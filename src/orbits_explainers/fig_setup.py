import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
fig, ax = plt.subplots(figsize=(8.6, 4.6)); ax.set_aspect('equal'); ax.axis('off')
O = np.array([0.0, 0.0]); r1 = np.array([2.2, 3.4]); r2 = np.array([7.6, 1.6]); m1, m2 = 3.0, 1.0
R = (m1 * r1 + m2 * r2) / (m1 + m2)
def arr(a, b, c, lw=1.8, ls='-'): ax.annotate('', xy=b, xytext=a, arrowprops=dict(arrowstyle='-|>', color=c, lw=lw, ls=ls, shrinkA=0, shrinkB=0))
ax.plot(*O, 'ko', ms=4); ax.text(-0.35, -0.35, 'O', fontsize=11)
arr(O, r1 - 0.25 * (r1 / np.linalg.norm(r1)), GR); ax.text(*(r1 * 0.45 + np.array([-0.75, 0.05])), r'$\mathbf{r}_1$', fontsize=13, color='#555')
arr(O, r2 - 0.18 * (r2 / np.linalg.norm(r2)), GR); ax.text(*(r2 * 0.5 + np.array([0.1, -0.5])), r'$\mathbf{r}_2$', fontsize=13, color='#555')
uu = (r2 - r1) / np.linalg.norm(r2 - r1); arr(r1 + 0.32 * uu, r2 - 0.22 * uu, C3, 2.2); mid = 0.5 * (r1 + r2); ax.text(mid[0] + 0.05, mid[1] + 0.3, r'$\mathbf{r} = \mathbf{r}_2 - \mathbf{r}_1$', fontsize=13, color=C3)
ax.add_patch(Circle(r1, 0.32, color='#f4b400', ec='k', lw=.6, zorder=5)); ax.add_patch(Circle(r2, 0.2, color=C1, zorder=5))
ax.text(r1[0] - 0.95, r1[1] + 0.4, r'$m_1$', fontsize=14); ax.text(r2[0] + 0.15, r2[1] + 0.3, r'$m_2$', fontsize=14)
u = (r2 - r1) / np.linalg.norm(r2 - r1); n = np.array([-u[1], u[0]])
a1, b1 = r1 + 0.45 * u - 0.32 * n, r1 + 1.9 * u - 0.32 * n; arr(a1, b1, RD, 2.2)
ax.text(*(r1 + 0.75 * u - 1.05 * n), r'$\mathbf{F}_1 = +\dfrac{Gm_1m_2}{r^3}\mathbf{r}$', fontsize=11, color=RD)
a2, b2 = r2 - 0.35 * u - 0.32 * n, r2 - 1.8 * u - 0.32 * n; arr(a2, b2, RD, 2.2)
ax.text(*(r2 - 1.6 * u - 1.2 * n), r'$\mathbf{F}_2 = -\dfrac{Gm_1m_2}{r^3}\mathbf{r}$', fontsize=11, color=RD)
ax.plot(*R, marker='x', color='k', ms=10, mew=2, zorder=6); ax.annotate('centre of mass\n' + r'$\mathbf{R} = \dfrac{m_1\mathbf{r}_1 + m_2\mathbf{r}_2}{m_1+m_2}$', R, xytext=(R[0] - 0.3, R[1] + 1.35), fontsize=10, ha='center', arrowprops=dict(arrowstyle='-', color='#555', lw=.8))
ax.set_xlim(-0.8, 9.2); ax.set_ylim(-0.7, 5.6)
fig.tight_layout(); fig.savefig('../../explainers/two-body-problem/fig_setup.png', dpi=150); plt.close(fig); print('ok')
