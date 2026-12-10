"""Shared loaders for the property series ("Bricks, Mortar and Money"). Reads data/ (see get_data.sh and data/SOURCES.md)."""
import json, re, numpy as np, pandas as pd
D = 'data/'
BOE = '../capitalism/data/boe_millennium.xlsx'          # Bank of England, A millennium of macroeconomic data, v3.1
POP = '../population/data/ukpopulationestimates18382025.xlsx'   # ONS population estimates, mid-1838 to mid-2025
OECD = '../productivity/data/oecd_hpi.csv'                 # OECD analytical house price indicators (annual)


def save(name, res):
    def conv(o):
        if isinstance(o, np.integer): return int(o)
        if isinstance(o, np.floating): return float(o)
        raise TypeError(type(o))
    json.dump(res, open(name, 'w'), indent=1, default=conv)
    for k, v in res.items(): print(f'{k}: {v}')


def _boe_sheet(sheet, first_data_row):
    d = pd.read_excel(BOE, sheet_name=sheet, header=None)
    yrs = pd.to_numeric(d.iloc[first_data_row:, 0], errors='coerce')
    body = d.iloc[first_data_row:, :].copy(); body.index = yrs
    body = body[body.index.notna()]; body.index = body.index.astype(int)
    return d, body.apply(pd.to_numeric, errors='coerce')


def boe_a1():
    """Headline annual series. Columns renamed to the ones used in this series."""
    d, b = _boe_sheet('A1. Headline series', 7)
    cols = {22: 'ngdp', 24: 'pop_uk_k', 25: 'pop_eng_k', 39: 'earnings_wk', 40: 'cpi', 44: 'bank_rate', 46: 'gilt10',
            48: 'mortgage_rate', 56: 'hpi', 58: 'secured_credit'}
    return b[list(cols)].rename(columns=cols)


def boe_a32():
    """Property prices and rents."""
    d, b = _boe_sheet('A32. Property prices & rent', 4)
    cols = {3: 'hpi_knoll', 8: 'hpi_nationwide', 19: 'build_cost_1939', 20: 'build_cost_1970', 24: 'comm_cap_growth',
            21: 'land_industrial', 22: 'land_commercial', 26: 'land_residential', 27: 'land_index', 28: 'land_agri'}
    return b[list(cols)].rename(columns=cols)


def boe_a65():
    """Household housing wealth and disposable income (ratio of housing wealth to disposable income in col 7)."""
    d, b = _boe_sheet('A65. Personal Sector Wealth', 3)
    return b[[26, 27, 11]].rename(columns={26: 'housing_wealth_mn', 27: 'housing_wealth_to_gdi', 11: 'gdi_mn'})


def oecd_gbr():
    d = pd.read_csv(OECD)
    g = d[d.REF_AREA == 'GBR'].pivot_table(index='TIME_PERIOD', columns='MEASURE', values='OBS_VALUE')
    g.index = g.index.astype(int)
    return g.rename(columns={'HPI': 'hpi', 'RHP': 'real_hpi', 'RPI': 'rent', 'HPI_RPI': 'price_rent', 'HPI_YDH': 'price_income'})


def oecd_all(measure='RHP'):
    d = pd.read_csv(OECD)
    g = d[d.MEASURE == measure].pivot_table(index='TIME_PERIOD', columns='REF_AREA', values='OBS_VALUE')
    g.index = g.index.astype(int); return g


def _pop_table(t):
    d = pd.read_excel(POP, sheet_name=t, header=None).iloc[2:, :2]
    d.columns = ['year', 'pop']
    d['year'] = d['year'].astype(str).str.extract(r'(\d{4})')[0]
    d = d.dropna().astype({'year': int}); d['pop'] = pd.to_numeric(d['pop'], errors='coerce')
    d = d.dropna().set_index('year')['pop'].sort_index()
    return d.where(d > 1e4, d * 1000)          # some early rows are in thousands


def population():
    """Mid-year population by nation. England before 1971 from the Bank of England's series; Wales before 1971 is
    England and Wales minus England."""
    ew = _pop_table('Table 7'); e = _pop_table('Table 10'); w = _pop_table('Table 12')
    s = _pop_table('Table 14'); ni = _pop_table('Table 17')
    a1 = boe_a1()
    e_old = a1['pop_eng_k'].dropna() * 1000
    e = pd.concat([e_old[e_old.index < 1971], e]).sort_index()
    w = pd.concat([(ew - e).dropna()[lambda x: x.index < 1971], w]).sort_index()
    df = pd.DataFrame({'england': e, 'wales': w, 'scotland': s, 'ni': ni, 'ew': ew})
    df['uk'] = df[['ew', 'scotland', 'ni']].sum(axis=1, min_count=3)
    return df


# Bank Rate at the end of each year, 2017-2026, from the Bank of England's Bank Rate history
# (https://www.bankofengland.co.uk/boeapps/database/Bank-Rate.asp; 2026 is the rate set on 5 November 2026).
BANK_RATE_END = {2017: 0.5, 2018: 0.75, 2019: 0.75, 2020: 0.1, 2021: 0.25, 2022: 3.5, 2023: 5.25, 2024: 4.75, 2025: 3.75, 2026: 4.0}


def _ons_series(path):
    d = pd.read_csv(path, header=None, names=['k', 'v'], skiprows=8)
    d = d[d.k.astype(str).str.fullmatch(r'\d{4}')]
    return pd.Series(pd.to_numeric(d.v).values, index=d.k.astype(int).values)


def macro():
    """Annual macro series 1845-2025: CPI (2015=100), house prices (nominal and real, 2015=100), average weekly earnings,
    Bank Rate (end-year), mortgage rate (to 2016). BoE millennium data to 2016, extended with ONS CPIH (L522),
    ONS average weekly earnings (KAB9) and OECD nominal house prices."""
    a = boe_a1().copy()
    cpih = _ons_series('../productivity/data/ons_l522.csv'); awe = _ons_series('../productivity/data/ons_kab9.csv')
    o = oecd_gbr()
    idx = range(a.index.min(), 2026); a = a.reindex(idx)
    for y in range(2017, 2026):
        a.loc[y, 'cpi'] = a.loc[y - 1, 'cpi'] * cpih[y] / cpih[y - 1]
        a.loc[y, 'earnings_wk'] = a.loc[y - 1, 'earnings_wk'] * awe[y] / awe[y - 1]
        a.loc[y, 'hpi'] = a.loc[y - 1, 'hpi'] * o.loc[y, 'hpi'] / o.loc[y - 1, 'hpi']
        a.loc[y, 'bank_rate'] = BANK_RATE_END[y]
    a['inflation'] = 100 * a.cpi.pct_change()
    a['real_hpi'] = a.hpi / a.cpi * 100
    a['real_hpi'] = 100 * a.real_hpi / a.real_hpi.loc[2015]
    a['price_earnings'] = a.hpi / a.earnings_wk
    return a
