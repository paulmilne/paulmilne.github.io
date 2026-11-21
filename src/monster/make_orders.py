# Combines the mmgroup samples, compares them with the exact order distribution, draws the figure and writes the JS data.
import json, glob, math, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from collections import Counter
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 150, 'legend.frameon': False})
S = []; secs = []
for f in sorted(glob.glob('orders_sample_*.json')): d = json.load(open(f)); S += d['orders']; secs.append(d['secs'] / len(d['orders']))
P = {int(k): v for k, v in json.load(open('monster.json'))['p_order'].items()}; N = len(S); C = Counter(S)
assert set(C) <= set(P), set(C) - set(P)
tv = 0.5 * sum(abs(C.get(o, 0) / N - P[o]) for o in P)
# chi-square over orders with expected >= 5, others pooled
exp = {o: N * p for o, p in P.items()}; big = [o for o in P if exp[o] >= 5]
chi = sum((C.get(o, 0) - exp[o]) ** 2 / exp[o] for o in big); rest_o = sum(C.get(o, 0) for o in P if o not in big); rest_e = sum(exp[o] for o in P if o not in big)
chi += (rest_o - rest_e) ** 2 / rest_e; dof = len(big)
from scipy.stats import chi2
pval = 1 - chi2.cdf(chi, dof)
top = C.most_common(5)
print(N, 'TV', round(tv, 4), 'chi2', round(chi, 1), 'dof', dof, 'p', round(pval, 3), 'top', top, 'min order', min(S), 'sec/el', round(np.mean(secs), 3), 'distinct', len(C))
fig, ax = plt.subplots(figsize=(11, 4)); os_ = sorted(P)
ax.bar(os_, [C.get(o, 0) / N for o in os_], width=.9, color='#d9622b', alpha=.75, label=f'{N:,} random elements from mmgroup')
ax.plot(os_, [P[o] for o in os_], 'o', color='#1f5fa8', ms=3.5, label='exact: Σ 1/|C(g)| over classes of that order')
for o in (59, 60, 71, 119):
    ax.annotate(str(o), (o, max(P[o], C.get(o, 0) / N)), xytext=(0, 6), textcoords='offset points', ha='center', fontsize=8)
ax.set_xlabel('order of the element'); ax.set_ylabel('proportion'); ax.set_xlim(0, 122); ax.legend(fontsize=8.5, loc='upper left')
ax.set_title(f'Element orders in the Monster: sample vs character table (total variation distance {tv:.3f}; χ² = {chi:.0f} on {dof} d.o.f., p = {pval:.2f})', fontsize=9)
fig.tight_layout(); fig.savefig('../../maths/monster-2-building/fig_orders.png'); plt.close(fig)
open('../../maths/monster-2-building/orders_data.js', 'w').write('export const ORD = ' + json.dumps({'p': {str(k): v for k, v in P.items()}, 'sample': S}) + ';\n')
json.dump({'N': N, 'tv': tv, 'chi': chi, 'dof': dof, 'p': pval, 'top': top, 'sec': float(np.mean(secs)), 'distinct': len(C), 'min': min(S)}, open('orders_summary.json', 'w'))
