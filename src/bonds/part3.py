# Bonds, Part 3: inflation, interest rates and policy. Figures and numbers for economics/bonds-3-inflation-and-policy/.
# Inputs (run get_data.sh first): FRED (OECD long-term yields and CPI inflation by country; GDPC1, GDPPOT, PCEPILFE,
# FEDFUNDS, GS10, TREAST, FYOIGDA188S, GDP, IRLTLT01JPM156N); NY Fed ACM term premium; Bank of England daily gilt yields.
import json, os, glob, numpy as np, pandas as pd
from style import *
import matplotlib.dates as mdates
P = '../../economics/bonds-3-inflation-and-policy/'; os.makedirs(P, exist_ok=True)
D = 'data/'
def fred(s):
    f = D + f'fred_{s}.csv'
    if not os.path.exists(f) or not open(f).read(16).startswith('observation'): return None
    x = pd.read_csv(f, na_values='.', parse_dates=[0]); x = x.set_index(x.columns[0]).iloc[:, 0].dropna()
    return x.astype(float)
R = {}

# ---------- 1. Fisher effect across countries, 2000-2024 ----------
NAMES = {'US': 'United States', 'GB': 'United Kingdom', 'DE': 'Germany', 'FR': 'France', 'IT': 'Italy', 'ES': 'Spain', 'NL': 'Netherlands',
         'BE': 'Belgium', 'AT': 'Austria', 'IE': 'Ireland', 'PT': 'Portugal', 'GR': 'Greece', 'FI': 'Finland', 'DK': 'Denmark', 'SE': 'Sweden',
         'NO': 'Norway', 'CH': 'Switzerland', 'JP': 'Japan', 'KR': 'South Korea', 'AU': 'Australia', 'NZ': 'New Zealand', 'CA': 'Canada',
         'MX': 'Mexico', 'CL': 'Chile', 'CO': 'Colombia', 'ZA': 'South Africa', 'CZ': 'Czechia', 'HU': 'Hungary', 'PL': 'Poland',
         'IS': 'Iceland', 'IL': 'Israel', 'TR': 'Turkey', 'IN': 'India', 'BR': 'Brazil', 'ID': 'Indonesia'}
rows = []
for c, name in NAMES.items():
    y, p = fred(f'IRLTLT01{c}M156N'), fred(f'CPALTT01{c}M659N')
    if y is None or p is None: continue
    y, p = y['2000':'2024'], p['2000':'2024']
    if len(y) < 240 or len(p) < 240: continue
    rows.append({'code': c, 'country': name, 'yield': round(float(y.mean()), 2), 'inflation': round(float(p.mean()), 2), 'months_yield': int(len(y))})
fx = pd.DataFrame(rows)
b, a = np.polyfit(fx.inflation, fx['yield'], 1); rho = float(np.corrcoef(fx.inflation, fx['yield'])[0, 1])
R['fisher'] = {'n_countries': int(len(fx)), 'slope': round(float(b), 2), 'intercept': round(float(a), 2), 'corr': round(rho, 2),
               'countries': fx.sort_values('inflation').to_dict('records')}

# ---------- 2. Taylor rule ----------
gdp, pot, core, ff = fred('GDPC1'), fred('GDPPOT'), fred('PCEPILFE'), fred('FEDFUNDS')
gap = ((gdp - pot) / pot * 100).dropna()
cq = core.resample('QS').mean(); infl = (cq / cq.shift(4) - 1) * 100
ffq = ff.resample('QS').mean()
T = pd.concat({'gap': gap, 'infl': infl, 'ff': ffq}, axis=1).dropna()['1987':]
T['taylor'] = 2 + T.infl + 0.5 * (T.infl - 2) + 0.5 * T.gap          # Taylor (1993): r* = 2, pi* = 2
T['taylor_low'] = T.taylor - 1.5                                     # with r* = 0.5
T['taylor_floor'] = T.taylor.clip(lower=0)
dev = T.ff - T.taylor
R['taylor'] = {'sample': [str(T.index[0].date()), str(T.index[-1].date())],
               'mean_abs_dev_1987_2007': round(float(dev['1987':'2007'].abs().mean()), 2),
               'corr_1987_2007': round(float(T.loc['1987':'2007', ['ff', 'taylor']].corr().iloc[0, 1]), 2),
               'max_shortfall': {'date': str(dev.idxmin().date()), 'ff': round(float(T.ff[dev.idxmin()]), 2), 'rule': round(float(T.taylor[dev.idxmin()]), 2),
                                 'infl': round(float(T.infl[dev.idxmin()]), 2), 'gap': round(float(T.gap[dev.idxmin()]), 2)},
               'q': {str(d.date()): {k: round(float(T.loc[d, k]), 2) for k in ('ff', 'taylor', 'taylor_low', 'infl', 'gap')}
                     for d in [pd.Timestamp(x) for x in ('2003-07-01', '2009-04-01', '2021-10-01', '2022-04-01', '2023-07-01', '2026-01-01')] if d in T.index},
               'latest': {'date': str(T.index[-1].date()), **{k: round(float(T.iloc[-1][k]), 2) for k in ('ff', 'taylor', 'taylor_low', 'infl', 'gap')}}}

# ---------- 3. QE: Fed Treasury holdings, 10-year yield, term premium ----------
tre = fred('TREAST') / 1e6                                              # $ trillion
gs10 = fred('GS10'); dgs10 = fred('DGS10')
acm = pd.read_excel(D + 'acm_term_premium.xls', sheet_name='ACM Monthly', engine='xlrd')
acm['DATE'] = pd.to_datetime(acm['DATE'], format='%d-%b-%Y'); acm = acm.set_index('DATE')
def at(s, d): return round(float(s[:d].iloc[-1]), 2)
R['qe'] = {'tre_2007': at(tre, '2007-12-31'), 'tre_2014_10': at(tre, '2014-10-31'), 'tre_2019_08': at(tre, '2019-08-31'),
           'tre_peak': {'date': str(tre.idxmax().date()), 'value': round(float(tre.max()), 2)}, 'tre_latest': {'date': str(tre.index[-1].date()), 'value': round(float(tre.iloc[-1]), 2)},
           'tp_2008_10': at(acm['ACMTP10'], '2008-10-31'), 'tp_2012_07': at(acm['ACMTP10'], '2012-07-31'), 'tp_2020_07': at(acm['ACMTP10'], '2020-07-31'),
           'tp_2022_10': at(acm['ACMTP10'], '2022-10-31')}
R['qe']['tre_min_since_peak'] = {'date': str(tre[tre.idxmax():].idxmin().date()), 'value': round(float(tre[tre.idxmax():].min()), 2)}

# ---------- 4. The 2022 gilt crisis ----------
g = pd.read_csv(D + 'boe_gilts_2022.csv'); g['DATE'] = pd.to_datetime(g['DATE'], format='%d %b %Y'); g = g.set_index('DATE').astype(float)
g.columns = ['10y', '20y']
def gv(c, d): return round(float(g.loc[:d, c].iloc[-1]), 2)
R['gilts'] = {c: {'sep21': gv(c, '2022-09-21'), 'sep22': gv(c, '2022-09-22'), 'sep23': gv(c, '2022-09-23'), 'sep27': gv(c, '2022-09-27'),
                  'sep28': gv(c, '2022-09-28'), 'oct12': gv(c, '2022-10-12'), 'oct31': gv(c, '2022-10-31'),
                  'max': round(float(g.loc['2022-09-01':'2022-11-30', c].max()), 2), 'max_date': str(g.loc['2022-09-01':'2022-11-30', c].idxmax().date())} for c in g.columns}
for c in g.columns:
    R['gilts'][c]['rise_sep21_to_sep27_bp'] = round((R['gilts'][c]['sep27'] - R['gilts'][c]['sep21']) * 100)
    R['gilts'][c]['fall_sep28_bp'] = round((R['gilts'][c]['sep28'] - R['gilts'][c]['sep27']) * 100)
d20 = g['20y'].diff() * 100
R['gilts']['20y_largest_daily_changes_bp'] = {str(k.date()): round(float(v)) for k, v in d20.abs().sort_values(ascending=False).head(5).items()}
R['gilts']['20y_daily_sd_jun_aug_bp'] = round(float(d20['2022-06-01':'2022-08-31'].std()), 1)

# ---------- 5. Japan: yield curve control ----------
jp = fred('IRLTLT01JPM156N')
R['japan'] = {'2016_08': at(jp, '2016-08-31'), 'mean_2016_10_to_2021_02': round(float(jp['2016-10':'2021-02'].mean()), 3),
              'range_2016_10_to_2021_02': [round(float(jp['2016-10':'2021-02'].min()), 3), round(float(jp['2016-10':'2021-02'].max()), 3)],
              '2022_12': at(jp, '2022-12-31'), '2023_10': at(jp, '2023-10-31'), '2024_03': at(jp, '2024-03-31'),
              'latest': {'date': str(jp.index[-1].date()), 'value': round(float(jp.iloc[-1]), 2)}, 'max_2026': round(float(jp['2026'].max()), 2),
              'max_2026_date': str(jp['2026'].idxmax().date())}

# ---------- 6. Fiscal arithmetic: interest burden and r - g ----------
ngdp = fred('GDP'); intq = fred('A091RC1Q027SBEA')       # federal government interest payments (NIPA, $bn SAAR)
intr = (intq / ngdp * 100).dropna()
ga = ngdp.groupby(ngdp.index.year).mean(); g_growth = (ga / ga.shift(1) - 1) * 100
ya = gs10.groupby(gs10.index.year).mean()
rg = (ya - g_growth).dropna().loc[1954:]
ia = intr.groupby(intr.index.year).mean()
R['fiscal'] = {'interest_series': 'BEA federal government interest payments (A091RC1Q027SBEA) over nominal GDP, annual average of quarters',
               'interest_max': {'year': int(ia.idxmax()), 'value': round(float(ia.max()), 2)},
               'interest_pct_gdp': {str(y): round(float(ia[y]), 2) for y in (1960, 1980, 1985, 1991, 2000, 2007, 2015, 2020, 2021, 2022, 2023, 2024, 2025, int(ia.index.max())) if y in ia},
               'interest_peak_pre2000': {'year': int(ia.loc[:2000].idxmax()), 'value': round(float(ia.loc[:2000].max()), 2)},
               'r_minus_g_mean': {'1954-1979': round(float(rg.loc[1954:1979].mean()), 2), '1980-2000': round(float(rg.loc[1980:2000].mean()), 2),
                                  '2001-2019': round(float(rg.loc[2001:2019].mean()), 2), '2020-2025': round(float(rg.loc[2020:2025].mean()), 2)},
               'share_years_r_below_g_1954_2025': round(float((rg.loc[1954:2025] < 0).mean() * 100), 1),
               'r_minus_g_2025': round(float(rg.get(2025, np.nan)), 2), 'r_minus_g_2026_partial': round(float(rg.get(2026, np.nan)), 2)}
json.dump(R, open('part3_results.json', 'w'), indent=1)

# ---------- figures ----------
# 1. Fisher scatter
fig, ax = plt.subplots(figsize=(11, 5.6))
hl = {'US': C1, 'GB': C2, 'JP': RD, 'DE': C3}
for _, r_ in fx.iterrows():
    col = hl.get(r_.code, GR)
    ax.plot(r_.inflation, r_['yield'], 'o', color=col, ms=6 if r_.code in hl else 4.5)
    ax.annotate(r_.country, (r_.inflation, r_['yield']), xytext=(4, 3), textcoords='offset points', fontsize=7, color=col if r_.code in hl else '#555')
xs = np.linspace(fx.inflation.min() - .3, fx.inflation.max() + .3, 10)
ax.plot(xs, a + b * xs, color='k', lw=1, ls='--', label=f'fitted line: yield = {a:.2f} + {b:.2f} × inflation (correlation {rho:.2f})')
ax.plot(xs, 2 + xs, color=GR, lw=.8, ls=':', label='one-for-one (Fisher) line with a 2% real rate')
ax.set_xlabel('average CPI inflation, % a year'); ax.set_ylabel('average 10-year government bond yield, %')
ax.legend(fontsize=8, loc='upper left'); ax.set_title(f'Inflation and long-term yields in {len(fx)} countries, 2000–2024 averages', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_fisher.png'); plt.close(fig)

# 2. Taylor rule
fig, ax = plt.subplots(figsize=(12, 4.8))
ax.plot(T.index, T.ff, color='k', lw=1.5, label='federal funds rate (quarterly average)')
ax.plot(T.index, T.taylor, color=C1, lw=1.2, label='Taylor (1993) rule: r* = 2%')
ax.plot(T.index, T.taylor_low, color=C1, lw=1, ls='--', label='same rule with r* = 0.5%')
ax.axhline(0, color=GR, lw=.6); ax.set_ylabel('% a year'); ax.legend(fontsize=8, loc='upper right')
ax.set_title('The federal funds rate and the Taylor rule, 1987–2026 (core PCE inflation, CBO output gap)', fontsize=10)
ax.xaxis.set_major_locator(mdates.YearLocator(5)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
fig.tight_layout(); fig.savefig(P + 'fig_taylor.png'); plt.close(fig)

# 3. QE
fig, (ax, bx) = plt.subplots(2, 1, figsize=(12, 6.4), sharex=True, gridspec_kw={'height_ratios': [1, 1.2]})
ax.fill_between(tre.index, 0, tre.values, color=C1, alpha=.5, lw=0); ax.set_ylabel('Fed holdings of\nTreasuries, $ trillion')
ax.set_title('Quantitative easing and tightening: the Fed\'s Treasury holdings, the 10-year yield and the term premium, 2003–2026', fontsize=10)
EV = [('2008-11-25', 'QE1'), ('2010-11-03', 'QE2'), ('2012-09-13', 'QE3'), ('2017-10-01', 'QT1'), ('2020-03-15', 'pandemic QE'), ('2022-06-01', 'QT2')]
for d, lab in EV:
    for z in (ax, bx): z.axvline(pd.Timestamp(d), color=GR, lw=.6, ls=':')
    ax.text(pd.Timestamp(d), ax.get_ylim()[1] * .92 if lab != 'pandemic QE' else ax.get_ylim()[1] * .75, ' ' + lab, fontsize=7.5, color='#444')
s0 = '2003-01-01'
bx.plot(gs10[s0:].index, gs10[s0:].values, color='k', lw=1.3, label='10-year Treasury yield')
bx.plot(acm['ACMTP10'][s0:].index, acm['ACMTP10'][s0:].values, color=C2, lw=1.2, label='10-year term premium (ACM)')
bx.axhline(0, color=GR, lw=.6); bx.set_ylabel('% a year'); bx.legend(fontsize=8, loc='upper right')
bx.xaxis.set_major_locator(mdates.YearLocator(2)); bx.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
fig.tight_layout(); fig.savefig(P + 'fig_qe.png'); plt.close(fig)

# 4. Gilt crisis
gg = g['2022-08-15':'2022-11-15']
fig, ax = plt.subplots(figsize=(12, 4.6))
ax.plot(gg.index, gg['20y'], color=C2, lw=1.5, marker='o', ms=2.5, label='20-year gilt (nominal par yield)')
ax.plot(gg.index, gg['10y'], color=C1, lw=1.3, marker='o', ms=2.5, label='10-year gilt (nominal par yield)')
for d, lab, y in [('2022-09-22', '22 Sep: Bank Rate\n+0.5 pt', 2.3), ('2022-09-23', '23 Sep: the\n"growth plan"', 2.95),
                  ('2022-09-28', '28 Sep: Bank of\nEngland buys gilts', 2.6), ('2022-10-14', '14 Oct: purchases\nend', 2.6)]:
    ax.axvline(pd.Timestamp(d), color=GR, lw=.6, ls=':'); ax.text(pd.Timestamp(d), y, ' ' + lab, fontsize=7.5, color='#333', va='top')
ax.set_ylabel('% a year'); ax.legend(fontsize=8, loc='lower right'); ax.set_title('The September 2022 gilt crisis: daily UK government bond yields', fontsize=10)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b'))
fig.tight_layout(); fig.savefig(P + 'fig_gilts.png'); plt.close(fig)

# 5. Japan YCC
jj = jp['2010-01-01':]
fig, ax = plt.subplots(figsize=(12, 4.6))
ax.axvspan(pd.Timestamp('2016-09-21'), pd.Timestamp('2024-03-19'), color='#eeeeee', lw=0, zorder=0)
ax.text(pd.Timestamp('2016-10-01'), 3.0, ' yield curve control,\n Sep 2016 – Mar 2024', fontsize=8, color='#444', va='top')
band = [('2021-03-19', '2022-12-20', .25), ('2022-12-20', '2023-07-28', .5)]
for s, e, w in band:
    ax.fill_between([pd.Timestamp(s), pd.Timestamp(e)], -w, w, color=C1, alpha=.15, lw=0)
ax.plot([pd.Timestamp('2023-07-28'), pd.Timestamp('2024-03-19')], [1, 1], color=C1, lw=1, ls='--')
ax.text(pd.Timestamp('2023-08-15'), 1.07, '1% cap, then\n"reference"', fontsize=7, color=C1)
ax.plot(jj.index, jj.values, color='k', lw=1.4, label='10-year Japanese government bond yield (monthly)')
ax.axhline(0, color=GR, lw=.6); ax.set_ylabel('% a year'); ax.legend(fontsize=8, loc='upper left')
ax.set_title('Japan: yield curve control and its end, 2010–2026 (shaded: permitted band around the 0% target)', fontsize=10)
ax.xaxis.set_major_locator(mdates.YearLocator(2)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
fig.tight_layout(); fig.savefig(P + 'fig_japan.png'); plt.close(fig)

# 6. Interest burden and r - g
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.4))
ax.plot(ia.index, ia.values, color=C1, lw=1.5); ax.set_ylabel('% of GDP'); ax.set_xlim(1950, ia.index.max() + 1)
ax.set_title('US federal government interest payments, % of GDP', fontsize=10)
bx.bar(rg.index, rg.values, color=[C2 if v > 0 else C3 for v in rg.values], width=.9)
bx.axhline(0, color=GR, lw=.6); bx.set_ylabel('percentage points')
bx.set_title('r − g: 10-year yield minus nominal GDP growth, US', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_fiscal.png'); plt.close(fig)
print(json.dumps(R, indent=1))
