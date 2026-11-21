import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
OUT = '../../explainers/sat-solvers/'
fig, ax = plt.subplots(figsize=(11, 6.0)); ax.axis('off'); ax.set_xlim(-0.6, 11.4); ax.set_ylim(-0.45, 5.95)
N = {'x1': (0.8, 3.0, 'x₁ = 1 @6', 'dec'), 'x9': (0.8, 1.2, 'x₉ = 0 @1', 'dec'), 'x2': (3.0, 4.2, 'x₂ = 1 @6', 'imp'), 'x3': (3.0, 1.9, 'x₃ = 1 @6', 'imp'),
     'x4': (5.2, 3.0, 'x₄ = 1 @6', 'uip'), 'x10': (5.2, 4.85, 'x₁₀ = 0 @2', 'dec'), 'x11': (5.2, 0.6, 'x₁₁ = 0 @3', 'dec'), 'x5': (7.6, 4.0, 'x₅ = 1 @6', 'imp'), 'x6': (7.6, 1.9, 'x₆ = 1 @6', 'imp'),
     'K': (10.0, 3.0, 'conflict\nc₆ = (¬x₅ ∨ ¬x₆)', 'conf')}
sty = {'dec': ('#fff4d6', '#b8860b'), 'imp': ('#e8f0fa', C1), 'uip': ('#e6f4ec', C3), 'conf': ('#fde3d6', RD)}
E = [('x1', 'x2', 'c₁'), ('x1', 'x3', 'c₂'), ('x9', 'x3', 'c₂'), ('x2', 'x4', 'c₃'), ('x3', 'x4', 'c₃'), ('x4', 'x5', 'c₄'), ('x10', 'x5', 'c₄'), ('x4', 'x6', 'c₅'), ('x11', 'x6', 'c₅'), ('x5', 'K', ''), ('x6', 'K', '')]
for a, b, lab in E:
    (x0, y0), (x1, y1) = N[a][:2], N[b][:2]
    ax.annotate('', xy=(x1 - 0.62 * np.sign(x1 - x0) if a != 'x10' and a != 'x11' else x1 - 0.55, y1 if abs(y1 - y0) < .1 else y1 - 0.28 * np.sign(y1 - y0)), xytext=(x0 + 0.62, y0), arrowprops=dict(arrowstyle='-|>', color='#555', lw=1.1))
    if lab: ax.text((x0 + x1) / 2 - (0.35 if a in ('x10','x11') else 0), (y0 + y1) / 2 + 0.15, lab, fontsize=9, color='#555', ha='center')
for k, (x, y, t, s) in N.items():
    fc, ec = sty[s]; w = 1.35 if s != 'conf' else 1.9
    ax.add_patch(FancyBboxPatch((x - w / 2, y - 0.28), w, 0.56 if s != 'conf' else 0.75, boxstyle='round,pad=0.05', fc=fc, ec=ec, lw=1.6)); ax.text(x, y + (0 if s != 'conf' else 0.1), t, ha='center', va='center', fontsize=9.5)
ax.plot([6.5, 6.5], [-0.2, 5.4], color=C3, ls='--', lw=1.5); ax.text(6.6, -0.25, 'cut at the first UIP', color=C3, fontsize=9)
ax.text(-0.5, 5.75, 'Clauses: c₁ = (¬x₁ ∨ x₂)   c₂ = (¬x₁ ∨ x₃ ∨ x₉)   c₃ = (¬x₂ ∨ ¬x₃ ∨ x₄)   c₄ = (¬x₄ ∨ x₅ ∨ x₁₀)   c₅ = (¬x₄ ∨ x₆ ∨ x₁₁)   c₆ = (¬x₅ ∨ ¬x₆)', fontsize=9)
ax.text(-0.5, -0.3, 'yellow: decisions (with their level)   blue: implied by unit propagation   green: x₄, the unique implication point', fontsize=8.5, color='#555')
ax.text(7.0, 0.25, 'learned clause (¬x₄ ∨ x₁₀ ∨ x₁₁)\nbackjump from level 6 to level 3,\nwhere it forces x₄ = 0', fontsize=9.5, color=C3)
fig.tight_layout(); fig.savefig(OUT + 'fig_cdcl.png', dpi=150); plt.close(fig); print('ok')
