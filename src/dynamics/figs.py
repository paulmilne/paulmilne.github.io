import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Arc
from scipy.linalg import solve_continuous_are
from scipy.integrate import quad
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
NW, LG, HM = '../../explainers/newtonian-mechanics/', '../../explainers/lagrangian-mechanics/', '../../explainers/hamiltonian-mechanics/'
S = json.load(open('sims.json'))
def arrow(ax, x0, y0, dx, dy, c, lab=None, off=(0.05, 0.05)):
    ax.annotate('', xy=(x0 + dx, y0 + dy), xytext=(x0, y0), arrowprops=dict(arrowstyle='-|>', color=c, lw=1.8))
    if lab: ax.text(x0 + dx + off[0], y0 + dy + off[1], lab, color=c, fontsize=10)
# ---------- Newton: free-body diagrams ----------
fig, axs = plt.subplots(1, 2, figsize=(10, 4.6))
ax = axs[0]; ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.3, 1.5); ax.set_ylim(-1.7, 0.35)
th = np.radians(35); bx, by = np.sin(th), -np.cos(th); ax.plot([-.4, .4], [0, 0], color='k', lw=2); ax.plot([0, bx], [0, by], color='#555', lw=1.5)
ax.add_patch(Circle((bx, by), .08, color=C1)); ax.plot([0, 0], [0, -1.15], ls=':', color=GR); ax.add_patch(Arc((0, 0), .5, .5, theta1=-90, theta2=-90 + 35, color=GR)); ax.text(.07, -.38, 'θ', fontsize=11)
arrow(ax, bx, by, 0, -.55, RD, 'mg'); arrow(ax, bx, by, -.4 * np.sin(th), .4 * np.cos(th), C2, 'T (unknown)', (-.95, -.05))
ax.set_title('Pendulum: gravity and an unknown tension', fontsize=10)
ax = axs[1]; ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.6, 1.8); ax.set_ylim(-1.5, 1.5)
ax.add_patch(Circle((0, 0), 1, fill=False, ec='#555', lw=1.5)); ax.plot([0, 0], [-1.4, 1.4], ls='--', color=GR); ax.annotate('', xy=(.35, 1.32), xytext=(-.35, 1.32), arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=-.4', color=GR)); ax.text(.42, 1.3, 'ω', fontsize=11, color=GR)
th = np.radians(50); bx, by = np.sin(th), -np.cos(th); ax.add_patch(Circle((bx, by), .07, color=C1))
arrow(ax, bx, by, 0, -.5, RD, 'mg'); arrow(ax, bx, by, -.45 * bx, -.45 * by, C2, 'N (unknown)', (-.5, .1)); arrow(ax, bx, by, .5, 0, PU, 'mω²r sinθ\n(rotating frame)', (.05, -.15))
ax.set_title('Bead on a spinning hoop: constraint force and a fictitious force', fontsize=10)
fig.tight_layout(); fig.savefig(NW + 'fig_fbd.png'); plt.close(fig)
# hoop bifurcation
fig, axs = plt.subplots(1, 2, figsize=(10, 3.9)); w = np.array(S['hoop_w'])
ax = axs[0]; eq = np.array(S['hoop_eq']); ax.plot(w, eq, color=C1, lw=2, label='stable'); ax.plot(w, -eq, color=C1, lw=2)
ax.plot(w[w <= 1], 0 * w[w <= 1], color=C1, lw=2); ax.plot(w[w > 1], 0 * w[w > 1], color=C1, lw=2, ls='--', label='unstable')
ax.set_xlabel('spin rate ω ÷ √(g/R)'); ax.set_ylabel('equilibrium angle θ* (degrees)'); ax.legend(fontsize=8.5); ax.set_title('Above a critical spin the bottom becomes unstable', fontsize=9.5)
ax = axs[1]; thg = np.linspace(-np.pi, np.pi, 400)
for ww, c in ((0.6, GR), (1.0, C3), (1.5, C1), (2.2, C2)):
    U = -np.cos(thg) - 0.5 * ww ** 2 * np.sin(thg) ** 2; ax.plot(np.degrees(thg), U, color=c, lw=1.6, label=f'ω = {ww}')
ax.set_xlabel('θ (degrees)'); ax.set_ylabel('effective potential (units of mgR)'); ax.legend(fontsize=8); ax.set_title('Effective potential: one well splits into two', fontsize=9.5)
fig.tight_layout(); fig.savefig(NW + 'fig_hoop.png'); plt.close(fig)
# ---------- Lagrange: brachistochrone ----------
fig, ax = plt.subplots(figsize=(8, 4)); g = 9.81; X, Y = np.pi, 2.0
def tcurve(xf, yf, dxf, dyf):
    T_ = quad(lambda s: np.sqrt(dxf(s) ** 2 + dyf(s) ** 2) / np.sqrt(2 * g * yf(s)), 0, 1, limit=200)[0]; s = np.linspace(0, 1, 400); return T_, xf(s), yf(s)
h = np.pi / 2
curves = [('straight line', lambda s: X * s, lambda s: Y * s, lambda s: X + 0 * s, lambda s: Y + 0 * s, GR),
          ('quarter ellipse', lambda s: X * (1 - np.cos(s * h)), lambda s: Y * np.sin(s * h), lambda s: X * h * np.sin(s * h), lambda s: Y * h * np.cos(s * h), C3),
          ('cycloid (the brachistochrone)', lambda s: s * np.pi - np.sin(s * np.pi), lambda s: 1 - np.cos(s * np.pi), lambda s: np.pi * (1 - np.cos(s * np.pi)), lambda s: np.pi * np.sin(s * np.pi), C2)]
for lab, fx, fy, dfx, dfy, c in curves:
    T_, x, y = tcurve(fx, fy, dfx, dfy); ax.plot(x, -y, color=c, lw=2, label=f'{lab}: {T_:.3f} s'); print(lab, T_)
ax.plot([0, X], [0, -Y], 'ko', ms=5); ax.set_aspect('equal'); ax.set_xlabel('x (m)'); ax.set_ylabel('height (m)'); ax.legend(fontsize=8.5, loc='upper right'); ax.set_title("Bernoulli's challenge (1696): the fastest slide from rest between two points", fontsize=9.5)
fig.tight_layout(); fig.savefig(LG + 'fig_brachistochrone.png'); plt.close(fig)
# action: stationary, not always least
a = np.array(S['act_a']); fig, ax = plt.subplots(figsize=(8, 3.8))
for T, c, lab in (('2.0', C1, 'T = 2 (less than half a period, π)'), ('4.0', C2, 'T = 4 (more than half a period)')):
    v = np.array(S['act'][T]); ax.plot(a, v - v[len(v) // 2], color=c, lw=2, label=lab)
ax.axvline(0, color='k', lw=.6); ax.set_xlabel('size of the wiggle added to the true path'); ax.set_ylabel('change in action'); ax.legend(fontsize=8.5)
ax.set_title('Harmonic oscillator: the true path makes the action stationary — a minimum only for short times', fontsize=9.5)
fig.tight_layout(); fig.savefig(LG + 'fig_stationary.png'); plt.close(fig)
# ---------- Hamilton: pendulum phase portrait + Liouville ----------
fig, axs = plt.subplots(1, 2, figsize=(11, 4.4))
q, p = np.meshgrid(np.linspace(-np.pi, np.pi, 400), np.linspace(-3, 3, 300)); Hh = 0.5 * p ** 2 - np.cos(q)
ax = axs[0]; ax.contour(q, p, Hh, levels=np.r_[np.linspace(-0.95, 0.9, 9), 1.4, 2.0, 2.8], colors=C1, linewidths=.9)
ax.contour(q, p, Hh, levels=[1.0], colors=RD, linewidths=2); ax.set_xlabel('angle q'); ax.set_ylabel('momentum p'); ax.set_title('Pendulum phase portrait: level sets of the energy', fontsize=9.5)
ax.text(-0.5, 0.2, 'oscillation', fontsize=8.5); ax.text(-0.6, 2.3, 'rotation', fontsize=8.5); ax.text(1.4, 1.25, 'separatrix', color=RD, fontsize=8.5)
ax = axs[1]; ax.contour(q, p, Hh, levels=np.r_[np.linspace(-0.95, 0.9, 9), 1.0, 1.4], colors='#ddd', linewidths=.7)
for (sym, c) in (('symp', C1), ('euler', C2)):
    for k, snap in enumerate(S['cloud'][sym]):
        if sym == 'euler' and k == 0: continue
        ax.fill(snap[0], snap[1], color=c, alpha=.35 if sym == 'symp' else .2, ec=c, lw=.8)
ax.text(-3.0, 2.6, f"symplectic: area stays {S['cloud']['symp'][-1][2]:.3f}", color=C1, fontsize=8.5); ax.text(-3.0, 2.25, f"explicit Euler: area grows to {S['cloud']['euler'][-1][2]:.3f}", color=C2, fontsize=8.5)
ax.set_xlim(-np.pi, np.pi); ax.set_ylim(-3, 3); ax.set_xlabel('angle q'); ax.set_title("Liouville's theorem: a blob of states shears but keeps its area", fontsize=9.5)
fig.tight_layout(); fig.savefig(HM + 'fig_phase.png'); plt.close(fig)
# double pendulum Poincare
fig, axs = plt.subplots(1, 4, figsize=(13, 3.6), sharey=True)
for ax, E in zip(axs, ('-2.0', '-1.0', '0.0', '1.0')):
    P = np.array(S['poincare'][E]); cm = plt.cm.tab20(P[:, 2].astype(int) % 20)
    ax.scatter(P[:, 0], P[:, 1], s=.6, c=cm); ax.set_title(f'E = {E}', fontsize=9.5); ax.set_xlabel('θ₂'); ax.set_xlim(-np.pi, np.pi); ax.grid(False)
axs[0].set_ylabel('p₂'); fig.suptitle('Double pendulum (equal masses and lengths), Poincaré section where θ₁ = 0: smooth curves (regular motion) dissolve into scattered dots (chaos) as the energy rises', fontsize=9.5)
fig.tight_layout(); fig.savefig(HM + 'fig_poincare.png'); plt.close(fig)
# Bohr-Sommerfeld
fig, ax = plt.subplots(figsize=(6.2, 5)); hbar = 1
for n in range(6):
    E = (n + .5) * hbar; r = np.sqrt(2 * E); tt = np.linspace(0, 2 * np.pi, 300); ax.plot(r * np.cos(tt), r * np.sin(tt), color=C1, lw=1.4)
    ax.text(r * np.cos(.75) + .05, r * np.sin(.75) + .05, f'n = {n}', fontsize=8, color=C1)
ax.set_aspect('equal'); ax.set_xlabel('position q'); ax.set_ylabel('momentum p'); ax.set_title('Harmonic oscillator: orbits enclosing area (n + ½)h,\nthe Bohr–Sommerfeld rule, give energies (n + ½)ħω', fontsize=9.5)
fig.tight_layout(); fig.savefig(HM + 'fig_quantum.png'); plt.close(fig)
# optimal control: minimum-time double integrator (bang-bang) and LQR
fig, axs = plt.subplots(1, 2, figsize=(11, 4.3))
ax = axs[0]; v = np.linspace(-3, 3, 300); ax.plot(-0.5 * v * np.abs(v), v, color=RD, lw=2, label='switching curve x = −½ v|v|')
for x0, v0 in ((3, 0), (-2, 1.5), (1, 2), (-3, -1)):
    # control: u = -1 above curve, +1 below
    x, vv = x0, v0; X_, V_ = [x], [vv]; h = .002
    for _ in range(20000):
        s = x + 0.5 * vv * abs(vv); u = -1 if s > 0 else 1
        if abs(s) < 1e-3: u = -np.sign(vv)
        vv += u * h; x += vv * h; X_.append(x); V_.append(vv)
        if x * x + vv * vv < 1e-4: break
    ax.plot(X_, V_, color=C1, lw=1.4); ax.plot(x0, v0, 'o', color=C1, ms=4)
ax.plot(0, 0, 'k*', ms=10); ax.set_xlabel('position x'); ax.set_ylabel('velocity v'); ax.legend(fontsize=8.5, loc='upper right'); ax.set_title('Minimum time to the origin with |u| ≤ 1: full thrust, then full brake', fontsize=9.5)
ax = axs[1]; A = np.array([[0, 1], [0, 0]]); B = np.array([[0], [1]])
for r_, c in ((10, C2), (1, C1), (0.1, C3)):
    P = solve_continuous_are(A, B, np.eye(2), np.array([[r_]])); K = (B.T @ P) / r_; x = np.array([3.0, 0.0]); tr = [x.copy()]
    for _ in range(4000): x = x + 0.005 * (A - B @ K) @ x; tr.append(x.copy())
    tr = np.array(tr); ax.plot(tr[:, 0], tr[:, 1], color=c, lw=1.8, label=f'R = {r_}: K = [{K[0,0]:.2f}, {K[0,1]:.2f}]')
ax.plot(3, 0, 'ko', ms=4); ax.plot(0, 0, 'k*', ms=10); ax.set_xlabel('position x'); ax.set_ylabel('velocity v'); ax.legend(fontsize=8.5, loc='lower left'); ax.set_title('LQR: smooth feedback, trading speed against effort', fontsize=9.5)
fig.tight_layout(); fig.savefig(HM + 'fig_control.png'); plt.close(fig)
print('ok')
