import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
OUT = '../../complexity/architecture-np-hard/'

# ---------- 1. 3-SAT -> stack selection ----------
cl = [[1, 2, -3], [-1, 2, 3], [1, -2, 3]]
sel_var = {1: 'f', 2: 't', 3: 't'}; sel_cl = [2, 2, 3]          # x2 = x3 = true, x1 = false
fig, ax = plt.subplots(figsize=(9.2, 4.6)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 6.9)
cell = {}
def comp(x, y, name, vers, chosen, sub):
    w = 0.62 * len(vers) + 0.3
    ax.add_patch(FancyBboxPatch((x - w / 2, y - 0.45), w, 1.15, boxstyle='round,pad=0.05', fc='#f7f7f7', ec=GR, lw=1.2))
    ax.text(x, y + 0.45, name, ha='center', fontsize=9.5, fontweight='bold'); ax.text(x, (y + 0.95) if sub.startswith('c') or '∨' in sub else (y - 0.75), sub.replace('c:', ''), ha='center', fontsize=8, color='#555')
    for i, v in enumerate(vers):
        cx = x - w / 2 + 0.15 + 0.62 * i + 0.31; on = (v == chosen)
        ax.add_patch(Rectangle((cx - 0.27, y - 0.35), 0.54, 0.5, fc=C1 if on else 'white', ec=C1 if on else GR, lw=1.2))
        ax.text(cx, y - 0.1, str(v), ha='center', va='center', fontsize=8.5, color='white' if on else '#333'); cell[(name, v)] = (cx, y)
ax.add_patch(FancyBboxPatch((4.35, 6.0), 1.3, 0.55, boxstyle='round,pad=0.05', fc='#e8f0fa', ec=C1, lw=1.2)); ax.text(5, 6.27, 'system', ha='center', va='center', fontsize=9.5, fontweight='bold')
lit = lambda l: ('' if l > 0 else '¬') + f'x{abs(l)}'
for j, c in enumerate(cl):
    x = 2 + 3 * j; comp(x, 3.7, f'c{j+1}', [1, 2, 3], sel_cl[j], ' ∨ '.join(lit(l) for l in c))
    ax.annotate('', xy=(x, 5.0), xytext=(5, 5.97), arrowprops=dict(arrowstyle='->', color=C1, lw=1.0))
    for k, l in enumerate(c, 1):
        a = cell[(f'c{j+1}', k)]; b = cell[(f'x{abs(l)}', 't' if l > 0 else 'f')] if (f'x{abs(l)}', 't') in cell else None
for i in (1, 2, 3): comp(2 + 3 * (i - 1), 0.95, f'x{i}', ['t', 'f'], sel_var[i], 'versions: true / false')
for j, c in enumerate(cl):
    for k, l in enumerate(c, 1):
        a = cell[(f'c{j+1}', k)]; b = cell[(f'x{abs(l)}', 't' if l > 0 else 'f')]; used = sel_cl[j] == k
        ax.annotate('', xy=(b[0], b[1] + 0.17), xytext=(a[0], a[1] - 0.36), arrowprops=dict(arrowstyle='->', color=C1 if used else '#bbb', lw=1.6 if used else 0.8, shrinkA=0, shrinkB=0))
ax.text(5.8, 6.2, 'requires one version of every clause component', fontsize=8, color=C1)
ax.text(5, -0.45, 'Version k of a clause component requires the variable version that makes its k-th literal true. Every component gets exactly one version.\nBlue: a consistent stack, which is the satisfying assignment x₁ = false, x₂ = x₃ = true.', ha='center', fontsize=8, color='#333')
fig.tight_layout(); fig.savefig(OUT + 'fig_reduction.png', bbox_inches='tight'); plt.close(fig)

# ---------- 2. scaling: random vs modular ----------
d = json.load(open('sat_stack.json'))
fig, ax = plt.subplots(figsize=(8, 4.2))
for kind, col, lab in (('random', C2, 'random dependencies (3-SAT at α = 4.26)'), ('modular', C3, 'modular dependencies (each requirement within a window of 12)')):
    ns = sorted(int(k) for k in d[kind]); med = [np.median(d[kind][str(n)]['conflicts']) + 1 for n in ns]
    q1 = [np.percentile(d[kind][str(n)]['conflicts'], 25) + 1 for n in ns]; q3 = [np.percentile(d[kind][str(n)]['conflicts'], 75) + 1 for n in ns]
    ax.fill_between(ns, q1, q3, color=col, alpha=.15, lw=0); ax.plot(ns, med, 'o-', color=col, label=lab, lw=2, ms=4)
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlabel('number of feature components n (plus about 4n clause components)'); ax.set_ylabel('clingo conflicts (median, + 1)')
ax.set_xticks([50, 100, 200, 400, 800, 1600]); ax.set_xticklabels(['50', '100', '200', '400', '800', '1600'])
ax.legend(fontsize=8.5, loc='upper left'); ax.set_title('The same solver, the same kind of problem: random structure explodes, modular structure does not', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_scaling.png'); plt.close(fig)

# ---------- 3. Graham's anomalies ----------
g = json.load(open('graham.json')); cols = plt.cm.tab10.colors
fig, axs = plt.subplots(4, 1, figsize=(8.4, 7.4), sharex=True, gridspec_kw=dict(height_ratios=[r['m'] for r in g.values()]))
for ax, (name, r) in zip(axs, g.items()):
    for (j, k, s, du) in r['schedule']:
        ax.add_patch(Rectangle((s, k + 0.12), du, 0.76, fc=cols[(j - 1) % 10], ec='white', alpha=.85)); ax.text(s + du / 2, k + 0.5, f'T{j}', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    ax.axvline(r['makespan'], color='k', lw=1.2); ax.set_ylim(r['m'], 0); ax.set_yticks([i + .5 for i in range(r['m'])]); ax.set_yticklabels([f'team {i+1}' for i in range(r['m'])], fontsize=8)
    ax.set_title(f"{name}:  finishes at week {r['makespan']:.0f}", fontsize=9.5, loc='left'); ax.grid(axis='y', visible=False); ax.set_xlim(0, 17)
axs[-1].set_xlabel('weeks')
fig.tight_layout(); fig.savefig(OUT + 'fig_graham.png'); plt.close(fig)

# ---------- 4. the ladder ----------
rows = [('P', 'polynomial', C3, 'build order (topological sort) · critical path with unlimited people · max-flow capacity · 2-SAT style either/or rules'),
        ('NP-complete', 'checkable', C1, 'stack selection with requires/conflicts · scope within budget (knapsack) · schedule with shared people (RCPSP)\nbalanced service decomposition · placement (bin packing) · staffing (assignment) · minimal test set (set cover)'),
        ('Σ₂ᵖ', '∃ design ∀ scenario', PU, 'robust design: is there an architecture that meets the SLA for every failure or veto in a set?'),
        ('PSPACE', 'planning over time', C2, 'finite-horizon delivery planning under partial observability (POMDP)'),
        ('undecidable', 'no algorithm at all', RD, 'indefinite-horizon planning under uncertainty (infinite-horizon POMDPs)\nverifying an arbitrary built system against a behavioural promise (Rice\'s theorem)')]
fig, ax = plt.subplots(figsize=(9.4, 4.8)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(-0.2, len(rows) + 0.25)
for i, (cls, sub, col, txt) in enumerate(rows):
    y = i
    ax.add_patch(FancyBboxPatch((0.05, y + 0.1), 1.9, 0.8, boxstyle='round,pad=0.02', fc=col, ec='none', alpha=.9))
    ax.text(1.0, y + 0.58, cls, ha='center', va='center', color='white', fontsize=10.5, fontweight='bold'); ax.text(1.0, y + 0.3, sub, ha='center', va='center', color='white', fontsize=7.5)
    ax.add_patch(FancyBboxPatch((2.1, y + 0.1), 7.85, 0.8, boxstyle='round,pad=0.02', fc='white', ec=col, lw=1.2)); ax.text(2.25, y + 0.5, txt, va='center', fontsize=8.3)
ax.annotate('', xy=(-0.05, len(rows) - 0.05), xytext=(-0.05, 0.1), arrowprops=dict(arrowstyle='->', color='#555', lw=1.2), annotation_clip=False)
ax.text(-0.18, len(rows) / 2, 'harder', rotation=90, ha='center', va='center', fontsize=9, color='#555')
ax.text(5, len(rows) + 0.1, 'Where the activities of architecture and delivery sit, in their natural formal versions', ha='center', fontsize=10.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_ladder.png', bbox_inches='tight'); plt.close(fig)
print('ok')
