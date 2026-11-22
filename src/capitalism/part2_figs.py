# Part 2: who gets the gains. Top shares (WID), productivity and pay (US: BLS via FRED; UK: Bank of England + ONS),
# who owns US household wealth (Fed Distributional Financial Accounts), and UK house prices relative to earnings.
import json, zipfile, numpy as np, pandas as pd
from style import *
P = OUT + 'capitalism-2-who-gets-the-gains/'
R = {}
def fred(s):
    d = pd.read_csv(f'data/fred_{s}.csv'); d.columns = ['date', 'v']; d['date'] = pd.to_datetime(d['date']); d['v'] = pd.to_numeric(d['v'], errors='coerce'); return d.dropna().set_index('date')['v']
ann = lambda s: s.groupby(s.index.year).mean()
# ---------- 1. top shares ----------
inc = pd.read_csv('data/owid_income-share-top-1-before-tax-wid.csv'); wl = pd.read_csv('data/owid_wealth-share-richest-1-percent.csv')
ic, wc = inc.columns[3], wl.columns[3]
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4))
for e, c in (('United States', C2), ('United Kingdom', C1), ('France', C3), ('Sweden', PU), ('China', RD), ('India', GO)):
    s = inc[inc.entity == e].set_index('year')[ic].dropna(); s = s[s.index >= 1900]; axs[0].plot(s.index, s.values, color=c, label=e)
    w = wl[wl.entity == e].set_index('year')[wc].dropna(); w = w[w.index >= 1900]; axs[1].plot(w.index, w.values, color=c)
    R[f'top1_income_{e}'] = {int(y): round(float(v), 1) for y, v in s.items() if y in (1913, 1950, 1980, 2000, s.index.max())}
    R[f'top1_wealth_{e}'] = {int(y): round(float(v), 1) for y, v in w.items() if y in (1913, 1950, 1980, 2000, w.index.max())}
axs[0].set_title('income share of the top 1% (pre-tax, %)', fontsize=9.5); axs[1].set_title('wealth share of the top 1% (%)', fontsize=9.5); axs[0].legend(fontsize=8)
fig.suptitle('The U-shape: top shares fell for half a century, then rose again in some countries but not all (World Inequality Database)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_topshares.png'); plt.close(fig)
# ---------- 2. productivity and pay, US ----------
prod = ann(fred('OPHNFB')); rcomp = ann(fred('COMPRNFB')); ncomp = ann(fred('HCOMPBS')); defl = ann(fred('IPDNBS')); med = ann(fred('LES1252881600Q')); ls = ann(fred('PRS85006173'))
yrs = [y for y in prod.index if 1973 <= y <= 2025]
ix = lambda s, base=1973: 100 * s / s[base]
comp_out = ncomp / defl
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.1))
ax = axs[0]
ax.plot(yrs, ix(prod)[yrs], color='k', lw=2, label='output per hour')
ax.plot(yrs, ix(comp_out)[yrs], color=C3, lw=1.6, label='compensation per hour, output deflator')
ax.plot(yrs, ix(rcomp)[yrs], color=C1, lw=1.6, label='compensation per hour, consumer prices')
m = med[med.index >= 1979]; ax.plot(m.index, 100 * m / m[1979] * ix(rcomp)[1979] / 100, color=C2, lw=1.6, label='median weekly earnings, consumer prices (from 1979)')
ax.set_title('US non-farm business, index 1973 = 100', fontsize=9.5); ax.legend(fontsize=7.5, loc='upper left')
y1 = max(yrs); R['us_prod_growth'] = float(ix(prod)[y1] - 100); R['us_comp_out'] = float(ix(comp_out)[y1] - 100); R['us_comp_cpi'] = float(ix(rcomp)[y1] - 100)
R['us_median_from_1979'] = float(100 * (m.iloc[-1] / m[1979] - 1)); R['us_prod_from_1979'] = float(100 * (prod[y1] / prod[1979] - 1)); R['us_year'] = int(y1)
ax = axs[1]; l = ls[ls.index >= 1947]; ax.plot(l.index, l.values, color=C1, lw=2); ax.set_title('US labour share, non-farm business (index 2017 = 100)', fontsize=9.5)
R['us_labour_share'] = {int(y): round(float(l[y]), 1) for y in (1960, 1980, 2000, int(l.index.max()))}
fig.tight_layout(); fig.savefig(P + 'fig_us_pay.png'); plt.close(fig)
# ---------- 3. productivity and pay, UK ----------
x = pd.read_excel('data/boe_millennium.xlsx', sheet_name='A1. Headline series', header=None)
yr = pd.to_numeric(x[0], errors='coerce'); body = x[yr.notna() & (yr > 1000)].copy(); body.index = yr[yr.notna() & (yr > 1000)].astype(int)
boe = pd.DataFrame({'gdp': pd.to_numeric(body[1], errors='coerce'), 'pop': pd.to_numeric(body[24], errors='coerce'), 'prod_hour': pd.to_numeric(body[32], errors='coerce'),
                    'labshare': pd.to_numeric(body[33], errors='coerce'), 'earn': pd.to_numeric(body[39], errors='coerce'), 'cpi': pd.to_numeric(body[40], errors='coerce'),
                    'realwage': pd.to_numeric(body[42], errors='coerce'), 'house': pd.to_numeric(body[56], errors='coerce')})
def ons(f):
    d = pd.read_csv(f'data/{f}', header=None, names=['p', 'v'], skiprows=8); d = d[d.p.astype(str).str.fullmatch(r'\d{4}')]; return pd.Series(pd.to_numeric(d.v.values), index=d.p.astype(int).values)
lz = ons('ons_lzvb.csv'); awe = ons('ons_kab9.csv'); cpih = ons('ons_l522.csv')
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.1))
ax = axs[0]; b = boe.loc[1855:2016]
ax.semilogy(b.index, b.prod_hour / b.prod_hour[1900] * 100, color='k', lw=2, label='output per hour (BoE)'); ax.semilogy(b.index, b.realwage / b.realwage[1900] * 100, color=C1, lw=1.6, label='real consumption wages (BoE)')
ax.set_title('UK 1855–2016, index 1900 = 100 (log scale)', fontsize=9.5); ax.legend(fontsize=8)
ax = axs[1]; yy = [y for y in range(2000, 2026) if y in lz.index and y in awe.index and y in cpih.index]
rw = awe[yy] / cpih[yy]; ax.plot(yy, 100 * lz[yy] / lz[2000], color='k', lw=2, label='output per hour (ONS LZVB)'); ax.plot(yy, 100 * rw / rw[2000], color=C1, lw=1.6, label='average weekly earnings ÷ CPIH (ONS)')
ax.axvline(2008, color=GR, ls=':'); ax.set_title('UK since 2000, index 2000 = 100', fontsize=9.5); ax.legend(fontsize=8)
R['uk_prod_2000_2007'] = float(100 * (lz[2007] / lz[2000] - 1)); R['uk_prod_2007_last'] = float(100 * (lz[yy[-1]] / lz[2007] - 1)); R['uk_rw_2007_last'] = float(100 * (rw[yy[-1]] / rw[2007] - 1)); R['uk_last'] = yy[-1]
R['uk_labshare'] = {int(y): round(float(boe.labshare[y]), 1) for y in (1860, 1900, 1950, 1975, 2000, 2016) if not np.isnan(boe.labshare.get(y, np.nan))}
R['uk_ratio_prod_wage_1900_2016'] = [float(b.prod_hour[2016] / b.prod_hour[1900]), float(b.realwage[2016] / b.realwage[1900])]
fig.suptitle("UK: wages tracked productivity for 150 years; since 2008 both have stalled (Bank of England 'Millennium' dataset; ONS)", fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_uk_pay.png'); plt.close(fig)
# UK house prices relative to earnings
hp = (boe.house / boe.earn).loc[1895:2016]; hp = 100 * hp / hp[1970]
R['uk_house_earn'] = {int(y): round(float(hp[y]), 0) for y in (1900, 1950, 1970, 1995, 2007, 2016)}
# ---------- 4. who owns US wealth ----------
z = zipfile.ZipFile('data/dfa.zip'); lv = pd.read_csv(z.open('dfa-networth-levels.csv'))
grp = {'TopPt1': 'top 0.1%', 'RemainingTop1': 'next 0.9%', 'Next9': 'next 9%', 'Next40': '50th–90th', 'Bottom50': 'bottom 50%'}
assets = ['Corporate equities and mutual fund shares', 'DC pension entitlements', 'DB pension entitlements', 'Real estate', 'Unincorporated businesses', 'Net worth']
last, first = lv.Date.max(), lv.Date.min()
L1 = lv[lv.Date == last].set_index('Category'); L0 = lv[lv.Date == first].set_index('Category')
own = {a: {grp[g]: float(L1.loc[g, a] / L1[a].sum()) for g in grp} for a in assets}
gain = {a: {grp[g]: float((L1.loc[g, a] - L0.loc[g, a]) / (L1[a].sum() - L0[a].sum())) for g in grp} for a in ('Net worth', 'Corporate equities and mutual fund shares')}
R['dfa_dates'] = [first, last]; R['dfa_own'] = own; R['dfa_gain'] = gain; R['dfa_networth_total'] = [float(L0['Net worth'].sum() / 1e6), float(L1['Net worth'].sum() / 1e6)]
fig, ax = plt.subplots(figsize=(10, 3.8)); cols = [RD, C2, GO, C1, C3]; labels = ['equities & mutual funds', 'DC pensions', 'DB pensions', 'real estate', 'private businesses', 'NET WORTH']
for i, a in enumerate(assets):
    left = 0
    for j, g in enumerate(grp.values()):
        v = own[a][g]; ax.barh(i, v, left=left, color=cols[j], edgecolor='white'); 
        if v > .06: ax.text(left + v / 2, i, f'{100 * v:.0f}%', ha='center', va='center', color='white', fontsize=8)
        left += v
ax.set_yticks(range(len(assets))); ax.set_yticklabels(labels); ax.invert_yaxis(); ax.set_xlim(0, 1); ax.grid(False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=cols[j], label=g) for j, g in enumerate(grp.values())], ncol=5, fontsize=8, loc='upper center', bbox_to_anchor=(.5, -.1))
ax.set_title(f'Who owns US household assets, {last} (Federal Reserve Distributional Financial Accounts; groups ranked by net worth)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_ownership.png'); plt.close(fig)
# DFA asset holdings by group (latest), for the interactive
hold = {grp[g]: {a: float(L1.loc[g, a]) for a in ['Corporate equities and mutual fund shares', 'DC pension entitlements', 'DB pension entitlements', 'Real estate', 'Unincorporated businesses', 'Net worth', 'Liabilities']} for g in grp}
POPS = {'top 0.1%': 0.001, 'next 0.9%': 0.009, 'next 9%': 0.09, '50th–90th': 0.4, 'bottom 50%': 0.5}
json.dump({'date': last, 'hold': hold, 'pop_share': POPS, 'households_m': 132.2}, open(P + 'gains_data.json', 'w'))
json.dump(R, open('part2_results.json', 'w'), indent=1)
for k, v in R.items(): print(k, v if not isinstance(v, dict) or len(str(v)) < 400 else str(v)[:400])
# ---------- 5. the global growth-incidence curve from PIP ----------
pv = pd.read_csv('pip_world_cdf.csv')
def quantiles(y):
    s = pv[pv.year == y].sort_values('line'); F = np.maximum.accumulate(s.h.values)
    ps = np.arange(1, 100); return np.exp(np.interp(ps / 100, F, np.log(s.line.values)))
Q = {y: quantiles(y) for y in sorted(pv.year.unique())}
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.1)); ps = np.arange(1, 100)
for (a, b), c in (((1990, 2019), C1), ((2000, 2024), C2)):
    g = 100 * ((Q[b] / Q[a]) ** (1 / (b - a)) - 1); axs[0].plot(ps, g, color=c, lw=2, label=f'{a}–{b}')
    R[f'gic_{a}_{b}'] = {int(p): round(float(g[p - 1]), 2) for p in (5, 10, 25, 50, 75, 80, 90, 95, 99)}
axs[0].axhline(0, color='k', lw=.6); axs[0].set_xlabel('percentile of the global distribution (people ranked by income or consumption)'); axs[0].set_ylabel('annual real growth (%)'); axs[0].legend(fontsize=8.5)
axs[0].set_title('Global growth-incidence curve from household surveys', fontsize=9.5)
for y, c in ((1990, GR), (2019, C1), (2024, C2)): axs[1].semilogy(ps, Q[y], color=c, lw=2, label=str(y))
axs[1].set_xlabel('percentile'); axs[1].set_ylabel('$ per person per day (2021 PPP, log)'); axs[1].legend(fontsize=8.5); axs[1].set_title('The global distribution, from World Bank PIP', fontsize=9.5)
fig.suptitle('Who gained, worldwide: fast growth from the 10th to the 70th percentile; slower near the 80th–95th (rich-country middle classes)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_global_gic.png'); plt.close(fig)
R['global_quantiles'] = {int(y): {int(p): round(float(Q[y][p - 1]), 2) for p in (10, 50, 90, 99)} for y in Q}
json.dump(R, open('part2_results.json', 'w'), indent=1)
print('GIC', R['gic_1990_2019'], R['gic_2000_2024'], R['global_quantiles'])
