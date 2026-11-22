# Scorecard graphic for Part 5: each test's verdict, coloured from refuted to supported.
from style import *
from matplotlib.patches import FancyBboxPatch, Patch
P = OUT + 'capitalism-5-scorecard/'
V = {'supported': '#2a9d6f', 'largely supported': '#7cc49f', 'mixed': '#e0b84a', 'partly supported': '#e0b84a', 'not supported': '#d9622b', 'refuted': '#b03a2e'}
rows = [('1. Lifted people out of poverty', [('T1.1 material progress', 'supported'), ('T1.2 breadth of poverty reduction', 'partly supported'), ('T1.3 attribution (natural experiments)', 'largely supported'), ('T1.4 markets alone, not mixed economies', 'not supported')]),
        ('3. Returns do not reach most people', [('T3.1 world (1990–2024)', 'refuted'), ('T3.1 world excl. China and India', 'mixed'), ('T3.2 pay vs productivity: US', 'supported'), ('T3.2 pay vs productivity: UK', 'partly supported'), ('T3.3 asset gains (US)', 'supported'), ('T3.4 top shares rising now', 'mixed')]),
        ('2. Concentration of power', [('T2.1 market power (US)', 'largely supported'), ('T2.2 AI', 'partly supported'), ('T2.3 political power', 'partly supported'), ('T2.4 harmful rather than efficient', 'mixed')]),
        ('4. Exponential resource demand', [('T4.1 materials and minerals', 'supported'), ('T4.1 land and water', 'refuted'), ('T4.2 no decoupling', 'mixed'), ('T4.3 geological limits this century', 'not supported')])]
n = sum(len(t) for _, t in rows) + len(rows)
fig, ax = plt.subplots(figsize=(9.5, 0.36 * n + 1)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, n + .5); y = n
for claim, tests in rows:
    ax.text(0, y, claim, fontsize=10.5, weight='bold', va='center'); y -= 1
    for t, v in tests:
        ax.text(.3, y, t, fontsize=9.5, va='center'); ax.add_patch(FancyBboxPatch((6.3, y - .36), 3.4, .72, boxstyle='round,pad=0.02', fc=V[v], ec='none'))
        ax.text(8.0, y, v, ha='center', va='center', color='white', fontsize=9, weight='bold'); y -= 1
ax.set_title('Capitalism: a stress test — the verdict on each test', fontsize=11)
fig.tight_layout(); fig.savefig(P + 'fig_scorecard.png'); plt.close(fig); print('ok')
