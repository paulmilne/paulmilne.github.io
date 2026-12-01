# Explainer: data and methods for The Productivity Puzzle. Draws the measure-sensitivity chart from the results files of
# Parts 1 and 2 (no new data).
import json, os, numpy as np
from style import *
P = '../../explainers/data-and-methods/'; os.makedirs(P, exist_ok=True)
r1 = json.load(open('part1_results.json')); r2 = json.load(open('part2_results.json'))
rows = [('ONS output per hour (LZVB), revised hours', r1['lzvb_growth']['1997_2007'], r1['lzvb_growth']['2007_2019']),
        ('ONS regional dataset, Nov 2026 (from 1998)', r2['region_growth']['UK']['1998_2007'], r2['region_growth']['UK']['2007_2019']),
        ('ONS industry dataset, Aug 2026 (old hours)', round(r2['industry']['1997_2007']['total'], 2), round(r2['industry']['2007_2019']['total'], 2)),
        ('Penn World Table 11.0, GDP per hour', r1['pwt_growth']['GBR']['1997_2007'], r1['pwt_growth']['GBR']['2007_2019']),
        ('Penn World Table 11.0, GDP per worker', r1['pwt_growth_worker']['GBR']['1997_2007'], r1['pwt_growth_worker']['GBR']['2007_2019'])]
fig, ax = plt.subplots(figsize=(10, 4.2)); y = np.arange(len(rows))
ax.barh(y + 0.2, [r[1] for r in rows], 0.38, color=GR, label='1997–2007')
ax.barh(y - 0.2, [r[2] for r in rows], 0.38, color=RD, label='2007–2019')
for i, r in enumerate(rows):
    ax.text(r[1] + 0.03, i + 0.2, f'{r[1]:.1f}', va='center', fontsize=8); ax.text(r[2] + 0.03, i - 0.2, f'{r[2]:.1f}', va='center', fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=8.5); ax.invert_yaxis()
ax.set_xlabel('UK growth, % a year'); ax.legend(fontsize=8, loc='lower right')
ax.set_title('One question, five answers: UK productivity growth before and after 2007', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_measures.png'); fig.savefig(P + 'thumbnail.png'); plt.close(fig)
json.dump({'rows': rows}, open('explainer_methods_results.json', 'w'), indent=1); print(rows)
