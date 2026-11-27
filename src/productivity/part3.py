# The Productivity Puzzle, Part 3: is it capital?
# Inputs: ONS NPQX (GFCF, current prices), YBHA (GDP, current prices), NPEL (business investment, CVM), ABMI (GDP, CVM),
# all released 12 November 2026; plus published figures entered by hand below, each with its source.
import csv, json, os, numpy as np
from style import *
P = '../../economics/productivity-3-is-it-capital/'; os.makedirs(P, exist_ok=True)
def ons(f):
    return {int(r[0]): float(r[1]) for r in csv.reader(open('data/' + f)) if len(r) == 2 and r[0].isdigit() and r[1]}
gfcf, gdp, bi, rgdp = ons('ons_npqx.csv'), ons('ons_ybha.csv'), ons('ons_npel.csv'), ons('ons_abmi.csv')
R = {}
yrs = [y for y in range(1997, 2026)]
share = {y: 100 * gfcf[y] / gdp[y] for y in yrs}
R['gfcf_share'] = {y: round(share[y], 1) for y in (1997, 2007, 2019, 2025)}
R['gfcf_share_avg'] = {'1997_2007': round(np.mean([share[y] for y in range(1997, 2008)]), 1), '2008_2025': round(np.mean([share[y] for y in range(2008, 2026)]), 1)}
cg = lambda d, a, b: round(100 * ((d[b] / d[a]) ** (1 / (b - a)) - 1), 2)
R['growth'] = {k: {'1997_2007': cg(d, 1997, 2007), '2007_2019': cg(d, 2007, 2019), '2019_2025': cg(d, 2019, 2025)} for k, d in (('business_investment', bi), ('gdp', rgdp))}
R['bi_minus_gdp_2007_2019_pct'] = round(100 * (bi[2019] / bi[2007] - rgdp[2019] / rgdp[2007]), 1)
# --- hand-entered published figures (sources in the post) ---
H = {'domestic_share_of_listed_equities': {'UK DC': 8, 'UK private DB': 11, 'UK LGPS': 17, 'Canada': 22, 'New Zealand': 42, 'Australia': 45},  # HM Treasury (2025)
     'uk_pensions_new_financial': {'equities': (73, 27), 'UK equities': (53, 6), 'years': (1997, 2021)},  # New Financial (2023)
     'fwd_pe_sep2026': {'MSCI UK': 12.1, 'MSCI Europe': 14.2, 'MSCI World': 17.9, 'MSCI USA': 19.4}}  # MSCI factsheets, 30 Sep 2026
R['hand_entered'] = H
R['uk_discount_vs_us_raw_pct'] = round(100 * (1 - 12.1 / 19.4), 0)
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={'width_ratios': [1.1, 1]})
k = list(H['domestic_share_of_listed_equities']); v = [H['domestic_share_of_listed_equities'][i] for i in k]
axs[0].barh(range(len(k)), v, color=[RD if i.startswith('UK') else C1 for i in k]); axs[0].set_yticks(range(len(k))); axs[0].set_yticklabels(k, fontsize=8.5)
for i, x in enumerate(v): axs[0].text(x + .8, i, f'{x}%', va='center', fontsize=8)
axs[0].set_xlabel('domestic shares as % of pension funds\' listed equities'); axs[0].set_title('Home bias in listed equities', fontsize=9.5); axs[0].set_xlim(0, 52)
nf = H['uk_pensions_new_financial']; yy = nf['years']
for lab, col in (('equities', C1), ('UK equities', RD)):
    axs[1].plot(yy, nf[lab], 'o-', color=col, lw=2, label=f'all {lab}' if lab == 'equities' else lab)
    for x, y in zip(yy, nf[lab]): axs[1].text(x, y + 2.5, f'{y}%', ha='center', fontsize=8.5)
axs[1].set_ylim(0, 85); axs[1].set_xticks(yy); axs[1].set_ylabel('% of UK pension fund assets'); axs[1].legend(fontsize=8.5)
axs[1].set_title('UK pension funds: share of assets in equities', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_pensions.png'); plt.close(fig)
fig, ax = plt.subplots(figsize=(8, 3.6))
pe = H['fwd_pe_sep2026']; kk = list(pe)
ax.bar(kk, [pe[i] for i in kk], color=[RD if i == 'MSCI UK' else C1 for i in kk])
for i, x in enumerate(kk): ax.text(i, pe[x] + .3, f'{pe[x]:.1f}', ha='center', fontsize=9)
ax.set_ylabel('forward price/earnings ratio'); ax.set_title('Share prices relative to expected earnings, 30 September 2026', fontsize=10); ax.set_ylim(0, 22)
fig.tight_layout(); fig.savefig(P + 'fig_valuation.png'); plt.close(fig)
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.2))
axs[0].plot(yrs, [share[y] for y in yrs], color='k', lw=2); axs[0].set_ylim(14, 22); axs[0].set_ylabel('% of GDP, current prices')
axs[0].set_title('UK gross fixed capital formation as a share of GDP', fontsize=9.5)
y2 = list(range(2000, 2026))
axs[1].plot(y2, [100 * bi[y] / bi[2007] for y in y2], color=C1, lw=2, label='business investment (NPEL)')
axs[1].plot(y2, [100 * rgdp[y] / rgdp[2007] for y in y2], color='k', lw=1.6, label='GDP (ABMI)')
axs[1].axhline(100, color=GR, lw=.6); axs[1].set_ylabel('2007 = 100, real terms'); axs[1].legend(fontsize=8.5); axs[1].set_title('Business investment and GDP', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_investment.png'); plt.close(fig)
json.dump(R, open('part3_results.json', 'w'), indent=1, default=float); print(json.dumps({k: R[k] for k in R if k != 'hand_entered'}, indent=0, default=float))
