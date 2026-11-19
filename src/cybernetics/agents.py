"""Governing agentic AI: oversight bandwidth, and open-world variety (Heaps and Good-Turing). Part 5."""
import json, math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.stats import norm
from scipy.optimize import brentq
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU,BR='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3','#b08d3c'
OUT='../../complexity/cybernetics-5-governing-agents/'; rng = np.random.default_rng(2026); RES = {}

# ---------- 1. oversight bandwidth ----------
def caught(lam, B, h=0.01, dprime=None, block_h=0.0, block_b=0.0):
    """Fraction of harmful actions stopped. lam actions/hour, human reviews B/hour, harmful fraction h.
    Attenuation blocks a fraction block_h of harmful and block_b of benign actions before review.
    Without a monitor the human samples at random; with a monitor (separation dprime) the human reviews the top-scoring actions."""
    lh, lb = lam * h * (1 - block_h), lam * (1 - h) * (1 - block_b); n = lh + lb
    stopped_by_block = block_h
    if n <= B: rev = 1.0
    elif dprime is None: rev = B / n
    else:
        q = B / n; ph = lh / n
        z = brentq(lambda z: ph * norm.sf(z - dprime) + (1 - ph) * norm.sf(z) - q, -10, 20); rev = norm.sf(z - dprime)
    return stopped_by_block + (1 - block_h) * rev
lams = np.logspace(1, 5, 200); B = 60
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4))
curves = [(dict(), GR, 'human reviews a random sample'), (dict(dprime=2.0), C1, '+ automated monitor (amplifier), d′ = 2'),
          (dict(dprime=3.0), PU, '+ better monitor, d′ = 3'), (dict(dprime=2.0, block_h=0.6, block_b=0.2), C3, '+ policy filter (attenuator) blocks 60% of harmful, 20% of benign')]
for kw, col, lab in curves:
    c = np.array([caught(l, B, **kw) for l in lams]); ax[0].semilogx(lams, 1 - c, color=col, lw=2, label=lab)
    RES[lab] = {str(int(l)): float(1 - caught(l, B, **kw)) for l in (100, 1000, 10000, 100000)}
ax[0].axvline(B, color=GR, ls=':'); ax[0].text(B * 0.9, 0.06, 'actions =\nreview capacity', fontsize=8, color='#555', ha='right')
ax[0].set_xlabel('agent actions per hour (one reviewer: 60 reviews per hour)'); ax[0].set_ylabel('fraction of harmful actions that escape'); ax[0].set_ylim(-0.02, 1.02)
ax[0].legend(fontsize=7.5, loc='upper left', bbox_to_anchor=(0, 1.0), framealpha=1, frameon=True); ax[0].set_title('Oversight is a variety problem: amplify, attenuate, or lose', fontsize=10)
# variety view: bits per hour the oversight system can resolve vs bits per hour the fleet generates
G = np.array([1, 10, 100]); ax[1].loglog(lams, lams, color='k', lw=1.5, label='actions to be overseen per hour')
for g, col in zip(G, [GR, C1, C3]): ax[1].loglog(lams, np.full_like(lams, B * g), color=col, ls='--', label=f'human capacity × amplification G = {g}')
ax[1].fill_between(lams, B, lams, where=lams > B, color=C2, alpha=0.07)
ax[1].set_xlabel('agent actions per hour'); ax[1].set_ylabel('per hour'); ax[1].legend(fontsize=8, loc='upper left')
ax[1].set_title('The requisite variety condition: V_human × G ≥ V_agents at peak', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_oversight.png'); plt.close(fig)
print(json.dumps(RES, indent=0)[:800])

# ---------- 2. open-world variety: Heaps' law, Good-Turing, and enumeration elasticity ----------
V = 2_000_000; ranks = np.arange(1, V + 1)
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4)); slopes = {}
for s, col in [(1.25, C2), (1.6, C1), (3.0, C3)]:
    p = ranks ** -s; p /= p.sum(); beta = 1 / s
    N = 400_000; draws = rng.choice(V, size=N, p=p)
    ns = np.unique(np.logspace(2, math.log10(N), 25).astype(int)); seen_first = {}
    K, miss_true, miss_gt = [], [], []
    seen = np.zeros(V, bool); counts = np.zeros(V, int); i0 = 0
    for n in ns:
        chunk = draws[i0:n]; np.add.at(counts, chunk, 1); seen[chunk] = True; i0 = n
        K.append(seen.sum()); miss_true.append(p[~seen].sum()); miss_gt.append((counts == 1).sum() / n)
    K, miss_true, miss_gt = map(np.array, (K, miss_true, miss_gt))
    bK = np.polyfit(np.log(ns[8:]), np.log(K[8:]), 1)[0]; bM = np.polyfit(np.log(ns[8:]), np.log(miss_true[8:]), 1)[0]
    slopes[s] = dict(beta_theory=beta, beta_fit=float(bK), missing_mass_slope=float(bM), predicted=-(1 - beta))
    ax[0].loglog(ns, K, 'o-', color=col, ms=3, label=f'Zipf exponent {s}: Heaps β = {bK:.2f}')
    ax[1].loglog(ns, miss_true, '-', color=col, lw=2, label=f'β = {bK:.2f}: slope {bM:.2f} (1 − β = {1 - bK:.2f})')
    ax[1].loglog(ns, miss_gt, ':', color=col, lw=1.5)
ax[0].set_xlabel('disturbances observed (enumeration effort n)'); ax[0].set_ylabel('distinct disturbance classes seen'); ax[0].legend(fontsize=8)
ax[0].set_title('Heaps\' law: new classes keep appearing, K(n) ∝ n^β', fontsize=10)
ax[1].set_xlabel('enumeration effort n'); ax[1].set_ylabel('traffic in classes not yet enumerated'); ax[1].legend(fontsize=7.8, loc='lower left')
ax[1].set_title('Unhandled traffic falls as n^−(1−β) (dotted: Good–Turing estimate N₁/n)', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_open_world.png'); plt.close(fig)
RES['open_world'] = {str(k): v for k, v in slopes.items()}; print(slopes)
json.dump(RES, open('agents_results.json', 'w'), indent=1)
