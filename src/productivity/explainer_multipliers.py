# Explainer: fiscal multipliers. Figure and numbers for explainers/fiscal-multipliers/.
# Left panel: published estimates, entered by hand, each with its source (see the explainer's Sources).
# Right panel: first-year arithmetic of a 1%-of-GDP consolidation on the debt ratio (illustration, stated assumptions).
import json, os, shutil, numpy as np
from style import *
P = '../../explainers/fiscal-multipliers/'; os.makedirs(P, exist_ok=True)
EST = [  # label, low, high, source
    ('OBR 2010: income tax / NICs', 0.30, 0.30, 'OBR box, July 2015 EFO'),
    ('OBR 2010: VAT', 0.35, 0.35, 'OBR box, July 2015 EFO'),
    ('OBR 2010: day-to-day spending, welfare', 0.60, 0.60, 'OBR box, July 2015 EFO'),
    ('OBR 2010: public investment', 1.00, 1.00, 'OBR box, July 2015 EFO'),
    ('Forecasters\' implicit assumption, pre-2009', 0.50, 0.50, 'Blanchard and Leigh 2013'),
    ('Blanchard and Leigh: actual, early crisis', 0.90, 1.70, 'Blanchard and Leigh 2013'),
    ('Ramey survey: spending, typical range', 0.60, 1.00, 'Ramey 2019'),
    ('Nakamura and Steinsson: US states (relative)', 1.50, 1.50, 'Nakamura and Steinsson 2014'),
]
d0 = 0.636   # UK public sector net debt ex BoE, 2009-10, OBR databank (part5_results.json)
taus = [0.4, 0.5]  # assumed responsiveness of the budget balance to output (share of GDP change that returns as deficit)
m = np.linspace(0, 2, 201)
dd = {t: -(1 - t * m) + d0 * m for t in taus}           # first-year change in debt ratio, % points, per 1% of GDP cut
R = {'d0_net_debt_2009_10': d0, 'breakeven_multiplier': {str(t): round(1 / (d0 + t), 2) for t in taus},
     'example_m0.5_tau0.4': round(-(1 - .4 * .5) + d0 * .5, 2), 'example_m1.5_tau0.4': round(-(1 - .4 * 1.5) + d0 * 1.5, 2)}
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={'width_ratios': [1.25, 1]})
ax = axs[0]
for i, (lab, lo, hi, _) in enumerate(EST[::-1]):
    c = GR if lab.startswith('OBR') or 'assumption' in lab else C1
    if hi > lo: ax.plot([lo, hi], [i, i], color=c, lw=7, solid_capstyle='butt')
    else: ax.plot(lo, i, 'o', color=c, ms=8)
ax.set_yticks(range(len(EST))); ax.set_yticklabels([e[0] for e in EST[::-1]], fontsize=8.5)
ax.axvline(1, color='k', lw=.7, ls=':'); ax.set_xlim(0, 2); ax.set_xlabel('£ change in GDP per £1 of fiscal change (first year or short run)')
ax.set_title('Published multiplier estimates (grey: assumptions used in forecasts)', fontsize=9.5)
ax = axs[1]
for t, ls in zip(taus, ['-', '--']):
    ax.plot(m, dd[t], color=RD, ls=ls, lw=2, label=f'budget responsiveness {t}')
    ax.axvline(1 / (d0 + t), color=RD, lw=.6, ls=ls)
ax.axhline(0, color='k', lw=.7); ax.set_xlabel('fiscal multiplier'); ax.set_ylabel('change in debt-to-GDP ratio after one year (% points)')
ax.set_title(f'A 1%-of-GDP cut with debt at {100*d0:.0f}% of GDP', fontsize=9.5); ax.legend(fontsize=8)
ax.text(1.62, 0.12, 'above zero: ratio rises\n(self-defeating in year one)', fontsize=7.5, color='#555', ha='center'); ax.text(0.05, -0.2, 'below zero: ratio falls', fontsize=7.5, color='#555')
fig.tight_layout(); fig.savefig(P + 'fig_multipliers.png'); shutil.copy(P + 'fig_multipliers.png', P + 'thumbnail.png'); plt.close(fig)
json.dump(R, open('explainer_multipliers_results.json', 'w'), indent=1); print(R)
