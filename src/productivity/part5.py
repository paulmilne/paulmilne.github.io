# The Productivity Puzzle, Part 5: putting it together. Fiscal figure from the OBR public finances databank (October 2026 EFO),
# and the series causal loop diagram (part5_cld.gv).
import json, os, subprocess, numpy as np, pandas as pd
from style import *
P = '../../economics/productivity-5-putting-it-together/'; os.makedirs(P, exist_ok=True)
d = pd.read_excel('data/obr_databank_oct2026.xlsx', sheet_name='Aggregates (per cent of GDP)', header=None)
d = d[d[1].astype(str).str.match(r'^\d{4}-\d{2}$')].copy()
d['y'] = d[1].str[:4].astype(int) + 1          # fiscal year ending (2010-11 -> 2011)
d = d.set_index('y')
col = {'psni': 5, 'psnb': 14, 'capb': 12, 'tme': 3, 'psnd': 24, 'gap': 32}
S = {k: pd.to_numeric(d[c], errors='coerce') for k, c in col.items()}
fy = lambda y: f'{y-1}-{str(y)[2:]}'
R = {k: {fy(y): round(float(S[k][y]), 2) for y in (2008, 2010, 2011, 2015, 2019, 2020, 2026)} for k in S}
R['psni_avg'] = {'1997-98_2007-08': round(float(S['psni'].loc[1998:2008].mean()), 2), '2008-09_2009-10': round(float(S['psni'].loc[2009:2010].mean()), 2),
                 '2010-11_2018-19': round(float(S['psni'].loc[2011:2019].mean()), 2)}
R['capb_change_2009-10_to_2018-19'] = round(float(S['capb'][2019] - S['capb'][2010]), 2)
R['psnb_change_2009-10_to_2018-19'] = round(float(S['psnb'][2019] - S['psnb'][2010]), 2)
yy = np.arange(1998, 2027)
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.3))
axs[0].plot(yy, S['psnb'][yy], color='k', lw=2, label='public sector net borrowing')
axs[0].plot(yy, -S['capb'][yy], color=RD, lw=1.6, ls='--', label='cyclically adjusted primary deficit')
axs[0].axvspan(2011, 2019, color=GR, alpha=.12, lw=0); axs[0].axhline(0, color=GR, lw=.6)
axs[0].set_ylabel('% of GDP'); axs[0].legend(fontsize=8); axs[0].set_title('Borrowing: the deficit was cut through the 2010s', fontsize=9.5)
axs[1].plot(yy, S['psni'][yy], color=C1, lw=2)
axs[1].axvspan(2011, 2019, color=GR, alpha=.12, lw=0)
axs[1].set_ylabel('% of GDP'); axs[1].set_title('Public sector net investment', fontsize=9.5); axs[1].set_ylim(0, 4)
for ax in axs: ax.set_xlabel('fiscal year ending'); ax.text(2011.2, ax.get_ylim()[1] * .92, 'austerity\n2010-11 to 2018-19', fontsize=7.5, color='#555')
fig.tight_layout(); fig.savefig(P + 'fig_fiscal.png'); plt.close(fig)
subprocess.run(['dot', '-Tpng', 'part5_cld.gv', '-o', P + 'fig_cld.png'], check=True)
json.dump(R, open('part5_results.json', 'w'), indent=1); print(json.dumps(R, indent=0))
# Share of the UK slowdown that other G7 countries also had (PWT 11.0 GDP per hour, from Part 1 results)
r1 = json.load(open('part1_results.json'))['pwt_growth']
sd = {c: round(v['1997_2007'] - v['2007_2019'], 2) for c, v in r1.items()}
oth = sorted(v for c, v in sd.items() if c != 'GBR'); med = float(np.median(oth))
R['pwt_slowdown_pts'] = sd; R['pwt_slowdown_median_other_g7'] = round(med, 2)
R['pwt_uk_excess_over_median'] = round(sd['GBR'] - med, 2); R['pwt_shared_share_pct'] = round(100 * med / sd['GBR'], 0)
L = json.load(open('part1_results.json'))['lzvb_growth']; R['lzvb_slowdown_pts'] = round(L['1997_2007'] - L['2007_2019'], 2)
json.dump(R, open('part5_results.json', 'w'), indent=1)
print(sd, med, R['pwt_uk_excess_over_median'], R['pwt_shared_share_pct'], R['lzvb_slowdown_pts'])
