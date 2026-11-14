"""Figures for the determinant, trace and vector-product sections of the eigenvectors explainer."""
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Ellipse
from scipy.linalg import expm
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
out='../../explainers/eigenvectors/'

# ---- determinant as signed area ----
mats = [("A = [2 1; 1 2]", np.array([[2, 1], [1, 2]])), ("shear [1 1.2; 0 1]", np.array([[1, 1.2], [0, 1]])),
        ("reflection [0 1; 1 0]", np.array([[0, 1], [1, 0]])), ("projection [1 1; 1 1]/2", np.array([[.5, .5], [.5, .5]]))]
fig, ax = plt.subplots(1, 4, figsize=(12, 3.4))
for a, (name, M) in zip(ax, mats):
    d = np.linalg.det(M); sq = np.array([[0, 0], [1, 0], [1, 1], [0, 1]]); im = sq@M.T
    a.add_patch(Polygon(sq, closed=True, fc='none', ec=GR, ls='--'))
    a.add_patch(Polygon(im, closed=True, fc=(C1 if d > 1e-9 else C2) + '33', ec=C1 if d > 1e-9 else C2, lw=1.5))
    # mark the image of e1 and e2 so orientation is visible
    a.annotate('', im[1], (0, 0), arrowprops=dict(arrowstyle='->', color=C3, lw=2)); a.annotate('', im[3], (0, 0), arrowprops=dict(arrowstyle='->', color=PU, lw=2))
    off = {0: ([0.08, -0.22], [-0.35, 0.08]), 1: ([0.08, -0.22], [-0.35, 0.08]), 2: ([0.08, 0.05], [0.05, -0.25]), 3: ([0.12, -0.2], [-0.42, 0.05])}[mats.index((name, M)) if False else [n for n, _ in mats].index(name)]
    a.text(*(im[1] + off[0]), 'Ae₁', color=C3); a.text(*(im[3] + off[1]), 'Ae₂', color=PU)
    a.set_xlim(-0.4, 3.3); a.set_ylim(-0.4, 3.3); a.set_aspect('equal')
    lab = f'det = {d:+.2f}'.replace('+-', '-') + ('  (flipped)' if d < -1e-9 else ('  (flattened)' if abs(d) < 1e-9 else ''))
    a.set_title(f'{name}\n{lab}', fontsize=9.5)
fig.text(0.5, 0.01, 'The dashed unit square (area 1) and its image. The determinant is the image\'s area, negative when the order of Ae₁ and Ae₂ is reversed.', ha='center', fontsize=8.5)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(out+'fig_det_area.png'); plt.close(fig)

# ---- trace as the rate of change of area (Liouville) ----
def area(P): x, y = P[:, 0], P[:, 1]; return 0.5*abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
th = np.linspace(0, 2*np.pi, 400, endpoint=False); disc = np.c_[0.5*np.cos(th) + 1.5, 0.5*np.sin(th)]
cases = [("stable spiral, tr A = −0.4", np.array([[-0.2, -1], [1, -0.2]])), ("saddle, tr A = 0", np.array([[0.5, 0], [0, -0.5]])), ("unstable node, tr A = +0.5", np.array([[0.3, 0.1], [0, 0.2]]))]
fig, ax = plt.subplots(1, 4, figsize=(13, 3.4), gridspec_kw=dict(width_ratios=[1, 1, 1, 1.2]))
ts = [0, 1, 2, 3]; cols = [PU, C3, BR, C2]
for a, (name, M), lc in zip(ax[:3], cases, [C1, GR, C2]):
    for t, c in zip(ts, cols):
        P = disc@expm(M*t).T; a.fill(P[:, 0], P[:, 1], color=c, alpha=.25, ec=c, lw=1, label=f't = {t}')
    a.set_aspect('equal'); a.set_title(name, fontsize=9.5); a.set_xlim(-3, 4); a.set_ylim(-3, 3)
    tt = np.linspace(0, 3, 30); A0 = area(disc)
    ax[3].plot(tt, [area(disc@expm(M*t).T)/A0 for t in tt], 'o', ms=3, color=lc, label=name.split(',')[0])
    ax[3].plot(tt, np.exp(np.trace(M)*tt), color=GR, lw=1)
ax[0].legend(fontsize=7.5, loc='lower left')
ax[3].set_yscale('log'); ax[3].set_xlabel('time t'); ax[3].set_ylabel('area ÷ starting area'); ax[3].legend(fontsize=7.5)
ax[3].set_title('measured area (dots) and e^(t·tr A) (lines)', fontsize=9.5)
fig.tight_layout(); fig.savefig(out+'fig_trace_flow.png'); plt.close(fig)

# ---- data: variables as vectors, and the covariance ellipse ----
rng = np.random.default_rng(3); S0 = np.array([[3, 1.6], [1.6, 1.4]]); Xs = rng.multivariate_normal([0, 0], S0, 400)
Xc = Xs - Xs.mean(0); S = Xc.T@Xc/(len(Xs) - 1); ev, V = np.linalg.eigh(S); r = S[0, 1]/np.sqrt(S[0, 0]*S[1, 1])
print('dataset: S', S.round(3).tolist(), 'eig', ev.round(3), 'tr', np.trace(S).round(3), 'det', np.linalg.det(S).round(3), 'r', round(r, 3), 'angle', np.degrees(np.arccos(r)).round(1))
fig, ax = plt.subplots(1, 3, figsize=(12.5, 4))
a = ax[0]; a.set_aspect('equal'); a.axis('off'); a.set_xlim(-0.3, 1.5); a.set_ylim(-0.3, 1.3)
ang = np.arccos(r)
a.annotate('', (1.2, 0), (0, 0), arrowprops=dict(arrowstyle='-|>', color=C1, lw=2.2)); a.text(1.22, -0.08, 'x (centred)', color=C1)
yv = 1.0*np.array([np.cos(ang), np.sin(ang)]); a.annotate('', yv, (0, 0), arrowprops=dict(arrowstyle='-|>', color=C2, lw=2.2)); a.text(yv[0] + 0.03, yv[1] + 0.03, 'y (centred)', color=C2)
tt = np.linspace(0, ang, 50); a.plot(0.3*np.cos(tt), 0.3*np.sin(tt), color='k', lw=1); a.text(0.33, 0.12, f'θ = {np.degrees(ang):.0f}°', fontsize=9)
a.plot([yv[0], yv[0]], [0, yv[1]], color=GR, ls=':'); a.text(yv[0] - 0.05, -0.12, 'projection', fontsize=8, color='#555', ha='center')
a.set_title(f'Each variable is a vector with 400 components\n(one per observation). Correlation r = cos θ = {r:.2f}', fontsize=9.5)
a = ax[1]; a.scatter(Xs[:, 0], Xs[:, 1], s=6, color=C1, alpha=.35)
for k in (2, 1):
    a.add_patch(Ellipse((Xs[:, 0].mean(), Xs[:, 1].mean()), 2*k*np.sqrt(ev[1]), 2*k*np.sqrt(ev[0]), angle=np.degrees(np.arctan2(V[1, 1], V[0, 1])), fc='none', ec=C2, lw=1.5 if k == 1 else .8))
a.set_aspect('equal'); a.set_xlim(-6, 6); a.set_ylim(-4.5, 4.5)
a.set_title(f'tr Σ = {np.trace(S):.2f} (total variance)\ndet Σ = {np.linalg.det(S):.2f} (generalised variance)', fontsize=9.5)
a = ax[2]
for rr, c in [(0, C1), (0.6, C3), (0.9, BR), (0.99, C2)]:
    Sr = np.array([[1, rr], [rr, 1]]); w, U = np.linalg.eigh(Sr)
    a.add_patch(Ellipse((0, 0), 2*np.sqrt(w[1]), 2*np.sqrt(max(w[0], 1e-6)), angle=45 if rr > 0 else 0, fc='none', ec=c, lw=1.8, label=f'r = {rr}: det = 1 − r² = {1 - rr*rr:.2f}'))
a.set_aspect('equal'); a.set_xlim(-1.8, 1.8); a.set_ylim(-1.8, 1.8); a.legend(fontsize=7.5, loc='lower right')
a.set_title('Standardised variables: the ellipse of the correlation matrix.\nIts area is π√det; it flattens as r → 1', fontsize=9.5)
fig.tight_layout(); fig.savefig(out+'fig_data_products.png'); plt.close(fig)
