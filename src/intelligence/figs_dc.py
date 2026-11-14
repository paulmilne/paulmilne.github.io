"""Figures for 'The Double Cross System'."""
import json, math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from doublecross import G, Hc, logit, sigm, drift, s_steady, simulate
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
OUT = '../../intelligence/double-cross/'
rng = np.random.default_rng(12); ss = s_steady(); N = 36

# ---- 1. credibility over time ----
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4))
for s, c, lab in [(0.0, C2, 'nothing of value (s = 0)'), (ss, BR, f'just enough to hold steady (s = {ss:.2f})'), (0.245, C1, 's = 0.25 (optimum, below)'), (G, C3, 'as much as a genuine agent (s = 0.30)')]:
    for k in range(6 if s > 0 else 1):
        hits = rng.random(N) < s; lo = logit(0.9) + np.cumsum(np.where(hits, math.log(G/Hc), math.log((1 - G)/(1 - Hc))))
        ax[0].plot(range(N + 1), np.r_[0.9, 1/(1 + np.exp(-lo))], color=c, lw=1 if k else 1.8, alpha=.5 if k else 1, label=lab if k == 0 else None)
ax[0].set_xlabel('monthly reports'); ax[0].set_ylabel("Abwehr's belief that the agent is genuine"); ax[0].legend(fontsize=7.5, loc='lower left'); ax[0].set_ylim(-0.02, 1.02)
ax[0].set_title('Credibility is earned with real secrets\n(sample histories for four policies)', fontsize=9.5)
sx = np.linspace(0, 0.45, 200)
ax[1].plot(sx, [drift(s) for s in sx], color=C1, lw=2); ax[1].axhline(0, color='k', lw=.8); ax[1].axvline(ss, color=BR, ls=':'); ax[1].axvline(G, color=C3, ls=':')
ax[1].text(ss + 0.005, -0.45, f's* = {ss:.3f}\nbreak-even', fontsize=8.5, color=BR); ax[1].text(G + 0.005, -0.45, 'genuine\nagent\'s rate', fontsize=8.5, color=C3)
ax[1].set_xlabel('s: fraction of reports carrying real, important, true information'); ax[1].set_ylabel('expected change in log-odds per report')
ax[1].set_title('Drift of German confidence: negative below s*, positive above', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT+'fig_credibility.png'); plt.close(fig)

# ---- 2. the optimum ----
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.9))
grid = np.linspace(0, 0.45, 91)
for Wc, c in [(10, GR), (40, C1), (160, C2)]:
    pay = []; 
    for s in grid: b, k = simulate(s, N, rng=rng, runs=6000); pay.append(Wc*b.mean() - k.mean())
    pay = np.array(pay); i = pay.argmax()
    ax[0].plot(grid, pay/Wc, color=c, lw=2, label=f'deception worth {Wc} real secrets'); ax[0].plot(grid[i], pay[i]/Wc, 'o', color=c)
ax[0].axvline(ss, color=BR, ls=':'); ax[0].set_xlabel('s'); ax[0].set_ylabel('net payoff, as a fraction of the deception\'s value'); ax[0].legend(fontsize=8)
ax[0].set_title(f'{N} monthly reports before D-Day: the best s (dots)', fontsize=9.5)
Ws = np.logspace(0.5, 3, 18); best = []
for Wc in Ws:
    pay = [Wc*simulate(s, N, rng=rng, runs=3000)[0].mean() - N*s for s in grid]; best.append(grid[int(np.argmax(pay))])
ax[1].semilogx(Ws, best, 'o-', color=C1); ax[1].axhline(ss, color=BR, ls=':'); ax[1].axhline(G, color=C3, ls=':')
ax[1].text(4, ss + 0.008, 'break-even s*', color=BR, fontsize=8.5); ax[1].text(4, G + 0.008, "genuine agent's rate", color=C3, fontsize=8.5)
ax[1].set_xlabel('value of the final deception, in real secrets'); ax[1].set_ylabel('best s'); ax[1].set_ylim(0, 0.42)
ax[1].set_title('The bigger the final lie, the more truth is worth spending', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT+'fig_optimum.png'); plt.close(fig)

# ---- 3. corroboration by controlled agents ----
r, prior = 3.0, 0.3; ks = np.arange(0, 9)
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw=dict(width_ratios=[1.1, 1]))
ax[0].plot(ks, [sigm(logit(prior) + k*math.log(r)) for k in ks], 'o-', color=C2, lw=2, label='Abwehr: reports treated as independent')
ax[0].plot(ks, [prior] + [sigm(logit(prior) + math.log(r))]*(len(ks) - 1), 's--', color=C1, lw=2, label='if recognised as one source')
ax[0].axhline(prior, color=GR, ls=':'); ax[0].set_xlabel('number of agents reporting the FUSAG build-up'); ax[0].set_ylabel('P(main landing at the Pas-de-Calais)')
ax[0].legend(fontsize=8, loc='lower right'); ax[0].set_ylim(0, 1.05); ax[0].set_title('Each report triples the odds, if it is independent', fontsize=9.5)
a = ax[1]; a.axis('off'); a.set_xlim(0, 10); a.set_ylim(0, 7)
a.text(5, 6.6, 'What the Abwehr saw: five independent sources', ha='center', fontsize=9, color=C2)
a.text(5, 5.9, 'Abwehr', ha='center', fontsize=8.5, bbox=dict(fc='#fff', ec=C2, boxstyle='round'))
a.text(5, 3.0, 'What it was: one author', ha='center', fontsize=9, color=C1)
a.text(5, 0.35, "MI5's B1A and the Twenty Committee", ha='center', fontsize=8.5, bbox=dict(fc='#fff', ec=C1, boxstyle='round'))
for i, nm in enumerate(['GARBO', 'BRUTUS', 'TATE', 'TRICYCLE', 'others']):
    x = 1 + i*2
    a.text(x, 4.5, nm, ha='center', fontsize=7.5, bbox=dict(fc='#fbeee6', ec=C2, boxstyle='round'))
    a.annotate('', (5, 5.65), (x, 4.8), arrowprops=dict(arrowstyle='->', color=C2, lw=1))
    a.text(x, 1.9, nm, ha='center', fontsize=7.5, bbox=dict(fc='#eef3fa', ec=C1, boxstyle='round'))
    a.annotate('', (x, 1.6), (5, 0.65), arrowprops=dict(arrowstyle='->', color=C1, lw=1))
fig.tight_layout(); fig.savefig(OUT+'fig_corroboration.png'); plt.close(fig)

# ---- 4. timing: true information that arrives too late ----
t = np.linspace(-6, 24, 400); tau = 6.0
fig, ax = plt.subplots(figsize=(7.2, 3.7))
ax.plot(t, np.where(t > 0, 1 - np.exp(-t/tau), 0), color=C2, lw=2, label='military value of the warning to the enemy')
ax.plot(t, np.ones_like(t)*0.6, color=C1, lw=2, label='credibility gained when it proves true')
ax.axvline(0, color='k', lw=.8); ax.text(0.3, 1.02, 'the landings begin', fontsize=8.5)
ax.axvspan(-6, 0, color=GR, alpha=.12)
ax.annotate("GARBO's D-Day warning: sent around 3 a.m.\non 6 June, read in Madrid hours later,\nafter the first troops were ashore", (-2.5, 0.0), xytext=(4, 0.25), fontsize=8.5, arrowprops=dict(arrowstyle='->', color=GR))
ax.set_xlabel('hours of warning the enemy receives before the event (negative: received after it)'); ax.set_ylabel('relative size'); ax.set_ylim(-0.02, 1.12)
ax.legend(fontsize=8, loc='upper left', bbox_to_anchor=(0.0, 0.93)); ax.set_title('Free credibility: true information timed to be useless', fontsize=10)
fig.tight_layout(); fig.savefig(OUT+'fig_timing.png'); plt.close(fig)
