"""Viable System Model: the VSM diagram, System 2 coordination, and a Cyberstride-style Bayesian monitor. Part 4."""
import json, math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Ellipse, FancyArrowPatch, Polygon
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU,BR='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3','#b08d3c'
OUT='../../complexity/cybernetics-4-viable-system/'; rng = np.random.default_rng(1972); RES = {}

# ---------- 1. the VSM diagram ----------
fig, ax = plt.subplots(figsize=(11, 7.2)); ax.set_xlim(0, 11); ax.set_ylim(0, 7.6); ax.axis('off')
def box(x, y, w, h, txt, fc, ec, fs=9.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.08', fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h / 2, txt, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal')
def arrow(p, q, col='#444', lw=1.3, style='-|>', rad=0.0, ls='-'):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=11, color=col, lw=lw, connectionstyle=f'arc3,rad={rad}', linestyle=ls))
# environment
env = Polygon([[0.2, 0.4], [1.6, 0.2], [2.4, 1.2], [2.2, 3.0], [2.6, 4.6], [1.8, 6.6], [0.6, 7.0], [0.15, 5.4], [0.5, 3.6], [0.1, 2.0]], closed=True, fc='#eef6ee', ec=C3, lw=1.5)
ax.add_patch(env); ax.text(1.25, 7.2, 'Environment', ha='center', color=C3, fontsize=10, fontweight='bold')
ax.text(1.25, 6.35, 'future and\nwider world', ha='center', fontsize=8, color='#555')
# operations S1: three units
for k, y in enumerate([0.6, 2.0, 3.4]):
    ax.add_patch(Ellipse((1.35, y + 0.5), 1.2, 0.85, fc='white', ec=C3, lw=1.2)); ax.text(1.35, y + 0.5, f'market\n{k + 1}', ha='center', va='center', fontsize=7.5, color='#555')
    ax.add_patch(Circle((4.0, y + 0.5), 0.55, fc='#e8f0fa', ec=C1, lw=1.6)); ax.text(4.0, y + 0.5, f'operation\n{k + 1}', ha='center', va='center', fontsize=7.8)
    box(5.3, y + 0.15, 1.2, 0.7, f'S1 mgmt {k + 1}', '#e8f0fa', C1, fs=8)
    arrow((1.95, y + 0.55), (3.45, y + 0.55), C3, rad=-0.15); arrow((3.45, y + 0.45), (1.95, y + 0.45), C3, rad=-0.15)
    arrow((5.3, y + 0.62), (4.55, y + 0.62)); arrow((4.55, y + 0.38), (5.3, y + 0.38))
ax.text(4.0, 4.55, 'System 1: operations', ha='center', fontsize=9, color=C1, fontweight='bold')
# S2 coordination
ax.add_patch(Polygon([[7.15, 0.9], [7.55, 1.6], [7.15, 2.3], [7.55, 3.0], [7.15, 3.7]], closed=False, fill=False, ec=PU, lw=2))
for y in (0.95, 2.35, 3.75): ax.plot([6.5, 7.15], [y - 0.2, y], color=PU, lw=1.2)
ax.text(7.7, 2.3, 'System 2\ncoordination\n(anti-oscillation)', fontsize=8, color=PU, va='center')
# metasystem
box(5.2, 4.9, 2.4, 0.75, 'System 3: control\ninside and now', '#fdf0e6', C2)
box(5.2, 5.95, 2.4, 0.7, 'System 4: intelligence\noutside and then', '#fdf0e6', C2)
box(5.2, 6.9, 2.4, 0.6, 'System 5: policy, identity', '#fdf0e6', C2, bold=True)
ax.plot([6.8, 6.8], [4.9, 0.95], color=C2, lw=1.4)
for y in (0.95, 2.35, 3.75): ax.plot([6.5, 6.8], [y + 0.12, y + 0.12], color=C2, lw=1.4)
arrow((6.8, 4.6), (6.8, 4.9), C2); ax.text(5.3, 4.62, 'command channel: resources,\naccountability', fontsize=7, color=C2)
arrow((6.0, 5.65), (6.0, 5.95), C2, style='<|-|>'); ax.text(6.55, 5.72, 'S3–S4 homeostat', fontsize=7, color=C2)
arrow((6.4, 6.65), (6.4, 6.9), C2, style='<|-|>')
# S3* audit
ax.add_patch(FancyArrowPatch((5.2, 5.05), (4.35, 4.38), arrowstyle='-|>', mutation_scale=10, color=BR, lw=1.4, linestyle='--', connectionstyle='arc3,rad=0.3'))
ax.text(4.1, 5.2, 'System 3*: audit,\ndirect into operations', fontsize=8, color=BR, ha='center')
# S4 to environment
arrow((5.2, 6.3), (2.3, 6.3), C3, rad=0.1); arrow((2.3, 6.1), (5.2, 6.1), C3, rad=0.1)
# algedonic channel
ax.plot([6.5, 9.9, 9.9], [0.5, 0.5, 7.2], color='#c62828', lw=1.8); arrow((9.9, 7.2), (7.6, 7.2), '#c62828', lw=1.8)
ax.text(9.75, 4.6, 'algedonic\nchannel:\nan alarm\nthat bypasses\nthe filters', fontsize=8, color='#c62828', ha='right')
ax.text(5.5, 0.05, 'Each operation is itself a viable system with the same structure: the model is recursive.', fontsize=8.5, color='#555', ha='center')
fig.tight_layout(); fig.savefig(OUT + 'fig_vsm.png'); plt.close(fig)

# ---------- 2. System 2: n units reacting to the same delayed signal ----------
def coord(n, c, tau=1.0, k=0.5, T=120, dt=0.01, umax=None, seed=0, xstar=0.0):
    r = np.random.default_rng(seed); steps = int(T / dt); d = int(tau / dt); x = np.zeros(steps + 1); g = k / (1 + c * (n - 1))
    umax = umax or 3.0
    for i in range(steps):
        xd = x[i - d] if i >= d else 0.0
        u = np.clip(g * (xd - xstar) + r.normal(0, 0.3, n), -umax, umax)   # each unit's correction (positive = draw down)
        x[i + 1] = x[i] + dt * (-u.sum() + r.normal(0, 0.5) )
    return np.arange(steps + 1) * dt, x
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.8))
for c, col, lab in [(0, C2, 'no coordination: each unit corrects the whole deviation'), (1, C3, 'System 2: units share the correction')]:
    t, x = coord(4, c); ax[0].plot(t, x, color=col, lw=1.1, label=lab)
ax[0].set_xlabel('time'); ax[0].set_ylabel('shared stock (deviation from target)'); ax[0].legend(fontsize=8, loc='lower left', framealpha=1, frameon=True); ax[0].set_ylim(-8, 9)
ax[0].set_title('Four units drawing on one stock, each seeing it with delay 1', fontsize=10)
ns = np.arange(1, 9); res = {}
for c, col, lab in [(0, C2, 'no coordination'), (0.5, C1, 'partial coordination (c = 0.5)'), (1, C3, 'full coordination')]:
    sd = [np.std(coord(n, c, seed=s)[1][2000:]) for n in ns for s in range(3)]; sd = np.array(sd).reshape(len(ns), 3).mean(1); res[c] = sd.tolist()
    ax[1].plot(ns, sd, 'o-', color=col, label=lab)
nc = math.pi / 2 / (0.5 * 1.0); ax[1].axvline(nc, color=GR, ls=':'); ax[1].text(nc + 0.1, ax[1].get_ylim()[1] * 0.45, f'n k τ = π/2:\nloop unstable\nwithout coordination', fontsize=8, color='#555')
ax[1].set_xlabel('number of operational units'); ax[1].set_ylabel('std of the shared stock'); ax[1].legend(fontsize=8, loc='upper left')
ax[1].set_title('Oscillation grows with the number of uncoordinated units', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_coordination.png'); plt.close(fig)
RES['coordination_sd'] = {str(k): v for k, v in res.items()}; print('coordination sd', {k: np.round(v, 2) for k, v in res.items()})

# ---------- 3. Cyberstride in the spirit of Harrison and Stevens (1971): a multi-process Bayesian monitor ----------
T = 120; tt = np.arange(T); level = 100 + 0.0 * tt; slope = np.zeros(T)
truth = np.zeros(T); mu = 100.0; b = 0.0
for t in range(T):
    if t == 40: mu += 8          # step: a strike, a new machine
    if t == 80: b = -0.6          # slope change: a slow decline
    mu += b; truth[t] = mu
y = truth + rng.normal(0, 1.0, T); y[60] += 9   # one transient: a misreported figure
models = {'steady': (1.0, 0.01, 1e-4), 'step': (1.0, 50.0, 1e-4), 'slope change': (1.0, 0.01, 0.4), 'transient': (50.0, 0.01, 1e-4)}   # (obs var, level var, slope var)
prior = {'steady': 0.91, 'step': 0.03, 'slope change': 0.03, 'transient': 0.03}
F = np.array([[1, 1], [0, 1]]); Hm = np.array([1.0, 0.0]); names = list(models)
comp = {j: (np.array([y[0], 0.0]), np.diag([4.0, 0.1]), prior[j]) for j in names}   # one Gaussian per most recent model (Harrison-Stevens class II)
post = {k: [] for k in models}; back = {k: [] for k in models}; fit = []
for t in range(1, T):
    joint = {}
    for j, (mj, Pj, wj) in comp.items():
        for k in names:
            V, Wl, Wb = models[k]; mp = F @ mj; Pp = F @ Pj @ F.T + np.diag([Wl, Wb]); S = Hm @ Pp @ Hm + V; K = Pp @ Hm / S; r = y[t] - Hm @ mp
            like = math.exp(-0.5 * r * r / S) / math.sqrt(2 * math.pi * S)
            joint[(j, k)] = (wj * prior[k] * like, mp + K * r, Pp - np.outer(K, Hm @ Pp))
    Z = sum(v[0] for v in joint.values())
    new = {}
    for k in names:
        ws = np.array([joint[(j, k)][0] / Z for j in names]); wk = ws.sum(); ms = [joint[(j, k)][1] for j in names]; Ps = [joint[(j, k)][2] for j in names]
        mk = sum(w * m_ for w, m_ in zip(ws, ms)) / wk; Pk = sum(w * (P_ + np.outer(m_ - mk, m_ - mk)) for w, m_, P_ in zip(ws, ms, Ps)) / wk
        new[k] = (mk, Pk, wk); post[k].append(wk)
    for j in names: back[j].append(sum(joint[(j, k)][0] for k in names) / Z)   # P(model at t-1 | data to t)
    comp = new; fit.append(sum(v[2] * v[0][0] for v in comp.values()))
post = {k: back[k][1:] + [np.nan] for k in models}   # diagnosis of day t-1, made once day t is seen
fig, ax = plt.subplots(2, 1, figsize=(11, 5.4), sharex=True, gridspec_kw=dict(height_ratios=[1.3, 1]))
ax[0].plot(tt, y, '.', color=GR, ms=4, label='daily production index (reported)'); ax[0].plot(tt[1:], fit, color=C1, lw=1.6, label='filtered level')
ax[0].plot(tt, truth, color='k', lw=0.8, ls=':', label='true level')
for x0, lab in [(40, 'step'), (60, 'one bad figure'), (80, 'slow decline starts')]: ax[0].axvline(x0, color=GR, lw=0.7, ls='--'); ax[0].text(x0 + 0.8, 113, lab, fontsize=8)
ax[0].set_ylabel('index'); ax[0].legend(fontsize=8, loc='lower left'); ax[0].set_ylim(70, 116)
for k, col in [('step', C2), ('slope change', PU), ('transient', BR)]: ax[1].plot(tt[1:], post[k], color=col, lw=1.4, label=f'P({k})')
ax[1].axhline(0.5, color=GR, ls=':'); ax[1].set_ylabel('probability, one day later'); ax[1].set_xlabel('day'); ax[1].legend(fontsize=8, ncol=3, loc='upper left'); ax[1].set_ylim(0, 1.05)
ax[0].set_title('A Cyberstride-style monitor: four Kalman models (steady, step, slope change, transient) weighted by Bayes', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_cyberstride.png'); plt.close(fig)
for k in ('step', 'slope change', 'transient'):
    pk = np.array(post[k]); print(k, 'days with P>0.5:', (np.flatnonzero(pk > 0.5) + 1).tolist()[:12])
json.dump(RES, open('vsm_results.json', 'w'), indent=1)
