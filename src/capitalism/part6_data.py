# Part 6: assemble the data for the rich West (10 countries + Japan and Korea as comparators).
import json, glob, numpy as np, pandas as pd
D = 'data6/'
C = {'US': 'USA', 'GB': 'GBR', 'DE': 'DEU', 'FR': 'FRA', 'IT': 'ITA', 'ES': 'ESP', 'NL': 'NLD', 'SE': 'SWE', 'CA': 'CAN', 'AU': 'AUS', 'JP': 'JPN', 'KR': 'KOR'}
NAME = {'USA': 'United States', 'GBR': 'United Kingdom', 'DEU': 'Germany', 'FRA': 'France', 'ITA': 'Italy', 'ESP': 'Spain', 'NLD': 'Netherlands', 'SWE': 'Sweden', 'CAN': 'Canada', 'AUS': 'Australia', 'JPN': 'Japan', 'KOR': 'South Korea'}
WEST = ['USA', 'GBR', 'DEU', 'FRA', 'ITA', 'ESP', 'NLD', 'SWE', 'CAN', 'AUS']
R = {}
cagr = lambda a, b, n: 100 * ((b / a) ** (1 / n) - 1)
# --- WID: post-tax disposable (adiinc) and pre-tax (aptinc) income per adult by g-percentile, constant local currency
w = pd.read_pickle(D + 'wid_west.pkl'); w['iso'] = w.country.map(C)
g = w[w.percentile.str.fullmatch(r'p\d+p\d+') & w.variable.isin(['adiinc992j', 'aptinc992j'])].copy()
g['lo'] = g.percentile.str.extract(r'p(\d+)p').astype(int); g['hi'] = g.percentile.str.extract(r'p\d+p(\d+)').astype(int)
g = g[g.hi == g.lo + 1]
top1 = w[(w.percentile == 'p99p100') & w.variable.isin(['adiinc992j', 'aptinc992j'])]
def gic(var, iso, y0, y1):
    s = g[(g.variable == var) & (g.iso == iso)]
    a = s[s.year == y0].set_index('lo').value.sort_index(); b = s[s.year == y1].set_index('lo').value.sort_index()
    out = cagr(a, b, y1 - y0)
    return out.reindex(range(100))
def med(var, iso):
    s = g[(g.variable == var) & (g.iso == iso) & (g.lo == 50)].set_index('year').value.sort_index(); return s
R['gic'] = {}
for iso in C.values():
    R['gic'][iso] = {}
    for var in ('adiinc992j', 'aptinc992j'):
        for y0, y1 in ((1980, 2024), (2000, 2024), (2007, 2024)):
            x = gic(var, iso, y0, y1)
            t = top1[(top1.variable == var) & (top1.iso == iso)].set_index('year').value
            R['gic'][iso][f'{var}_{y0}_{y1}'] = {'p': [None if np.isnan(v) else round(float(v), 3) for v in x.values],
                                               'top1': round(float(cagr(t[y0], t[y1], y1 - y0)), 3) if y0 in t and y1 in t else None,
                                               'avg': None}
# average income growth (mean of percentiles = average per adult)
for iso in C.values():
    for var in ('adiinc992j', 'aptinc992j'):
        s = g[(g.variable == var) & (g.iso == iso)].groupby('year').value.mean()
        for k in list(R['gic'][iso]):
            if k.startswith(var):
                y0, y1 = map(int, k.split('_')[1:]); R['gic'][iso][k]['avg'] = round(float(cagr(s[y0], s[y1], y1 - y0)), 3)
# median post-tax disposable income index per country
R['median'] = {iso: {int(y): round(float(v), 1) for y, v in med('adiinc992j', iso).items()} for iso in C.values()}
# top shares (pre-tax income and wealth)
sh = w[(w.variable.isin(['sptinc992j', 'shweal992j'])) & (w.percentile.isin(['p99p100', 'p90p100', 'p0p50']))]
R['shares'] = {iso: {f'{v}_{p}': {int(y): round(float(x), 4) for y, x in sh[(sh.iso == iso) & (sh.variable == v) & (sh.percentile == p)].set_index('year').value.items()}
                     for v in ('sptinc992j', 'shweal992j') for p in ('p99p100', 'p90p100', 'p0p50')} for iso in C.values()}
# wealth / national income
wr = pd.read_csv(D + 'wid_wealthratio.csv.gz', sep=';', header=None, names=['country', 'variable', 'percentile', 'year', 'value', 'age', 'pop', 'q'])
wr['iso'] = wr.country.map(C)
R['wealth_ratio'] = {iso: {v: {int(y): round(float(x), 3) for y, x in wr[(wr.iso == iso) & (wr.variable == v)].set_index('year').value.items()} for v in ('whweal999i', 'wpweal999i', 'wnweal999i')} for iso in C.values()}
# --- OECD: house price-to-income, average wages (constant prices)
h = pd.read_csv(D + 'oecd_house.csv.gz', low_memory=False)
h = h[(h.Measure == 'Price to income ratio') & (h['Frequency of observation'] == 'Annual') & h.REF_AREA.isin(C.values())]
R['house_pti'] = {iso: {int(y): round(float(v), 1) for y, v in h[h.REF_AREA == iso].set_index('TIME_PERIOD').OBS_VALUE.items()} for iso in C.values()}
aw = pd.read_csv(D + 'oecd_avwage.csv.gz', low_memory=False)
aw = aw[(aw['Price base'] == 'Constant prices') & (aw['Unit of measure'] != 'US dollars, PPP converted') & aw.REF_AREA.isin(C.values())]
R['avwage'] = {iso: {int(y): round(float(v), 1) for y, v in aw[aw.REF_AREA == iso].set_index('TIME_PERIOD').OBS_VALUE.items()} for iso in C.values()}
pr = pd.read_csv(D + 'owid_labor-productivity-per-hour-pennworldtable.csv')
R['prod_hour'] = {iso: {int(y): round(float(v), 2) for y, v in pr[pr.code == iso].set_index('year').productivity.items()} for iso in C.values()}
gd = pd.read_csv(D + 'owid_gdp-per-capita-worldbank.csv')
R['gdppc'] = {iso: {int(y): round(float(v)) for y, v in gd[gd.code == iso].set_index('year').ny_gdp_pcap_pp_kd.items()} for iso in C.values()}
ls = pd.read_csv(D + 'owid_labor-share-of-gdp.csv')
R['labour_share'] = {iso: {int(y): float(v) for y, v in ls[ls.code == iso].set_index('year').iloc[:, -1].items()} for iso in C.values()}
for c in ('USA', 'FRA', 'ITA'):
    f = pd.read_csv(f'data6/fred/LABSHP{c}156NRUG.csv'); R.setdefault('labour_share_pwt', {})[c] = {int(d[:4]): round(100 * v, 1) for d, v in zip(f.iloc[:, 0], f.iloc[:, 1])}
# --- age-group income relative to the population mean (OECD IDD)
idd = pd.read_csv(D + 'oecd_idd.csv.gz', low_memory=False)
a = idd[(idd.Measure == 'Disposable income') & (idd['Statistical operation'] == 'Arithmetic mean') & idd.REF_AREA.isin(C.values()) & (idd.Definition == 'Current definition')]
R['age_rel'] = {}
for iso in C.values():
    for meth, mk in (('Income definition until 2011', 'old'), ('Income definition since 2012', 'new')):
        s = a[(a.REF_AREA == iso) & (a.Methodology == meth)].pivot_table(index='TIME_PERIOD', columns='Age', values='OBS_VALUE')
        if 'Total' not in s: continue
        for ag in ('From 18 to 25 years', 'From 26 to 40 years', 'From 66 to 75 years', 'Over 65 years'):
            if ag in s: R['age_rel'].setdefault(iso, {}).setdefault(f'{ag}|{mk}', {int(y): round(float(v), 3) for y, v in (s[ag] / s['Total']).dropna().items()})
# --- life expectancy, consumption CO2
le = pd.read_csv('data/life_expectancy.csv'); R['life_exp'] = {iso: {int(y): round(float(v), 2) for y, v in le[(le.code == iso) & (le.year >= 1950)].set_index('year').life_expectancy_0.items()} for iso in C.values()}
co = pd.read_csv('data/co2.csv'); R['co2_cons_pc'] = {iso: {int(y): round(float(v), 2) for y, v in co[co.iso_code == iso].set_index('year').consumption_co2_per_capita.dropna().items()} for iso in list(C.values()) + ['CHN', 'IND', 'OWID_WRL']}
R['co2_cons_pc']['OWID_WRL'] = {int(y): round(float(v), 2) for y, v in co[(co.country == 'World') & (co.year >= 1990)].set_index('year').co2_per_capita.dropna().items()}
R['co2_terr_pc'] = {iso: {int(y): round(float(v), 2) for y, v in co[(co.iso_code == iso) & (co.year >= 1950)].set_index('year').co2_per_capita.dropna().items()} for iso in C.values()}
mf = pd.read_csv(D + 'owid_material-footprint-per-capita.csv'); R['matfoot'] = {e: {int(y): float(v) for y, v in mf[mf.entity == e].set_index('year').iloc[:, -1].items()} for e in ('Europe and Northern America (UN SDG)', 'World', 'Australia and New Zealand (UN SDG)', 'Eastern and South-Eastern Asia (UN SDG)', 'Sub-Saharan Africa (UN SDG)')}
# --- Pew 2024 vs PIP median growth for 36 countries
pew = pd.read_csv(D + 'pew_children_2024.csv')
rows = []
for iso in list(pew.iso3) + ['CHN']:
    r = {}
    for y in (2004, 2014, 2019, 2023):
        try:
            x = [q for q in json.load(open(f'{D}pipmed/{iso}_{y}.json')) if q['reporting_level'] == 'national']
            r[y] = x[0]['median'] if x else None
        except Exception: r[y] = None
    rows.append({'iso3': iso, **{f'med{y}': r[y] for y in r}})
pm = pd.DataFrame(rows); pew = pew.merge(pm, on='iso3', how='left')
pew['g_med_04_23'] = cagr(pew.med2004, pew.med2023, 19); pew['g_med_14_23'] = cagr(pew.med2014, pew.med2023, 9)
gd2 = gd.pivot_table(index='code', columns='year', values='ny_gdp_pcap_pp_kd')
pew['g_gdp_04_23'] = [cagr(gd2.loc[i, 2004], gd2.loc[i, 2023], 19) if i in gd2.index else np.nan for i in pew.iso3]
pew['rich'] = [gd2.loc[i, 2023] > 40000 if i in gd2.index else False for i in pew.iso3]
pew['gdppc23'] = [gd2.loc[i, 2023] if i in gd2.index else np.nan for i in pew.iso3]
pew.to_csv('part6_pew_pip.csv', index=False)
print(pew[['country', 'worse', 'better', 'med2004', 'med2023', 'g_med_04_23', 'g_gdp_04_23', 'gdppc23']].round(2).to_string())
json.dump(R, open('part6_data.json', 'w'))
print({k: len(v) for k, v in R.items()})
