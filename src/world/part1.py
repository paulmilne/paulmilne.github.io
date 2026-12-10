"""World, Part 1: the UK's flows in and out - energy, capital, people, trade and communications.
Writes figures to world/uk-flows/ and every quoted number to part1_results.json."""
from style import *
from common import *
import matplotlib.ticker as mt
OUTD = OUT + 'uk-flows/'; os.makedirs(OUTD, exist_ok=True)
R = {}
gdp = ons_series('ons_ybha.csv'); X = ons_series('ons_ikbh.csv'); M = ons_series('ons_ikbi.csv')
LAST = 2025

# ======================= TRADE =======================
R['exports_pct_gdp'] = {str(y): round(100 * X[y] / gdp[y], 1) for y in [1955, 1970, 1985, 2000, 2008, 2016, 2019, 2022, LAST]}
R['imports_pct_gdp'] = {str(y): round(100 * M[y] / gdp[y], 1) for y in [1955, 1970, 1985, 2000, 2008, 2016, 2019, 2022, LAST]}
R['trade_pct_gdp_peak'] = {'year': int(((X + M) / gdp).loc[1948:].idxmax()), 'pct': round(100 * ((X + M) / gdp).loc[1948:].max(), 1)}
c1 = pd.read_excel(D + 'pinkbook2026_ch1.xlsx', sheet_name='1.1', header=None)
c1 = c1.iloc[6:].copy(); c1 = c1[c1[0].astype(str).str.fullmatch(r'\d{4}')]; c1.index = c1[0].astype(int)
bal = pd.DataFrame({'goods': pd.to_numeric(c1[1]), 'services': pd.to_numeric(c1[2])})
hdr = pd.read_excel(D + 'pinkbook2026_ch1.xlsx', sheet_name='1.1', header=None).iloc[4].astype(str).tolist()
pi_col = [j for j, h in enumerate(hdr) if 'Primary income' in h and 'Total' in h]
pi_col = pi_col[0] if pi_col else [j for j, h in enumerate(hdr) if 'rimary income' in h][-1]
bal['primary_income'] = pd.to_numeric(c1[pi_col]); R['primary_income_col'] = hdr[pi_col].replace('\n', ' ')
balpct = bal.div(gdp, axis=0).dropna() * 100
for k in ['goods', 'services', 'primary_income']:
    R[f'{k}_balance_pct_gdp'] = {str(y): round(balpct.loc[y, k], 1) for y in [1970, 1985, 1997, 2007, 2019, LAST]}
R['services_surplus_every_year_since'] = int(max(y for y in balpct.index if balpct.loc[y, 'services'] <= 0) + 1)
R['services_balance_min_1950_70'] = round(balpct.loc[1950:1970, 'services'].min(), 2)
R['goods_deficit_every_year_since'] = int(max(y for y in balpct.index if balpct.loc[y, 'goods'] > 0) + 1)
# by partner (Pink Book 9.3 goods and services, 9.4 goods, 9.5 services)
def by_country(sheet, which):
    t = pinkbook('pinkbook2026_ch9.xlsx', sheet); t = t[t.section.str.contains(which)]
    t['iso'] = t.country.map(iso); return t
tx, tm = by_country('9.3', 'Exports'), by_country('9.3', 'Imports')
gx, gm = by_country('9.4', 'Exports'), by_country('9.4', 'Imports')
sx, sm = by_country('9.5', 'Exports'), by_country('9.5', 'Imports')
def total(t, label): return t[t.country == label].set_index('year').value
for nm, t in [('exports', tx), ('imports', tm), ('goods_exports', gx), ('goods_imports', gm), ('services_exports', sx), ('services_imports', sm)]:
    eu = total(t, 'Total EU') / total(t, 'World total') * 100
    R[f'eu_share_{nm}'] = {str(y): round(eu[y], 1) for y in [1999, 2007, 2015, 2019, 2021, LAST]}
    us = t[t.iso == 'USA'].set_index('year').value / total(t, 'World total') * 100
    R[f'us_share_{nm}'] = {str(y): round(us[y], 1) for y in [1999, 2015, LAST]}
top = lambda t, n=10: t[(t.year == LAST) & t.iso.notna()].groupby('iso').value.sum().sort_values(ascending=False).head(n)
R['top_export_partners'] = {k: round(v / 1e3, 1) for k, v in top(tx).items()}
R['top_import_partners'] = {k: round(v / 1e3, 1) for k, v in top(tm).items()}
R['world_exports_bn'] = round(total(tx, 'World total')[LAST] / 1e3, 1); R['world_imports_bn'] = round(total(tm, 'World total')[LAST] / 1e3, 1)
# Brexit test: EU share of UK trade, linear trend 1999-2015 extrapolated to 2025
for nm, t in [('goods_exports', gx), ('goods_imports', gm), ('services_exports', sx), ('services_imports', sm)]:
    eu = (total(t, 'Total EU') / total(t, 'World total') * 100).loc[1999:LAST]
    b = np.polyfit(eu.loc[1999:2015].index, eu.loc[1999:2015].values, 1)
    R[f'eu_share_{nm}_trend_2025'] = round(np.polyval(b, LAST), 1); R[f'eu_share_{nm}_gap_2025'] = round(eu[LAST] - np.polyval(b, LAST), 1)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
yy = range(1948, LAST + 1)
a1.plot(list(yy), [100 * X[y] / gdp[y] for y in yy], color=C1, lw=2, label='Exports of goods and services')
a1.plot(list(yy), [100 * M[y] / gdp[y] for y in yy], color=C2, lw=2, label='Imports of goods and services')
a1.set_ylabel('% of GDP'); a1.legend(fontsize=8.5, loc='upper left'); a1.set_title('How open the UK is to trade', fontsize=10.5, loc='left')
q = balpct.loc[1955:]
a2.plot(q.index, q.goods, color=C2, lw=2, label='Goods'); a2.plot(q.index, q.services, color=C1, lw=2, label='Services')
a2.plot(q.index, q.primary_income, color=GR, lw=1.5, ls='--', label='Primary income (investment income and wages)')
a2.axhline(0, color='k', lw=.6); a2.set_ylabel('Balance, % of GDP'); a2.legend(fontsize=8.5, loc='lower left')
a2.set_title('Goods deficit, services surplus', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_trade_long.png'); plt.close()

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.4))
names = {'USA': 'United States', 'DEU': 'Germany', 'NLD': 'Netherlands', 'IRL': 'Ireland', 'FRA': 'France', 'CHN': 'China', 'CHE': 'Switzerland',
         'BEL': 'Belgium', 'ESP': 'Spain', 'ITA': 'Italy', 'NOR': 'Norway', 'JPN': 'Japan', 'IND': 'India', 'HKG': 'Hong Kong', 'SGP': 'Singapore',
         'CAN': 'Canada', 'AUS': 'Australia', 'SWE': 'Sweden', 'POL': 'Poland', 'LUX': 'Luxembourg', 'QAT': 'Qatar', 'TUR': 'Turkey', 'KOR': 'South Korea',
         'SAU': 'Saudi Arabia', 'ARE': 'UAE', 'DNK': 'Denmark', 'BRA': 'Brazil', 'ZAF': 'South Africa', 'PAK': 'Pakistan', 'ROU': 'Romania', 'NGA': 'Nigeria',
         'BGD': 'Bangladesh', 'PRT': 'Portugal', 'GRC': 'Greece', 'NZL': 'New Zealand', 'PHL': 'Philippines', 'LTU': 'Lithuania', 'DZA': 'Algeria', 'BGR': 'Bulgaria'}
R['names'] = names
pt = pd.DataFrame({'Exports': top(tx, 40), 'Imports': tm[(tm.year == LAST) & tm.iso.notna()].groupby('iso').value.sum()}).fillna(0)
pt = pt.loc[(pt.Exports + pt.Imports).sort_values(ascending=False).index[:12]][::-1] / 1e3
yv = np.arange(len(pt))
a1.barh(yv + .2, pt.Exports, height=.4, color=C1, label='Exports from the UK'); a1.barh(yv - .2, pt.Imports, height=.4, color=C2, label='Imports to the UK')
a1.set_yticks(yv); a1.set_yticklabels([names.get(i, i) for i in pt.index], fontsize=8.5); a1.set_xlabel('£ billion, 2025')
a1.legend(fontsize=8); a1.set_title('Largest trading partners, goods and services', fontsize=10, loc='left')
for nm, t, c, ls in [('Goods exports', gx, C1, '-'), ('Goods imports', gm, C2, '-'), ('Services exports', sx, C1, '--'), ('Services imports', sm, C2, '--')]:
    eu = (total(t, 'Total EU') / total(t, 'World total') * 100).loc[1999:LAST]; a2.plot(eu.index, eu, color=c, ls=ls, lw=1.8, label=nm)
a2.axvline(2016, color=GR, lw=.7, ls=':'); a2.axvline(2021, color=GR, lw=.7, ls=':')
a2.text(2016.2, 62, 'Referendum', fontsize=7.5, color=GR); a2.text(2021.2, 62, 'Trade and\nCooperation\nAgreement', fontsize=7.5, color=GR)
a2.set_ylabel('EU share of UK trade, %'); a2.legend(fontsize=8, loc='lower left'); a2.set_title('Share of UK trade with the EU', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_trade_partners.png'); plt.close()
save('part1_results.json', R); print(json.dumps(R, indent=0)[:3000])

# ======================= ENERGY =======================
def g1(sheet):
    g = pd.read_excel(D + 'dukes/DUKES_G.1.xlsx', sheet_name=sheet, header=None)
    yrs = [int(str(v)[:4]) for v in g.iloc[5, 1:].tolist()]
    t = g.iloc[6:, :].set_index(0); t.columns = yrs; return t.apply(pd.to_numeric, errors='coerce')
gi, ge, gn = g1('G.1 Imports'), g1('G.1 Exports'), g1('G.1 Net Trade')
net = gn.loc['Net Trade']
R['energy_net_importer_since'] = int(min(y for y in net.index if all(net.loc[y:] > 0)))
R['energy_imports_mtoe'] = {str(y): round(gi.loc['Total Imports', y], 1) for y in [2000, 2010, 2019, 2022, LAST]}
R['energy_exports_mtoe'] = {str(y): round(-ge.loc['Total Exports', y], 1) for y in [2000, 2010, 2019, 2022, LAST]}
R['energy_net_mtoe'] = {str(y): round(net[y], 1) for y in [2000, 2004, 2010, 2019, 2022, LAST]}
R['energy_net_by_fuel_2025'] = {k: round(gn.loc[k, LAST], 1) for k in ['Coal', 'Primary oil', 'Petroleum products', 'Natural gas', 'Electricity', 'Renewables']}
# gas by route and country
g45 = pd.read_excel(D + 'dukes/DUKES_4.5.xlsx', sheet_name='4.5a', header=None)
yrs = {j: int(str(v)[:4]) for j, v in enumerate(g45.iloc[5].tolist()) if j >= 3 and str(v)[:4].isdigit()}
gas = []
for _, r in g45.iloc[6:].iterrows():
    for j, y in yrs.items(): gas.append((r[0], r[1], re.sub(r'\s*\[note.*?\]', '', str(r[2])), y, pd.to_numeric(r[j], errors='coerce')))
gas = pd.DataFrame(gas, columns=['dir', 'route', 'country', 'year', 'gwh'])
gimp = gas[(gas.dir == 'Import') & ~gas.country.str.startswith('Total')]
gexp = gas[(gas.dir == 'Export') & ~gas.country.str.startswith('Total')]
tot_imp = gas[(gas.dir == 'Import') & (gas.country == 'Total imports')].set_index('year').gwh
tot_exp = gas[(gas.dir == 'Export') & (gas.country == 'Total exports')].set_index('year').gwh
gi25 = gimp[gimp.year == LAST].groupby('country').gwh.sum().sort_values(ascending=False)
R['gas_imports_twh'] = {str(y): round(tot_imp[y] / 1e3, 0) for y in [2010, 2019, 2021, 2022, LAST]}
R['gas_exports_twh'] = {str(y): round(tot_exp[y] / 1e3, 0) for y in [2010, 2019, 2021, 2022, LAST]}
R['gas_import_shares_2025'] = {k: round(100 * v / tot_imp[LAST], 1) for k, v in gi25.head(6).items()}
R['gas_lng_share'] = {str(y): round(100 * gimp[(gimp.year == y) & (gimp.route == 'LNG')].gwh.sum() / tot_imp[y], 1) for y in [2010, 2019, 2022, LAST]}
R['gas_norway_pipeline_share_2025'] = round(100 * gimp[(gimp.year == LAST) & (gimp.route == 'Pipeline') & (gimp.country == 'Norway')].gwh.sum() / tot_imp[LAST], 1)
ge25 = gexp[gexp.year == LAST].groupby('country').gwh.sum()
R['gas_exports_2025_twh'] = {k: round(v / 1e3, 1) for k, v in ge25.sort_values(ascending=False).items() if v > 0}
R['gas_reexport_ratio'] = {str(y): round(100 * tot_exp[y] / tot_imp[y], 1) for y in [2010, 2019, 2022, LAST]}
R['gas_hhi_2025'] = round(hhi(gi25.values), 2)
# oil by country
def oil(fname, y):
    d = pd.read_excel(D + 'dukes/' + fname, sheet_name=str(y), header=None)
    h = d.iloc[3].tolist(); d = d.iloc[4:]; d.columns = h
    d = d[~d.Country.astype(str).str.startswith('Total')]
    return d.set_index('Country')[['Crude oil', 'Total primary oils', 'Total petroleum products', 'Total oil']].apply(pd.to_numeric, errors='coerce')
oi, oe = oil('DUKES_3.7.xlsx', LAST), oil('DUKES_3.8.xlsx', LAST)
oi21 = oil('DUKES_3.7.xlsx', 2021)
R['oil_import_top_2025_kt'] = {k: round(v) for k, v in oi['Total oil'].sort_values(ascending=False).head(8).items()}
R['oil_import_total_2025_mt'] = round(oi['Total oil'].sum() / 1e3, 1)
R['crude_import_top_2025_share'] = {k: round(100 * v / oi['Crude oil'].sum(), 1) for k, v in oi['Crude oil'].sort_values(ascending=False).head(5).items()}
R['oil_export_top_2025_kt'] = {k: round(v) for k, v in oe['Total oil'].sort_values(ascending=False).head(8).items()}
R['oil_export_total_2025_mt'] = round(oe['Total oil'].sum() / 1e3, 1)
R['russia_oil_import_share_2021'] = round(100 * oi21.loc[[i for i in oi21.index if 'Russia' in str(i)], 'Total oil'].sum() / oi21['Total oil'].sum(), 1)
R['russia_oil_import_2025_kt'] = round(oi.loc[[i for i in oi.index if 'Russia' in str(i)], 'Total oil'].sum(), 1)
R['oil_import_hhi_2025'] = round(hhi(oi['Total oil'].fillna(0).values), 3)
# electricity interconnectors
ic = pd.read_excel(D + 'dukes/DUKES_5.13.xlsx', sheet_name='5.13', header=None)
h = [str(x) for x in ic.iloc[5].tolist()]; ic = ic.iloc[6:]; ic.columns = h; ic = ic.set_index('Year').apply(pd.to_numeric, errors='coerce'); ic.index = ic.index.astype(int)
pairs = {'France': 'France and UK', 'Norway': 'Norway and UK', 'Netherlands': 'Netherlands and UK', 'Belgium': 'Belgium and UK', 'Denmark': 'Denmark and UK',
         'Ireland (Wales)': 'Ireland and Wales', 'Ireland (NI)': 'Ireland and Northern Ireland'}
icn = {}
for k, p in pairs.items():
    a, b = p.split(' and ')
    imp = [c for c in h if c.startswith('Imports (') and a in c and b in c][0]; exp = [c for c in h if c.startswith('Exports (') and a in c and b in c][0]
    icn[k] = (ic.loc[LAST, imp] / 1e3, ic.loc[LAST, exp] / 1e3)
R['elec_interconnector_2025_twh'] = {k: [round(v[0], 1), round(v[1], 1)] for k, v in icn.items()}
R['elec_net_imports_twh'] = {str(y): round(ic.loc[y, 'Net imports (to UK)'] / 1e3, 1) for y in [2010, 2019, 2022, LAST]}
R['elec_imports_twh'] = {str(y): round(ic.loc[y, 'Total Imports (to UK)'] / 1e3, 1) for y in [2010, 2019, 2022, LAST]}

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
yy = gi.columns
a1.plot(yy, gi.loc['Total Imports'], color=C2, lw=2, label='Imports'); a1.plot(yy, -ge.loc['Total Exports'], color=C1, lw=2, label='Exports')
a1.fill_between(yy, gi.loc['Total Imports'], -ge.loc['Total Exports'], where=gi.loc['Total Imports'] > -ge.loc['Total Exports'], color=C2, alpha=.15, label='Net imports')
a1.fill_between(yy, gi.loc['Total Imports'], -ge.loc['Total Exports'], where=gi.loc['Total Imports'] <= -ge.loc['Total Exports'], color=C1, alpha=.15, label='Net exports')
a1.set_ylabel('Million tonnes of oil equivalent'); a1.legend(fontsize=8); a1.set_title('Energy in and out of the UK', fontsize=10.5, loc='left')
# 2025 partner flows, TWh: gas by country, electricity by link, oil converted at 11.63 MWh per toe x 1.0 (crude ~1.02 toe/t)
TWH_PER_MT_OIL = 11.63 * 1.02
fl = {}
for k, v in gi25.items(): fl.setdefault(k, [0, 0, 0])[0] += v / 1e3
for k, v in oi['Total oil'].items():
    if v > 0: fl.setdefault(str(k), [0, 0, 0])[1] += v / 1e3 * TWH_PER_MT_OIL
for k, (i_, e_) in icn.items():
    kk = 'Ireland' if k.startswith('Ireland') else k; fl.setdefault(kk, [0, 0, 0])[2] += i_
fl = pd.DataFrame(fl, index=['Gas', 'Oil', 'Electricity']).T
fl.index = [{'USA': 'United States', 'Not elsewhere specified': 'Not specified', 'Republic of Ireland': 'Ireland'}.get(i, i) for i in fl.index]
fl = fl.groupby(level=0).sum(); fl = fl.loc[fl.sum(1).sort_values(ascending=False).index[:10]][::-1]
R['energy_import_partners_twh_2025'] = {k: round(v, 0) for k, v in fl.sum(1)[::-1].items()}
R['energy_import_total_twh_2025'] = round(gi.loc['Total Imports', LAST] * 11.63, 0)
left = np.zeros(len(fl))
for c, col in zip(fl.columns, [C2, GR, C1]):
    a2.barh(range(len(fl)), fl[c], left=left, color=col, label=c); left += fl[c].values
a2.set_yticks(range(len(fl))); a2.set_yticklabels(fl.index, fontsize=8.5); a2.set_xlabel('TWh, 2025 (oil converted at 11.9 TWh per million tonnes)')
a2.legend(fontsize=8, loc='lower right'); a2.set_title('Where imported energy comes from', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_energy.png'); plt.close()
save('part1_results.json', R)
print({k: v for k, v in R.items() if k.startswith(('energy', 'gas', 'oil', 'crude', 'russia', 'elec'))})

# ======================= CAPITAL =======================
c8 = pd.read_excel(D + 'pinkbook2026_ch8.xlsx', sheet_name='8.1', header=None)
def c8tab(start):
    h = [str(x).replace('\n', ' ') for x in c8.iloc[start].tolist()]; rows = []
    for _, r in c8.iloc[start + 2:].iterrows():
        if not str(r[0]).replace('.0', '').isdigit(): break
        rows.append(r.tolist())
    t = pd.DataFrame(rows, columns=h).set_index('Time period'); t.index = t.index.astype(int); return t.apply(pd.to_numeric, errors='coerce')
A, L = c8tab(5), c8tab(38)
A_tot, L_tot = A['Total'], L['Total']
R['ext_assets_pct_gdp'] = {str(y): round(100 * A_tot[y] * 1e3 / gdp[y], 0) for y in [1997, 2007, 2008, 2019, LAST]}
R['ext_liabs_pct_gdp'] = {str(y): round(100 * L_tot[y] * 1e3 / gdp[y], 0) for y in [1997, 2007, 2008, 2019, LAST]}
R['ext_assets_bn_2025'] = round(A_tot[LAST], 0); R['ext_liabs_bn_2025'] = round(L_tot[LAST], 0); R['niip_bn_2025'] = round(A_tot[LAST] - L_tot[LAST], 0)
R['niip_pct_gdp'] = {str(y): round(100 * (A_tot[y] - L_tot[y]) * 1e3 / gdp[y], 1) for y in [1997, 2007, 2015, 2019, LAST]}
comp = {}
for nm, t in [('assets', A), ('liabilities', L)]:
    cols = {'Direct investment': [c for c in t.columns if c.startswith('Total direct')][0],
            'Portfolio': [c for c in t.columns if c.startswith('Total portfolio')][0],
            'Derivatives': [c for c in t.columns if c.startswith('Financial derivatives')][0],
            'Other (loans and deposits)': [c for c in t.columns if c.startswith('Other investment')][0]}
    if nm == 'assets': cols['Reserves'] = 'Reserve assets'
    comp[nm] = {k: round(t.loc[LAST, c], 0) for k, c in cols.items()}
R['ext_composition_2025_bn'] = comp
R['gdp_2025_bn'] = round(gdp[LAST] / 1e3, 0)
# income on the stocks (Pink Book 9.6, primary income incl. compensation of employees)
pi = pinkbook('pinkbook2026_ch9.xlsx', '9.6'); pi['iso'] = pi.country.map(iso)
pic = pi[pi.section.str.contains('Exports') & (pi.country == 'World total')].set_index('year').value
pid = pi[pi.section.str.contains('Imports') & (pi.country == 'World total')].set_index('year').value
R['primary_income_credits_bn_2025'] = round(pic[LAST] / 1e3, 0); R['primary_income_debits_bn_2025'] = round(pid[LAST] / 1e3, 0)
R['yield_on_assets_pct'] = {str(y): round(100 * pic[y] / 1e3 / A_tot[y - 1], 2) for y in [2007, 2015, 2019, 2023, LAST]}
R['yield_on_liabs_pct'] = {str(y): round(100 * pid[y] / 1e3 / L_tot[y - 1], 2) for y in [2007, 2015, 2019, 2023, LAST]}
# by country (Pink Book 10.2 assets, 10.3 liabilities)
pa, pl = pinkbook('pinkbook2026_ch10.xlsx', '10.2'), pinkbook('pinkbook2026_ch10.xlsx', '10.3')
for t in (pa, pl): t['iso'] = t.country.map(iso)
eu_a = pa[pa.country == 'Total EU'].set_index('year').value / pa[pa.country == 'World total'].set_index('year').value * 100
eu_l = pl[pl.country == 'Total EU'].set_index('year').value / pl[pl.country == 'World total'].set_index('year').value * 100
R['eu_share_ext_assets'] = {str(y): round(eu_a[y], 1) for y in [2015, LAST]}; R['eu_share_ext_liabs'] = {str(y): round(eu_l[y], 1) for y in [2015, LAST]}
ca = pa[(pa.year == LAST) & pa.iso.notna()].groupby('iso').value.sum(); cl = pl[(pl.year == LAST) & pl.iso.notna()].groupby('iso').value.sum()
cap = pd.DataFrame({'assets': ca, 'liabilities': cl}).fillna(0) / 1e3
cap['gross'] = cap.assets + cap.liabilities; cap = cap.sort_values('gross', ascending=False)
R['capital_top_partners_bn'] = {k: [round(r.assets), round(r.liabilities)] for k, r in cap.head(10).iterrows()}
R['capital_us_share_gross'] = round(100 * cap.loc['USA', 'gross'] / (A_tot[LAST] + L_tot[LAST]), 1)
R['capital_hhi_gross'] = round(hhi(cap.gross.values), 3)
# FDI by investor economy (directional), 2024
def fdi(fname):
    d = pd.read_excel(D + fname, sheet_name='3.1', header=None)
    h = [str(x).split('\n')[0] for x in d.iloc[3].tolist()]; d = d.iloc[4:]; d.columns = h
    d = d.set_index(['Continent [note 5]', 'Area', 'Economy']); return d.apply(pd.to_numeric, errors='coerce')
fi, fo = fdi('fdi_inward.xlsx'), fdi('fdi_outward.xlsx')
FY = '2024'
wi, wo = fi.loc[('World', 'Total', 'All'), FY], fo.loc[('World', 'Total', 'All'), FY]
R['fdi_inward_bn_2024'] = round(wi / 1e3, 0); R['fdi_outward_bn_2024'] = round(wo / 1e3, 0)
def share(f, key, w): return round(100 * f.loc[key, FY] / w, 1)
us = ('The Americas', 'Economy', 'United States (including Puerto Rico)')
R['fdi_inward_shares_2024'] = {'United States': share(fi, us, wi), 'EU': share(fi, ('Europe', 'EU', 'All'), wi),
                               'UK offshore islands': share(fi, ('Europe', 'Other European Countries', 'UK Offshore Islands'), wi),
                               'Japan': share(fi, ('Asia', 'Other Asian Countries – Economy', 'Japan'), wi),
                               'China': share(fi, ('Asia', 'Other Asian Countries – Economy', 'China'), wi)}
R['fdi_outward_shares_2024'] = {'United States': share(fo, us, wo), 'EU': share(fo, ('Europe', 'EU', 'All'), wo),
                                'UK offshore islands': share(fo, ('Europe', 'Other European Countries', 'UK Offshore Islands'), wo),
                                'Hong Kong': share(fo, ('Asia', 'Other Asian Countries – Economy', 'Hong Kong'), wo),
                                'China': share(fo, ('Asia', 'Other Asian Countries – Economy', 'China'), wo)}
eu_rows = [k for k in fi.index if k[1] == 'EU' and k[2] != 'All']
fe = pd.DataFrame({'in': fi.loc[eu_rows, FY], 'out': fo.reindex(eu_rows)[FY]}); fe.index = [k[2] for k in fe.index]
R['fdi_inward_top_eu_2024'] = {k: round(v / 1e3) for k, v in fe['in'].sort_values(ascending=False).head(5).items()}
R['fdi_us_inward_bn'] = {y: round(fi.loc[us, y] / 1e3) for y in ['2015', '2019', '2024']}

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.4))
yy = [y for y in A_tot.index if y in gdp.index]
a1.plot(yy, [100 * A_tot[y] * 1e3 / gdp[y] for y in yy], color=C1, lw=2, label='UK assets abroad')
a1.plot(yy, [100 * L_tot[y] * 1e3 / gdp[y] for y in yy], color=C2, lw=2, label='Foreign claims on the UK')
a1.plot(yy, [100 * (A_tot[y] - L_tot[y]) * 1e3 / gdp[y] for y in yy], color=GR, lw=1.5, ls='--', label='Net position')
a1.axhline(0, color='k', lw=.6); a1.set_ylabel('% of GDP'); a1.legend(fontsize=8, loc='center right', bbox_to_anchor=(1, .38))
a1.set_title('The UK balance sheet with the world', fontsize=10.5, loc='left')
cp = cap.head(10)[::-1]; yv = np.arange(len(cp))
a2.barh(yv + .2, cp.assets, height=.4, color=C1, label='UK assets in'); a2.barh(yv - .2, cp.liabilities, height=.4, color=C2, label='Liabilities to')
a2.set_yticks(yv); a2.set_yticklabels([names.get(i, {'JEY': 'Jersey', 'GGY': 'Guernsey', 'CYM': 'Cayman Islands', 'IMN': 'Isle of Man'}.get(i, i)) for i in cp.index], fontsize=8.5)
a2.set_xlabel('£ billion, end-2025'); a2.legend(fontsize=8, loc='lower right'); a2.set_title('Largest capital partners', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_capital.png'); plt.close()
save('part1_results.json', R)
print({k: v for k, v in R.items() if k.startswith(('ext', 'niip', 'primary_income_c', 'primary_income_d', 'yield', 'eu_share_ext', 'capital', 'fdi', 'gdp'))})

# ======================= PEOPLE =======================
lt = pd.read_csv('../population/data/derived/ltim_1.csv')
lt['lab'] = lt.Period.str.extract(r'(YE \w+ \d+)')[0]
def ltv(flow, lab, col='All Nationalities'): return int(lt[(lt.Flow == flow) & (lt.lab == lab)][col].iloc[-1])
LATEST = lt.lab.iloc[-1]; R['ltim_latest_period'] = LATEST
imm_all = lt[lt.Flow == 'Immigration'].drop_duplicates('lab', keep='last').set_index('lab')
emi_all = lt[lt.Flow == 'Emigration'].drop_duplicates('lab', keep='last').set_index('lab')
net_all = lt[lt.Flow == 'Net migration'].drop_duplicates('lab', keep='last').set_index('lab')
R['imm_peak'] = {'period': imm_all['All Nationalities'].idxmax(), 'value': int(imm_all['All Nationalities'].max())}
R['net_peak'] = {'period': net_all['All Nationalities'].idxmax(), 'value': int(net_all['All Nationalities'].max())}
R['ltim_latest'] = {f: {c: int(t.loc[LATEST, c]) for c in ['All Nationalities', 'British', 'EU+', 'Non-EU+']} for f, t in
                    [('immigration', imm_all), ('emigration', emi_all), ('net', net_all)]}
R['british_net_emigration_every_period'] = bool((net_all['British'] < 0).all())
R['eu_net_negative_since'] = next((p for p in net_all.index if (net_all.loc[p:, 'EU+'] < 0).all()), None)
# UN DESA stocks, 2024
un = pd.read_csv(D + 'migrant_stock_destination_origin.csv')
un = un[un.year == 2024]
abroad = un[(un.origin_code == 826) & (un.destination_is_aggregate.astype(str).str.lower() == 'false')].set_index('destination').migrants.drop('Other', errors='ignore').sort_values(ascending=False)
inuk = un[(un.destination_code == 826) & (un.origin_is_aggregate.astype(str).str.lower() == 'false')].set_index('origin').migrants.drop('Other', errors='ignore').sort_values(ascending=False)
inuk_tot = un[(un.destination_code == 826) & (un.origin_code == 900)].migrants.iloc[0]
ab_tot = un[(un.origin_code == 826) & (un.destination_code == 900)].migrants.iloc[0]
R['uk_born_abroad_2024_m'] = round(ab_tot / 1e6, 2); R['foreign_born_in_uk_2024_m'] = round(inuk_tot / 1e6, 2)
R['uk_born_abroad_top'] = {k: round(v / 1e3) for k, v in abroad.head(8).items()}
R['uk_born_abroad_top4_share'] = round(100 * abroad.head(4).sum() / ab_tot, 1)
R['foreign_born_top'] = {k: round(v / 1e3) for k, v in inuk.head(10).items()}
orig = un[(un.destination_code == 900) & (un.origin_is_aggregate.astype(str).str.lower() == 'false')].set_index('origin').migrants.sort_values(ascending=False)
R['uk_rank_as_origin'] = int(list(orig.index).index([o for o in orig.index if o.startswith('United Kingdom')][0]) + 1)
dest = un[(un.origin_code == 900) & (un.destination_is_aggregate.astype(str).str.lower() == 'false')].set_index('destination').migrants.sort_values(ascending=False)
R['uk_rank_as_destination'] = int(list(dest.index).index([o for o in dest.index if o.startswith('United Kingdom')][0]) + 1)
R['foreign_born_hhi'] = round(hhi(inuk.values), 3)
R['foreign_born_other_unallocated_m'] = round((inuk_tot - inuk.sum()) / 1e6, 2)
ukpop = pd.read_csv('../population/data/derived/pop_uk.csv'); 
R['foreign_born_share_pop_2024'] = round(100 * inuk_tot / ukpop.set_index(ukpop.columns[0]).iloc[:, 0].loc[2024], 1)
# remittances, World Bank
rem = {}
for k in ['received', 'paid']:
    d = json.load(open(D + f'wb_remit_{k}_gbr.json'))[1]; rem[k] = {int(x['date']): x['value'] for x in d if x['value']}
R['remit_received_usd_bn'] = {str(y): round(rem['received'][y] / 1e9, 1) for y in [2010, 2019, LAST]}
R['remit_paid_usd_bn'] = {str(y): round(rem['paid'][y] / 1e9, 1) for y in [2010, 2019, LAST]}

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.5))
top_in = inuk.head(12)[::-1] / 1e6; top_out = abroad.head(12)[::-1] / 1e6
short = lambda s: {'United Kingdom of Great Britain and Northern Ireland': 'UK', 'United States of America': 'United States', 'China, Hong Kong SAR': 'Hong Kong'}.get(s, s)
a1.barh(range(12), top_in.values, color=C2); a1.set_yticks(range(12)); a1.set_yticklabels([short(s) for s in top_in.index], fontsize=8.5)
a1.set_xlabel('Million people, 2024'); a1.set_title(f'Born abroad, living in the UK ({inuk_tot/1e6:.1f}m)', fontsize=10, loc='left')
a2.barh(range(12), top_out.values, color=C1); a2.set_yticks(range(12)); a2.set_yticklabels([short(s) for s in top_out.index], fontsize=8.5)
a2.set_xlabel('Million people, 2024'); a2.set_title(f'Born in the UK, living abroad ({ab_tot/1e6:.1f}m)', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_people.png'); plt.close()
save('part1_results.json', R)
print({k: v for k, v in R.items() if k.startswith(('ltim', 'imm', 'net_', 'british', 'eu_net', 'uk_', 'foreign', 'remit'))})

# ======================= COMMUNICATIONS =======================
cab = [json.load(open(D + 'cables/' + f)) for f in sorted(os.listdir(D + 'cables')) if f.endswith('.json')]
rows = []
for c in cab:
    ctys = sorted({lp['country'] for lp in c['landing_points']} - {'United Kingdom'})
    uklp = [lp['name'].replace(', United Kingdom', '') for lp in c['landing_points'] if lp['country'] == 'United Kingdom']
    ln = pd.to_numeric(str(c.get('length') or '').replace(',', '').replace(' km', ''), errors='coerce')
    rows.append(dict(id=c['id'], name=c['name'], rfs=c.get('rfs_year'), planned=bool(c.get('is_planned')), length=ln, countries=ctys, uk_points=uklp,
                     domestic=len(ctys) == 0))
cb = pd.DataFrame(rows)
live = cb[~cb.planned]
R['cables_total'] = int(len(cb)); R['cables_live'] = int(len(live)); R['cables_planned'] = int(cb.planned.sum())
R['cables_domestic_live'] = int(live.domestic.sum())
R['cables_live_length_km'] = round(live.length.sum())
cc = pd.Series([c for l in live.countries for c in l]).value_counts()
R['cables_by_country_live'] = {k: int(v) for k, v in cc.head(12).items()}
R['cables_to_us_live'] = int(cc.get('United States', 0)); R['cables_to_ireland_live'] = int(cc.get('Ireland', 0))
R['cables_countries_reached_live'] = int(len(cc))
lpc = pd.Series([p for l in live.uk_points for p in l]).value_counts()
R['uk_landing_points_live'] = {k: int(v) for k, v in lpc.head(8).items()}; R['uk_landing_points_n'] = int(len(lpc))
dec = live.rfs.dropna().astype(int)
R['cables_live_by_decade'] = {f'{d}s': int(((dec // 10) * 10 == d).sum()) for d in [1990, 2000, 2010, 2020]}
R['cables_live_rfs_before_2000'] = int((dec < 2000).sum()); R['cables_live_median_rfs'] = int(dec.median())
R['cables_planned_list'] = {r['name']: [r['rfs'], r['countries']] for _, r in cb[cb.planned].iterrows()}
# digital services trade: telecoms, computer and information services
sv = pd.read_excel(D + 'services_type_country.xlsx', sheet_name='Sheet 1. Time Series', header=None)
hh = [str(x) for x in sv.iloc[2].tolist()]; sv = sv.iloc[3:]; sv.columns = hh
ICT = 'Telecommunications, computer and information services'
def sv_get(direction, stype, country, y=str(LAST)):
    v = sv[(sv.Direction == direction) & (sv['Service type'] == stype) & (sv.Country == country)][y]
    return float(pd.to_numeric(v, errors='coerce').iloc[0]) if len(v) else np.nan
R['ict_exports_bn'] = {y: round(sv_get('Exports', ICT, 'World total', y) / 1e3, 1) for y in ['2016', '2019', str(LAST)]}
R['ict_imports_bn'] = {y: round(sv_get('Imports', ICT, 'World total', y) / 1e3, 1) for y in ['2016', '2019', str(LAST)]}
R['ict_share_services_exports'] = {y: round(100 * sv_get('Exports', ICT, 'World total', y) / sv_get('Exports', 'Total Services', 'World total', y), 1) for y in ['2016', str(LAST)]}
ix = sv[(sv.Direction == 'Exports') & (sv['Service type'] == ICT)].copy(); ix['v'] = pd.to_numeric(ix[str(LAST)], errors='coerce'); ix['iso'] = ix.Country.map(iso)
ix = ix[ix.iso.notna()].set_index('Country').v.sort_values(ascending=False)
R['ict_export_top_2025_bn'] = {k: round(v / 1e3, 1) for k, v in ix.head(6).items()}
R['ict_export_us_share'] = round(100 * sv_get('Exports', ICT, 'United States inc Puerto Rico') / sv_get('Exports', ICT, 'World total'), 1)
R['ict_export_eu_share'] = round(100 * sv_get('Exports', ICT, 'Total EU27') / sv_get('Exports', ICT, 'World total'), 1)

land = json.load(open(D + 'ne_50m_land.geojson'))
geo = json.load(open(D + 'cable_geo.json'))
ids = set(live.id); plan_ids = set(cb[cb.planned].id); era = dict(zip(cb.id, cb.rfs))
fig, ax = plt.subplots(figsize=(10.5, 5.6))
for f in land['features']:
    polys = f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']]
    for p in polys:
        xy = np.array(p[0]); ax.fill(xy[:, 0], xy[:, 1], color='#e9e9e9', lw=0)
def col(y):
    if y is None or (isinstance(y, float) and np.isnan(y)): return GR
    return C2 if y < 2000 else (GR if y < 2015 else C1)
for f in geo['features']:
    cid = f['properties']['id']
    if cid not in ids and cid not in plan_ids: continue
    for seg in f['geometry']['coordinates']:
        xy = np.array(seg); ax.plot(xy[:, 0], xy[:, 1], color=col(era.get(cid)), lw=.9, ls=':' if cid in plan_ids else '-', alpha=.9)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], color=C2, label='Ready before 2000'), Line2D([], [], color=GR, label='2000 to 2014'),
                   Line2D([], [], color=C1, label='2015 onwards'), Line2D([], [], color=GR, ls=':', label='Planned')], fontsize=8, loc='lower left')
ax.set_xlim(-82, 80); ax.set_ylim(-38, 70); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values(): s.set_visible(False)
ax.set_title(f'Submarine cables landing in the UK ({len(live)} in service, {int(cb.planned.sum())} planned)', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_cables.png'); plt.close()
save('part1_results.json', R)
print({k: v for k, v in R.items() if k.startswith(('cables', 'uk_landing', 'ict'))})

# ======================= FOOD =======================
fs = pd.read_csv(D + 'food_supply_ratio.csv').set_index('year')
R['food_ssr_all'] = {str(y): int(fs.loc[y, 'all_food']) for y in [1956, 1970, 1984, 1990, 2000, 2010, 2020, 2023, 2024, 2025]}
R['food_ssr_indig'] = {str(y): int(fs.loc[y, 'indigenous_food']) for y in [1956, 1984, 2000, 2024, 2025]}
R['food_ssr_peak'] = {'year': int(fs.all_food.idxmax()), 'all': int(fs.all_food.max()), 'indigenous': int(fs.loc[fs.all_food.idxmax(), 'indigenous_food'])}
R['food_ssr_2003_2023_range'] = [int(fs.loc[2003:2023, 'all_food'].min()), int(fs.loc[2003:2023, 'all_food'].max())]
ffx = pd.ExcelFile(D + 'ffd_trade_2025.ods', engine='odf')
def ffd_annual(sheet):
    d = pd.read_excel(ffx, sheet_name=sheet, header=None).iloc[6:17, :7]
    d.columns = ['year', 'eu_cur', 'eu_real', 'noneu_cur', 'noneu_real', 'tot_cur', 'tot_real']
    d = d[pd.to_numeric(d.year, errors='coerce').notna()]; d.year = d.year.astype(int); return d.set_index('year').astype(float)
fx, fm = ffd_annual('Exports_Annual'), ffd_annual('Imports_Annual')
R['ffd_imports_bn'] = {str(y): round(fm.loc[y, 'tot_cur'], 1) for y in [2015, 2019, LAST]}
R['ffd_exports_bn'] = {str(y): round(fx.loc[y, 'tot_cur'], 1) for y in [2015, 2019, LAST]}
R['ffd_gap_bn_2025'] = round(fm.loc[LAST, 'tot_cur'] - fx.loc[LAST, 'tot_cur'], 1)
R['ffd_imports_eu_share'] = {str(y): round(100 * fm.loc[y, 'eu_cur'] / fm.loc[y, 'tot_cur'], 1) for y in [2015, 2019, 2020, 2021, LAST]}
R['ffd_exports_eu_share'] = {str(y): round(100 * fx.loc[y, 'eu_cur'] / fx.loc[y, 'tot_cur'], 1) for y in [2015, 2019, 2020, 2021, LAST]}
R['ffd_real_change_2019_2025'] = {'exports': round(100 * (fx.loc[LAST, 'tot_real'] / fx.loc[2019, 'tot_real'] - 1), 1),
                                  'imports': round(100 * (fm.loc[LAST, 'tot_real'] / fm.loc[2019, 'tot_real'] - 1), 1),
                                  'eu_imports': round(100 * (fm.loc[LAST, 'eu_real'] / fm.loc[2019, 'eu_real'] - 1), 1),
                                  'noneu_imports': round(100 * (fm.loc[LAST, 'noneu_real'] / fm.loc[2019, 'noneu_real'] - 1), 1),
                                  'eu_exports': round(100 * (fx.loc[LAST, 'eu_real'] / fx.loc[2019, 'eu_real'] - 1), 1),
                                  'noneu_exports': round(100 * (fx.loc[LAST, 'noneu_real'] / fx.loc[2019, 'noneu_real'] - 1), 1)}
R['ffd_food_share_goods_imports'] = round(100 * fm.loc[LAST, 'tot_cur'] / (total(gm, 'World total')[LAST] / 1e3), 1)
gsitc = pd.read_excel(ffx, sheet_name='Annual_Imports_SITC', header=None).iloc[7:19, [2, 13]].dropna()
R['ffd_imports_by_group_2025_bn'] = {r[2]: round(r[13] / 1e3, 1) for _, r in gsitc.sort_values(13, ascending=False).iterrows()}
# partners: Pink Book 9.11, SITC 0 (food and live animals), 1 (beverages and tobacco) and 4 (animal and vegetable oils and fats)
p11 = pd.read_excel(D + 'pinkbook2026_ch9.xlsx', sheet_name='9.11', header=None)
i2 = p11.index[p11[0].astype(str).str.startswith('Table 2')][0]
def p11tab(a, b):
    t = p11.iloc[a + 1:b].copy(); t.columns = [str(c) for c in p11.iloc[a + 1]]; t = t.iloc[1:]
    cols = [c for c in t.columns if c.startswith(('SITC 0', 'SITC 1', 'SITC 4'))]
    t['food'] = t[cols].apply(pd.to_numeric, errors='coerce').sum(1)
    import pycountry
    def a2(c):
        r = pycountry.countries.get(alpha_2=str(c).strip()); return r.alpha_3 if r else None
    t['iso'] = t['Country Code'].map(a2); return t
fe11, fi11 = p11tab(3, i2), p11tab(i2, len(p11))
wf_i = fi11[fi11.Country == 'World Total'].food.iloc[0]; wf_e = fe11[fe11.Country == 'World Total'].food.iloc[0]
fpi = fi11[fi11.iso.notna()].groupby('iso').food.sum().sort_values(ascending=False)
fpe = fe11[fe11.iso.notna()].groupby('iso').food.sum().sort_values(ascending=False)
R['food_pb_imports_bn'] = round(wf_i / 1e3, 1); R['food_pb_exports_bn'] = round(wf_e / 1e3, 1)
R['food_import_partners_share'] = {k: round(100 * v / wf_i, 1) for k, v in fpi.head(10).items()}
R['food_export_partners_share'] = {k: round(100 * v / wf_e, 1) for k, v in fpe.head(6).items()}
R['food_import_top5_share'] = round(100 * fpi.head(5).sum() / wf_i, 1)
# prices: CPI food and non-alcoholic beverages against all items, annual rates, monthly
def ons_monthly(f):
    d = pd.read_csv(D + f, header=None, skiprows=8); d = d[d[0].astype(str).str.match(r'^\d{4} [A-Z]{3}$')]
    return pd.Series(d[1].astype(float).values, index=pd.to_datetime(d[0], format='%Y %b'))
cf, ca = ons_monthly('ons_d7g8.csv'), ons_monthly('ons_d7g7.csv')
R['cpi_food_peak'] = {'month': cf.idxmax().strftime('%B %Y'), 'rate': float(cf.max()), 'all_items_same_month': float(ca[cf.idxmax()])}
R['cpi_food_latest'] = {'month': cf.index[-1].strftime('%B %Y'), 'rate': float(cf.iloc[-1]), 'all_items': float(ca.iloc[-1])}
lvl = (1 + cf.loc['2021-07':'2025-06'] / 100)  # not a level index; cumulative price change computed below from annual rates
R['cpi_food_cum_jun21_jun24'] = round(100 * ((1 + cf['2022-06-01'] / 100) * (1 + cf['2023-06-01'] / 100) * (1 + cf['2024-06-01'] / 100) - 1), 1)
R['cpi_all_cum_jun21_jun24'] = round(100 * ((1 + ca['2022-06-01'] / 100) * (1 + ca['2023-06-01'] / 100) * (1 + ca['2024-06-01'] / 100) - 1), 1)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
a1.plot(fs.index, fs.all_food, color=C1, lw=2, label='All food'); a1.plot(fs.index, fs.indigenous_food, color=C2, lw=2, label='Foods that can be grown in the UK')
a1.set_ylabel('UK production as % of supply (by value)'); a1.set_ylim(40, 100); a1.legend(fontsize=8.5, loc='lower right')
a1.set_title('How much of its food the UK produces', fontsize=10.5, loc='left')
fp = pd.Series({**{k: v for k, v in fpi.head(12).items()}})[::-1] / 1e3
flbl = dict(names, NZL='New Zealand', THA='Thailand', ZAF='South Africa', BRA='Brazil', DNK='Denmark', POL='Poland', ITA='Italy', KEN='Kenya', MAR='Morocco', PER='Peru', CHL='Chile', VNM='Vietnam', GHA='Ghana', CIV="Côte d'Ivoire")
a2.barh(range(len(fp)), fp.values, color=C2); a2.set_yticks(range(len(fp))); a2.set_yticklabels([flbl.get(i, i) for i in fp.index], fontsize=8.5)
a2.set_xlabel('£ billion, 2025'); a2.set_title('Where imported food and drink comes from', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_food.png'); plt.close()

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.0))
yy = fm.index
a1.plot(yy, fm.eu_real, color=C2, lw=2, label='Imports from the EU'); a1.plot(yy, fm.noneu_real, color=C2, lw=2, ls='--', label='Imports from outside the EU')
a1.plot(yy, fx.eu_real, color=C1, lw=2, label='Exports to the EU'); a1.plot(yy, fx.noneu_real, color=C1, lw=2, ls='--', label='Exports outside the EU')
a1.axvline(2021, color=GR, lw=.7, ls=':'); a1.set_ylabel('£ billion, 2025 prices'); a1.legend(fontsize=8, loc='center left', bbox_to_anchor=(0, .62))
a1.set_title('Trade in food, feed and drink, real terms', fontsize=10.5, loc='left')
q1 = cf.loc['2015':]; q2 = ca.loc['2015':]
a2.plot(q1.index, q1, color=C2, lw=2, label='Food and non-alcoholic drinks'); a2.plot(q2.index, q2, color=GR, lw=1.5, label='All items')
a2.axhline(0, color='k', lw=.6); a2.set_ylabel('Annual rate of CPI inflation, %'); a2.legend(fontsize=8.5, loc='upper left')
a2.set_title('Food prices', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_food_trade.png'); plt.close()
save('part1_results.json', R)

# ======================= SHIPPING =======================
# UK ports: DfT PORT0101 (tonnage by year), PORT0302 (by port and route), PORT0304 (2025 by port and cargo group)
p101 = pd.read_excel(D + 'dft_port0101.ods', sheet_name='port0101_(both_directions)', header=7, engine='calamine')
p101.columns = [str(c).split(' [')[0].strip() for c in p101.columns]
gb = p101[p101.Ports == 'Great Britain Total'].iloc[0]; ukt = p101[p101.Ports == 'United Kingdom Total'].iloc[0]
yrs = [c for c in p101.columns if c.isdigit()]
gbs = pd.Series({int(y): pd.to_numeric(gb[y], errors='coerce') for y in yrs}).dropna() / 1e3
R['ports_gb_mt'] = {str(y): round(gbs[y], 0) for y in [1965, 1980, 2000, 2005, 2019, LAST]}
R['ports_gb_peak'] = {'year': int(gbs.idxmax()), 'mt': round(gbs.max(), 0)}
R['ports_uk_mt_2025'] = round(pd.to_numeric(ukt[str(LAST)]) / 1e3, 0)
cache = D + 'dft_port0302_2025.csv'
if not os.path.exists(cache):
    t = pd.read_excel(D + 'dft_port0302.ods', sheet_name='Data', header=3, engine='calamine'); t[t.Year == LAST].to_csv(cache, index=False)
p302 = pd.read_csv(cache)
a = p302[(p302['Cargo Group Name'] == 'All Cargo') & (p302.Direction == 'Both Directions')].groupby(['Region 1', 'Region 2'])['Tonnage (thousands)'].sum() / 1e3
intl = a['International'].sum()
R['ports_major_mt_2025'] = round(a.sum(), 0); R['ports_intl_mt_2025'] = round(intl, 0)
R['ports_intl_route_share_2025'] = {k: round(100 * v / intl, 1) for k, v in a['International'].items()}
R['ports_domestic_mt_2025'] = round(a['Domestic'].sum(), 0)
dirn = p302[(p302['Cargo Group Name'] == 'All Cargo') & (p302['Region 1'] == 'International')].groupby('Direction')['Tonnage (thousands)'].sum() / 1e3
R['ports_intl_in_out_mt'] = {k: round(v, 0) for k, v in dirn.items()}
p304 = pd.read_excel(D + 'dft_port0304.ods', sheet_name='port0304_data', header=4, engine='calamine').dropna(subset=['Port'])
p304 = p304[p304.Port.astype(str).str.len() < 40].set_index('Port').apply(pd.to_numeric, errors='coerce') / 1e3
R['ports_top10_mt'] = {k: round(v, 1) for k, v in p304.Total.sort_values(ascending=False).head(10).items()}
R['ports_container_share_fxt_lon_sou'] = round(100 * p304.loc[['Felixstowe', 'London', 'Southampton'], 'Containers'].sum() / p304.Containers.sum(), 1)
R['ports_top5_share_major'] = round(100 * p304.Total.sort_values(ascending=False).head(5).sum() / a.sum(), 1)
# approximate port positions (decimal degrees) for the map
PC = {'London': (51.47, 0.45), 'Grimsby & Immingham': (53.63, -0.19), 'Milford Haven': (51.70, -5.05), 'Southampton': (50.90, -1.40),
      'Liverpool': (53.45, -3.02), 'Tees & Hartlepool': (54.62, -1.16), 'Felixstowe': (51.96, 1.33), 'Dover': (51.12, 1.33), 'Belfast': (54.62, -5.90),
      'Forth': (56.03, -3.40), 'Rivers Hull & Humber': (53.70, -0.70), 'Bristol': (51.50, -2.71), 'Medway': (51.43, 0.70), 'Hull': (53.74, -0.30),
      'Manchester': (53.28, -2.90), 'Heysham': (54.03, -2.92), 'Glensanda': (56.57, -5.53), 'Holyhead': (53.31, -4.63), 'Sullom Voe': (60.46, -1.29),
      'Tyne': (55.00, -1.44), 'Warrenpoint': (54.10, -6.25), 'Newport': (51.55, -2.98), 'Aberdeen': (57.14, -2.08), 'Cairnryan': (54.97, -5.02),
      'Larne': (54.85, -5.80), 'Portsmouth': (50.81, -1.09), 'Clyde': (55.95, -4.75), 'Harwich': (51.95, 1.27), 'Loch Ryan': (55.02, -5.05),
      'Ipswich': (52.05, 1.16), 'Londonderry': (55.05, -7.20), 'Great Yarmouth': (52.57, 1.73), 'Plymouth': (50.36, -4.14)}
assert set(p304.index) <= set(PC), set(p304.index) - set(PC)
# chokepoints: IMF PortWatch daily transits (AIS)
cpd = pd.DataFrame(json.load(open(D + 'pw_chokepoints_daily.json'))); cpd['date'] = pd.to_datetime(cpd.date); cpd['year'] = cpd.date.dt.year
cpm = cpd.groupby(['portname', 'year']).agg(n=('n_total', 'mean'), cap=('capacity', 'mean'))
def cpy(name, y): return cpm.loc[(name, y)]
R['cp_daily_transits'] = {nm: {str(y): round(cpy(nm, y).n, 0) for y in [2019, 2023, 2024, LAST, 2026]} for nm in
                          ['Suez Canal', 'Bab el-Mandeb Strait', 'Cape of Good Hope', 'Strait of Hormuz', 'Dover Strait', 'Gibraltar Strait', 'Panama Canal', 'Malacca Strait']}
R['cp_2026_data_to'] = cpd.date.max().strftime('%d %B %Y')
R['cp_capacity_mt_per_day_2025'] = {k: round(v / 1e6, 2) for k, v in cpm.xs(LAST, level='year').cap.sort_values(ascending=False).head(8).items()}
R['cp_dover_rank_2025'] = int(list(cpm.xs(LAST, level='year').n.sort_values(ascending=False).index).index('Dover Strait') + 1)
h = cpd[cpd.portname == 'Strait of Hormuz'].set_index('date').n_total.sort_index()
R['hormuz_feb2026_mean'] = round(h['2026-02'].mean(), 0); R['hormuz_mar_nov2026_mean'] = round(h['2026-03-01':].mean(), 1)
# UK energy exposure to the Gulf in 2025 (producers whose seaborne exports must pass Hormuz)
GULF_IN = ['Kuwait', 'Qatar', 'Iraq', 'Bahrain']
R['uk_oil_imports_from_inner_gulf_2025_pct'] = round(100 * oi.loc[[c for c in oi.index if str(c) in GULF_IN], 'Total oil'].sum() / oi['Total oil'].sum(), 1)
R['uk_gas_imports_from_qatar_2025_pct'] = round(100 * gi25.get('Qatar', 0) / tot_imp[LAST], 1)

lanes = json.load(open(D + 'shipping_lanes.geojson'))
cpg = json.load(open(D + 'pw_chokepoints.json'))
cpl = {f['properties']['portname']: (f['properties']['lon'], f['properties']['lat']) for f in cpg['features']}
def draw_land(ax):
    for f in land['features']:
        polys = f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']]
        for p in polys:
            xy = np.array(p[0]); ax.fill(xy[:, 0], xy[:, 1], color='#e9e9e9', lw=0)
fig, ax = plt.subplots(figsize=(10.5, 4.6))
draw_land(ax)
sty = {'Major': (C1, 1.6, .85), 'Middle': (C1, .8, .6), 'Minor': (GR, .5, .5)}
for f in lanes['features']:
    c, lw, al = sty.get(f['properties']['Type'], (GR, .5, .5))
    for seg in f['geometry']['coordinates']:
        xy = np.array(seg); ax.plot(xy[:, 0], xy[:, 1], color=c, lw=lw, alpha=al, solid_capstyle='round')
cap25 = cpm.xs(LAST, level='year').cap
for nm, (lo, la) in cpl.items():
    if nm not in cap25: continue
    ax.scatter(lo, la, s=12 + cap25[nm] / 4e4, color=C2, alpha=.75, edgecolor='white', lw=.6, zorder=5)
lab = {'Suez Canal': (6, 6), 'Bab el-Mandeb Strait': (6, -10), 'Cape of Good Hope': (6, -10), 'Strait of Hormuz': (6, 4), 'Dover Strait': (-62, 6),
       'Gibraltar Strait': (-70, -10), 'Panama Canal': (6, -8), 'Malacca Strait': (6, -10), 'Bosporus Strait': (6, 4)}
for nm, off in lab.items():
    lo, la = cpl[nm]; ax.annotate(nm.replace(' Strait', '').replace('Strait of ', ''), (lo, la), xytext=off, textcoords='offset points', fontsize=7.5, zorder=6)
ax.set_xlim(-180, 180); ax.set_ylim(-58, 78); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_visible(False)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], color=C1, lw=1.6, label='Major shipping lane'), Line2D([], [], color=C1, lw=.8, alpha=.6, label='Middle'),
                   Line2D([], [], color=GR, lw=.5, label='Minor'),
                   Line2D([], [], marker='o', ls='', color=C2, alpha=.75, markersize=8, label='Chokepoint, sized by tonnage carried in 2025')],
          fontsize=7.5, loc='lower left', framealpha=.9)
ax.set_title('Shipping lanes and chokepoints', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_shipping_map.png', bbox_inches='tight'); plt.close()

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 5.4), gridspec_kw={'width_ratios': [1, 1.25]})
draw_land(a1)
grp = {'Liquid Bulk': C2, 'Dry bulk & other general cargo': GR, 'Ro-Ro': C1, 'Containers': PU}
main = p304[list(grp)].idxmax(axis=1)
for port, r in p304.sort_values('Total', ascending=False).iterrows():
    la, lo = PC[port]; a1.scatter(lo, la, s=r.Total * 9, color=grp[main[port]], alpha=.7, edgecolor='white', lw=.6, zorder=5)
for port in p304.Total.sort_values(ascending=False).head(10).index:
    la, lo = PC[port]
    off = {'Dover': (5, -9), 'Felixstowe': (6, 2), 'Liverpool': (-48, 2), 'Milford Haven': (-30, -14), 'Belfast': (-40, 6), 'Southampton': (-20, -14),
           'London': (6, -2), 'Grimsby & Immingham': (6, 2), 'Forth': (6, 2), 'Tees & Hartlepool': (6, 2)}.get(port, (5, 3))
    a1.annotate(port, (lo, la), xytext=off, textcoords='offset points', fontsize=7.2, zorder=6)
a1.set_xlim(-8.5, 3.2); a1.set_ylim(49.8, 61); a1.set_aspect(1 / np.cos(np.radians(55))); a1.set_xticks([]); a1.set_yticks([])
for sp in a1.spines.values(): sp.set_visible(False)
a1.legend(handles=[Line2D([], [], marker='o', ls='', color=c, alpha=.7, markersize=7, label=k) for k, c in grp.items()], fontsize=7, loc='upper left', title='Largest cargo type', title_fontsize=7.5)
a1.set_title(f'UK major ports, 2025 (circle area = tonnage)', fontsize=10, loc='left')
roll = cpd.set_index('date').groupby('portname').n_total.apply(lambda s: s.sort_index().rolling(30, min_periods=20).mean())
for nm, c, ls in [('Suez Canal', C1, '-'), ('Cape of Good Hope', C2, '-'), ('Strait of Hormuz', PU, '-'), ('Dover Strait', GR, '-')]:
    s_ = roll.loc[nm]; a2.plot(s_.index, s_.values, color=c, ls=ls, lw=1.7, label=nm)
a2.axvline(pd.Timestamp('2023-11-19'), color=GR, lw=.7, ls=':'); a2.text(pd.Timestamp('2023-12-10'), 196, 'Red Sea\nattacks begin', fontsize=7.3, color=GR, va='top')
a2.axvline(pd.Timestamp('2026-02-28'), color=GR, lw=.7, ls=':'); a2.text(pd.Timestamp('2026-01-20'), 196, 'Iran\nwar', fontsize=7.3, color=GR, va='top', ha='right')
a2.set_ylabel('Ships a day, 30-day average'); a2.set_ylim(0, 200); a2.legend(fontsize=8, loc='center left', bbox_to_anchor=(0, .62))
a2.set_title('Daily transits through four chokepoints', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_ports_chokepoints.png'); plt.close()
save('part1_results.json', R)

# ======================= CROSS-CUTTING =======================
# 1. Openness compared (World Bank series via OWID: exports plus imports as % of GDP)
ow = pd.read_csv(D + 'owid_trade_share.csv')
cmp_codes = {'GBR': 'UK', 'USA': 'United States', 'JPN': 'Japan', 'FRA': 'France', 'ITA': 'Italy', 'DEU': 'Germany', 'NLD': 'Netherlands', 'IRL': 'Ireland', 'WLD': 'World'}
ow = ow[ow.code.isin(cmp_codes)]
oy = int(ow[ow.code == 'GBR'].year.max()); R['owid_year'] = oy
R['openness_compare'] = {cmp_codes[c]: round(ow[(ow.code == c) & (ow.year == oy)].ne_trd_gnfs_zs.iloc[0], 0) for c in cmp_codes if len(ow[(ow.code == c) & (ow.year == oy)])}
# 2. Gravity test on total trade (Pink Book 9.3, 2025) against partner GDP (World Bank) and distance from London
wbc = {c['id']: c for c in json.load(open(D + 'wb_countries.json'))[1]}
gd = pd.DataFrame([(x['countryiso3code'], int(x['date']), x['value']) for x in json.load(open(D + 'wb_gdp_usd.json'))[1] if x['value']], columns=['iso', 'year', 'gdp'])
gd = gd.sort_values('year').groupby('iso').last()
lon0, lat0 = -0.1276, 51.5072
def dist(i):
    c = wbc.get(i)
    if not c or not c['latitude']: return np.nan
    la, lo = np.radians(float(c['latitude'])), np.radians(float(c['longitude'])); a0, o0 = np.radians(lat0), np.radians(lon0)
    return 6371 * 2 * np.arcsin(np.sqrt(np.sin((la - a0) / 2) ** 2 + np.cos(la) * np.cos(a0) * np.sin((lo - o0) / 2) ** 2))
trade = (tx[(tx.year == LAST) & tx.iso.notna()].groupby('iso').value.sum() + tm[(tm.year == LAST) & tm.iso.notna()].groupby('iso').value.sum()).dropna()
gv = pd.DataFrame({'trade': trade}); gv['gdp'] = gd.gdp.reindex(gv.index); gv['dist'] = [dist(i) for i in gv.index]
gv = gv[(gv.trade > 0) & gv.gdp.notna() & gv.dist.notna() & (gv.dist > 0)]
Xg = np.column_stack([np.ones(len(gv)), np.log(gv.gdp), np.log(gv.dist)]); yg = np.log(gv.trade)
b, *_ = np.linalg.lstsq(Xg, yg, rcond=None); res = yg - Xg @ b
R['gravity_n'] = int(len(gv)); R['gravity_gdp_elasticity'] = round(b[1], 2); R['gravity_distance_elasticity'] = round(b[2], 2)
R['gravity_r2'] = round(1 - (res ** 2).sum() / ((yg - yg.mean()) ** 2).sum(), 2)
sig = np.sqrt((res ** 2).sum() / (len(gv) - 3)); cov = sig ** 2 * np.linalg.inv(Xg.T @ Xg)
R['gravity_se'] = [round(np.sqrt(cov[1, 1]), 2), round(np.sqrt(cov[2, 2]), 2)]
gv['resid'] = res
R['gravity_above'] = {k: round(np.exp(v), 1) for k, v in gv.resid.sort_values(ascending=False).head(6).items()}
R['gravity_below'] = {k: round(np.exp(v), 2) for k, v in gv.resid.sort_values().head(6).items()}
R['gravity_resid'] = {k: round(np.exp(gv.resid[k]), 2) for k in ['USA', 'DEU', 'FRA', 'IRL', 'NLD', 'CHN', 'IND', 'JPN', 'AUS', 'NOR'] if k in gv.index}
# EU vs non-EU residual, to see whether distance and size explain the EU share
eu27 = {'AUT', 'BEL', 'BGR', 'HRV', 'CYP', 'CZE', 'DNK', 'EST', 'FIN', 'FRA', 'DEU', 'GRC', 'HUN', 'IRL', 'ITA', 'LVA', 'LTU', 'LUX', 'MLT', 'NLD', 'POL', 'PRT', 'ROU', 'SVK', 'SVN', 'ESP', 'SWE'}
R['food_import_eu_share_pb'] = round(100 * fi11[fi11.iso.isin(eu27)].food.sum() / wf_i, 1)
R['food_hhi_partners'] = round(hhi(fpi.values), 3)
R['gravity_mean_resid_eu'] = round(np.exp(gv[gv.index.isin(eu27)].resid.mean()), 2)
R['gravity_mean_resid_noneu'] = round(np.exp(gv[~gv.index.isin(eu27)].resid.mean()), 2)

nos = ~gv.index.isin(['RUS', 'BLR', 'IRN', 'VEN'])
R['gravity_mean_resid_noneu_ex_sanctioned'] = round(np.exp(gv[nos & ~gv.index.isin(eu27)].resid.mean()), 2)
Xs, ys = Xg[nos], yg[nos]; bs, *_ = np.linalg.lstsq(Xs, ys, rcond=None)
Xe = np.column_stack([Xs, gv.index[nos].isin(eu27).astype(float)]); be, *_ = np.linalg.lstsq(Xe, ys, rcond=None)
re_ = ys - Xe @ be; ce = (re_ @ re_) / (len(ys) - 4) * np.linalg.inv(Xe.T @ Xe)
R['gravity_eu_dummy_ex_sanctioned'] = [round(np.exp(be[3]), 2), round(be[3], 2), round(np.sqrt(ce[3, 3]), 2)]
R['gravity_ex_sanctioned'] = [round(bs[1], 2), round(bs[2], 2)]

# 3. Concentration (HHI by partner) for each flow
conc = {
    'Exports of goods and services (2025)': hhi(tx[(tx.year == LAST) & tx.iso.notna()].groupby('iso').value.sum().clip(lower=0)),
    'Imports of goods and services (2025)': hhi(tm[(tm.year == LAST) & tm.iso.notna()].groupby('iso').value.sum().clip(lower=0)),
    'External assets and liabilities (end-2025)': hhi(cap.gross),
    'Gas imports (2025)': hhi(gi25.values),
    'Oil imports (2025)': hhi(oi['Total oil'].fillna(0).values),
    'Electricity imports (2025)': hhi([v[0] for v in icn.values()]),
    'Foreign-born residents (2024)': hhi(inuk.values),
    'UK-born living abroad (2024)': hhi(abroad.values),
    'Submarine cables, by country reached': hhi(cc.values),
    'Exports of ICT services (2025)': hhi(ix.clip(lower=0).values),
    'Food, drink and tobacco imports (2025)': hhi(fpi.clip(lower=0).values)}
R['hhi'] = {k: round(v, 3) for k, v in conc.items()}
R['hhi_equiv_partners'] = {k: round(1 / v, 1) for k, v in conc.items()}

# 4. Partners across flows: share of each UK flow accounted for by each partner
def sh(series, key, denom=None, missing=0.0):
    if key not in series.index: return missing
    return 100 * series[key] / (series.sum() if denom is None else denom)
P = ['USA', 'DEU', 'FRA', 'NLD', 'IRL', 'NOR', 'CHN', 'IND', 'CHE', 'JPN']
lbl = {'USA': 'United States', 'DEU': 'Germany', 'FRA': 'France', 'NLD': 'Netherlands', 'IRL': 'Ireland', 'NOR': 'Norway', 'CHN': 'China', 'IND': 'India', 'CHE': 'Switzerland', 'JPN': 'Japan'}
exp_s = tx[(tx.year == LAST) & tx.iso.notna()].groupby('iso').value.sum(); imp_s = tm[(tm.year == LAST) & tm.iso.notna()].groupby('iso').value.sum()
en = fl_all = {}
fl_full = {}
for k, v in gi25.items(): fl_full[iso(k)] = fl_full.get(iso(k), 0) + v / 1e3
for k, v in oi['Total oil'].items():
    if v > 0 and iso(k): fl_full[iso(k)] = fl_full.get(iso(k), 0) + v / 1e3 * TWH_PER_MT_OIL
for k, (i_, e_) in icn.items(): kk = iso(k.split(' (')[0]); fl_full[kk] = fl_full.get(kk, 0) + i_
en_s = pd.Series(fl_full).drop([None], errors='ignore')
fb = pd.Series({iso(k): v for k, v in inuk.items() if iso(k)}); ab = pd.Series({iso(k): v for k, v in abroad.items() if iso(k)})
cab_s = pd.Series({iso(k): v for k, v in cc.items() if iso(k)})
mat = pd.DataFrame({'Exports': [sh(exp_s, p, total(tx, 'World total')[LAST]) for p in P], 'Imports': [sh(imp_s, p, total(tm, 'World total')[LAST]) for p in P], 'Capital (gross)': [sh(cap.gross, p, (A_tot[LAST] + L_tot[LAST])) for p in P],
                    'FDI into UK': [np.nan] * len(P), 'Energy imports': [sh(en_s, p) for p in P], 'Food imports': [sh(fpi, p, wf_i) for p in P], 'Born there, live in UK': [sh(fb, p, inuk_tot, np.nan) for p in P],
                    'UK-born living there': [sh(ab, p, ab_tot, np.nan) for p in P], 'Cables': [sh(cab_s, p) for p in P], 'ICT exports': [sh(ix.rename(index=lambda s: iso(s)), p, sv_get('Exports', ICT, 'World total')) for p in P]}, index=P)
fdi_map = {'USA': us, 'JPN': ('Asia', 'Other Asian Countries – Economy', 'Japan'), 'CHN': ('Asia', 'Other Asian Countries – Economy', 'China'),
           'IND': ('Asia', 'Other Asian Countries – Economy', 'India'), 'CHE': ('Europe', 'EFTA', 'Switzerland')}
for p in P:
    key = fdi_map.get(p) or next((k for k in fi.index if k[1] == 'EU' and iso(k[2]) == p), None) or next((k for k in fi.index if iso(k[2]) == p), None)
    if key is not None and key in fi.index: mat.loc[p, 'FDI into UK'] = 100 * fi.loc[key, FY] / wi
mat = mat.round(1); R['partner_matrix'] = {lbl[p]: mat.loc[p].to_dict() for p in P}
R['us_share_range'] = [float(mat.loc['USA'].min()), float(mat.loc['USA'].max())]

fig, ax = plt.subplots(figsize=(10.5, 4.6))
M_ = mat.values.astype(float)
im = ax.imshow(np.nan_to_num(M_, nan=0), cmap='Blues', vmin=0, vmax=35, aspect='auto')
ax.set_xticks(range(mat.shape[1])); ax.set_xticklabels(mat.columns, fontsize=8.5, rotation=25, ha='right')
ax.set_yticks(range(len(P))); ax.set_yticklabels([lbl[p] for p in P], fontsize=9)
for i in range(M_.shape[0]):
    for j in range(M_.shape[1]):
        v = M_[i, j]; ax.text(j, i, '–' if np.isnan(v) else f'{v:.0f}', ha='center', va='center', fontsize=8, color='white' if (not np.isnan(v) and v > 20) else 'k')
cbar = fig.colorbar(im, ax=ax, fraction=.025); cbar.set_label('% of the UK flow', fontsize=8.5)
ax.set_title('Share of each UK flow accounted for by each partner', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_partners.png'); plt.close()

fig, ax = plt.subplots(figsize=(7.5, 4.6))
pred = Xg @ b
ax.scatter(pred, yg, s=14, color=C1, alpha=.7)
glab = dict(lbl, RUS='Russia', BRA='Brazil', AUS='Australia', SGP='Singapore', NZL='New Zealand', HKG='Hong Kong', BLR='Belarus', IRN='Iran')
for k in ['USA', 'DEU', 'IRL', 'NLD', 'CHN', 'IND', 'JPN', 'AUS', 'CHE', 'NOR', 'BRA', 'RUS', 'SGP', 'NZL', 'HKG', 'BLR', 'IRN']:
    if k in gv.index:
        off = {'IND': (4, -9), 'CHN': (4, -9), 'CHE': (4, 3), 'HKG': (-52, 3), 'SGP': (3, 2), 'JPN': (-26, -12)}.get(k, (3, 2))
        ax.annotate(glab.get(k, k), (pred[list(gv.index).index(k)], yg.iloc[list(gv.index).index(k)]), fontsize=7.5, xytext=off, textcoords='offset points')
lo_, hi_ = min(pred.min(), yg.min()), max(pred.max(), yg.max()); ax.plot([lo_, hi_], [lo_, hi_], color=GR, lw=.8, ls='--')
ax.set_xlabel('Predicted from partner GDP and distance (log)'); ax.set_ylabel('Actual UK trade, exports plus imports (log £m)')
ax.set_title(f'Gravity: {len(gv)} partners, R² = {R["gravity_r2"]}', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_gravity.png'); plt.close()
save('part1_results.json', R)
print({k: v for k, v in R.items() if k.startswith(('owid', 'openness', 'gravity', 'hhi', 'partner', 'us_share_range', 'ict_export_top'))})
