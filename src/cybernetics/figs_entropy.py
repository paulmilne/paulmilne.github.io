"""Figures for the entropy and information explainer."""
import math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3'
OUT='../../explainers/entropy-and-information/'
h = lambda p: np.where((p > 0) & (p < 1), -p*np.log2(np.clip(p,1e-300,1)) - (1-p)*np.log2(np.clip(1-p,1e-300,1)), 0.0)
H = lambda q: -sum(x*math.log2(x) for x in np.ravel(q) if x > 0)

# 1. surprise and binary entropy; BSC capacity
p = np.linspace(0.001, 0.999, 500)
fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.4))
ax[0].plot(p, -np.log2(p), color=C1); ax[0].set_xlabel('probability p of the event'); ax[0].set_ylabel('surprise −log₂ p (bits)'); ax[0].set_ylim(0, 8)
for q, lab in [(0.5, 'coin: 1 bit'), (1/6, 'die: 2.58'), (1/26, 'letter: 4.70')]: ax[0].plot(q, -math.log2(q), 'o', color=C2); ax[0].annotate(lab, (q, -math.log2(q)), xytext=(8, 4), textcoords='offset points', fontsize=8)
ax[0].set_title('Rare events carry more information', fontsize=10)
ax[1].plot(p, h(p), color=C1); ax[1].set_xlabel('p (probability of heads)'); ax[1].set_ylabel('H (bits)'); ax[1].set_title('Entropy of a biased coin', fontsize=10)
ax[2].plot(p, 1 - h(p), color=C3); ax[2].set_xlabel('crossover probability ε'); ax[2].set_ylabel('capacity (bits per use)')
ax[2].set_title('Binary symmetric channel: C = 1 − h(ε)', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_binary.png'); plt.close(fig)

# 2. information diagram for a worked example: X = weather (3 states), Y = umbrella (2 states)
P = np.array([[0.40, 0.05], [0.10, 0.15], [0.02, 0.28]])   # rows: sun, cloud, rain; cols: no umbrella, umbrella
Hx, Hy, Hxy = H(P.sum(1)), H(P.sum(0)), H(P); I = Hx + Hy - Hxy
print(f'H(X)={Hx:.3f} H(Y)={Hy:.3f} H(X,Y)={Hxy:.3f} I={I:.3f} H(X|Y)={Hxy-Hy:.3f} H(Y|X)={Hxy-Hx:.3f}')
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.9), gridspec_kw=dict(width_ratios=[1, 1.4]))
ax[0].axis('off'); cell = ax[0].table(cellText=[[f'{v:.2f}' for v in r] for r in P], rowLabels=['sun', 'cloud', 'rain'], colLabels=['no umbrella', 'umbrella'], loc='center', cellLoc='center')
cell.scale(1, 1.8); ax[0].set_title('Joint distribution p(x, y)', fontsize=10)
ax[1].add_patch(Circle((-0.55, 0), 1.0, fc=C1, alpha=.18, ec=C1, lw=2)); ax[1].add_patch(Circle((0.55, 0), 0.85, fc=C2, alpha=.18, ec=C2, lw=2))
ax[1].text(-1.0, 0, f'H(X|Y)\n{Hxy-Hy:.2f}', ha='center', va='center', fontsize=10); ax[1].text(0.0, 0, f'I(X;Y)\n{I:.2f}', ha='center', va='center', fontsize=10, fontweight='bold')
ax[1].text(0.95, 0, f'H(Y|X)\n{Hxy-Hx:.2f}', ha='center', va='center', fontsize=10)
ax[1].text(-0.55, 1.12, f'H(X) = {Hx:.2f} (weather)', ha='center', color=C1); ax[1].text(0.55, -1.08, f'H(Y) = {Hy:.2f} (umbrella)', ha='center', color=C2)
ax[1].set_xlim(-1.9, 1.9); ax[1].set_ylim(-1.3, 1.3); ax[1].set_aspect('equal'); ax[1].axis('off'); ax[1].set_title(f'Information diagram (bits); H(X,Y) = {Hxy:.2f}', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_venn.png'); plt.close(fig)

# 3. variety vs entropy: uniform maximises; data processing inequality illustration
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.5))
rng = np.random.default_rng(2); n = 8
for k, (alpha, col, lab) in enumerate([(100, C1, 'nearly uniform'), (1, C3, 'moderately uneven'), (0.15, C2, 'very uneven')]):
    q = np.sort(rng.dirichlet(np.full(n, alpha)))[::-1]
    ax[0].bar(np.arange(n) + (k - 1) * 0.27, q, 0.27, color=col, label=f'{lab}: H = {H(q):.2f} bits')
ax[0].axhline(1 / n, color=GR, ls=':'); ax[0].set_xlabel('state'); ax[0].set_ylabel('probability'); ax[0].legend(fontsize=8)
ax[0].set_title(f'8 states: variety log₂ 8 = 3 bits is the most entropy can be', fontsize=10)
eps = np.linspace(0, 0.5, 200); ixy = 1 - h(eps); ixz = 1 - h(2 * eps * (1 - eps))
ax[1].plot(eps, ixy, color=C1, label='I(X;Y): one noisy copy'); ax[1].plot(eps, ixz, color=C2, label='I(X;Z): a copy of the copy')
ax[1].set_xlabel('noise ε of each binary channel'); ax[1].set_ylabel('bits'); ax[1].legend(fontsize=8.5)
ax[1].set_title('Data processing: X → Y → Z can only lose information', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_variety.png'); plt.close(fig)
print('done')
