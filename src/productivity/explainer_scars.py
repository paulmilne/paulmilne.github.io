# Explainer: why recessions leave scars. Figure and numbers for explainers/recession-scars/.
# Inputs: ONS IHXW (UK GDP per head, CVM, released 12 November 2026); Penn World Table 11.0 (rgdpna, pop).
import csv, json, os, numpy as np, pandas as pd
from style import *
P = '../../explainers/recession-scars/'; os.makedirs(P, exist_ok=True)
rows = list(csv.reader(open('data/ons_ihxw.csv')))
g = pd.Series({int(r[0]): float(r[1]) for r in rows if len(r) == 2 and r[0].isdigit() and r[1]})
cagr = lambda a, b, n: 100 * ((b / a) ** (1 / n) - 1)
gp = cagr(g[1997], g[2007], 10); yrs = np.arange(1997, 2026); tr = g[2007] * (1 + gp / 100) ** (yrs - 2007)
R = {'uk_gdppc_growth_1997_2007': round(gp, 2), 'uk_gdppc_growth_2007_2025': round(cagr(g[2007], g[2025], 18), 2),
     'uk_gdppc_2025_pct_of_trend': round(100 * g[2025] / tr[-1], 1), 'uk_gdppc_first_above_2007': int(min(y for y in g.index if y > 2007 and g[y] > g[2007]))}
pwt = pd.read_excel('data/pwt110.xlsx', sheet_name='Data')
G7 = ['GBR', 'USA', 'DEU', 'FRA', 'ITA', 'JPN', 'CAN']
NAME = {'GBR': 'United Kingdom', 'USA': 'United States', 'DEU': 'Germany', 'FRA': 'France', 'ITA': 'Italy', 'JPN': 'Japan', 'CAN': 'Canada'}
gap = {}
for c in G7:
    s = pwt[pwt.countrycode == c].set_index('year'); y = s.rgdpna / s['pop']
    r = (y[2007] / y[1997]) ** .1
    gap[c] = {'growth_1997_2007': round(100 * (r - 1), 2), 'pct_of_trend_2019': round(100 * y[2019] / (y[2007] * r ** 12), 1), 'pct_of_trend_2023': round(100 * y[2023] / (y[2007] * r ** 16), 1)}
R['g7'] = gap
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={'width_ratios': [1.3, 1]})
m = yrs >= 2007
axs[0].fill_between(yrs[m], g[yrs][m] / 1000, tr[m] / 1000, color=RD, alpha=.12, lw=0)
axs[0].plot(yrs, g[yrs] / 1000, color='k', lw=2, label='GDP per head (ONS IHXW)')
axs[0].plot(yrs[m], tr[m] / 1000, color=RD, ls='--', lw=1.5, label=f'1997–2007 trend ({gp:.1f}% a year) continued')
axs[0].set_ylabel('£ thousand, 2024 prices'); axs[0].legend(fontsize=8, loc='upper left'); axs[0].set_title('UK real GDP per head and its pre-crisis trend', fontsize=9.5)
o = sorted(G7, key=lambda c: gap[c]['pct_of_trend_2019'])
axs[1].barh(range(7), [100 - gap[c]['pct_of_trend_2019'] for c in o], color=[RD if c == 'GBR' else C1 for c in o])
axs[1].set_yticks(range(7)); axs[1].set_yticklabels([NAME[c] for c in o], fontsize=8.5); axs[1].invert_yaxis()
axs[1].set_xlabel('% below own 1997–2007 trend'); axs[1].set_title('Shortfall of GDP per head in 2019 (Penn World Table)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_scars.png'); plt.close(fig)
json.dump(R, open('explainer_scars_results.json', 'w'), indent=1); print(json.dumps(R, indent=0))
