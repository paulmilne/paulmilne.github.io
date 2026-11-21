# The eight symmetries of a square, and the multiplication table of D4 (Cayley table) as a coloured grid.
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size': 10, 'figure.dpi': 150})
P = '../../explainers/group-theory-basics/'
corners = np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]], float); cols = ['#1f5fa8', '#d9622b', '#2a9d6f', '#7b4fa8']
def R(t): return np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
F = lambda a: np.array([[np.cos(2 * a), np.sin(2 * a)], [np.sin(2 * a), -np.cos(2 * a)]])
ops = [('e (do nothing)', np.eye(2)), ('r: rotate 90°', R(np.pi / 2)), ('r²: rotate 180°', R(np.pi)), ('r³: rotate 270°', R(3 * np.pi / 2)),
       ('s: flip in vertical axis', F(np.pi / 2)), ('rs: flip in a diagonal', R(np.pi / 2) @ F(np.pi / 2)), ('r²s: flip in horizontal axis', R(np.pi) @ F(np.pi / 2)), ('r³s: flip in other diagonal', R(3 * np.pi / 2) @ F(np.pi / 2))]
fig, axs = plt.subplots(2, 4, figsize=(11, 5.6))
for ax, (nm, M) in zip(axs.flat, ops):
    pts = corners @ M.T; ax.fill([1, -1, -1, 1], [1, 1, -1, -1], color='#f4f4f4', ec='#999')
    for k in range(4): ax.scatter(*pts[k], s=260, color=cols[k], zorder=3); ax.text(*pts[k], str(k + 1), color='white', ha='center', va='center', weight='bold', zorder=4)
    ax.set_title(nm, fontsize=9.5); ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6); ax.set_aspect('equal'); ax.axis('off')
fig.suptitle('The eight symmetries of a square, the dihedral group D₄: where each labelled corner ends up', fontsize=10.5)
fig.tight_layout(); fig.savefig(P + 'fig_square.png'); plt.close(fig)
# Cayley table
def key(M): return tuple(np.round(M, 6).ravel())
K = {key(M): i for i, (_, M) in enumerate(ops)}; names = ['e', 'r', 'r²', 'r³', 's', 'rs', 'r²s', 'r³s']
T = np.array([[K[key(A @ B)] for _, B in ops] for _, A in ops])
fig, ax = plt.subplots(figsize=(5.6, 5)); cm = plt.cm.tab10
ax.imshow(T, cmap=matplotlib.colors.ListedColormap([cm(i) for i in range(8)]), alpha=.55)
for i in range(8):
    for j in range(8): ax.text(j, i, names[T[i, j]], ha='center', va='center', fontsize=9)
ax.set_xticks(range(8)); ax.set_yticks(range(8)); ax.set_xticklabels(names); ax.set_yticklabels(names); ax.xaxis.tick_top()
ax.set_title('Multiplication table of D₄: row × column (do the column, then the row)\nEach element appears exactly once in every row and column', fontsize=9)
for s in ax.spines.values(): s.set_visible(False)
fig.tight_layout(); fig.savefig(P + 'fig_table.png'); plt.close(fig)
print('ok', T[1, 4], T[4, 1])
