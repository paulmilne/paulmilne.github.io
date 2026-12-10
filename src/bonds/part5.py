# Bonds, Part 5: the US ten-year yield. Figures and numbers for economics/bonds-5-the-ten-year/.
# Inputs (run get_data.sh first): FRED series, Shiller's ie_data.xls (long rate and CPI before 1953),
# MeasuringWorth US long-term rate (US government securities, 1798-1861), NY Fed ACM term premium.
import json, os, numpy as np, pandas as pd, xlrd
from style import *
import matplotlib.dates as mdates
P = '../../economics/bonds-5-the-ten-year/'; os.makedirs(P, exist_ok=True)
D = 'data/'

def fred(s):
    x = pd.read_csv(D + f'fred_{s}.csv', na_values='.', parse_dates=[0]); x = x.set_index(x.columns[0]).iloc[:, 0].dropna()
    return x.astype(float)

# ---------- assemble the long series ----------
# MeasuringWorth: first table UK, second US; first data column = contemporary series. US 1798-1861 = US government securities.
t = pd.read_html(D + 'measuringworth_long.html')
def mw(i):
    x = t[i].copy(); x.columns = x.iloc[0]; x = x[1:]; x = x.set_index(x.columns[0]); x.index = x.index.astype(int)
    return x.iloc[:, 0].astype(float)
mw_us, mw_uk = mw(1).loc[1798:1861].dropna(), mw(0).dropna()
# Shiller monthly long rate and CPI (used before April 1953 only)
sh = xlrd.open_workbook(D + 'shiller_ie_data.xls').sheet_by_name('Data')
rows = [sh.row_values(r)[:7] for r in range(8, sh.nrows)]
rows = [r for r in rows if isinstance(r[0], float) and r[6] != '' and r[4] != '']
def sdate(v):
    y = int(v); m = int(round((v - y) * 100)); return pd.Timestamp(y, m if m else 10, 1)
shl = pd.Series({sdate(r[0]): float(r[6]) for r in rows}).sort_index()
shc = pd.Series({sdate(r[0]): float(r[4]) for r in rows}).sort_index()
gs10 = fred('GS10'); dgs10 = fred('DGS10')
mon = pd.concat([shl[:'1953-03-01'], gs10]).sort_index()
mon[pd.Timestamp('2026-12-01')] = dgs10['2026-12-01':].mean()      # December 2026 to date, from the daily series
cpi = fred('CPIAUCSL')
infl = pd.concat([(shc.pct_change(12) * 100)[:'1947-12-01'], (cpi.pct_change(12) * 100)['1948-01-01':]]).dropna()
ann = mon.groupby(mon.index.year).mean()
ann_infl = infl.groupby(infl.index.year).mean()

R = {}
R['latest'] = {'dgs10_date': str(dgs10.index[-1].date()), 'dgs10': float(dgs10.iloc[-1]), 'gs10_last_month': str(gs10.index[-1].date()), 'gs10_last': float(gs10.iloc[-1])}
pk = dgs10.idxmax(); lo = dgs10.idxmin()
R['daily_peak'] = {'date': str(pk.date()), 'value': float(dgs10[pk])}
R['daily_low'] = {'date': str(lo.date()), 'value': float(dgs10[lo])}
R['monthly_peak'] = {'date': str(gs10.idxmax().date()), 'value': float(gs10.max())}
R['monthly_low'] = {'date': str(gs10.idxmin().date()), 'value': float(gs10.min())}
d26 = dgs10['2026']; R['y2026'] = {'max_date': str(d26.idxmax().date()), 'max': float(d26.max()), 'min_date': str(d26.idxmin().date()), 'min': float(d26.min())}
prev = dgs10[:'2025-12-31']; above = prev[prev >= d26.max()]
R['y2026']['max_highest_since'] = str(above.index[-1].date()) if len(above) else None
R['mw_us'] = {str(y): float(mw_us[y]) for y in (1798, 1800, 1812, 1813, 1814, 1815, 1820, 1830, 1840, 1850, 1857, 1860, 1861) if y in mw_us}
R['mw_us_mean_1798_1861'] = round(float(mw_us.mean()), 2)
R['mw_uk_mean_1798_1861'] = round(float(mw_uk.loc[1798:1861].mean()), 2)
R['shiller_annual'] = {str(y): round(float(ann[y]), 2) for y in (1871, 1880, 1899, 1913, 1920, 1929, 1932, 1941, 1946, 1950, 1952)}
R['shiller_min_pre1953'] = {'date': str(shl[:'1953-03-01'].idxmin().date()), 'value': round(float(shl[:'1953-03-01'].min()), 2)}

ERAS = [(1871, 1913, 'Classical gold standard'), (1914, 1941, 'Wars and depression'), (1942, 1951, 'The wartime peg'),
        (1952, 1965, 'After the Accord'), (1966, 1981, 'The Great Inflation'), (1982, 2007, 'The great bond rally'),
        (2008, 2021, 'Zero rates and QE'), (2022, 2026, 'Inflation returns')]
R['eras'] = []
for a, b, lab in ERAS:
    y = ann.loc[a:b]; i = ann_infl.loc[a:b]
    R['eras'].append({'from': a, 'to': b, 'label': lab, 'mean_yield': round(float(y.mean()), 2), 'min': round(float(y.min()), 2),
                      'max': round(float(y.max()), 2), 'mean_infl': round(float(i.mean()), 2), 'mean_real_expost': round(float((y - i).mean()), 2),
                      'start': round(float(y.iloc[0]), 2), 'end': round(float(y.iloc[-1]), 2)})
def at(s, d): return round(float(s[:d].iloc[-1]), 2)
R['episodes'] = {
    'peg_1942_1951_max_monthly': round(float(mon['1942-05-01':'1951-03-01'].max()), 2),
    'gs10_1953_04': float(gs10.iloc[0]), 'gs10_1965_01': float(gs10['1965-01-01']),
    'dgs10_1979_10_05': at(dgs10, '1979-10-05'), 'dgs10_1980_q1_max': round(float(dgs10['1980-01-01':'1980-03-31'].max()), 2),
    'cpi_peak_1980': round(float(infl['1979-01-01':'1981-12-01'].max()), 1), 'cpi_peak_1980_date': str(infl['1979-01-01':'1981-12-01'].idxmax().date()),
    'infl_1981_09': round(float(infl['1981-09-01']), 1), 'infl_1983_06': round(float(infl['1983-06-01']), 1), 'gs10_1983_06': float(gs10['1983-06-01']),
    'dgs10_1993_min': round(float(dgs10['1993'].min()), 2), 'dgs10_1994_max': round(float(dgs10['1994'].max()), 2),
    'dgs10_2000_max': round(float(dgs10['2000'].max()), 2),
    'dgs10_2004_06_30': at(dgs10, '2004-06-30'), 'dgs10_2005_06_min': round(float(dgs10['2005-01-01':'2005-06-30'].min()), 2),
    'dgs10_2007_max': round(float(dgs10['2007'].max()), 2), 'dgs10_2008_min': round(float(dgs10['2008'].min()), 2),
    'dgs10_2012_min': round(float(dgs10['2012'].min()), 2), 'dgs10_2012_min_date': str(dgs10['2012'].idxmin().date()),
    'dgs10_2013_05_21': at(dgs10, '2013-05-21'), 'dgs10_2013_12_31': at(dgs10, '2013-12-31'),
    'dgs10_2018_max': round(float(dgs10['2018'].max()), 2),
    'dgs10_2020_03_09': at(dgs10, '2020-03-09'), 'dgs10_2020_03_18': at(dgs10, '2020-03-18'),
    'dgs10_2021_12_31': at(dgs10, '2021-12-31'), 'dgs10_2022_max': round(float(dgs10['2022'].max()), 2), 'dgs10_2022_max_date': str(dgs10['2022'].idxmax().date()),
    'dgs10_2023_spring_min': round(float(dgs10['2023-03-01':'2023-06-30'].min()), 2), 'dgs10_2023_10_19': at(dgs10, '2023-10-19'),
    'dgs10_2023_12_27': at(dgs10, '2023-12-27'),
    'dgs10_2025_04_04': at(dgs10, '2025-04-04'), 'dgs10_2025_04_11': at(dgs10, '2025-04-11'),
    'dgs10_2026_02_27': at(dgs10, '2026-02-27'), 'dgs10_2026_09_14': at(dgs10, '2026-09-14'),
    'cpi_peak_2022': round(float(infl['2021-01-01':'2023-12-01'].max()), 1), 'cpi_peak_2022_date': str(infl['2021-01-01':'2023-12-01'].idxmax().date()),
    'cpi_latest': round(float(infl.iloc[-1]), 1), 'cpi_latest_date': str(infl.index[-1].date()),
    'cpi_2026_02': round(float(infl['2026-02-01']), 1),
}
R['rally'] = {'from': R['monthly_peak'], 'to': R['monthly_low'], 'years': round((gs10.idxmin() - gs10.idxmax()).days / 365.25, 1)}

# ---------- decompositions ----------
def acm_sheet(n):
    a = pd.read_excel(D + 'acm_term_premium.xls', sheet_name=n, engine='xlrd')
    a['DATE'] = pd.to_datetime(a['DATE'], format='%d-%b-%Y'); return a.set_index('DATE')
acm, acmm = acm_sheet('ACM Daily'), acm_sheet('ACM Monthly')
tp, rn, fy = acmm['ACMTP10'], acmm['ACMRNY10'], acmm['ACMY10']
R['acm'] = {'tp_max': round(float(tp.max()), 2), 'tp_max_date': str(tp.idxmax().date()), 'tp_min': round(float(tp.min()), 2),
            'tp_min_date': str(tp.idxmin().date()), 'tp_latest': round(float(acm['ACMTP10'].iloc[-1]), 2), 'latest_date': str(acm.index[-1].date()),
            'rn_latest': round(float(acm['ACMRNY10'].iloc[-1]), 2),
            'neg_months_2015_2021': int((tp['2015':'2021'] < 0).sum()), 'months_2015_2021': int(len(tp['2015':'2021'])),
            'tp_mean_1961_2007': round(float(tp[:'2007'].mean()), 2), 'tp_mean_2008_2021': round(float(tp['2008':'2021'].mean()), 2),
            'tp_1981_09': round(float(tp['1981-09'].iloc[0]), 2), 'rn_1981_09': round(float(rn['1981-09'].iloc[0]), 2)}
def acmd(d): return acm.loc[:d].iloc[-1]
for k, d in [('a_2004_06_30', '2004-06-30'), ('a_2005_06_30', '2005-06-30'), ('a_2023_07_31', '2023-07-31'), ('a_2023_10_19', '2023-10-19'),
             ('a_2023_12_29', '2023-12-29'), ('a_2026_02_27', '2026-02-27'), ('a_2026_10_05', '2026-10-05')]:
    r = acmd(d); R['acm'][k] = {'y': round(float(r['ACMY10']), 2), 'rn': round(float(r['ACMRNY10']), 2), 'tp': round(float(r['ACMTP10']), 2)}
real, be, kw, dgs2 = fred('DFII10'), fred('T10YIE'), fred('THREEFYTP10'), fred('DGS2')
def v(s, d): return round(float(s[:d].iloc[-1]), 2)
end = R['latest']['dgs10_date']
R['shock_2026'] = {k: {'feb27': v(s, '2026-02-27'), 'oct05': v(s, '2026-10-05'), 'latest': v(s, end), 'latest_date': str(s[:end].index[-1].date())} for k, s in
                   [('ten', dgs10), ('two', dgs2), ('real', real), ('breakeven', be), ('kw_tp', kw), ('acm_tp', acm['ACMTP10']), ('acm_rn', acm['ACMRNY10'])]}
for k in R['shock_2026']:
    R['shock_2026'][k]['chg_latest'] = round(R['shock_2026'][k]['latest'] - R['shock_2026'][k]['feb27'], 2)
    R['shock_2026'][k]['chg_peak'] = round(R['shock_2026'][k]['oct05'] - R['shock_2026'][k]['feb27'], 2)
r26 = float(real['2026'].max()); rprev = real[:'2025-12-31']
R['tips'] = {'real_min': round(float(real.min()), 2), 'real_min_date': str(real.idxmin().date()), 'be_max': round(float(be.max()), 2),
             'be_max_date': str(be.idxmax().date()), 'be_min': round(float(be.min()), 2), 'be_min_date': str(be.idxmin().date()),
             'real_2021_12_31': v(real, '2021-12-31'), 'real_2022_max': round(float(real['2022'].max()), 2),
             'be_2022_max': round(float(be['2022'].max()), 2), 'be_2022_max_date': str(be['2022'].idxmax().date()),
             'real_latest': v(real, end), 'be_latest': round(float(be.iloc[-1]), 2), 'be_latest_date': str(be.index[-1].date()),
             'real_2026_max': round(r26, 2), 'real_2026_max_date': str(real['2026'].idxmax().date()),
             'real_2026_max_highest_since': str(rprev[rprev >= r26].index[-1].date()) if (rprev >= r26).any() else 'start of series (2003)',
             'be_mean_2003_2026': round(float(be.mean()), 2), 'be_sd_2003_2026': round(float(be.std()), 2)}

# ---------- yield curve and recessions ----------
tb3 = fred('TB3MS'); rec = fred('USREC')
spr = (pd.concat([shl['1934-01-01':'1953-03-01'], gs10]).sort_index() - tb3).dropna()['1934-01-01':]
recs = []; inr = False
for d, x in rec['1934-01-01':].items():
    if x == 1 and not inr: st = d; inr = True
    if x == 0 and inr: recs.append((st, d)); inr = False
if inr: recs.append((st, rec.index[-1]))
lead = []
for s, e in recs:
    if s < pd.Timestamp('1955-01-01'): continue
    w = spr[s - pd.DateOffset(months=24):s]; inv = w[w < 0]
    lead.append({'recession_start': str(s.date()), 'first_inversion_within_24m': str(inv.index[0].date()) if len(inv) else None,
                 'lead_months': int((s.year - inv.index[0].year) * 12 + s.month - inv.index[0].month) if len(inv) else None})
R['curve'] = {'recessions': lead}
neg = spr[spr < 0]; eps = []; prevd = None
for d in neg.index:
    if prevd is None or (d.year - prevd.year) * 12 + d.month - prevd.month > 1: eps.append([d, d])
    else: eps[-1][1] = d
    prevd = d
R['curve']['inversions_since_1955'] = [{'start': str(a.date()), 'end': str(b.date()), 'months': (b.year - a.year) * 12 + b.month - a.month + 1,
                                        'min': round(float(spr[a:b].min()), 2)} for a, b in eps if a >= pd.Timestamp('1955-01-01')]
R['curve']['latest'] = {'date': str(spr.index[-1].date()), 'spread': round(float(spr.iloc[-1]), 2)}
R['curve']['last_recession'] = [str(recs[-1][0].date()), str(recs[-1][1].date())]
debt = fred('GFDEGDQ188S'); R['debt_gdp'] = {'latest': round(float(debt.iloc[-1]), 1), 'latest_date': str(debt.index[-1].date()),
                                             '2007q4': round(float(debt['2007-10-01']), 1), '1981q3': round(float(debt['1981-07-01']), 1)}
json.dump(R, open('part5_results.json', 'w'), indent=1)

# ---------- figures ----------
def shade_rec(ax, start):
    for s, e in recs:
        if e >= pd.Timestamp(start): ax.axvspan(max(s, pd.Timestamp(start)), e, color='#dddddd', lw=0, zorder=0)
yr = lambda y, m=1, d=1: pd.Timestamp(y, m, d)

# Figure 1: two centuries
fig, (ax, bx) = plt.subplots(2, 1, figsize=(12, 7.4), sharex=True, gridspec_kw={'height_ratios': [2.3, 1]})
ERA_BANDS = [(1798, 1861, 'Early republic', '#f4f0e6'), (1871, 1913, 'Gold standard', '#efe7d4'), (1942, 1951, 'Peg', '#e3e3e3'),
             (1966, 1981, 'Great\nInflation', '#f6dccf'), (1982, 2007, 'Great bond rally', '#dbe8f3'), (2008, 2021, 'Zero rates\nand QE', '#e4efdc')]
for a, b, lab, c in ERA_BANDS:
    for z in (ax, bx): z.axvspan(yr(a), yr(b, 12, 31), color=c, lw=0, zorder=0)
    ax.text(yr(a) + (yr(b, 12, 31) - yr(a)) / 2, 16.7, lab, ha='center', va='top', fontsize=7.5, color='#555')
xm = pd.to_datetime([f'{y}-07-01' for y in mw_us.index])
ax.plot(xm, mw_us.values, color=C1, lw=1.2, ls='--', label='US government securities, annual (MeasuringWorth), 1798–1861')
ax.plot(shl[:'1953-03-01'].index, shl[:'1953-03-01'].values, color=C1, lw=.9, label='long-term government bond yield, monthly (Shiller), 1871–1953')
ax.plot(gs10.index, gs10.values, color='k', lw=1.0, label='10-year Treasury yield, monthly (FRED GS10), 1953–2026')
ax.set_ylabel('yield, % a year'); ax.set_ylim(0, 17); ax.legend(loc='upper left', bbox_to_anchor=(0, .86), fontsize=7.5)
ax.set_title('US long-term government bond yield, 1798–2026', fontsize=10)
y1812 = mw_us.loc[1812:1815]
for d, val, txt, dy in [(yr(int(y1812.idxmax()), 7), y1812.max(), f'War of 1812: {y1812.max():.1f}%', 10),
                        (shl[:'1953-03-01'].idxmin(), shl[:'1953-03-01'].min(), f"{shl[:'1953-03-01'].idxmin():%b %Y}: {shl[:'1953-03-01'].min():.2f}%", -20), (yr(1981, 9), gs10['1981-09-01'], f"Sep 1981: {gs10['1981-09-01']:.2f}%", 0),
                        (yr(2020, 7), gs10['2020-07-01'], f"Jul 2020: {gs10['2020-07-01']:.2f}%", 0), (yr(2026, 12), mon.iloc[-1], f"Dec 2026: {dgs10.iloc[-1]:.2f}%", 22)]:
    off = {'Sep': (48, -4), 'Jul': (-66, 0)}.get(txt[:3], (0, dy))
    ax.annotate(txt, (d, val), xytext=off, textcoords='offset points', ha='center', va='center' if txt[:3] in ('Sep', 'Jul') else 'baseline', fontsize=7.5, arrowprops=dict(arrowstyle='-', color=GR, lw=.6))
ax.text(yr(1866, 6), 1.0, 'Civil War\n(no series)', ha='center', fontsize=7, color=GR)
bx.plot(infl.index, infl.values.clip(-15, 25), color=C2, lw=.7)
bx.axhline(0, color=GR, lw=.6); bx.set_ylim(-15, 25); bx.set_ylabel('CPI inflation,\n% on a year earlier')
bx.xaxis.set_major_locator(mdates.YearLocator(20)); bx.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
bx.set_xlim(yr(1795), yr(2029))
fig.tight_layout(); fig.savefig(P + 'fig_long.png'); plt.close(fig)

# Figure 2: since 1954, with the policy rate and inflation
ff = fred('FEDFUNDS')
fig, ax = plt.subplots(figsize=(12, 4.8))
shade_rec(ax, '1954-07-01')
ax.plot(ff.index, ff.values, color=C2, lw=.9, label='federal funds rate')
ax.plot(infl['1954-07-01':].index, infl['1954-07-01':].values, color=C3, lw=.9, label='CPI inflation, % on a year earlier')
ax.plot(gs10['1954-07-01':].index, gs10['1954-07-01':].values, color='k', lw=1.4, label='10-year Treasury yield')
ax.axhline(0, color=GR, lw=.6); ax.set_ylabel('% a year'); ax.legend(loc='upper right', fontsize=8)
ax.set_title('The 10-year yield, the policy rate and inflation, 1954–2026 (grey bands: NBER recessions)', fontsize=10)
ax.xaxis.set_major_locator(mdates.YearLocator(5)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y')); ax.set_xlim(yr(1954), yr(2027, 6))
fig.tight_layout(); fig.savefig(P + 'fig_drivers.png'); plt.close(fig)

# Figure 3: ACM decomposition
fig, (ax, bx) = plt.subplots(2, 1, figsize=(12, 6.2), sharex=True, gridspec_kw={'height_ratios': [1.7, 1]})
shade_rec(ax, '1961-06-01'); shade_rec(bx, '1961-06-01')
ax.plot(fy.index, fy.values, color='k', lw=1.2, label='10-year yield (model fit)')
ax.plot(rn.index, rn.values, color=C1, lw=1.0, label='expected average short rate over the next 10 years')
ax.set_ylabel('% a year'); ax.legend(loc='upper right', fontsize=8)
ax.set_title('Splitting the 10-year yield: expected short rates and the term premium (NY Fed ACM model), 1961–2026', fontsize=10)
bx.fill_between(tp.index, 0, tp.values, where=tp.values >= 0, color=C2, alpha=.6, lw=0)
bx.fill_between(tp.index, 0, tp.values, where=tp.values < 0, color=C3, alpha=.6, lw=0)
bx.axhline(0, color=GR, lw=.6); bx.set_ylabel('term premium,\npercentage points')
bx.xaxis.set_major_locator(mdates.YearLocator(5)); bx.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
fig.tight_layout(); fig.savefig(P + 'fig_acm.png'); plt.close(fig)

# Figure 4: real yield and breakeven, 2003-2026 (weekly averages)
w = pd.concat({'real': real, 'be': be, 'nom': dgs10}, axis=1)['2003-01-01':].resample('W').mean().dropna()
fig, ax = plt.subplots(figsize=(12, 4.6))
ax.fill_between(w.index, w.real, w.real + w.be, color=C2, alpha=.45, lw=0, label='breakeven inflation (nominal minus TIPS yield)')
ax.fill_between(w.index, 0, w.real, color=C1, alpha=.8, lw=0, label='real yield (10-year TIPS)')
ax.plot(w.index, w.nom, color='k', lw=1.0, label='10-year nominal yield')
ax.axhline(0, color=GR, lw=.6); ax.set_ylabel('% a year'); ax.legend(loc='upper center', fontsize=8)
ax.set_title('Real yield plus expected inflation: the 10-year yield split using inflation-protected bonds, 2003–2026', fontsize=10)
ax.xaxis.set_major_locator(mdates.YearLocator(2)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
fig.tight_layout(); fig.savefig(P + 'fig_tips.png'); plt.close(fig)

# Figure 5: the yield curve and recessions
fig, ax = plt.subplots(figsize=(12, 4.4))
shade_rec(ax, '1934-01-01')
ax.plot(spr.index, spr.values, color='k', lw=.9)
ax.fill_between(spr.index, 0, spr.values, where=spr.values < 0, color=RD, alpha=.7, lw=0, label='inverted: the 3-month bill yields more than the 10-year')
ax.axhline(0, color=GR, lw=.6); ax.set_ylabel('10-year minus 3-month,\npercentage points'); ax.legend(loc='lower left', fontsize=8)
ax.set_title('The slope of the yield curve and recessions, 1934–2026 (grey bands: NBER recessions)', fontsize=10)
ax.xaxis.set_major_locator(mdates.YearLocator(10)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
fig.tight_layout(); fig.savefig(P + 'fig_curve.png'); plt.close(fig)

# Figure 6: 2025-2026 in daily detail
s0 = '2025-01-01'
fig, (ax, bx) = plt.subplots(2, 1, figsize=(12, 6.6), sharex=True, gridspec_kw={'height_ratios': [1.4, 1]})
ax.plot(dgs10[s0:].index, dgs10[s0:].values, color='k', lw=1.2, label='10-year yield')
ax.plot(dgs2[s0:].index, dgs2[s0:].values, color=C2, lw=1.0, label='2-year yield')
ff_d = ff[s0:]; ax.step(ff_d.index, ff_d.values, where='post', color=GR, lw=.9, label='federal funds rate (monthly average)')
ax.set_ylabel('% a year'); ax.legend(loc='lower left', fontsize=8); ax.set_ylim(3.2, 5.6)
ax.set_title('2025–2026: tariffs, the Iran war and the first Fed rate rise since 2023', fontsize=10)
for d, txt, y in [('2025-04-04', 'Apr 2025:\ntariff sell-off', 5.5), ('2026-02-27', 'late Feb 2026:\nIran war begins', 5.5),
                  ('2026-04-07', 'Apr 7:\nceasefire', 5.05), ('2026-09-16', 'Sep 16:\nFed raises rates', 5.5), ('2026-10-05', f"Oct 5:\n{d26.max():.2f}% peak", 3.6)]:
    ax.axvline(pd.Timestamp(d), color=GR, lw=.6, ls=':')
    ax.text(pd.Timestamp(d), y, txt, fontsize=7.2, ha='center', va='top', color='#333', bbox=dict(fc='white', ec='none', alpha=.85, pad=1))
ww = pd.concat({'real': real, 'be': be}, axis=1)[s0:].dropna()
bx.plot(ww.index, ww.real, color=C1, lw=1.1, label='real yield (10-year TIPS)')
bx.plot(ww.index, ww.be, color=C2, lw=1.1, label='breakeven inflation')
kwd = kw[s0:]; bx.plot(kwd.index, kwd.values, color=PU, lw=1.0, label='term premium (Kim–Wright)')
acd = acm['ACMTP10'][s0:]; bx.plot(acd.index, acd.values, color=PU, lw=1.0, ls='--', label='term premium (ACM)')
bx.axvline(pd.Timestamp('2026-02-27'), color=GR, lw=.6, ls=':'); bx.axhline(0, color=GR, lw=.6)
bx.set_ylabel('% a year'); bx.legend(loc='upper left', fontsize=7.5, ncol=2)
bx.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10])); bx.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
fig.tight_layout(); fig.savefig(P + 'fig_2026.png'); plt.close(fig)
print(json.dumps(R, indent=1))
