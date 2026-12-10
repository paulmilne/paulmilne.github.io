"""Part 1: the stock. How many homes, how old, how fast the stock renews, and how it compares across the four nations.
Writes figures to economics/property-1-the-stock/ and part1_results.json."""
from style import *
from common import *
import os
OUTD = OUT + 'property-1-the-stock/'; os.makedirs(OUTD, exist_ok=True)
R = {}
st = pd.read_csv(D + 'lt104_england_stock.csv').drop_duplicates('year', keep='last').set_index('year')
pop = population()
eng_c = pd.read_csv(D + 'lt244_england_starts_completions.csv').set_index('year')
uk_c = pd.read_csv(D + 'lt241_uk_completions.csv').set_index('year')
w_c = pd.read_csv(D + 'lt245_wales_completions.csv').set_index('year')
s_c = pd.read_csv(D + 'lt246_scotland_completions.csv').set_index('year')
n_c = pd.read_csv(D + 'lt247_ni_completions.csv').set_index('year')
comp = pd.read_csv(D + 'lt120_england_components.csv')
comp['y'] = comp.year.str[:4].astype(int) + 1
vin = pd.read_csv(D + 'ctsop40_build_period_2026.csv').set_index('area')

# ---------- Figure 1: England's dwelling stock since 1801 and people per dwelling
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
s = st['all'] / 1e6
a1.plot(s.index, s, 'o-', color=C1, ms=3, lw=1.6)
a1.axvspan(1939, 1945, color=GR, alpha=.15); a1.text(1942, 21, 'War', ha='center', fontsize=8, color=GR)
a1.set_ylabel('Million dwellings'); a1.set_title('Dwellings in England, 1801–2025', fontsize=10.5, loc='left')
pp = (pop['england'].reindex(st.index) / st['all']).dropna()
a2.plot(pp.index, pp, 'o-', color=C2, ms=3, lw=1.6)
a2.set_ylabel('People per dwelling'); a2.set_title('People per dwelling, England', fontsize=10.5, loc='left')
for y in [1801, 1911, 1951, 2025]:
    a2.annotate(f'{pp[y]:.2f}', (y, pp[y]), (4, 6), textcoords='offset points', fontsize=8)
fig.tight_layout(); fig.savefig(OUTD + 'fig_stock_longrun.png'); plt.close()
for y in [1801, 1901, 1911, 1921, 1931, 1951, 1971, 2001, 2025]:
    R[f'eng_stock_{y}_m'] = round(st.loc[y, 'all'] / 1e6, 2)
for y in [1801, 1911, 1951, 1971, 2001, 2025]: R[f'eng_people_per_dwelling_{y}'] = round(pp[y], 2)
R['eng_stock_growth_1951_2025_pct'] = round(100 * (st.loc[2025, 'all'] / st.loc[1951, 'all'] - 1))
R['eng_pop_growth_1951_2025_pct'] = round(100 * (pop.loc[2025, 'england'] / pop.loc[1951, 'england'] - 1))
R['eng_stock_added_1921_31_k_per_yr'] = round((st.loc[1931, 'all'] - st.loc[1921, 'all']) / 10 / 1e3)
R['eng_stock_added_1931_51_k_per_yr'] = round((st.loc[1951, 'all'] - st.loc[1931, 'all']) / 20 / 1e3)
R['eng_stock_added_1911_21_k_per_yr'] = round((st.loc[1921, 'all'] - st.loc[1911, 'all']) / 10 / 1e3)

# ---------- Figure 2: completions by tenure, UK 1949-2018 and England 1946-2025
fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 7.2), sharex=True)
u = uk_c / 1e3
a1.stackplot(u.index, u.local_authority, u.housing_association, u.private, colors=[C2, C3, C1], alpha=.85,
             labels=['Local authorities', 'Housing associations', 'Private enterprise'])
a1.set_ylabel('Thousands a year'); a1.legend(loc='upper right', fontsize=8.5)
a1.set_title('Permanent dwellings completed, United Kingdom, 1949–2018', fontsize=10.5, loc='left')
e = eng_c / 1e3
a2.stackplot(e.index, e.compl_la, e.compl_ha, e.compl_private, colors=[C2, C3, C1], alpha=.85)
a2.plot(comp.y, comp.net_additions / 1e3, 'k.-', lw=1, ms=4, label='Net additions to the stock (all sources)')
a2.legend(loc='upper right', fontsize=8.5); a2.set_ylabel('Thousands a year')
a2.set_title('Permanent dwellings completed, England, 1946–2025', fontsize=10.5, loc='left')
for x, t in [(1968, '1968 peak'), (1980, 'Right to Buy'), (2008, 'Financial crisis')]:
    a2.axvline(x, color=GR, lw=.6, ls=':'); a2.text(x + .4, 330, t, fontsize=7.5, color=GR)
a2.set_xlim(1946, 2026)
fig.tight_layout(); fig.savefig(OUTD + 'fig_completions.png'); plt.close()
R['uk_peak_year'] = int(uk_c['all'].idxmax()); R['uk_peak_k'] = round(uk_c['all'].max() / 1e3)
R['uk_la_peak_year'] = int(uk_c.local_authority.idxmax()); R['uk_la_peak_k'] = round(uk_c.local_authority.max() / 1e3)
R['uk_private_peak_year'] = int(uk_c.private.idxmax()); R['uk_private_peak_k'] = round(uk_c.private.max() / 1e3)
R['uk_la_share_1949_79_pct'] = round(100 * uk_c.loc[1949:1979, 'local_authority'].sum() / uk_c.loc[1949:1979, 'all'].sum())
R['uk_avg_1950s_k'] = round(uk_c.loc[1950:1959, 'all'].mean() / 1e3); R['uk_avg_1960s_k'] = round(uk_c.loc[1960:1969, 'all'].mean() / 1e3)
R['uk_avg_1970s_k'] = round(uk_c.loc[1970:1979, 'all'].mean() / 1e3); R['uk_avg_1980s_k'] = round(uk_c.loc[1980:1989, 'all'].mean() / 1e3)
R['uk_avg_1990s_k'] = round(uk_c.loc[1990:1999, 'all'].mean() / 1e3); R['uk_avg_2000s_k'] = round(uk_c.loc[2000:2009, 'all'].mean() / 1e3)
R['uk_avg_2010_18_k'] = round(uk_c.loc[2010:2018, 'all'].mean() / 1e3)
R['uk_low_year'] = int(uk_c.loc[1950:, 'all'].idxmin()); R['uk_low_k'] = round(uk_c.loc[1950:, 'all'].min() / 1e3)
R['eng_compl_2025_k'] = round(eng_c.loc[2025, 'compl_all'] / 1e3); R['eng_compl_1968_k'] = round(eng_c.loc[1968, 'compl_all'] / 1e3)
R['eng_starts_2024_k'] = round(eng_c.loc[2024, 'starts_all'] / 1e3)
R['eng_net_add_2025_26_k'] = round(comp.net_additions.iloc[-1] / 1e3); R['eng_net_add_peak_k'] = round(comp.net_additions.max() / 1e3)
R['eng_net_add_peak_year'] = comp.year[comp.net_additions.idxmax()]

# ---------- Figure 3: how old the stock is (England and Wales, 31 March 2026) and how much of each era survives
per = [('pre1900', 'Before 1900', None, None), ('1900_1918', '1900–18', 1900, 1918), ('1919_1929', '1919–29', 1919, 1929),
       ('1930_1939', '1930–39', 1930, 1939), ('1945_1954', '1945–54', 1945, 1954), ('1955_1964', '1955–64', 1955, 1964),
       ('1965_1972', '1965–72', 1965, 1972), ('1973_1982', '1973–82', 1973, 1982), ('1983_1992', '1983–92', 1983, 1992),
       ('1993_1999', '1993–99', 1993, 1999), ('2000_2008', '2000–08', 2000, 2008)]
ew = vin.loc['England and Wales']
yrs = [str(y) for y in range(2009, 2026)]
ewc = (eng_c['compl_all'].add(w_c['all'], fill_value=np.nan)).dropna()       # England and Wales completions 1946-2018
rows = []
for k, lab, a, b in per:
    n = ew[k]; peryr = n / (b - a + 1) if a else np.nan
    built = ewc.loc[max(a, 1946):b].sum() if a and a >= 1945 and b <= 2018 else np.nan
    if a == 1945: built = built * 10 / 9                       # completions series starts in 1946
    rows.append(dict(key=k, label=lab, n=n, per_year=peryr, built=built, survive=n / built if built == built else np.nan))
rows.append(dict(key='2009_2025', label='2009–25', n=ew[yrs].sum(), per_year=ew[yrs].sum() / 17, built=np.nan, survive=np.nan))
v = pd.DataFrame(rows)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.4), gridspec_kw=dict(width_ratios=[1.35, 1]))
x = np.arange(len(v)); a1.bar(x, v.n / 1e6, color=C1)
a1.set_xticks(x); a1.set_xticklabels(v.label, rotation=60, ha='right', fontsize=8)
a1.set_ylabel('Million dwellings'); a1.set_title('Dwellings standing in 2026, by when built\nEngland and Wales', fontsize=10.5, loc='left')
for i, r in v.iterrows():
    if r.per_year == r.per_year: a1.text(i, r.n / 1e6 + .05, f'{r.per_year/1e3:.0f}k/yr', ha='center', fontsize=6.5, color=GR)
a1.text(3.5, 4.0, 'No band for\n1940–44', fontsize=7.5, color=GR, ha='center')
q = v.dropna(subset=['survive'])
a2.bar(np.arange(len(q)), 100 * q.survive, color=[C3 if s_ < 1 else C2 for s_ in q.survive])
a2.axhline(100, color='k', lw=.7); a2.set_xticks(np.arange(len(q))); a2.set_xticklabels(q.label, rotation=60, ha='right', fontsize=8)
a2.set_ylabel('% of completions'); a2.set_title('Dwellings standing in 2026 as a share\nof the homes completed in each period', fontsize=10.5, loc='left')
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
a2.legend(handles=[Patch(color=C3, label='Fewer standing than completed\n(demolitions and losses)'),
                   Patch(color=C2, label='More standing than completed\n(conversions, undercounted completions)'),
                   Line2D([], [], color='k', lw=.7, label='100%: every home completed still standing')],
          fontsize=7, loc='upper left', framealpha=.9)
a2.set_ylim(0, max(100 * q.survive.max() * 1.45, 150))
fig.tight_layout(); fig.savefig(OUTD + 'fig_vintages.png'); plt.close()
tot = ew['all']
R['ew_stock_2026_m'] = round(tot / 1e6, 2)
R['ew_pre1919_pct'] = round(100 * (ew.pre1900 + ew['1900_1918']) / tot, 1)
R['ew_pre1945_pct'] = round(100 * (ew.pre1900 + ew['1900_1918'] + ew['1919_1929'] + ew['1930_1939']) / tot, 1)
R['ew_pre1900_m'] = round(ew.pre1900 / 1e6, 2)
R['ew_post2000_pct'] = round(100 * (ew['2000_2008'] + ew[yrs].sum() + ew['2026']) / tot, 1)
R['ew_1930s_per_year_k'] = round(ew['1930_1939'] / 10 / 1e3); R['ew_1965_72_per_year_k'] = round(ew['1965_1972'] / 8 / 1e3)
R['ew_2009_25_per_year_k'] = round(ew[yrs].sum() / 17 / 1e3)
for _, r in q.iterrows(): R[f'survive_{r.key}_pct'] = round(100 * r.survive)
for reg in ['London', 'North West', 'North East', 'Wales', 'South East', 'East of England', 'England']:
    r = vin.loc[reg]
    R[f'pre1919_pct_{reg}'] = round(100 * (r.pre1900 + r['1900_1918']) / r['all'], 1)
    R[f'post2000_pct_{reg}'] = round(100 * (r['2000_2008'] + r[yrs].sum() + r['2026']) / r['all'], 1)

# ---------- Figure 4: the flows that change the stock, England, and the implied replacement period
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw=dict(width_ratios=[1.5, 1]))
xx = np.arange(len(comp)); b = np.zeros(len(comp))
for col, lab, c in [('new_build', 'New build', C1), ('net_change_of_use', 'Change of use', C3), ('net_conversions', 'Conversions', GO),
                    ('net_other', 'Other', GR), ('census_adjustment', 'Census adjustment', '#cccccc')]:
    a1.bar(xx, comp[col] / 1e3, bottom=b, color=c, label=lab); b += comp[col] / 1e3
a1.bar(xx, -comp.demolitions / 1e3, color=RD, label='Demolitions')
a1.plot(xx, comp.net_additions / 1e3, 'k.-', lw=1, label='Net additions')
a1.set_xticks(xx[::2]); a1.set_xticklabels(comp.year[::2], rotation=60, ha='right', fontsize=7.5)
a1.axhline(0, color='k', lw=.6); a1.set_ylabel('Thousands a year'); a1.set_ylim(-35, 330); a1.legend(fontsize=7.5, ncol=3, loc='upper left')
a1.set_title('Components of net housing supply, England', fontsize=10.5, loc='left')
stock_at = st['all'].reindex(comp.y).values
rep = stock_at / comp.demolitions.values
a2.semilogy(comp.y, rep, 'o-', color=RD, ms=3)
a2.set_ylabel('Years (log scale)'); a2.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter()); a2.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); a2.set_yticks([1000, 2000, 3000, 5000]); a2.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True)); a2.set_xlabel('Year to March'); a2.set_title('Stock ÷ demolitions: years to\nreplace every home at that rate', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_flows.png'); plt.close()
R['demol_2006_07'] = int(comp.demolitions.iloc[0]); R['demol_2025_26'] = int(comp.demolitions.iloc[-1])
R['replace_years_2006_07'] = round(rep[0], -1); R['replace_years_2024_25'] = round(rep[-2], -2)
R['new_build_share_2025_26_pct'] = round(100 * comp.new_build.iloc[-1] / comp.net_additions.iloc[-1])
R['office_to_resi_pd_total_k'] = round(comp.pd_office_to_residential.sum() / 1e3)
R['office_to_resi_pd_peak'] = int(comp.pd_office_to_residential.max())
R['change_of_use_total_2006_26_k'] = round(comp.net_change_of_use.sum() / 1e3)
R['demol_total_2006_26_k'] = round(comp.demolitions.sum() / 1e3)
R['newbuild_total_2006_26_k'] = round(comp.new_build.sum() / 1e3)

# ---------- Figure 5: the four nations
comp_n = pd.DataFrame({'England': eng_c.compl_all, 'Wales': w_c['all'], 'Scotland': s_c['all'], 'Northern Ireland': n_c['all']}).loc[1949:2018]
popn = pop[['england', 'wales', 'scotland', 'ni']].rename(columns={'england': 'England', 'wales': 'Wales', 'scotland': 'Scotland', 'ni': 'Northern Ireland'})
rate = 1000 * comp_n / popn.reindex(comp_n.index)
sc = pd.read_csv(D + 'scotland_stock_by_tenure.csv').set_index('year')['all']; ni = pd.read_csv(D + 'ni_housing_stock.csv').set_index('year')['all']
dens = pd.DataFrame({'England': 1000 * st['all'] / pop['england'].reindex(st.index), 'Scotland': 1000 * sc / pop['scotland'].reindex(sc.index),
                     'Northern Ireland': 1000 * ni / pop['ni'].reindex(ni.index)})
WALES_2025 = 1487200       # Welsh Government, dwelling stock estimates, 31 March 2025
w_d = 1000 * WALES_2025 / pop.loc[2025, 'wales']
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
cols = {'England': C1, 'Wales': RD, 'Scotland': C3, 'Northern Ireland': GO}
for k in cols: a1.plot(rate.index, rate[k].rolling(3, center=True).mean(), color=cols[k], lw=1.6, label=k)
a1.set_ylabel('Completions per 1,000 people (3-yr average)'); a1.legend(fontsize=8.5)
a1.set_title('House building per head, 1949–2018', fontsize=10.5, loc='left')
for k in ['England', 'Scotland', 'Northern Ireland']:
    dd = dens[k].dropna(); dd = dd[dd.index >= 1951]; a2.plot(dd.index, dd, 'o-', ms=2.5, color=cols[k], lw=1.4, label=k)
a2.plot([2025], [w_d], 's', color=cols['Wales'], ms=6, label='Wales (2025)')
a2.set_ylabel('Dwellings per 1,000 people'); a2.legend(fontsize=8.5, loc='lower right')
a2.set_title('Dwellings per 1,000 people', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_nations.png'); plt.close()
for k in cols:
    R[f'rate_{k}_1949_79'] = round(rate.loc[1949:1979, k].mean(), 1); R[f'rate_{k}_2000_18'] = round(rate.loc[2000:2018, k].mean(), 1)
R['dens_england_1951'] = round(dens.loc[1951, 'England']); R['dens_england_2025'] = round(dens.loc[2025, 'England'])
R['dens_scotland_2025'] = round(dens.loc[2025, 'Scotland']); R['dens_ni_2025'] = round(dens.loc[2025, 'Northern Ireland'])
R['dens_wales_2025'] = round(w_d)
uk_d = st.loc[2025, 'all'] + WALES_2025 + sc.loc[2025] + ni.loc[2025]
R['uk_dwellings_2025_m'] = round(uk_d / 1e6, 1); R['uk_dens_2025'] = round(1000 * uk_d / pop.loc[2025, 'uk'])
R['uk_pop_2025_m'] = round(pop.loc[2025, 'uk'] / 1e6, 1)
R['ni_stock_growth_2008_26_pct'] = round(100 * (ni.loc[2026] / ni.loc[2008] - 1), 1)
R['eng_stock_growth_2008_25_pct'] = round(100 * (st.loc[2025, 'all'] / st.loc[2008, 'all'] - 1), 1)
R['sco_stock_growth_2008_25_pct'] = round(100 * (sc.loc[2025] / sc.loc[2008] - 1), 1)
R['pop_growth_eng_2008_25_pct'] = round(100 * (pop.loc[2025, 'england'] / pop.loc[2008, 'england'] - 1), 1)
R['pop_growth_sco_2008_25_pct'] = round(100 * (pop.loc[2025, 'scotland'] / pop.loc[2008, 'scotland'] - 1), 1)
R['pop_growth_ni_2008_25_pct'] = round(100 * (pop.loc[2025, 'ni'] / pop.loc[2008, 'ni'] - 1), 1)
save('part1_results.json', R)
