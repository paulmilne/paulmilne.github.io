import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
O1, O2, O3 = '../../complexity/safe-1-knapsack/', '../../complexity/safe-2-partitioning/', '../../complexity/safe-3-scheduling/'
import os
for d in (O1, O2, O3): os.makedirs(d, exist_ok=True)

# ---------- part 1 ----------
k = json.load(open('knapsack.json'))
fig, axs = plt.subplots(1, 2, figsize=(9.4, 3.9), sharey=True)
for ax, name, title in zip(axs, ('typical', 'lumpy'), ('typical backlog: 30 features', 'lumpy backlog: 8 features, wide spread of sizes')):
    d = k['split'][name]; ks = [int(x) for x in d]
    ax.plot(ks, [d[str(x)]['mean'] for x in ks], 'o-', color=C1, lw=2, label='mean')
    ax.plot(ks, [d[str(x)]['p05'] for x in ks], 's--', color=C2, lw=1.5, label='worst 5% of backlogs')
    ax.plot(ks, [d[str(x)]['worst'] for x in ks], 'v:', color=RD, lw=1.5, label='single worst backlog')
    ax.set_xlabel('each feature split into k slices'); ax.set_title(title, fontsize=9.5); ax.set_xticks(ks)
axs[0].set_ylabel('greedy WSJF value ÷ optimum'); axs[0].legend(fontsize=8.5, loc='lower right'); axs[0].set_ylim(0.74, 1.005)
fig.suptitle('Splitting features closes the gap between greedy WSJF and the best possible commitment', fontsize=10.5)
fig.tight_layout(); fig.savefig(O1 + 'fig_split.png'); plt.close(fig)

e = k['estimation']; sig = [float(s) for s in e]
fig, ax = plt.subplots(figsize=(7.8, 3.9))
ax.axhline(k['split']['typical']['1']['mean'], color=GR, lw=1, ls=':'); ax.text(0.76, k['split']['typical']['1']['mean'] + 0.004, 'greedy with true values', fontsize=8, color=GR, ha='right')
ax.plot(sig, [e[str(s)]['continuous'] for s in sig], 'o-', color=C1, lw=2, label='estimates kept as numbers (mean)')
ax.plot(sig, [e[str(s)]['fibonacci'] for s in sig], 's-', color=C2, lw=2, label='estimates rounded to modified Fibonacci (mean)')
ax.plot(sig, [e[str(s)]['cont_p05'] for s in sig], 'o--', color=C1, lw=1, alpha=.7, label='worst 5% of backlogs')
ax.plot(sig, [e[str(s)]['fib_p05'] for s in sig], 's--', color=C2, lw=1, alpha=.7)
ax.set_xlabel('estimation error σ (lognormal: σ = 0.5 means typically out by a factor of about 1.6)'); ax.set_ylabel('value committed ÷ optimum')
ax.set_xticks(sig); ax.legend(fontsize=8.5, loc='lower left'); ax.set_title('What WSJF loses comes from the estimates, not from the greedy rule or the Fibonacci scale', fontsize=10)
fig.tight_layout(); fig.savefig(O1 + 'fig_estimation.png'); plt.close(fig)

# pathological pair
fig, ax = plt.subplots(figsize=(8.4, 2.6)); ax.axis('off'); ax.set_xlim(-1.5, 10.6); ax.set_ylim(-0.4, 2.6)
def box(x, y, wdt, txt, col): ax.add_patch(Rectangle((x, y), wdt, 0.7, fc=col, ec='white', alpha=.9)); ax.text(x + wdt / 2, y + 0.35, txt, ha='center', va='center', color='white', fontsize=8.5, fontweight='bold')
ax.add_patch(Rectangle((0, 1.6), 10, 0.7, fc='none', ec='k', lw=1.2)); ax.add_patch(Rectangle((0, 0.3), 10, 0.7, fc='none', ec='k', lw=1.2))
box(0, 1.6, 1, 'A', C2); ax.text(1.15, 1.95, 'greedy WSJF: A (WSJF 2.0) first; B (WSJF 1.9) no longer fits. Value 2', va='center', fontsize=8.5)
box(0, 0.3, 10, 'B   cost of delay 19, size 10', C1); ax.text(10.25, 0.65, 'value 19', va='center', fontsize=8.5)
ax.text(0, 2.45, 'capacity 10', fontsize=8.5); ax.text(-0.15, 1.95, 'greedy', ha='right', va='center', fontsize=8.5, fontweight='bold'); ax.text(-0.15, 0.65, 'optimum', ha='right', va='center', fontsize=8.5, fontweight='bold'); ax.text(0, -0.25, 'Feature A: cost of delay 2, size 1.  Feature B: cost of delay 19, size 10.  Scale B up and the ratio is unbounded.', fontsize=8)
fig.tight_layout(); fig.savefig(O1 + 'fig_pathological.png', bbox_inches='tight'); plt.close(fig)

# ---------- part 2 ----------
p = json.load(open('partition.json')); A = np.array(p['A']); n = len(A)
names = list(p['parts']); cols = [C2, GR, C3, C1]
fig, axs = plt.subplots(1, 2, figsize=(9.4, 4.7))
for ax, name, ttl in zip(axs, ['by technical layer', 'local search (best of 30 starts)'], ['teams organised by technical layer', 'teams found by local search on the dependency graph']):
    part = np.array(p['parts'][name]); order = np.lexsort((np.array(p['stream']), part)); B = A[np.ix_(order, order)]
    ax.imshow(B, cmap='Greys', interpolation='nearest'); ax.grid(False); ax.set_xticks([]); ax.set_yticks([])
    for t in range(4):
        idx = np.flatnonzero(part[order] == t); ax.add_patch(Rectangle((idx[0] - .5, idx[0] - .5), len(idx), len(idx), fill=False, ec=C1, lw=1.6))
    ax.set_title(f"{ttl}\n{p['res'][name]['cut']} of {p['E']} dependencies cross a team boundary", fontsize=9.5)
fig.suptitle('The same 48 capabilities and the same dependencies, drawn as a design structure matrix ordered by team', fontsize=10.5)
fig.tight_layout(); fig.savefig(O2 + 'fig_dsm.png'); plt.close(fig)

fig, axs = plt.subplots(1, 2, figsize=(9.4, 3.7))
labs = ['by technical\nlayer', 'random', 'local\nsearch', 'planted value\nstreams']
axs[0].bar(labs, [p['res'][x]['cut'] for x in names], color=cols); axs[0].set_ylabel('dependencies crossing teams'); axs[0].set_title('cut size', fontsize=9.5)
axs[1].bar(labs, [p['res'][x]['on_time'] for x in names], color=cols); axs[1].set_ylim(0.5, 1); axs[1].set_ylabel('features on time (model)')
axs[1].set_title(f"features on time if each extra team involved\nslips with probability {p['p_slip']}", fontsize=9.5)
for ax in axs: ax.tick_params(axis='x', labelsize=8.5); ax.grid(axis='x', visible=False)
for i, x in enumerate(names): axs[1].text(i, p['res'][x]['on_time'] + .01, f"{p['res'][x]['on_time']:.0%}", ha='center', fontsize=8.5)
fig.tight_layout(); fig.savefig(O2 + 'fig_ontime.png'); plt.close(fig)

# ---------- part 3 ----------
s = json.load(open('schedule.json')); g = s['graham']['cases']; tc = plt.cm.tab10.colors
fig, axs = plt.subplots(4, 1, figsize=(8.4, 7.4), sharex=True, gridspec_kw=dict(height_ratios=[r['m'] for r in g.values()]))
for ax, (name, r) in zip(axs, g.items()):
    for (j, kk, st, du) in r['schedule']:
        ax.add_patch(Rectangle((st, kk + 0.12), du, 0.76, fc=tc[j % 10], ec='white', alpha=.85)); ax.text(st + du / 2, kk + 0.5, f'T{j+1}', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    ax.axvline(r['makespan'], color='k', lw=1.2); ax.set_ylim(r['m'], 0); ax.set_yticks([i + .5 for i in range(r['m'])]); ax.set_yticklabels([f'team {i+1}' for i in range(r['m'])], fontsize=8)
    ax.set_title(f"{name}:  finishes week {r['makespan']},  cost of delay {r['cost']}", fontsize=9.5, loc='left'); ax.grid(axis='y', visible=False); ax.set_xlim(0, 17)
axs[-1].set_xlabel('weeks')
fig.tight_layout(); fig.savefig(O3 + 'fig_graham_wsjf.png'); plt.close(fig)

an = s['anomalies']; kinds = list(an['WSJF']); rl = list(an); rc = [C1, C2, C3]
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.9), sharey=True)
x = np.arange(len(kinds)); wdt = 0.26
for ax, metric, ttl in zip(axs, ('cost', 'makespan'), ('cost of delay goes up', 'plan finishes later')):
    for i, r in enumerate(rl):
        ax.bar(x + (i - 1) * wdt, [100 * an[r][kk][metric] for kk in kinds], wdt, color=rc[i], label=r)
    ax.set_xticks(x); ax.set_xticklabels([kk.replace(' a ', '\na ').replace(' every', '\nevery') for kk in kinds], fontsize=8.5); ax.set_title(ttl, fontsize=9.5); ax.grid(axis='x', visible=False)
axs[0].set_ylabel('% of 4,000 random ARTs'); axs[0].legend(fontsize=8.5)
fig.suptitle('How often an apparent improvement makes the plan worse (10 features, 2 teams)', fontsize=10.5)
fig.tight_layout(); fig.savefig(O3 + 'fig_anomalies.png'); plt.close(fig)
print('ok')
