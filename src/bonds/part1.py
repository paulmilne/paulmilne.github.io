# Bonds, Part 1: what a bond is and why it exists. Figures and numbers for economics/bonds-1-origins/.
# Inputs (run get_data.sh first): Schmelzing (2020) BoE SWP 845 data; Bank of England Millennium of Macroeconomic Data
# (sheets A29 national debt and A31 interest rates); US Treasury Historical Debt Outstanding; MeasuringWorth US GDP;
# FRED (GDP, debt held by the public, Fed and foreign holdings of Treasuries, OECD 10-year gilt yield); ONS HF6X;
# and the Part 5 inputs (MeasuringWorth, Shiller, GS10) for the US long-term yield.
import json, os, numpy as np, pandas as pd, openpyxl, xlrd
from style import *
import matplotlib.dates as mdates
P = '../../economics/bonds-1-origins/'; os.makedirs(P, exist_ok=True)
D = 'data/'
BOE = '../capitalism/data/boe_millennium.xlsx'

def fred(s):
    x = pd.read_csv(D + f'fred_{s}.csv', na_values='.', parse_dates=[0]); x = x.set_index(x.columns[0]).iloc[:, 0].dropna()
    return x.astype(float)
def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None
R = {}

# ---------- Schmelzing: eight centuries of real rates ----------
wb = openpyxl.load_workbook(D + 'schmelzing_swp845.xlsx', read_only=True, data_only=True)
rows = list(wb['II. Headline series'].iter_rows(values_only=True))
sch = pd.DataFrame([(int(r[0]), num(r[4]), num(r[7]), num(r[2]), num(r[5]), num(r[12]), num(r[15])) for r in rows
                    if isinstance(r[0], (int, float)) and 1300 < r[0] < 2100],
                   columns=['year', 'global_real_7y', 'safe_real_7y', 'global_nom_7y', 'safe_nom_7y', 'global_real', 'safe_real']).set_index('year')
def slope(s):
    s = s.dropna(); b = np.polyfit(s.index.values, s.values, 1)[0]; return round(float(b * 100), 2)   # basis points a year
R['schmelzing'] = {'first_year': int(sch.global_real_7y.dropna().index.min()), 'last_year': int(sch.index.max()),
                   'trend_bp_per_year_global': slope(sch.global_real), 'trend_bp_per_year_safe': slope(sch.safe_real),
                   'safe_nom_7y': {str(y): round(float(sch.safe_nom_7y[y]), 2) for y in (1320, 1400, 1500, 1600, 1650, 1700, 1750, 1800, 1900, 2000, 2018) if pd.notna(sch.safe_nom_7y.get(y))},
                   'safe_real_7y': {str(y): round(float(sch.safe_real_7y[y]), 2) for y in (1320, 1400, 1500, 1600, 1650, 1700, 1750, 1800, 1900, 2000, 2018) if pd.notna(sch.safe_real_7y.get(y))},
                   'global_real_7y_mean_by_century': {f'{c}s': round(float(sch.global_real_7y.loc[c:c + 99].mean()), 2) for c in range(1300, 2001, 100)}}

# ---------- UK national debt and long-term yields (Bank of England millennium dataset) ----------
bw = openpyxl.load_workbook(BOE, read_only=True, data_only=True)
a29 = list(bw['A29. The National Debt'].iter_rows(values_only=True))
uk_debt = {}
for r in a29[6:]:
    lab = r[0]
    if isinstance(lab, str) and '/' in lab and lab[:4].isdigit():
        y = int(lab[:4]) + 1                                    # financial year 1702/03 -> 1703 (end of year)
        v = num(r[41])
        if v is not None: uk_debt[y] = v
uk_debt = pd.Series(uk_debt).sort_index()
ons = pd.read_csv(D + 'ons_hf6x.csv', header=None, skiprows=8, names=['p', 'v'])
ons = ons[ons.p.str.match(r'^\d{4} MAR$')]; ons = pd.Series(ons.v.astype(float).values, index=ons.p.str[:4].astype(int))
last_boe = int(uk_debt.index.max())
uk_debt = pd.concat([uk_debt, ons.loc[last_boe + 1:]]).sort_index()
a31 = list(bw['A31. Interest rates & asset ps '].iter_rows(values_only=True))
uk_long = {}
for r in a31[7:]:
    y = num(r[0])
    if y and 1600 < y < 2100 and num(r[19]) is not None: uk_long[int(y)] = num(r[19])
uk_long = pd.Series(uk_long).sort_index()
gilt = fred('IRLTLT01GBM156N'); ga = gilt.groupby(gilt.index.year).mean()
uk_long = pd.concat([uk_long, ga.loc[int(uk_long.index.max()) + 1:]]).sort_index()

# ---------- US federal debt (Treasury) over nominal GDP ----------
dj = json.load(open(D + 'us_debt_outstanding.json'))['data']
us_d = pd.Series({int(d['record_calendar_year']): float(d['debt_outstanding_amt']) for d in dj}).sort_index()   # dollars
mwg = pd.read_html(D + 'measuringworth_usgdp.html')[0].iloc[2:, :2]; mwg.columns = ['y', 'g']
mwg = mwg[mwg.y.astype(str).str.match(r'^\d{4}$')]; us_g = pd.Series(mwg.g.astype(float).values * 1e6, index=mwg.y.astype(int))
fg = fred('GDP'); fga = fg.groupby(fg.index.year).mean() * 1e9
us_g = pd.concat([us_g.loc[:1946], fga.loc[1947:]]).sort_index()
us_debt = (us_d / us_g * 100).dropna()
R['us_debt_gdp'] = {str(y): round(float(us_debt[y]), 1) for y in (1791, 1800, 1835, 1860, 1866, 1916, 1919, 1929, 1946, 1974, 2000, 2007, 2020, int(us_debt.index.max())) if y in us_debt}
R['us_debt_gdp_note'] = 'Total public debt outstanding at fiscal-year end (Treasury) over calendar-year nominal GDP (MeasuringWorth to 1946, BEA via FRED from 1947; 2026 = average of first three quarters).'
R['us_debt_peak_1946'] = round(float(us_debt.loc[1940:1950].max()), 1)
R['us_debt_min_1835'] = {'year': int(us_debt.loc[1830:1840].idxmin()), 'value': round(float(us_debt.loc[1830:1840].min()), 3)}
R['uk_debt_gdp'] = {str(y): round(float(uk_debt[y]), 1) for y in (1693, 1700, 1715, 1750, 1764, 1784, 1815, 1819, 1822, 1850, 1900, 1914, 1919, 1923, 1939, 1946, 1947, 1975, 1991, 2007, 2016, 2020, 2021, 2026) if y in uk_debt}
R['uk_debt_peak_napoleonic'] = {'year': int(uk_debt.loc[1800:1840].idxmax()), 'value': round(float(uk_debt.loc[1800:1840].max()), 1)}
R['uk_debt_peak_ww'] = {'year': int(uk_debt.loc[1940:1960].idxmax()), 'value': round(float(uk_debt.loc[1940:1960].max()), 1)}
R['uk_debt_ww1'] = {'year': int(uk_debt.loc[1915:1935].idxmax()), 'value': round(float(uk_debt.loc[1915:1935].max()), 1)}
R['uk_debt_min_postwar'] = {'year': int(uk_debt.loc[1960:2010].idxmin()), 'value': round(float(uk_debt.loc[1960:2010].min()), 1)}
R['uk_debt_min_1900s'] = {'year': int(uk_debt.loc[1850:1914].idxmin()), 'value': round(float(uk_debt.loc[1850:1914].min()), 1)}
R['uk_long'] = {str(y): round(float(uk_long[y]), 2) for y in (1703, 1710, 1720, 1730, 1750, 1752, 1760, 1782, 1797, 1798, 1815, 1850, 1897, 1900, 1913, 1920, 1946, 1974, 2000, 2020, 2026) if y in uk_long}
R['uk_long_mean'] = {'1703-1750': round(float(uk_long.loc[1703:1750].mean()), 2), '1751-1913': round(float(uk_long.loc[1751:1913].mean()), 2),
                     '1914-2026': round(float(uk_long.loc[1914:2026].mean()), 2)}
R['uk_long_napoleonic_max'] = {'year': int(uk_long.loc[1790:1820].idxmax()), 'value': round(float(uk_long.loc[1790:1820].max()), 2)}
R['uk_long_min_pre1950'] = {'year': int(uk_long.loc[1850:1950].idxmin()), 'value': round(float(uk_long.loc[1850:1950].min()), 2)}
R['uk_long_max'] = {'year': int(uk_long.idxmax()), 'value': round(float(uk_long.max()), 2)}

# US long yield (as in Part 5): MeasuringWorth to 1861, Shiller 1871-1952, GS10 from 1953, annual averages
t = pd.read_html(D + 'measuringworth_long.html')[1]; t.columns = t.iloc[0]; t = t[1:]; t = t.set_index(t.columns[0]); t.index = t.index.astype(int)
mw_us = t.iloc[:, 0].astype(float).loc[1798:1861].dropna()
sh = xlrd.open_workbook(D + 'shiller_ie_data.xls').sheet_by_name('Data')
srows = [sh.row_values(r)[:7] for r in range(8, sh.nrows)]
shl = pd.Series({int(r[0]): None for r in srows if isinstance(r[0], float)})
shm = pd.DataFrame([(int(r[0]), float(r[6])) for r in srows if isinstance(r[0], float) and r[6] != ''], columns=['y', 'v']).groupby('y').v.mean()
gs = fred('GS10'); gsa = gs.groupby(gs.index.year).mean()
us_long = pd.concat([mw_us, pd.Series(np.nan, index=range(1862, 1871)), shm.loc[1871:1952], gsa.loc[1953:]]).sort_index()

# ---------- who holds US Treasuries ----------
pub, tot = fred('FYGFDPUN') / 1e3, fred('GFDEBTN') / 1e3          # $bn
fed, frn = fred('FDHBFRBN'), fred('FDHBFIN')
h = pd.concat({'total': tot, 'public': pub, 'fed': fed, 'foreign': frn}, axis=1).dropna()
h['intragov'] = h.total - h.public; h['domestic'] = h.public - h.fed - h.foreign
sh_ = h[['intragov', 'fed', 'foreign', 'domestic']].div(h.total, axis=0) * 100
def hrow(d):
    r = h.loc[d]; s = sh_.loc[d]
    return {'date': str(d.date()), 'total_bn': round(float(r.total)), 'public_bn': round(float(r.public)), 'fed_bn': round(float(r.fed)),
            'foreign_bn': round(float(r.foreign)), 'domestic_bn': round(float(r.domestic)), 'intragov_bn': round(float(r.intragov)),
            'share_fed': round(float(s.fed), 1), 'share_foreign': round(float(s.foreign), 1), 'share_domestic': round(float(s.domestic), 1),
            'share_intragov': round(float(s.intragov), 1),
            'foreign_share_of_public': round(float(r.foreign / r.public * 100), 1), 'fed_share_of_public': round(float(r.fed / r.public * 100), 1)}
R['holders'] = {k: hrow(h.index[h.index <= pd.Timestamp(d)][-1]) for k, d in [('1970', '1970-12-31'), ('1990', '1990-12-31'), ('2000', '2000-12-31'),
                                                                                ('2008', '2008-12-31'), ('2014', '2014-12-31'), ('2021', '2021-12-31'), ('latest', '2100-01-01')]}
R['holders']['foreign_share_of_public_peak'] = {'date': str((h.foreign / h.public).idxmax().date()), 'value': round(float((h.foreign / h.public).max() * 100), 1)}
json.dump(R, open('part1_results.json', 'w'), indent=1)

# ---------- figures ----------
# Figure 1: anatomy of four bonds
fig, axs = plt.subplots(1, 4, figsize=(12.5, 3.4), sharey=True)
n = 10; c = 5
cases = [('Coupon (bullet) bond\n5% coupon, 10 years', [c] * (n - 1) + [100 + c]),
         ('Zero-coupon bond\n10 years', [0] * (n - 1) + [100]),
         ('Perpetual bond (consol)\n5% coupon, no maturity', [c] * n),
         ('Amortising bond (annuity)\nlevel payments, 10 years', [100 * 0.05 / (1 - 1.05 ** -10)] * n)]
for ax, (title, cf) in zip(axs, cases):
    x = np.arange(1, n + 1)
    ax.bar(0, -100, color=RD, width=.6); ax.bar(x, cf, color=C1, width=.6)
    if 'Perpetual' in title: ax.text(n + .6, c + 3, '... for ever', fontsize=8, color=C1, ha='right')
    ax.axhline(0, color=GR, lw=.6); ax.set_title(title, fontsize=9); ax.set_xticks([0, 5, 10]); ax.set_xlabel('year')
    ax.set_ylim(-110, 115)
axs[0].set_ylabel('cash flow to the lender\n(per 100 lent)')
axs[0].text(0.4, -104, 'price paid', fontsize=7.5, color=RD)
fig.tight_layout(); fig.savefig(P + 'fig_anatomy.png'); plt.close(fig)

# Figure 2: eight centuries of real rates
ERAS = [(1311, 1508, 'Italian city-states', '#efe7d4'), (1509, 1598, 'Spain', '#f6dccf'), (1599, 1702, 'Holland', '#e4efdc'),
        (1703, 1918, 'Britain', '#dbe8f3'), (1919, 1961, 'US', '#ece0f2'), (1962, 1980, 'Germany', '#eeeeee'), (1981, 2018, 'US', '#ece0f2')]
fig, ax = plt.subplots(figsize=(12, 4.8))
for a, b, lab, col in ERAS:
    ax.axvspan(a, b + 1, color=col, lw=0, zorder=0)
    ax.text((a + b) / 2, 31, lab, ha='center', va='top', fontsize=7.2, color='#555', rotation=0 if b - a > 40 else 90)
ax.plot(sch.index, sch.global_real_7y, color=GR, lw=.9, label='global real rate (GDP-weighted, 7-year average)')
ax.plot(sch.index, sch.safe_real_7y, color=C1, lw=1.3, label="the 'safe asset provider' (7-year average)")
s = sch.safe_real.dropna(); b = np.polyfit(s.index, s.values, 1)
ax.plot(s.index, np.polyval(b, s.index), color=RD, lw=1, ls='--', label=f'trend in the safe-asset rate: {b[0] * 100:.2f} basis points a year')
ax.axhline(0, color=GR, lw=.6); ax.set_ylim(-12, 32); ax.set_xlim(1310, 2020)
ax.set_ylabel('real long-term interest rate, %'); ax.legend(loc='upper right', bbox_to_anchor=(1, .86), fontsize=8)
ax.set_title('Eight centuries of real interest rates on government debt, 1317–2018', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_centuries.png'); plt.close(fig)

# Figure 3: wars, debt and the price of credit
fig, (ax, bx) = plt.subplots(2, 1, figsize=(12, 7.2), sharex=True, gridspec_kw={'height_ratios': [1.5, 1]})
WARS = [(1702, 1713, 'Spanish\nSuccession'), (1756, 1763, 'Seven\nYears'), (1775, 1783, 'American\nIndependence'),
        (1793, 1815, 'French and\nNapoleonic'), (1861, 1865, 'US Civil\nWar'), (1914, 1918, 'WWI'), (1939, 1945, 'WWII')]
for a, b2, lab in WARS:
    for z in (ax, bx): z.axvspan(a, b2 + 1, color='#eeeeee', lw=0, zorder=0)
    ax.text((a + b2 + 1) / 2, 292, lab, ha='center', va='top', fontsize=6.8, color='#555')
ax.plot(uk_debt.index, uk_debt.values, color=C2, lw=1.4, label='United Kingdom: national debt, % of GDP')
ax.plot(us_debt.index, us_debt.values, color=C1, lw=1.4, label='United States: federal debt, % of GDP')
ax.set_ylabel('% of GDP'); ax.set_ylim(0, 300); ax.legend(loc='upper left', bbox_to_anchor=(0.0, .8), fontsize=8)
ax.set_title('Wars built the bond markets: government debt and long-term yields, 1700–2026 (grey: major wars)', fontsize=10)
bx.plot(uk_long.index, uk_long.values, color=C2, lw=1.1, label='UK: consols to 2016, then 10-year gilt')
bx.plot(us_long.index, us_long.values, color=C1, lw=1.1, label='US: long-term government yield (as in Part 5)')
bx.set_ylabel('long-term yield, %'); bx.set_ylim(0, 16); bx.legend(loc='upper left', fontsize=8); bx.set_xlim(1698, 2030)
fig.tight_layout(); fig.savefig(P + 'fig_wars.png'); plt.close(fig)

# Figure 4: who holds US Treasuries
fig, ax = plt.subplots(figsize=(12, 4.6))
ax.stackplot(sh_.index, sh_.domestic, sh_.foreign, sh_.fed, sh_.intragov, colors=[C3, C2, C1, '#bbbbbb'], alpha=.8,
             labels=['US private investors (banks, funds, pensions, insurers, households, states)', 'foreign investors (official and private)',
                     'Federal Reserve', 'federal government accounts (e.g. Social Security trust funds)'])
ax.set_ylim(0, 100); ax.set_ylabel('% of total federal debt'); ax.legend(loc='upper left', fontsize=7.5, bbox_to_anchor=(0, -.08), ncol=2, frameon=False)
ax.set_title('Who holds US federal debt, 1970–2026', fontsize=10)
ax.xaxis.set_major_locator(mdates.YearLocator(5)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y')); ax.set_xlim(sh_.index[0], sh_.index[-1])
fig.tight_layout(); fig.savefig(P + 'fig_holders.png'); plt.close(fig)
print(json.dumps(R, indent=1))
