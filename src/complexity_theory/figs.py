import json, math, numpy as np, matplotlib, networkx as nx
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU,BR='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3','#b08d3c'
OUT='../../complexity/computational-complexity/'

# 1. growth of running times, at a billion steps a second
n = np.arange(1, 101)
fig, ax = plt.subplots(figsize=(10, 4.2))
for f, lab, col in [(n, 'n', GR), (n * np.log2(n), 'n log n', C3), (n**2, 'n²', C1), (n**3, 'n³', PU), (2.0**n, '2ⁿ', C2), ([math.factorial(int(k)) for k in n], 'n!', BR)]:
    ax.semilogy(n, np.array(f, float) / 1e9, color=col, lw=2, label=lab)
for secs, lab in [(1, '1 second'), (3.15e7, '1 year'), (4.35e17, 'age of the universe')]:
    ax.axhline(secs, color='k', lw=0.6, ls=':'); ax.text(99, secs * 1.8, lab, ha='right', fontsize=8.5)
ax.set_ylim(1e-9, 1e40); ax.set_xlabel('input size n'); ax.set_ylabel('time at 10⁹ steps per second (s)'); ax.legend(fontsize=9, ncol=6, loc='upper left')
ax.set_title('Polynomial against exponential: 2ⁿ steps passes the age of the universe at n ≈ 89', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_growth.png'); plt.close(fig)

# 2. the class diagram: two worlds
fig, ax = plt.subplots(1, 2, figsize=(11.5, 5.2)); 
def blob(a, xy, w, h, fc, ec, lab, ly=None, fs=10):
    a.add_patch(Ellipse(xy, w, h, fc=fc, ec=ec, lw=1.6, alpha=0.9)); a.text(xy[0], ly if ly is not None else xy[1] + h / 2 - 0.62, lab, ha='center', fontsize=fs, fontweight='bold', color=ec)
a = ax[0]
blob(a, (0, 0), 9.4, 7.6, '#f7f7f7', GR, 'EXPTIME   (generalised chess, go)', ly=3.0, fs=9)
blob(a, (0, -0.35), 8.0, 6.3, '#f3eefa', PU, 'PSPACE   (quantified formulas, games)', ly=1.95, fs=9)
blob(a, (-1.0, -0.9), 5.2, 4.2, '#fdf0e6', C2, 'NP', ly=0.75)
blob(a, (1.0, -0.9), 5.2, 4.2, '#eef6ee', C3, 'co-NP', ly=0.75)
blob(a, (0, -1.25), 2.4, 2.2, '#e8f0fa', C1, 'P', ly=-0.5)
a.text(0, -1.7, 'sorting\nshortest paths\nprimality\n2-SAT', ha='center', fontsize=7.5, color='#333')
a.text(-2.55, -1.0, 'NP-complete:\n3-SAT, TSP,\ncolouring,\nSudoku', ha='center', fontsize=7.5, color=C2)
a.text(2.55, -1.0, 'co-NP-complete:\nUNSAT,\ntautology', ha='center', fontsize=7.5, color=C3)
a.text(0, 0.05, 'factoring,\ngraph\nisomorphism?', ha='center', fontsize=7, color='#555')
a.set_xlim(-5, 5); a.set_ylim(-4.2, 4.5); a.set_aspect('equal'); a.axis('off'); a.text(0, 4.15, 'The world most researchers expect (P ≠ NP)', ha='center', fontsize=10.5)
a = ax[1]
blob(a, (0, 0), 9.4, 7.6, '#f7f7f7', GR, 'EXPTIME', ly=3.0, fs=9)
blob(a, (0, -0.35), 8.0, 6.3, '#f3eefa', PU, 'PSPACE', ly=2.15, fs=9)
blob(a, (0, -1.0), 4.6, 3.6, '#e8f0fa', C1, 'P = NP = co-NP', ly=0.3)
a.text(0, -1.4, 'every efficiently checkable\nproblem is efficiently solvable', ha='center', fontsize=8)
a.set_xlim(-5, 5); a.set_ylim(-4.2, 4.5); a.set_aspect('equal'); a.axis('off'); a.text(0, 4.15, 'If P = NP', ha='center', fontsize=10.5)
fig.text(0.5, 0.02, 'Known for certain: P ⊆ NP ⊆ PSPACE ⊆ EXPTIME, and P ≠ EXPTIME. So at least one of the inclusions is strict, but no one knows which.', ha='center', fontsize=9, color='#333')
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(OUT + 'fig_classes.png'); plt.close(fig)

# 3. reduction 3-SAT -> independent set, for (x1 ∨ x2 ∨ ¬x3) ∧ (¬x1 ∨ x2 ∨ x3) ∧ (x1 ∨ ¬x2 ∨ x3)
cls = [(1, 2, -3), (-1, 2, 3), (1, -2, 3)]
lab = lambda l: ('¬' if l < 0 else '') + f'x{abs(l)}'
G = nx.Graph(); pos = {}
for j, c in enumerate(cls):
    cx = j * 3.2
    for k, l in enumerate(c):
        node = (j, k); G.add_node(node, lit=l); ang = np.pi / 2 + 2 * np.pi * k / 3; pos[node] = (cx + 0.9 * np.cos(ang), 0.9 * np.sin(ang))
tri = [(u, v) for u in G for v in G if u < v and u[0] == v[0]]
neg = [(u, v) for u in G for v in G if u < v and u[0] != v[0] and G.nodes[u]['lit'] == -G.nodes[v]['lit']]
choice = {(0, 1), (1, 1), (2, 2)}   # x2 true, x2 true, x3 true: an independent set of size 3 -> assignment x2 = x3 = true
fig, ax = plt.subplots(figsize=(10, 4))
nx.draw_networkx_edges(G, pos, edgelist=tri, ax=ax, edge_color=GR, width=1.6)
nx.draw_networkx_edges(G, pos, edgelist=neg, ax=ax, edge_color=C2, width=1.2, style='dashed', connectionstyle='arc3,rad=0.25', arrows=True, arrowstyle='-')
for u, (x, y) in pos.items():
    on = u in choice
    ax.text(x, y, lab(G.nodes[u]['lit']), ha='center', va='center', fontsize=11, fontweight='bold', color='white' if on else '#222',
            bbox=dict(boxstyle='circle,pad=0.35', fc=C1 if on else 'white', ec=C1))
for j, c in enumerate(cls): ax.text(j * 3.2, -1.65, '(' + ' ∨ '.join(lab(l) for l in c) + ')', ha='center', fontsize=10)
ax.set_xlim(-1.5, 7.9); ax.set_ylim(-2.0, 1.5); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('3-SAT → independent set: one triangle per clause; dashed edges join contradictory literals.\nAn independent set of size 3 (blue) picks one true literal per clause: x₂ = x₃ = true satisfies the formula.', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_reduction.png'); plt.close(fig)
print('ok')

# 4. the 3-SAT phase transition
R = json.load(open('sat_results.json')); al = np.array(R['alphas'])
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4))
cols = {'25': GR, '50': C1, '75': PU, '100': C2}
for n, r in R['runs'].items():
    ax[0].plot(al, r['p_sat'], 'o-', ms=3, color=cols[n], label=f'n = {n} variables')
    ax[1].semilogy(al, r['median_nodes'], 'o-', ms=3, color=cols[n], label=f'n = {n}')
for a in ax: a.axvline(4.267, color='k', ls='--', lw=0.9)
ax[0].text(4.32, 0.9, 'α ≈ 4.27', fontsize=9); ax[0].set_xlabel('clauses per variable, α = m / n'); ax[0].set_ylabel('fraction satisfiable'); ax[0].legend(fontsize=8.5)
ax[0].set_title('Random 3-SAT: a sharp transition from almost always\nsatisfiable to almost never', fontsize=10)
ax[1].set_xlabel('clauses per variable, α'); ax[1].set_ylabel('median DPLL search nodes'); ax[1].legend(fontsize=8.5)
ax[1].set_title('Easy, hard, easy: the hardest instances sit at the transition,\nand get exponentially harder with n', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_phase.png'); plt.close(fig)
