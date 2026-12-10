"""Figures for 'Scaled Agile, Formally 5: AI Opportunities from Funnel to Measurement'."""
import sys, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams.update({'font.size': 9.5, 'figure.dpi': 150, 'axes.spines.top': False, 'axes.spines.right': False})
C1, C2, C3, GR, BR, PU = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#b08d3c', '#7b4fa3'
OUT = sys.argv[1] if len(sys.argv) > 1 else '../../complexity/safe-5-ai-opportunities/'

def box(ax, x, y, w, h, fc, ec, title, body, ts=9.6, bs=7.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.1', fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + h - .14, title, ha='center', va='top', fontsize=ts, weight='bold')
    ax.text(x + .1, y + h - .5, body, ha='left', va='top', fontsize=bs, linespacing=1.3)
def arrow(ax, a, b, c=GR, rad=0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=13, color=c, lw=1.2, connectionstyle=f'arc3,rad={rad}'))

# 1. the end-to-end process: portfolio Kanban with AI gates, the ART, and the measurement loop
fig, ax = plt.subplots(figsize=(13, 5.6)); ax.set_xlim(0, 13); ax.set_ylim(0, 5.7); ax.axis('off')
ax.text(.1, 5.5, 'Portfolio Kanban (Lean Portfolio Management)', fontsize=10.5, weight='bold', color=C1)
states = [('Funnel', 'ideas from value\nstreams, teams,\nstrategic themes'),
          ('Reviewing', 'AI epic hypothesis\nbaseline measured?\ndoes it need AI?'),
          ('Analysing', 'data readiness\nfeasibility spike\nrisk classification\ncost model\nMVP + kill criteria'),
          ('Portfolio\nbacklog', 'ranked by the\nvalue of finding\nout (part 6)'),
          ('Implementing:\nMVP', 'ART builds the\nthinnest slice that\ntests the hypothesis'),
          ('Persevere /\npivot / stop', 'leading indicators\nagainst the kill\ncriteria'),
          ('Done', 'in service,\nmonitored,\nowned')]
w, gap, y0, h = 1.62, .2, 3.45, 1.85
for i, (t, b) in enumerate(states):
    x = .1 + i * (w + gap); hl = t.startswith('Analysing') or t.startswith('Persevere')
    box(ax, x, y0, w, h, '#fdf1e7' if hl else '#eef3fa', C2 if hl else C1, t, b)
    if i: arrow(ax, (x - gap + .02, y0 + h / 2), (x - .02, y0 + h / 2))
for k in (2, 5): ax.text(.1 + k * (w + gap) + w / 2, y0 - .17, 'AI-specific gate', ha='center', fontsize=7.5, color=C2, style='italic')
ax.text(2.0, 2.95, 'Agile Release Train (Planning Interval cadence)', fontsize=10.5, weight='bold', color=C3)
art = [('Design', 'human-in-the-loop pattern\nevaluation set = acceptance\nfallback when the model\nis wrong'),
       ('Build', 'data pipeline (enabler)\nprompt / retrieval / model\nintegration into the\nworkflow'),
       ('Test', 'offline evaluation, red\nteam, bias and robustness\nchecks, model card,\ndatasheet'),
       ('Deploy', 'shadow, assist, approve,\nautomate; behind flags;\nrelease on demand'),
       ('Measure', 'model: accuracy, drift\nusage: adoption, overrides\noutcome: KPI against\nthe baseline')]
w2, gap2, y1, h2 = 2.35, .25, 1.0, 1.75
for i, (t, b) in enumerate(art):
    x = .1 + i * (w2 + gap2); box(ax, x, y1, w2, h2, '#eef7f2', C3, t, b)
    if i: arrow(ax, (x - gap2 + .02, y1 + h2 / 2), (x - .02, y1 + h2 / 2))
xi = .1 + 4 * (w + gap) + w / 2
ax.add_patch(FancyArrowPatch((xi, y0 - .02), (xi, 2.95 + .25), arrowstyle='-', color=C3, lw=1.2))
ax.add_patch(FancyArrowPatch((xi, 3.2), (.1 + w2 / 2 + .3, 3.2), arrowstyle='-', color=C3, lw=1.2))
arrow(ax, (.1 + w2 / 2 + .3, 3.2), (.1 + w2 / 2 + .3, y1 + h2 + .02), c=C3)
ax.text(xi - .1, 3.08, 'MVP features go to PI planning', ha='right', va='top', fontsize=7.6, color=C3, style='italic')
xm = .1 + 4 * (w2 + gap2) + w2 / 2; xp = .1 + 5 * (w + gap) + w / 2
arrow(ax, (xm, y1 + h2 + .02), (xp, y0 - .3), c=C2)
ax.text(xm + .12, 3.0, 'evidence', color=C2, fontsize=8.5, style='italic')
ax.add_patch(FancyArrowPatch((xm, y1 - .02), (.1 + w2 / 2, y1 - .02), arrowstyle='-|>', mutation_scale=13, color=PU, lw=1.2, connectionstyle='arc3,rad=-.08'))
ax.text(6.4, .62, 'Inspect and Adapt: drift, overrides and incidents feed the next PI', ha='center', fontsize=8.5, color=PU, style='italic')
ax.add_patch(FancyBboxPatch((.1, .05), 12.75, .3, boxstyle='round,pad=0.01,rounding_size=0.06', fc='#f4f4f4', ec=GR, lw=.8))
ax.text(6.45, .2, 'Governance throughout: risk tier, data protection impact assessment, documentation, human oversight, incident response (NIST AI RMF: govern, map, measure, manage)',
        ha='center', va='center', fontsize=7.8, color='#444')
fig.tight_layout(); fig.savefig(OUT + 'fig_process.png'); plt.close(fig)

# 2. the worked example through the gates
cases = ['Customer-contact summaries', 'Invoice-to-order matching', 'Spares demand forecasting', 'Contract clause review',
         'Field-engineer knowledge assistant', 'Leak detection from network sensors', 'Complaint classification and routing', 'CV screening']
gates = ['value\nhypothesis', 'needs AI?', 'data\nreadiness', 'feasibility\nspike', 'risk\nclass', 'cost\nmodel', 'MVP\nresult']
# 1 pass, 0 fail, 2 conditional / enabler needed, -1 not reached
R = [[1, 1, 1, 1, 1, 1, 1],
     [1, 1, 1, 1, 1, 1, 1],
     [1, 1, 2, 1, 1, 1, 2],
     [1, 1, 1, 2, 1, 0, -1],
     [1, 1, 2, 1, 1, 1, 0],
     [1, 1, 0, -1, -1, -1, -1],
     [1, 0, -1, -1, -1, -1, -1],
     [0, -1, -1, -1, -1, -1, -1]]
outcome = ['persevere: scale to all teams', 'persevere', 'pivot: weekly to monthly horizon', 'stop: run cost above value',
           'pivot: narrow to two asset types', 'enabler epic: sensor data first', 'no: a rules engine does it', 'stop: high-risk tier, low value']
fig, ax = plt.subplots(figsize=(12.5, 4.4)); ax.set_xlim(-.5, len(gates) + 3.2); ax.set_ylim(len(cases) - .5, -1.2); ax.axis('off')
sym = {1: ('●', C3), 0: ('✕', C2), 2: ('◐', BR), -1: ('·', '#cccccc')}
for j, g in enumerate(gates): ax.text(j, -.75, g, ha='center', va='center', fontsize=8.2, weight='bold')
ax.text(len(gates) + .1, -.75, 'decision', ha='left', va='center', fontsize=8.2, weight='bold')
for i, (c, r, o) in enumerate(zip(cases, R, outcome)):
    ax.text(-.6, i, c, ha='right', va='center', fontsize=8.6)
    for j, v in enumerate(r):
        s, col = sym[v]; ax.text(j, i, s, ha='center', va='center', fontsize=13 if v != -1 else 16, color=col)
    ax.text(len(gates) + .1, i, o, ha='left', va='center', fontsize=8.4)
    if i % 2 == 0: ax.add_patch(plt.Rectangle((-4.6, i - .5), len(gates) + 7.8, 1, color='#f6f6f6', zorder=-1))
ax.text(-4.5, len(cases) - .05 + .35, '●  passed     ◐  passed with a condition or a pivot     ✕  stopped here     ·  not reached', fontsize=8, color='#444')
fig.tight_layout(); fig.savefig(OUT + 'fig_funnel.png', bbox_inches='tight'); plt.close(fig)

# 3. unit economics of the invoice-matching example: where the human in the loop puts the break-even point
def per_case(q, t0=6, trev=1, w=35, r=.9, cerr=40, cinf=.05):
    return (t0 - trev) / 60 * w - (1 - q) * (r * t0 / 60 * w + (1 - r) * cerr) - cinf
N, u, F = 120000, .8, 60000
q = np.linspace(.5, 1, 501)
fig, ax = plt.subplots(figsize=(8, 4))
for (name, trev, r, c) in (('full review (1 min, catches 90%)', 1, .9, C1), ('light review (20 s, catches 60%)', 1 / 3, .6, C3), ('no review (catches nothing)', 0, 0, C2)):
    v = (N * u * per_case(q, trev=trev, r=r) - F) / 1000
    ax.plot(q * 100, v, color=c, lw=2, label=name)
    i = np.argmin(np.abs(v)); ax.plot(q[i] * 100, 0, 'o', color=c, ms=5)
ax.axhline(0, color='k', lw=.8); ax.set_xlabel('share of invoices the model matches correctly (%)'); ax.set_ylabel('net value a year (£k)')
ax.legend(fontsize=8.5, frameon=False, loc='lower right'); ax.grid(alpha=.25); ax.set_ylim(-450, 320); ax.set_xlim(60, 100)
ax.set_title('Invoice matching: the review design sets the accuracy the model must reach', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_breakeven.png'); plt.close(fig)
for trev, r in ((1, .9), (1 / 3, .6), (0, 0)):
    v = N * u * per_case(q, trev=trev, r=r) - F; i = np.argmin(np.abs(v)); print('review', trev, r, 'break-even accuracy', round(q[i], 3), 'value at 90%', round((N*u*per_case(.9,trev=trev,r=r)-F)/1000,1), 'at 97%', round((N*u*per_case(.97,trev=trev,r=r)-F)/1000,1))
print('per case at .9 full', per_case(.9))
