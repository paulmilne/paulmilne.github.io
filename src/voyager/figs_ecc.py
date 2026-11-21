import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch
EX = '../../explainers/error-correcting-codes/'
C1, C2, C3 = '#1f5fa8', '#d9622b', '#2a9d6f'
# Hamming (7,4) Venn diagram
fig, axs = plt.subplots(1, 2, figsize=(9, 4.2))
for ax, (title, flip) in zip(axs, (('Message 1011 encoded: every circle has even parity', None), ('Bit d₂ flipped: circles A and C fail, B passes', 'd2'))):
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-2.6, 2.6); ax.set_ylim(-2.4, 2.6)
    cs = {'A': (-0.6, 0.45, C1), 'B': (0.6, 0.45, C2), 'C': (0, -0.55, C3)}
    bad = {'A', 'C'} if flip else set()
    for k, (x, y, c) in cs.items():
        ax.add_patch(Circle((x, y), 1.25, fill=True, alpha=0.08 if k not in bad else 0.25, color=c)); ax.add_patch(Circle((x, y), 1.25, fill=False, ec=c, lw=2 if k in bad else 1.2))
    lab = {'A': (-1.55, 1.6), 'B': (1.55, 1.6), 'C': (0, -2.1)}
    for k, (x, y) in lab.items(): ax.text(x, y, k, color=cs[k][2], fontsize=12, ha='center', fontweight='bold')
    # data bits d1..d4 = 1 0 1 1 ; parity p1 (A: d1 d2 d4), p2 (B: d1 d3 d4), p3 (C: d2 d3 d4)
    d = {'d1': 1, 'd2': 0, 'd3': 1, 'd4': 1}; p = {'p1': (d['d1'] + d['d2'] + d['d4']) % 2, 'p2': (d['d1'] + d['d3'] + d['d4']) % 2, 'p3': (d['d2'] + d['d3'] + d['d4']) % 2}
    if flip: d['d2'] ^= 1
    pos = {'d1': (0, 0.85), 'd2': (-0.55, -0.25), 'd3': (0.55, -0.25), 'd4': (0, 0.12), 'p1': (-1.15, 0.85), 'p2': (1.15, 0.85), 'p3': (0, -1.25)}
    for k, (x, y) in pos.items():
        v = d.get(k, p.get(k)); col = 'k' if k.startswith('d') else '#666'; red = flip and k == 'd2'
        ax.text(x, y, f"{v}", ha='center', va='center', fontsize=15, fontweight='bold', color='#b03a2e' if red else col); ax.text(x, y - 0.32, k, ha='center', fontsize=7.5, color='#777')
    ax.set_title(title, fontsize=9.5)
fig.tight_layout(); fig.savefig(EX + 'fig_hamming.png', dpi=150); plt.close(fig)
# convolutional encoder
fig, ax = plt.subplots(figsize=(9, 3.4)); ax.axis('off'); ax.set_xlim(-1, 11); ax.set_ylim(-2.2, 2.4)
ax.text(-0.9, 0, 'input\nbit', va='center', fontsize=9); ax.annotate('', xy=(0.8, 0), xytext=(0.0, 0), arrowprops=dict(arrowstyle='->'))
for i in range(7):
    ax.add_patch(Rectangle((0.8 + i * 1.1, -0.35), 1.0, 0.7, fc='#f2f2f2', ec='#555')); ax.text(1.3 + i * 1.1, 0, 'now' if i == 0 else f't−{i}', ha='center', va='center', fontsize=8)
g1 = [1, 1, 1, 1, 0, 0, 1]; g2 = [1, 0, 1, 1, 0, 1, 1]   # 171 and 133 octal, most recent bit first
ax.add_patch(Circle((5.0, 1.6), 0.32, fc='white', ec=C1, lw=1.5)); ax.text(5.0, 1.6, '⊕', ha='center', va='center', fontsize=13, color=C1)
ax.add_patch(Circle((5.0, -1.6), 0.32, fc='white', ec=C2, lw=1.5)); ax.text(5.0, -1.6, '⊕', ha='center', va='center', fontsize=13, color=C2)
for i in range(7):
    x = 1.3 + i * 1.1
    if g1[i]: ax.plot([x, 5.0], [0.35, 1.28], color=C1, lw=0.9)
    if g2[i]: ax.plot([x, 5.0], [-0.35, -1.28], color=C2, lw=0.9)
ax.annotate('', xy=(8.3, 1.6), xytext=(5.32, 1.6), arrowprops=dict(arrowstyle='->', color=C1)); ax.text(8.4, 1.6, 'output 1  (generator 171 octal)', va='center', fontsize=9, color=C1)
ax.annotate('', xy=(8.3, -1.6), xytext=(5.32, -1.6), arrowprops=dict(arrowstyle='->', color=C2)); ax.text(8.4, -1.6, 'output 2  (generator 133 octal)', va='center', fontsize=9, color=C2)
ax.text(5, 2.25, 'Each input bit produces two output bits, each the parity of a fixed pattern of the last seven input bits', ha='center', fontsize=9)
fig.tight_layout(); fig.savefig(EX + 'fig_conv.png', dpi=150); plt.close(fig)
print('ok')
