# UK Energy, Part 2: strategies, past and present. A timeline of eras, a scorecard of stated targets against outturns,
# the energy "trilemma" over time, and what Parliament talked about (Hansard mentions of policy terms).
# Inputs (see get_data.sh): data/owid_energy.csv, data/owid_co2.csv (Our World in Data), data/nsta_pprs_annual.csv (NSTA),
# data/hansard_mentions.csv (Hansard search API), ../productivity/part2_results.json (DESNZ table 5.4.1, computed in that series).
# Outputs: figures in economics/energy-2-strategies/ and every number quoted in the post in part2_results.json.
import json, os, numpy as np, pandas as pd
from style import *
P = '../../economics/energy-2-strategies/'; os.makedirs(P, exist_ok=True)
R = {}; r1 = lambda v: round(float(v), 1)
u = pd.read_csv('data/owid_energy.csv'); u = u[u.country == 'United Kingdom'].set_index('year').sort_index()
c = pd.read_csv('data/owid_co2.csv'); c = c[c.country == 'United Kingdom'].set_index('year').sort_index()
ERAS = [(1945, 1979, 'Nationalised planning', '#e8e0d0'), (1979, 2000, 'Markets and privatisation', '#dfe8f3'), (2000, 2021, 'Decarbonisation by statute', '#e1f1e7'), (2021, 2026.9, 'Security and the state return', '#f6e3dc')]
def shade(ax, labels=False, y=None):
    for k, (a, b, l, col) in enumerate(ERAS):
        ax.axvspan(a, b, color=col, lw=0, zorder=0)
        if labels: ax.text((a + b) / 2, y - 0.05 * (k == 3), l.replace(' and the state return', '\nand the state return'), ha='center', va='top', fontsize=7.5, style='italic')

# ---------- 1. timeline with outcomes ----------
EV = [(1947, 'Coal nationalised (NCB)'), (1956, 'Calder Hall, first nuclear station'), (1957, 'Electricity Act: CEGB'), (1965, 'Gas found at West Sole'), (1974, 'Plan for Coal'), (1975, 'BNOC; first North Sea oil'),
      (1982, 'Lawson: markets, not plans'), (1984, 'Miners\' strike'), (1990, 'Electricity privatised'), (1995, 'Sizewell B, the only PWR'), (2002, 'Renewables Obligation'), (2006, 'Stern Review'), (2008, 'Climate Change Act'),
      (2013, 'EMR: contracts for difference'), (2014, 'Wood Review: MER UK'), (2019, 'Net zero by 2050'), (2022, 'Energy Profits Levy; security strategy'), (2024, 'Clean Power 2030; last coal plant shuts'), (2025, 'North Sea Future Plan'), (2026, 'Energy Independence Bill')]
fig, axs = plt.subplots(2, 1, figsize=(11.5, 7.6), gridspec_kw={'height_ratios': [1.15, 1]}, sharex=True)
ax = axs[0]; shade(ax, True, 1.0)
for i, (yr, txt) in enumerate(EV):
    y = 0.08 + 0.085 * (i % 10)
    ax.plot([yr, yr], [0, y], color=GR, lw=.6); ax.plot(yr, y, 'o', color='k', ms=3)
    ax.text(yr + .4, y, f'{yr} {txt}', fontsize=7.2, va='center')
ax.set_ylim(0, 1.03); ax.set_yticks([]); ax.grid(False); ax.spines['left'].set_visible(False)
ax.set_title('Eras of UK energy policy, with key events', fontsize=10)
ax = axs[1]; shade(ax)
fos_c = u[['coal_consumption', 'oil_consumption', 'gas_consumption']].sum(axis=1); fos_p = u[['coal_production', 'oil_production', 'gas_production']].sum(axis=1)
dep = (100 * (fos_c - fos_p) / fos_c).loc[1965:2024]
ax.plot(dep.index, dep.values, color='k', lw=1.8, label='net import dependence, fossil fuels (%)')
lc = u.low_carbon_share_elec.loc[1985:2025]; ax.plot(lc.index, lc.values, color=C3, lw=1.8, label='low-carbon share of electricity (%)')
co = 100 * c.co2.loc[1945:2025] / c.co2.loc[1990]; ax.plot(co.index, co.values, color=RD, lw=1.6, label='territorial CO$_2$, 1990 = 100')
ax.axhline(0, color='k', lw=.6); ax.set_ylim(-40, 125); ax.set_xlim(1945, 2026.9); ax.legend(fontsize=8, loc='lower left', ncol=3)
ax.set_title('Outcomes: import dependence, clean electricity and emissions', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_timeline.png'); plt.close(fig)
R['co2_peak'] = {'year': int(c.co2.loc[1900:].idxmax()), 'mt': r1(c.co2.loc[1900:].max())}

# ---------- 2. scorecard numbers ----------
ghg = c.total_ghg_excluding_lucf
R['kyoto'] = {'ghg_1990': r1(ghg.loc[1990]), 'avg_2008_12': r1(ghg.loc[2008:2012].mean()), 'change_pct': r1(100 * (ghg.loc[2008:2012].mean() / ghg.loc[1990] - 1))}
R['co2_2010_vs_1990_pct'] = r1(100 * (c.co2.loc[2010] / c.co2.loc[1990] - 1))
R['ghg_2024_vs_1990_pct'] = r1(100 * (ghg.loc[2024] / ghg.loc[1990] - 1)); R['ghg_last_year'] = int(ghg.dropna().index.max())
R['co2_territorial_change_1990_2024'] = r1(100 * (c.co2.loc[2024] / c.co2.loc[1990] - 1))
R['co2_consumption_change_1990_2024'] = r1(100 * (c.consumption_co2.loc[2024] / c.consumption_co2.loc[1990] - 1))
R['co2_consumption_peak'] = {'year': int(c.consumption_co2.idxmax()), 'mt': r1(c.consumption_co2.max())}
R['co2_consumption_vs_territorial_2024'] = r1(100 * (c.consumption_co2.loc[2024] / c.co2.loc[2024] - 1))
R['ren_elec_2010'] = r1(u.loc[2010, 'renewables_share_elec']); R['ren_elec_2020'] = r1(u.loc[2020, 'renewables_share_elec'])
lcs = u.low_carbon_share_elec
R['low_carbon_elec'] = {y: r1(lcs.loc[y]) for y in (2010, 2015, 2020, 2025)}
R['low_carbon_pace'] = {'2015_2025_pts_per_yr': round((lcs.loc[2025] - lcs.loc[2015]) / 10, 2), '2020_2025_pts_per_yr': round((lcs.loc[2025] - lcs.loc[2020]) / 5, 2), 'needed_2025_2030_pts_per_yr': round((95 - lcs.loc[2025]) / 5, 2)}
OW_NOW, OW_BUILD, OW_LO, OW_HI = 16.5, 11.4, 43, 50   # GW: Crown Estate Offshore Wind Report 2025; CP30 range
R['offshore_wind'] = {'now': OW_NOW, 'under_construction': OW_BUILD, 'if_all_built': OW_NOW + OW_BUILD, 'needed_per_year_lo': round((OW_LO - OW_NOW) / 5, 1), 'needed_per_year_hi': round((OW_HI - OW_NOW) / 5, 1), 'avg_per_year_2000_2025': round(OW_NOW / 25, 2)}
ns = pd.read_csv('data/nsta_pprs_annual.csv').set_index('year'); ns['total'] = ns.oil_cond_mboe + ns.gas_mboe
R['ukcs_production_mboe'] = {y: r1(ns.loc[y, 'total']) for y in (2013, 2014, 2018, 2019, 2025)}
R['ukcs_2014_2018_change_pct'] = r1(100 * (ns.loc[2018, 'total'] / ns.loc[2014, 'total'] - 1)); R['ukcs_2018_2025_change_pct'] = r1(100 * (ns.loc[2025, 'total'] / ns.loc[2018, 'total'] - 1))
R['ukcs_cum_2015_2025_bnboe'] = round(float(ns.loc[2015:2025, 'total'].sum()) / 1000, 2)

# figure: targets against outturns
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.4))
ax = axs[0]
rs = u.renewables_share_elec.loc[1990:2025]; ax.plot(rs.index, rs.values, color=C3, lw=2, label='renewables, % of generation')
ax.plot(lcs.loc[1990:2025].index, lcs.loc[1990:2025].values, color=C1, lw=1.6, label='all low-carbon (incl. nuclear)')
for yr, val, txt, col in ((2010, 10, '10% renewables\nby 2010 (set 2000)', C3), (2020, 30, '30% renewables by 2020\n(2009 renewable energy plan)', C3), (2030, 95, '95% clean by 2030\n(Clean Power 2030, GB)', C1)):
    ax.plot(yr, val, marker='*', ms=12, color=col, mec='k', mew=.5); ax.annotate(txt, (yr, val), xytext=(-8, 6), textcoords='offset points', ha='right', fontsize=7.2)
xs = np.array([2025, 2030]); pace = R['low_carbon_pace']['2020_2025_pts_per_yr']
ax.plot(xs, lcs.loc[2025] + pace * (xs - 2025), color=C1, ls=':', lw=1.4, label='2020–25 pace continued')
ax.set_xlim(1990, 2031); ax.set_ylim(0, 100); ax.set_ylabel('% of UK electricity generation'); ax.legend(fontsize=7.5, loc='upper left'); ax.set_title('Electricity targets against outturns', fontsize=9.5)
ax = axs[1]
for s, col, l in ((c.co2, RD, 'territorial CO$_2$'), (c.consumption_co2, 'k', 'consumption-based CO$_2$'), (ghg, PU, 'all greenhouse gases (excl. land use)')):
    s = s.loc[1990:2024]; ax.plot(s.index, 100 * s / s.loc[1990], color=col, lw=1.8, label=l)
ax.plot([2008, 2012], [87.5, 87.5], color=PU, lw=3, alpha=.6); ax.text(2012.4, 88.5, 'Kyoto: −12.5%, 2008–12 average', fontsize=7.2, color=PU)
ax.plot(2010, 80, marker='*', ms=12, color=RD, mec='k', mew=.5); ax.annotate('domestic goal:\nCO$_2$ −20% by 2010', (2010, 80), xytext=(1999, 68), fontsize=7.2, color=RD, arrowprops=dict(arrowstyle='->', lw=.7, color=RD))
ax.set_xlim(1990, 2025); ax.set_ylim(30, 120); ax.set_ylabel('1990 = 100'); ax.legend(fontsize=7.5, loc='lower left'); ax.set_title('Emissions targets against outturns', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_targets.png'); plt.close(fig)

# ---------- 3. trilemma ----------
pr = json.load(open('../productivity/part2_results.json'))['electricity_uk_rel_median']; pr = pd.Series({int(k): v for k, v in pr.items()})
R['industrial_elec_rel_eu'] = {int(k): v for k, v in pr.items() if int(k) in (2008, 2013, 2019, 2024, 2025)}
fig, axs = plt.subplots(1, 3, figsize=(12, 3.8))
ax = axs[0]; shade(ax); ax.plot(dep.index, dep.values, color='k', lw=1.8); ax.axhline(0, color='k', lw=.6); ax.set_xlim(1965, 2026); ax.set_title('Security: net fossil fuel imports, % of use', fontsize=9)
ax = axs[1]; shade(ax); ci = u.carbon_intensity_elec.loc[1990:2025]; ax.plot(ci.index, ci.values, color=C3, lw=1.8); ax.set_xlim(1965, 2026); ax.set_ylim(0, 800); ax.set_title('Sustainability: g CO$_2$e per kWh', fontsize=9)
ax = axs[2]; shade(ax); ax.plot(pr.index, pr.values, color=RD, lw=1.8, marker='o', ms=3); ax.axhline(100, color='k', lw=.6); ax.set_xlim(2007, 2026); ax.set_xticks(range(2008, 2027, 4)); ax.set_ylim(80, 220); ax.set_title('Affordability: UK industrial power price,\n% of EU-14 + UK median', fontsize=9)
fig.tight_layout(); fig.savefig(P + 'fig_trilemma.png'); plt.close(fig)

# ---------- 4. what Parliament talked about ----------
h = pd.read_csv('data/hansard_mentions.csv').set_index('term')
TERMS = ['North Sea oil', 'dash for gas', 'energy security', 'Stern Review', 'Climate Change Act', 'maximising economic recovery', 'net zero', 'energy profits levy', 'Clean Power 2030', 'Rosebank']
hh = h.loc[TERMS]
R['hansard_policy'] = {t: {k: int(v) for k, v in hh.loc[t].items()} for t in TERMS}
R['hansard_totals'] = {t: int(hh.loc[t].sum()) for t in TERMS}
fig, ax = plt.subplots(figsize=(11, 4.4))
m = np.log10(hh.values + 1); im = ax.imshow(m, aspect='auto', cmap='YlOrRd')
for i in range(hh.shape[0]):
    for j in range(hh.shape[1]):
        v = hh.values[i, j]
        if v: ax.text(j, i, f'{v:,}', ha='center', va='center', fontsize=7, color='white' if m[i, j] > 2.6 else 'k')
ax.set_yticks(range(len(TERMS))); ax.set_yticklabels([f'"{t}"' for t in TERMS], fontsize=8.5)
ax.set_xticks(range(hh.shape[1])); ax.set_xticklabels([c.replace('-', '–\n') for c in hh.columns], fontsize=7.5); ax.grid(False)
ax.set_title('Spoken contributions in Parliament mentioning each phrase, by five-year period', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_hansard.png'); plt.close(fig)

json.dump(R, open('part2_results.json', 'w'), indent=1); print(json.dumps(R, indent=1))
