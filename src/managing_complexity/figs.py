import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
OUT = '../../complexity/managing-complexity/'

# 1. DSM
d = json.load(open('dsm.json'))
fig, axs = plt.subplots(1, 2, figsize=(9, 4.6))
for ax, M, t in ((axs[0], d['As'], f"Components in arbitrary order\n{d['edges']} dependencies"), (axs[1], d['Ac'], f"Reordered by spectral clustering\n{d['cut']} cross-module dependencies (random grouping: {d['rand_cut']:.0f})")):
    ax.imshow(np.array(M), cmap='Blues', vmin=0, vmax=1.4, interpolation='nearest'); ax.set_title(t, fontsize=9.5); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
lab = np.array(d['lab']); edges = np.r_[0, np.flatnonzero(np.diff(lab)) + 1, len(lab)]
for a, b in zip(edges[:-1], edges[1:]): axs[1].add_patch(Rectangle((a - .5, a - .5), b - a, b - a, fill=False, ec=C2, lw=1.4))
fig.tight_layout(); fig.savefig(OUT + 'fig_dsm.png'); plt.close(fig)

# 2. approximation
a = json.load(open('approx.json'))
fig, axs = plt.subplots(1, 3, figsize=(10, 3.6))
spec = [('knapsack', 'Scope within budget (knapsack)\ngreedy by value per cost', 'value found ÷ optimum', 0.5, 'guarantee ≥ 0.5'),
        ('setcover', 'Fewest test scenarios (set cover)\ngreedy: most new coverage first', 'tests used ÷ optimum', None, 'guarantee ≤ ln 60 + 1 ≈ 5.1'),
        ('lpt', 'Packages to 4 teams (P||Cmax)\nlongest package first', 'finish time ÷ optimum', 4 / 3 - 1 / 12, 'guarantee ≤ 4/3 − 1/12 ≈ 1.25')]
for ax, (k, t, xl, g, gl) in zip(axs, spec):
    v = np.array(a[k]); ax.hist(v, bins=25, color=C1, alpha=.8); ax.set_title(t, fontsize=9); ax.set_xlabel(xl, fontsize=9); ax.set_yticks([])
    ax.axvline(1, color='k', lw=1); ax.text(.04 if k == "knapsack" else .97, .93, f"mean {v.mean():.3f}\noptimal in {np.mean(np.isclose(v, 1)) * 100:.0f}%\n{gl}", transform=ax.transAxes, ha="left" if k == "knapsack" else "right", va="top", fontsize=8)
fig.tight_layout(); fig.savefig(OUT + 'fig_approx.png'); plt.close(fig)

# 3. architecture + plan
p = json.load(open('archplan.json')); dur = {'ui': {'react': 4, 'vue': 3}, 'api': {'java': 6, 'node': 4}, 'db': {'postgres': 3, 'oracle': 2}, 'msg': {'kafka': 3, 'rabbit': 2}, 'auth': {'keycloak': 4, 'entra': 2}}
col = {'ui': C1, 'api': C2, 'db': C3, 'msg': PU, 'auth': '#b9b62c', 'integrate': GR, 'e2e': '#444'}
fig, axs = plt.subplots(2, 1, figsize=(8.6, 4.8), sharex=True)
for ax, key, nt in ((axs[0], 'time first, 2 teams', 2), (axs[1], 'time first, 3 teams', 3)):
    at = p[key]['atoms']; use = dict(x[4:-1].split(',') for x in at if x.startswith('use')); st = {x[6:-1].split(',')[0]: int(x[6:-1].split(',')[1]) for x in at if x.startswith('start')}
    D = {c: dur[c][v] for c, v in use.items()}; D['integrate'] = 3; D['e2e'] = 2
    lanes = [[] for _ in range(nt)]
    for pk in sorted(st, key=lambda k: st[k]):
        for L in lanes:
            if all(st[pk] >= st[q] + D[q] or st[pk] + D[pk] <= st[q] for q in L): L.append(pk); break
    for i, L in enumerate(lanes):
        for pk in L:
            ax.add_patch(Rectangle((st[pk], i + .12), D[pk], .76, fc=col[pk], ec='white', alpha=.85))
            ax.text(st[pk] + D[pk] / 2, i + .5, pk + (f"\n{use[pk]}" if pk in use else ''), ha='center', va='center', fontsize=7.5, color='white', fontweight='bold')
    fin = max(st[k] + D[k] for k in st); ax.axvline(fin, color='k', lw=1.2)
    lic = sum({'oracle': 120, 'entra': 40, 'kafka': 30}.get(v, 0) for v in use.values())
    ax.set_title(f"{nt} teams: finishes week {fin}, licences £{lic}k", fontsize=9.5, loc='left'); ax.set_ylim(nt, 0); ax.set_yticks([i + .5 for i in range(nt)]); ax.set_yticklabels([f'team {i+1}' for i in range(nt)], fontsize=8); ax.grid(axis='y', visible=False)
axs[-1].set_xlabel('weeks'); axs[-1].set_xlim(0, 12.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_archplan.png'); plt.close(fig)

# 4. re-planning
r = json.load(open('replan.json')); f = json.load(open('forecast.json')); o = np.array(r['oracle'])
fig, axs = plt.subplots(1, 2, figsize=(10, 3.9))
ax = axs[0]; bins = np.linspace(.98, 1.5, 40)
for k, c, lab in (('fixed', C2, 'fixed baseline plan'), ('dispatch', C1, 'dispatch when free'), ('rolling', C3, 'dispatch + re-estimate')):
    v = np.array(r[k]) / o; ax.hist(v, bins=bins, histtype='step', lw=1.8, color=c, label=f"{lab} (mean {v.mean():.3f})")
ax.set_xlabel('finish time ÷ finish with perfect knowledge'); ax.set_yticks([]); ax.set_ylim(0, ax.get_ylim()[1] * 1.1); ax.legend(fontsize=8); ax.set_title('Executing the plan: 1,500 simulated programmes', fontsize=9.5)
ax = axs[1]; bins = np.linspace(-.6, .8, 50)
for k, c, lab in (('plan', C2, 'original plan'), ('refc', C3, 're-forecast when a third is done')):
    v = np.array(f[k]); ax.hist(v, bins=bins, color=c, alpha=.45, label=f"{lab} (median |error| {np.median(abs(v)) * 100:.0f}%)")
ax.axvline(0, color='k', lw=1); ax.set_xlabel('forecast finish ÷ actual − 1'); ax.set_yticks([]); ax.set_ylim(0, ax.get_ylim()[1] * 1.3); ax.legend(fontsize=8, loc='upper left'); ax.set_title('Forecasting the end date', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_replan.png'); plt.close(fig)

# 5. standards
s = json.load(open('standards.json')); keys = sorted(s['good'], key=float); fs = [float(k) for k in keys]
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.6))
ax = axs[0]; med = [np.median(s['good'][k]['conf']) + 1 for k in keys]
ax.plot([x * 100 for x in fs], med, 'o-', color=C3, lw=2); ax.set_yscale('log'); ax.set_xlabel('% of components fixed by a sound standard'); ax.set_ylabel('solver conflicts (median, + 1)'); ax.set_title('A sound standard shrinks the search', fontsize=9.5)
ax = axs[1]; ps = [np.mean(s['random'][k]['sat']) for k in keys]; pg = [np.mean(s['good'][k]['sat']) for k in keys]
ax.plot([x * 100 for x in fs], pg, 'o-', color=C3, lw=2, label='sound standard'); ax.plot([x * 100 for x in fs], ps, 'o-', color=RD, lw=2, label='careless standard')
ax.set_ylim(-.05, 1.05); ax.set_xlabel('% of components fixed'); ax.set_ylabel('fraction with a consistent stack'); ax.legend(fontsize=8.5); ax.set_title('A careless one removes every solution', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_standards.png'); plt.close(fig)

# 6. Cynefin
fig, ax = plt.subplots(figsize=(9, 6.2)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 7)
dom = [((0.1, 3.6), 'Complex', 'probe → sense → respond', PU, 'cause and effect visible only in hindsight\nsafe-to-fail experiments, rolling plans,\nreal options, variety engineering\n(wicked problems live here)'),
       ((5.1, 3.6), 'Complicated', 'sense → analyse → respond', C1, 'cause and effect knowable by analysis\nexperts, models and solvers:\nthe NP-hard problems of the last post,\nsolved well enough by search'),
       ((0.1, 0.2), 'Chaotic', 'act → sense → respond', RD, 'no visible cause and effect\nact to stabilise first,\nthen move the problem elsewhere'),
       ((5.1, 0.2), 'Clear', 'sense → categorise → respond', C3, 'cause and effect obvious\nbest practice, standards, runbooks:\nthe polynomial part of the work')]
for (x, y), name, how, c, txt in dom:
    ax.add_patch(FancyBboxPatch((x, y), 4.8, 3.2, boxstyle='round,pad=0.05', fc=c, alpha=.1, ec=c, lw=1.5))
    ax.text(x + 2.4, y + 2.75, name, ha='center', fontsize=13, fontweight='bold', color=c); ax.text(x + 2.4, y + 2.3, how, ha='center', fontsize=9.5, style='italic')
    ax.text(x + 2.4, y + 1.1, txt, ha='center', va='center', fontsize=8.8)
ax.add_patch(plt.Circle((5, 3.5), 0.42, fc='white', ec=GR, lw=1.2)); ax.text(5, 3.5, 'confused', ha='center', va='center', fontsize=8, color='#555')
fig.tight_layout(); fig.savefig(OUT + 'fig_cynefin.png'); plt.close(fig)
print('ok')
