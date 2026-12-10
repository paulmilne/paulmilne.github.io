"""Diagrams for 'Scaled Agile, Formally 0: SAFe in Outline'."""
import sys, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams.update({'font.size': 9.5, 'figure.dpi': 150})
C1, C2, C3, GR, BR, PU = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#b08d3c', '#7b4fa3'
OUT = sys.argv[1] if len(sys.argv) > 1 else '../../complexity/safe-0-overview/'

def box(ax, x, y, w, h, fc, ec, title=None, body=None, tsize=10.5, bsize=8.6, tcol='k'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.12', fc=fc, ec=ec, lw=1.3))
    if title: ax.text(x + .15, y + h - .18, title, ha='left', va='top', fontsize=tsize, weight='bold', color=tcol)
    if body: ax.text(x + .15, y + h - .55, body, ha='left', va='top', fontsize=bsize, linespacing=1.35)

# 1. structure: four levels, the backlog that flows down them, and where the series' problems sit
fig, ax = plt.subplots(figsize=(12.5, 6.4)); ax.set_xlim(0, 12.6); ax.set_ylim(0.4, 7.6); ax.axis('off')
levels = [
    (5.7, 'Portfolio', '#eef3fa', C1, 'Lean Portfolio Management: strategic themes, lean budgets and guardrails,\nthe portfolio Kanban. Epic owners, enterprise architect.', 'Epics', 'large initiatives, with a lean business case\nand a minimum viable product'),
    (4.0, 'Large solution (optional)', '#f3eef8', PU, 'A Solution Train coordinates several ARTs building one large system.\nSolution management, solution architect, solution train engineer.', 'Capabilities', 'behaviour of the whole solution,\nspanning several ARTs'),
    (2.3, 'Agile Release Train (ART)', '#eef7f2', C3, '50–125 people in several Agile teams, planning and delivering together\non a Planning Interval cadence. Product management, system architect,\nrelease train engineer (RTE), business owners.', 'Features', 'deliverable in one PI by one ART;\nranked by WSJF'),
    (0.6, 'Agile teams', '#fbf3ec', C2, 'Cross-functional teams of ten or fewer, working in iterations (SAFe Scrum)\nor flow (SAFe Kanban). Product owner, Scrum master / team coach.', 'Stories', 'small enough to finish in an iteration;\nenablers for technical work'),
]
for y, t, fc, ec, body, item, idesc in levels:
    box(ax, .2, y, 6.6, 1.5, fc, ec, t, body)
    box(ax, 7.05, y, 2.75, 1.5, 'white', ec, item, idesc, tsize=10, bsize=7.8)
for (y1, *_), (y2, *_) in zip(levels[:-1], levels[1:]):
    ax.add_patch(FancyArrowPatch((8.42, y1 + .02), (8.42, y2 + 1.5 - .02), arrowstyle='-|>', mutation_scale=14, color=GR, lw=1.2))
notes = [(5.7, 'Which epics to fund:\na portfolio-level knapsack\n(part 1, with budgets)'),
         (4.0, 'Which ART owns what:\ngraph partitioning\n(part 2)'),
         (2.3, 'PI planning: what to commit\n(part 1, knapsack); who owns\nwhat (part 2, partitioning)'),
         (0.6, 'Sequencing work on each team:\nWSJF is Smith\'s rule; with\ndependencies, list scheduling\n(part 3)')]
for y, n in notes:
    ax.text(10.05, y + .75, n, ha='left', va='center', fontsize=8.2, style='italic', color='#444')
ax.text(8.42, 7.35, 'the backlog', ha='center', fontsize=9.5, color=GR, weight='bold')
ax.text(11.2, 7.35, 'the formal problem\n(this series)', ha='center', fontsize=9.5, color='#444', weight='bold', va='center')
ax.text(3.5, 7.35, 'SAFe levels (the four configurations add levels from the bottom up)', ha='center', fontsize=9.5, weight='bold')
fig.tight_layout(); fig.savefig(OUT + 'fig_structure.png'); plt.close(fig)

# 2. the Planning Interval cadence
fig, ax = plt.subplots(figsize=(12, 3.6)); ax.set_xlim(-.6, 12.8); ax.set_ylim(-2.2, 2.3); ax.axis('off')
for i in range(5):
    ip = i == 4; x = i * 2
    ax.add_patch(FancyBboxPatch((x + .05, 0), 1.9, .9, boxstyle='round,pad=0.01,rounding_size=0.08', fc='#f6e7da' if ip else '#e3eef9', ec=C2 if ip else C1))
    ax.text(x + 1, .45, 'Innovation and\nPlanning (IP)' if ip else f'iteration {i + 1}', ha='center', va='center', fontsize=8.8)
    if not ip:
        ax.plot(x + 1.95, 1.15, 'v', color=C3, ms=8); ax.text(x + 1.95, 1.35, 'system\ndemo', ha='center', va='bottom', fontsize=7.6, color=C3)
ax.add_patch(FancyBboxPatch((10.05, 0), 1.9, .9, boxstyle='round,pad=0.01,rounding_size=0.08', fc='#e3eef9', ec=C1, alpha=.45))
ax.text(11, .45, 'next PI', ha='center', va='center', fontsize=8.8, color=GR)
for x, lab, c in ((0, 'PI planning\n(two days)', C1), (8.05, 'Inspect and Adapt\n(PI system demo,\nretrospective)', PU), (9.4, 'PI planning\nfor the next PI', C1)):
    ax.annotate(lab, xy=(x + .05, -.05), xytext=(x + .05, -.6), ha='center', va='top', fontsize=8, color=c, arrowprops=dict(arrowstyle='-|>', color=c, lw=1))
ax.annotate('', xy=(0, 1.95), xytext=(10, 1.95), arrowprops=dict(arrowstyle='<->', color='k', lw=1))
ax.text(5, 2.05, 'one Planning Interval: 8–12 weeks, typically four development iterations of two weeks and an IP iteration', ha='center', va='bottom', fontsize=8.8)
ax.text(-.5, -2.05, 'Throughout: ART sync (PO and coach syncs) each week; continuous integration and the ability to release on demand, decoupled from the PI cadence.', fontsize=8, color='#444')
fig.tight_layout(); fig.savefig(OUT + 'fig_cadence.png'); plt.close(fig)
print('ok')
