# Explainer: why British electricity costs so much. Figure for explainers/uk-electricity-prices/.
# Left panel is a stylised merit order (illustrative numbers, not data). Right panel: DESNZ table 5.4.1.
import json, os, numpy as np, pandas as pd
from style import *
P = '../../explainers/uk-electricity-prices/'; os.makedirs(P, exist_ok=True)
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={'width_ratios': [1.2, 1]})
# illustrative merit order: (name, capacity GW, marginal cost £/MWh, colour)
MO = [('Wind and solar', 14, 2, C3), ('Nuclear', 6, 10, PU), ('Biomass', 3, 60, GO), ('Gas (combined cycle)', 20, 95, C2), ('Gas (peaking)', 5, 160, RD)]
x0 = 0
for n, cap, mc, col in MO:
    axs[0].bar(x0, mc, width=cap, align='edge', color=col, edgecolor='white', label=n); x0 += cap
D = 36
axs[0].axvline(D, color='k', lw=1.5, ls='--'); axs[0].text(D + .5, 170, 'demand', fontsize=8.5)
axs[0].axhline(95, color='k', lw=1); axs[0].text(.5, 101, 'price paid to every generator = cost of the last plant needed', fontsize=8)
axs[0].set_xlim(0, 48); axs[0].set_ylim(0, 185); axs[0].set_xlabel('available capacity, GW (cheapest first)'); axs[0].set_ylabel('marginal cost, £ per MWh')
axs[0].legend(fontsize=7.5, loc='upper left', bbox_to_anchor=(0, .9)); axs[0].set_title('How the merit order sets the price (illustrative)', fontsize=9.5)
R = json.load(open('part2_results.json'))['electricity_uk_rel_median']
yy = sorted(int(y) for y in R)
axs[1].plot(yy, [R[str(y)] for y in yy], 'o-', color=RD, lw=2, ms=4); axs[1].set_ylim(80, 220)
axs[1].axhline(100, color='k', lw=.8); axs[1].set_xticks(range(2008, 2026, 2)); axs[1].set_ylabel('UK price as % of EU-14 + UK median')
axs[1].set_title('UK industrial electricity relative to Europe', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_electricity.png'); plt.close(fig); print('ok')
