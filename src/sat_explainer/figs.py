import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1, C2, C3, GR = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888'
OUT = '../../explainers/sat-solvers/'; d = json.load(open('exps.json'))
fig, ax = plt.subplots(figsize=(8, 3.9)); a = d['twosat']['alphas']
for n, c in (('100', GR), ('1000', C1), ('10000', C2)): ax.plot(a, d['twosat'][n], 'o-', color=c, ms=3.5, lw=1.8, label=f'n = {int(n):,}')
ax.axvline(1, color='k', ls='--', lw=1); ax.set_xlabel('clauses per variable α'); ax.set_ylabel('fraction satisfiable'); ax.legend(fontsize=8.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_2sat.png'); plt.close(fig)
sc = d['scaling']; ws = json.load(open('ws_runs.json')); fig, ax = plt.subplots(figsize=(8.8, 4.8))
def series(raw):
    ns = sorted(int(k) for k in raw); arr = [np.array([np.inf if x is None else x for x in raw[str(n)]], float) for n in ns]
    q = lambda a, p: np.percentile(a, p) if np.isfinite(np.percentile(a, p)) else np.nan
    return np.array(ns), np.array([np.median(a) for a in arr]), np.array([q(a, 25) for a in arr]), np.array([q(a, 75) for a in arr])
def per50(ns, med): b = np.polyfit(ns, np.log(med), 1)[0]; return np.exp(50 * b)
for raw, c, lab in ((sc['dpll'], GR, 'DPLL search nodes (Python, run to n = 150)'), ({k: v['conf'] for k, v in sc['cdcl'].items()}, C1, 'CDCL conflicts (Glucose, run to n = 300)'), (ws, C2, 'WalkSAT flips (satisfiable formulas only, run to n = 200)')):
    ns, med, lo, hi = series(raw); g = per50(ns, med)
    ax.fill_between(ns, lo, hi, color=c, alpha=.15, lw=0); ax.semilogy(ns, med, 'o-', color=c, lw=2, ms=4, label=f'{lab}: ×{g:.0f} per 50 variables')
ax.set_xlabel('variables n, at α = 4.26 clauses per variable'); ax.set_ylabel('steps, each in its own unit (median)'); ax.legend(fontsize=8.3, loc='upper left')
ax.set_title('All three grow exponentially: straight lines on a log scale. Shaded bands: middle half of the runs', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_scaling.png'); plt.close(fig)
