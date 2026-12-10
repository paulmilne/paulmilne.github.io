"""Part 2: the money. Prices, rents, interest rates, credit, land, tenure and policy.
Writes figures to economics/property-2-the-money/ and part2_results.json."""
from style import *
from common import *
import os
OUTD = OUT + 'property-2-the-money/'; os.makedirs(OUTD, exist_ok=True)
R = {}
m = macro(); o = oecd_gbr(); p32 = boe_a32()

# ---------- Figure 1: real house prices since 1900, real rents since 1962, and prices relative to earnings
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
rh = m.real_hpi.loc[1900:2025]
a1.semilogy(rh.index, rh, color=C1, lw=1.8, label='Real house prices')
rr = (o.rent / m.cpi.reindex(o.index)); rr = 100 * rr / rr.loc[2015]; rr = rr.loc[1962:2025]
a1.semilogy(rr.index, rr, color=C2, lw=1.6, label='Real private rents (from 1962)')
a1.set_ylabel('Index, 2015 = 100 (log scale)'); a1.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter()); a1.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); a1.set_yticks([5, 10, 20, 50, 100]); a1.legend(fontsize=8.5, loc='upper left')
a1.set_title('House prices and rents after inflation, UK', fontsize=10.5, loc='left')
for x in [1914, 1939]: a1.axvspan(x, x + (4 if x == 1914 else 6), color=GR, alpha=.12)
pe = m.price_earnings.loc[1920:2025]; pe = pe / pe.loc[1970]
a2.plot(pe.index, pe, color=PU, lw=1.8)
a2.axhline(1, color=GR, lw=.6); a2.set_ylabel('House prices ÷ average earnings, 1970 = 1')
a2.set_title('House prices relative to earnings, UK', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_prices.png'); plt.close()
R['real_hpi_x_1950_2025'] = round(rh.loc[2025] / rh.loc[1950], 1); R['real_hpi_x_1900_1950'] = round(rh.loc[1950] / rh.loc[1900], 2)
R['real_hpi_x_1995_2025'] = round(rh.loc[2025] / rh.loc[1995], 2); R['real_hpi_x_1970_2025'] = round(rh.loc[2025] / rh.loc[1970], 2)
R['real_hpi_peak_year'] = int(rh.idxmax()); R['real_hpi_2025_vs_peak_pct'] = round(100 * (rh.loc[2025] / rh.max() - 1), 1)
R['real_rent_x_1995_2025'] = round(rr.loc[2025] / rr.loc[1995], 2); R['real_rent_x_1970_2025'] = round(rr.loc[2025] / rr.loc[1970], 2)
R['pe_1920'] = round(pe.loc[1920], 2); R['pe_1933'] = round(pe.loc[1933], 2); R['pe_1950'] = round(pe.loc[1950], 2); R['pe_1995'] = round(pe.loc[1995], 2)
R['pe_2007'] = round(pe.loc[2007], 2); R['pe_2025'] = round(pe.loc[2025], 2); R['pe_peak_year'] = int(pe.idxmax()); R['pe_peak'] = round(pe.max(), 2)
R['pe_x_1995_2025'] = round(pe.loc[2025] / pe.loc[1995], 2)
# reading the index: nominal house prices, consumer prices and earnings since 1990, and an illustrative mortgage payment
R['real_hpi_1990'] = round(rh.loc[1990], 1); R['pe_1990'] = round(pe.loc[1990], 2); R['pe_x_1990_2025'] = round(pe.loc[2025] / pe.loc[1990], 2)
R['hpi_x_1990_2025'] = round(m.hpi.loc[2025] / m.hpi.loc[1990], 1); R['cpi_x_1990_2025'] = round(m.cpi.loc[2025] / m.cpi.loc[1990], 1)
R['earn_x_1990_2025'] = round(m.earnings_wk.loc[2025] / m.earnings_wk.loc[1990], 1)
R['hpi_vs_cpi_x_1990_2025'] = round((m.hpi.loc[2025] / m.hpi.loc[1990]) / (m.cpi.loc[2025] / m.cpi.loc[1990]), 2)
def annuity(r, n=25): r = r / 100; return r / (1 - (1 + r) ** -n)   # annual repayment per pound borrowed, 25-year repayment mortgage
for y in [1990, 2007, 2016]:
    R[f'pay_factor_{y}'] = round(annuity(m.mortgage_rate.loc[y]), 3)
# repayments on a loan that is the same multiple of the house price, relative to earnings; 1990 = 1
pay = {y: m.price_earnings.loc[y] * annuity(m.mortgage_rate.loc[y]) for y in [1990, 2007, 2016]}
R['pay_earn_2007_vs_1990'] = round(pay[2007] / pay[1990], 2); R['pay_earn_2016_vs_1990'] = round(pay[2016] / pay[1990], 2)
R['pe_x_1990_2016'] = round(m.price_earnings.loc[2016] / m.price_earnings.loc[1990], 2); R['mort_2007'] = round(m.mortgage_rate.loc[2007], 2)

# ---------- Figure 2: interest rates and the price-to-rent ratio
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
mm = m.loc[1945:2025]
a1.step(mm.index, mm.bank_rate, where='post', color=C1, lw=1.4, label='Bank Rate (end of year)')
a1.plot(mm.index, mm.mortgage_rate, color=C2, lw=1.4, label='Mortgage rate (to 2016)')
a1.plot(mm.index, mm.inflation, color=GR, lw=1, ls='--', label='Consumer price inflation')
a1.axhline(0, color='k', lw=.5); a1.set_ylabel('% a year'); a1.legend(fontsize=8)
a1.set_title('Interest rates and inflation, UK, 1945–2025', fontsize=10.5, loc='left')
# real mortgage rate: nominal minus the average of inflation this year and the previous two (a rough expectation)
m['exp_inf'] = m.inflation.rolling(3).mean(); m['real_mort'] = m.mortgage_rate - m.exp_inf
j = pd.DataFrame({'pr': o.price_rent, 'rm': m.real_mort.rolling(3).mean()}).loc[1971:2016].dropna()
e_, l_ = j.loc[:1989], j.loc[1990:]
a2.scatter(e_.rm, e_.pr, facecolors='none', edgecolors=GR, s=22, label='1971–89 (rationed credit)')
sc = a2.scatter(l_.rm, l_.pr, c=l_.index, cmap='viridis', s=24, label='1990–2016')
for y in [1974, 1980, 1990, 1995, 2007, 2016]: a2.annotate(str(y), (j.rm[y], j.pr[y]), (4, 3), textcoords='offset points', fontsize=7.5)
b1, b0 = np.polyfit(l_.rm, np.log(l_.pr), 1); xs = np.linspace(l_.rm.min(), l_.rm.max(), 50)
a2.plot(xs, np.exp(b0 + b1 * xs), color='k', lw=.9, ls=':')
a2.legend(fontsize=7.5, loc='lower left'); a2.set_xlim(-7, 10.5)
a2.set_xlabel('Real mortgage rate, 3-year average (%)'); a2.set_ylabel('Price-to-rent ratio (OECD index, 2015 = 100)')
a2.set_title('Cheaper money, dearer houses (relative to rents)', fontsize=10.5, loc='left')
plt.colorbar(sc, ax=a2, fraction=.04, pad=.02)
fig.tight_layout(); fig.savefig(OUTD + 'fig_rates.png'); plt.close()
R['corr_realmort_logpr_1971_2016'] = round(np.corrcoef(j.rm, np.log(j.pr))[0, 1], 2); R['corr_realmort_logpr_1990_2016'] = round(np.corrcoef(l_.rm, np.log(l_.pr))[0, 1], 2)
R['slope_pct_per_pt_1990_2016'] = round(100 * (np.exp(b1) - 1), 1); R['real_mort_1971_79_avg'] = round(m.real_mort.loc[1971:1979].mean(), 1)
R['pr_1995'] = round(o.price_rent.loc[1995]); R['pr_2007'] = round(o.price_rent.loc[2007]); R['pr_2025'] = round(o.price_rent.loc[2025])
R['pr_x_1995_2025'] = round(o.price_rent.loc[2025] / o.price_rent.loc[1995], 2)
# the path of the coloured dots: chart values (3-year average real mortgage rate, OECD price-to-rent ratio)
for y in [1990, 1995, 2007, 2016]: R[f'chart_rm_{y}'] = round(j.rm.loc[y], 1); R[f'chart_pr_{y}'] = round(j.pr.loc[y])
R['chart_pr_1995_min_year'] = int(j.pr.loc[1990:1999].idxmin()); R['chart_pr_1990s_min'] = round(j.pr.loc[1990:1999].min())
R['chart_pr_2009_2016_min'] = round(j.pr.loc[2009:2016].min()); R['chart_pr_2009_2016_max'] = round(j.pr.loc[2009:2016].max())
R['chart_rm_2009_2016_min'] = round(j.rm.loc[2009:2016].min(), 1)
R['fit_pr_change_pct_1995_2007'] = round(100 * (np.exp(b1 * (j.rm.loc[2007] - j.rm.loc[1995])) - 1))
R['actual_pr_change_pct_1995_2007'] = round(100 * (j.pr.loc[2007] / j.pr.loc[1995] - 1))
R['r2_1990_2016'] = round(np.corrcoef(l_.rm, np.log(l_.pr))[0, 1] ** 2, 2)
# user-cost worked example in the text: rent of 10,000 a year, other costs net of rent growth 2% of the price
for r_ in [4, 1]: R[f'uc_price_r{r_}'] = int(round(10000 / ((r_ + 2) / 100), -3)); R[f'uc_multiple_r{r_}'] = round(100 / (r_ + 2))
R['real_mort_1990'] = round(m.real_mort.loc[1990], 1); R['real_mort_2007'] = round(m.real_mort.loc[2007], 1); R['real_mort_2015'] = round(m.real_mort.loc[2015], 1)
R['mort_1990'] = round(m.mortgage_rate.loc[1990], 1); R['mort_2016'] = round(m.mortgage_rate.loc[2016], 2)
R['bank_rate_min_2020'] = 0.1; R['bank_rate_2023'] = 5.25

# ---------- Figure 3: land, building costs and house prices
lc = p32[['hpi_knoll', 'build_cost_1939', 'build_cost_1970', 'land_index', 'land_residential']].copy()
bc = lc.build_cost_1939.copy()
k = lc.build_cost_1970.loc[1970] / lc.build_cost_1939.loc[1970]
bc.loc[1971:] = lc.build_cost_1970.loc[1971:] / k
hp = m.hpi
cpi = m.cpi
d = pd.DataFrame({'House prices': hp / cpi, 'Building costs': bc / cpi, 'Land prices (residential, from 1963)': lc.land_index / cpi}).loc[1939:2001]
d = d.div(d.loc[1963]).mul(100)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
for c_, col in zip([C1, GR, C3], d.columns): a1.semilogy(d.index, d[col], color=c_, lw=1.7, label=col)
a1.set_ylabel('Real index, 1963 = 100 (log scale)'); a1.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter()); a1.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); a1.set_yticks([60, 100, 200, 400, 800]); a1.legend(fontsize=8)
a1.set_title('House prices, building costs and land, UK, 1939–2001', fontsize=10.5, loc='left')
# implied land share: P = S + L, with S tracking building costs and a land share s0 in 1963
q = (hp / bc).loc[1963:2001]; q = q / q.loc[1963]
for s0, ls in [(0.2, '-'), (0.3, '--'), (0.4, ':')]:
    share = 1 - (1 - s0) / q
    a2.plot(share.index, 100 * share, color=PU, ls=ls, lw=1.6, label=f'If land was {int(s0*100)}% of the price in 1963')
a2.axhline(0, color='k', lw=.5); a2.set_ylabel('% of house price'); a2.legend(fontsize=8, loc='lower right')
a2.set_title('Implied land share of the price of a house', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_land.png'); plt.close()
R['real_hp_x_1963_2001'] = round(d.loc[2001, 'House prices'] / 100, 2); R['real_bc_x_1963_2001'] = round(d.loc[2001, 'Building costs'] / 100, 2)
R['real_land_x_1963_2001'] = round(d.loc[2001, 'Land prices (residential, from 1963)'] / 100, 2)
R['land_share_2001_if_30'] = round(100 * (1 - 0.7 / q.loc[2001])); R['land_share_2001_if_20'] = round(100 * (1 - 0.8 / q.loc[2001]))
R['real_hp_x_1945_1963'] = round(d.loc[1963, 'House prices'] / d.loc[1945, 'House prices'], 2)

# ---------- Figure 4: mortgage credit relative to GDP, with policy markers
cr = (100 * m.secured_credit / m.ngdp).loc[1880:2016]
fig, ax = plt.subplots(figsize=(9.5, 4.3))
ax.plot(cr.index, cr, color=C1, lw=2)
marks = [(1946, 'Cheap money', 30), (1971, 'Competition and\nCredit Control', 30), (1980, 'Right to Buy;\nbanks enter\nmortgage lending', 48),
         (1986, 'Building\nSocieties Act', 62), (1988, 'Housing Act 1988', 8), (1996, 'Buy-to-let\nmortgages', 22),
         (2008, 'Financial\ncrisis', 40), (2013, 'Help to Buy,\nFunding for\nLending', 22)]
for x, t, yy in marks:
    ax.axvline(x, color=GR, lw=.6, ls=':'); ax.text(x + .5, yy, t, fontsize=7, color=GR)
ax.set_ylabel('% of GDP'); ax.set_xlim(1880, 2018)
ax.set_title('Lending secured on dwellings, UK, % of GDP, 1880–2016', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_credit.png'); plt.close()
for y in [1900, 1938, 1950, 1970, 1980, 1990, 2000, 2007, 2016]: R[f'credit_gdp_{y}'] = round(cr.loc[y])

# ---------- Figure 5: tenure in England since 1961, and Right to Buy
st = pd.read_csv(D + 'lt104_england_stock.csv').drop_duplicates('year', keep='last').set_index('year').loc[1961:]
st['social'] = st.local_authority.fillna(0) + st.housing_association.fillna(0) + st.other_public.fillna(0)
sh = st[['owner_occupied', 'private_rented', 'social']].div(st['all'], axis=0) * 100
rtb = pd.read_csv(D + 'lt678_social_sales.csv'); rtb['y'] = rtb.year.str[:4].astype(int) + 1
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
for col, c_, lab in [('owner_occupied', C1, 'Owner-occupied'), ('private_rented', C2, 'Private rented'), ('social', C3, 'Social rented')]:
    a1.plot(sh.index, sh[col], 'o-', ms=2.5, color=c_, lw=1.6, label=lab)
a1.set_ylabel('% of dwellings'); a1.legend(fontsize=8.5); a1.set_title('Dwellings by tenure, England, 1961–2025', fontsize=10.5, loc='left')
a2.bar(rtb.y, rtb.rtb / 1e3, color=C3, width=.8)
a2.set_ylabel('Thousands a year'); a2.set_title('Right to Buy sales, England', fontsize=10.5, loc='left')
a2b = a2.twinx(); a2b.plot(rtb.y, rtb.rtb.cumsum() / 1e6, color='k', lw=1.2); a2b.set_ylabel('Cumulative, millions')
a2b.spines['right'].set_visible(True)
fig.tight_layout(); fig.savefig(OUTD + 'fig_tenure.png'); plt.close()
for y in [1961, 1971, 1981, 1991, 2001, 2007, 2016, 2025]:
    for col in sh.columns: R[f'{col}_{y}_pct'] = round(sh.loc[y, col], 1)
R['la_stock_peak_year'] = int(st.local_authority.idxmax()); R['la_stock_peak_m'] = round(st.local_authority.max() / 1e6, 2)
R['la_stock_2025_m'] = round(st.loc[2025, 'local_authority'] / 1e6, 2); R['ha_stock_2025_m'] = round(st.loc[2025, 'housing_association'] / 1e6, 2)
R['prs_1991_m'] = round(st.loc[1991, 'private_rented'] / 1e6, 2); R['prs_2025_m'] = round(st.loc[2025, 'private_rented'] / 1e6, 2)
R['oo_peak_year'] = int(sh.owner_occupied.idxmax()); R['oo_peak_pct'] = round(sh.owner_occupied.max(), 1)
R['rtb_total_to_2024_25'] = int(rtb.rtb.sum()); R['rtb_1980s_k'] = round(rtb[(rtb.y >= 1981) & (rtb.y <= 1990)].rtb.sum() / 1e3)
R['rtb_2024_25'] = int(rtb.rtb.iloc[-1])

# ---------- Figure 6: the UK in an international boom
rhp = oecd_all('RHP')
cs = {'GBR': ('UK', 'k'), 'USA': ('US', C1), 'DEU': ('Germany', C2), 'FRA': ('France', C3), 'CAN': ('Canada', PU),
      'AUS': ('Australia', GO), 'NLD': ('Netherlands', RD), 'JPN': ('Japan', GR)}
fig, ax = plt.subplots(figsize=(9.5, 4.3))
for c_, (lab, col) in cs.items():
    s = rhp[c_].loc[1970:2025].dropna(); s = 100 * s / s.loc[1995]
    ax.semilogy(s.index, s, color=col, lw=2.2 if c_ == 'GBR' else 1.3, label=lab)
    R[f'real_hpi_x_1995_2025_{lab}'] = round(s.loc[2025] / 100, 2) if 2025 in s.index else None
ax.set_ylabel('Real house prices, 1995 = 100 (log scale)'); ax.legend(fontsize=8, ncol=4); ax.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter()); ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.set_yticks([60, 80, 100, 150, 200, 300])
ax.set_title('Real house prices in eight rich countries, 1970–2025', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_international.png'); plt.close()
save('part2_results.json', R)
