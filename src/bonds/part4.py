# Bonds, Part 4: how bonds are issued and traded. Figures and numbers for economics/bonds-4-issuance-and-trading/.
# Inputs (run get_data.sh first): US Treasury auction results (Fiscal Data API, topped up from TreasuryDirect),
# FRED (SOFR, SOFRVOL, IORB, IOER, RRPONTSYD, RPONTSYD), CFTC Traders in Financial Futures, UK DMO gilt auction results.
import json, os, re, glob, numpy as np, pandas as pd
from style import *
import matplotlib.dates as mdates
P = '../../economics/bonds-4-issuance-and-trading/'; os.makedirs(P, exist_ok=True)
D = 'data/'
def fred(s):
    x = pd.read_csv(D + f'fred_{s}.csv', na_values='.', parse_dates=[0]); x = x.set_index(x.columns[0]).iloc[:, 0].dropna()
    return x.astype(float)
R = {}

# ---------- US Treasury auctions ----------
num = ['offering_amt', 'total_accepted', 'total_tendered', 'comp_accepted', 'comp_tendered', 'bid_to_cover_ratio', 'high_yield',
       'primary_dealer_accepted', 'direct_bidder_accepted', 'indirect_bidder_accepted', 'soma_accepted']
a = pd.DataFrame(sum((json.load(open(f))['data'] for f in sorted(glob.glob(D + 'us_auctions_p*.json'))), [])).replace('null', np.nan)
for c in num: a[c] = pd.to_numeric(a[c])
a['date'] = pd.to_datetime(a.auction_date)
a['tips'] = a.inflation_index_security.eq('Yes'); a['frn'] = a.floating_rate.eq('Yes')
a = a[['date', 'cusip', 'security_type', 'security_term', 'reopening', 'tips', 'frn'] + num]
# top up with the TreasuryDirect web service for auctions after the last Fiscal Data record
td = []
for f in glob.glob(D + 'td_recent_*.json'):
    for x in json.load(open(f)):
        g = lambda k: pd.to_numeric(x.get(k) or np.nan)
        td.append({'date': pd.to_datetime(x['auctionDate'] if x.get('auctionDate') else x['competitiveAuctionCloseDate']).normalize(),
                   'cusip': x['cusip'], 'security_type': x['securityType'], 'security_term': x['securityTerm'], 'reopening': x['reopening'],
                   'tips': x.get('inflationProtected') == 'Yes' or x.get('type') == 'TIPS', 'frn': x.get('floatingRate') == 'Yes' or x.get('type') == 'FRN',
                   'offering_amt': g('offeringAmount'), 'total_accepted': g('totalAccepted') if x.get('totalAccepted') else g('grandTotalParAwarded'),
                   'total_tendered': g('totalTendered') if x.get('totalTendered') else g('grandTotalParRecognized'),
                   'comp_accepted': g('competitiveAccepted') if x.get('competitiveAccepted') else g('subtotalCompetitiveParAwardedInsideOfOfferingAmount'),
                   'comp_tendered': g('competitiveTendered') if x.get('competitiveTendered') else g('subtotalCompetitiveParRecognizedInsideOfOfferingAmount'),
                   'bid_to_cover_ratio': g('bidToCoverRatio'), 'high_yield': g('highYield'),
                   'primary_dealer_accepted': g('primaryDealersCompetitiveParAwarded'), 'direct_bidder_accepted': g('directBiddersCompetitiveParAwarded'),
                   'indirect_bidder_accepted': g('indirectBiddersCompetitiveParAwarded'),
                   'soma_accepted': g('somaAccepted') if x.get('somaAccepted') else g('somaNoncompetitiveParAwarded')})
td = pd.DataFrame(td).drop_duplicates(['date', 'cusip'])
td = td[td.date > a.date.max()]
a = pd.concat([a, td], ignore_index=True).sort_values('date')
a['kind'] = np.select([a.security_type.eq('Bill'), a.tips, a.frn, a.security_type.eq('Note'), a.security_type.eq('Bond')],
                      ['Bills', 'TIPS', 'FRNs', 'Notes', 'Bonds'], 'Other')
a['public'] = a.total_accepted - a.soma_accepted.fillna(0)      # sold to the public: excludes the Fed's rollover add-ons
a['yr'] = a.date.dt.year
last = a.date.max()
R['us'] = {'first_auction': str(a.date.min().date()), 'last_auction': str(last.date()), 'n_auctions': int(len(a))}
gross = a.pivot_table(index='yr', columns='kind', values='public', aggfunc='sum').fillna(0) / 1e12
R['us']['gross_tn'] = {str(y): {k: round(float(v), 3) for k, v in gross.loc[y].items()} | {'total': round(float(gross.loc[y].sum()), 2)}
                       for y in (1990, 2000, 2007, 2019, 2020, 2021, 2024, 2025)}
R['us']['gross_2026_to_date_tn'] = round(float(gross.loc[2026].sum()), 2)
R['us']['auctions_per_year'] = {str(y): int(n) for y, n in a.groupby('yr').size().loc[[1990, 2007, 2019, 2020, 2025]].items()}
R['us']['bill_share_gross_2025_pct'] = round(float(gross.loc[2025, 'Bills'] / gross.loc[2025].sum() * 100), 1)
coup = gross.drop(columns='Bills').sum(axis=1)
R['us']['coupon_tn'] = {str(y): round(float(coup.loc[y]), 2) for y in (2007, 2008, 2009, 2019, 2020, 2021, 2022, 2024, 2025)}

# the ten-year note: original issues and reopenings, nominal only
t10 = a[(~a.tips) & (~a.frn) & a.security_type.eq('Note') & a.security_term.str.match(r'^(10-Year|9-Year)')].copy()
t10 = t10[t10.date >= '1998-01-01']
t10['ind'] = t10.indirect_bidder_accepted / t10.comp_accepted * 100
t10['dir'] = t10.direct_bidder_accepted / t10.comp_accepted * 100
t10['pd'] = t10.primary_dealer_accepted / t10.comp_accepted * 100
lt = t10.iloc[-1]
R['ten_year'] = {'n': int(len(t10)), 'latest': {'date': str(lt.date.date()), 'term': lt.security_term, 'offering_bn': round(lt.offering_amt / 1e9, 1),
                 'btc': float(lt.bid_to_cover_ratio), 'high_yield': float(lt.high_yield), 'indirect_pct': round(float(lt.ind), 1),
                 'direct_pct': round(float(lt.dir), 1), 'dealer_pct': round(float(lt.pd), 1)}}
s = t10.dropna(subset=['pd']).set_index('date')
ann = s[['ind', 'dir', 'pd']].groupby(s.index.year).mean()
R['ten_year']['shares_by_year'] = {str(y): {k: round(float(v), 1) for k, v in ann.loc[y].items()} for y in ann.index if y in (2009, 2010, 2013, 2016, 2019, 2022, 2024, 2025, 2026)}
btc = t10.set_index('date').bid_to_cover_ratio.dropna()
R['ten_year']['btc_mean'] = {p: round(float(btc[p[:4]:p[5:]].mean()), 2) for p in ('2000-2007', '2008-2012', '2013-2019', '2020-2026')}
R['ten_year']['btc_low'] = {'date': str(btc.idxmin().date()), 'btc': float(btc.min())}
R['ten_year']['size_bn'] = {str(y): round(float(t10[t10.yr == y].offering_amt.max() / 1e9), 0) for y in (2000, 2007, 2009, 2019, 2021, 2025, 2026)}
# all coupon auctions: dealer share since 2009
cpn = a[a.kind.isin(['Notes', 'Bonds']) & (a.date >= '2009-01-01')].dropna(subset=['primary_dealer_accepted'])
cy = cpn.groupby('yr')[['primary_dealer_accepted', 'indirect_bidder_accepted', 'direct_bidder_accepted', 'comp_accepted']].sum()
R['coupons_dealer_share_pct'] = {str(y): round(float(cy.loc[y, 'primary_dealer_accepted'] / cy.loc[y, 'comp_accepted'] * 100), 1) for y in (2009, 2012, 2016, 2019, 2022, 2025, 2026)}

# ---------- repo ----------
sofr, vol = fred('SOFR'), fred('SOFRVOL')
ior = pd.concat([fred('IOER')[:'2021-07-28'], fred('IORB')])
rrp, srp = fred('RRPONTSYD'), fred('RPONTSYD')
spr = ((sofr - ior.reindex(sofr.index).ffill()) * 100).dropna()
R['repo'] = {'sofr_2019_09_16': float(sofr['2019-09-16']), 'sofr_2019_09_17': float(sofr['2019-09-17']),
             'spread_2019_09_17_bp': round(float(spr['2019-09-17']), 0),
             'sofr_vol_first_bn': float(vol.iloc[0]), 'sofr_vol_latest_bn': float(vol.iloc[-1]), 'sofr_vol_latest_date': str(vol.index[-1].date()),
             'sofr_latest': float(sofr.iloc[-1]), 'iorb_latest': float(ior.iloc[-1]),
             'spread_mean_bp': {p: round(float(spr[p[:4]:p[5:]].mean()), 1) for p in ('2018-2019', '2021-2023', '2025-2026')},
             'rrp_peak_bn': round(float(rrp.max()), 0), 'rrp_peak_date': str(rrp.idxmax().date()), 'rrp_latest_bn': round(float(rrp.iloc[-1]), 1),
             'srp_max_since_2021_bn': round(float(srp['2021-08':].max()), 1), 'srp_max_since_2021_date': str(srp['2021-08':].idxmax().date())}
yend = spr['2025-12-25':'2026-01-05']
R['repo']['spread_max_2025_26_bp'] = round(float(spr['2025':].max()), 0); R['repo']['spread_max_2025_26_date'] = str(spr['2025':].idxmax().date())

# ---------- futures positioning (CFTC Traders in Financial Futures) ----------
c = pd.DataFrame(json.load(open(D + 'cftc_tff_treasuries.json')))
c['date'] = pd.to_datetime(c.report_date_as_yyyy_mm_dd)
face = {'042601': 200000, '044601': 100000, '043602': 100000, '043607': 100000, '020601': 100000, '020604': 100000}
c = c[c.cftc_contract_market_code.isin(face)]
for k in ['open_interest_all', 'dealer_positions_long_all', 'dealer_positions_short_all', 'asset_mgr_positions_long', 'asset_mgr_positions_short',
          'lev_money_positions_long', 'lev_money_positions_short']:
    c[k] = pd.to_numeric(c[k]) * c.cftc_contract_market_code.map(face) / 1e9
c['lev_net'] = c.lev_money_positions_long - c.lev_money_positions_short
c['am_net'] = c.asset_mgr_positions_long - c.asset_mgr_positions_short
c['dl_net'] = c.dealer_positions_long_all - c.dealer_positions_short_all
f = c.groupby('date')[['lev_net', 'am_net', 'dl_net', 'open_interest_all']].sum()
f = f[f.index >= '2010-03-01']   # all six contracts reported from March 2010 (ultra 10-year from 2016)
R['futures'] = {'first': str(f.index[0].date()), 'last': str(f.index[-1].date()),
                'lev_net_latest_bn': round(float(f.lev_net.iloc[-1]), 0), 'am_net_latest_bn': round(float(f.am_net.iloc[-1]), 0),
                'oi_latest_bn': round(float(f.open_interest_all.iloc[-1]), 0),
                'lev_net_min_bn': round(float(f.lev_net.min()), 0), 'lev_net_min_date': str(f.lev_net.idxmin().date()),
                'lev_net_2020_02_bn': round(float(f.lev_net['2020-02'].min()), 0), 'lev_net_2020_04_bn': round(float(f.lev_net['2020-04'].iloc[-1]), 0),
                'lev_net_2025_03_bn': round(float(f.lev_net['2025-03'].iloc[-1]), 0), 'lev_net_2025_04_end_bn': round(float(f.lev_net['2025-04'].iloc[-1]), 0),
                'lev_net_2015_bn': round(float(f.lev_net['2015'].mean()), 0)}

# ---------- gilt auctions (UK DMO) ----------
g = pd.read_excel(D + 'dmo_gilt_auctions.xls', header=None)
hdr = g.index[g.iloc[:, 0].astype(str).str.strip().eq('Auction Date')][0]
g = g.iloc[hdr + 1:, :10]; g.columns = ['date', 'name', 'nominal', 'paof', 'total', 'cash', 'cover', 'aap', 'yld', 'tl']
g = g[pd.to_datetime(g.date, errors='coerce').notna()].copy(); g['date'] = pd.to_datetime(g.date)
for k in ['nominal', 'paof', 'total', 'cash', 'cover', 'yld', 'tl']:
    g[k] = pd.to_numeric(g[k].astype(str).str.replace(',', '').str.strip().replace({'-': np.nan, 'nan': np.nan, 'N/A': np.nan}), errors='coerce')
g['il'] = g.name.str.contains('Index', case=False)
g['mat'] = g.name.str.findall(r'(19\d\d|20\d\d)').str[-1].astype(float)
g['ttm'] = g.mat - (g.date.dt.year + g.date.dt.dayofyear / 365.25)
g['bucket'] = np.where(g.il, 'Index-linked', np.where(g.ttm < 7, 'Short (under 7 years)', np.where(g.ttm <= 15, 'Medium (7–15 years)', 'Long (over 15 years)')))
g['fy'] = np.where(g.date.dt.month >= 4, g.date.dt.year, g.date.dt.year - 1)   # financial year starting April
g = g.sort_values('date')
gc = g[~g.il]
R['gilts'] = {'first': str(g.date.min().date()), 'last': str(g.date.max().date()), 'n': int(len(g)), 'n_conv': int(len(gc)),
              'latest': {'date': str(g.date.iloc[-1].date()), 'name': g.name.iloc[-1], 'nominal_m': float(g.nominal.iloc[-1]),
                         'cover': float(g.cover.iloc[-1]), 'yield': round(float(g.yld.iloc[-1]), 3), 'tail_bp': float(g.tl.iloc[-1])},
              'cover_by_fy': {str(int(y)): round(float(v), 2) for y, v in g.groupby('fy').cover.mean().items() if y in (2000, 2007, 2009, 2015, 2019, 2021, 2022, 2023, 2024, 2025, 2026)},
              'tail_conv_median_bp': {p: round(float(gc[(gc.fy >= int(p[:4])) & (gc.fy <= int(p[5:]))].tl.median()), 2) for p in ('1998-2007', '2008-2019', '2020-2026')},
              'tail_conv_max': {'bp': float(gc.tl.max()), 'date': str(gc.loc[gc.tl.idxmax(), 'date'].date()), 'name': gc.loc[gc.tl.idxmax(), 'name']},
              'uncovered': [{'date': str(r.date.date()), 'name': r['name'], 'cover': float(r.cover)} for _, r in g[g.cover < 1].iterrows()]}
byfy = g.pivot_table(index='fy', columns='bucket', values='total', aggfunc='sum').fillna(0) / 1e3
R['gilts']['nominal_bn_by_fy'] = {str(int(y)): {k: round(float(v), 1) for k, v in byfy.loc[y].items()} for y in (2007, 2009, 2019, 2020, 2022, 2024, 2025, 2026) if y in byfy.index}
R['gilts']['long_share_conv_pct_by_fy'] = {str(int(y)): round(float(byfy.loc[y, 'Long (over 15 years)'] / byfy.loc[y].drop('Index-linked').sum() * 100), 1)
                                           for y in (2005, 2010, 2015, 2019, 2021, 2022, 2023, 2024, 2025, 2026) if y in byfy.index}
# autumn 2022
g22 = g[(g.date >= '2022-09-01') & (g.date <= '2022-11-30')]
R['gilts']['autumn_2022'] = [{'date': str(r.date.date()), 'name': r['name'], 'cover': float(r.cover), 'tail': None if pd.isna(r.tl) else float(r.tl)} for _, r in g22.iterrows()]
json.dump(R, open('part4_results.json', 'w'), indent=1, default=str)

# ============ figures ============
# 1. issuance
cols = [('Bills', GR), ('Notes', C1), ('Bonds', C2), ('TIPS', C3), ('FRNs', PU)]
gg = gross.loc[1980:2025]
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.4))
bot = np.zeros(len(gg))
for k, col in cols:
    ax.bar(gg.index, gg[k], bottom=bot, color=col, width=.85, label=k); bot += gg[k].values
ax.set_ylabel('$ trillion a year'); ax.set_title('Gross sales at Treasury auctions, all securities', fontsize=10); ax.legend(fontsize=8, loc='upper left')
bot = np.zeros(len(gg))
for k, col in cols[1:]:
    bx.bar(gg.index, gg[k], bottom=bot, color=col, width=.85, label=k); bot += gg[k].values
bx.set_ylabel('$ trillion a year'); bx.set_title('Coupon securities only (notes, bonds, TIPS, FRNs)', fontsize=10)
for z in (ax, bx): z.set_xlim(1979, 2026)
fig.tight_layout(); fig.savefig(P + 'fig_issuance.png'); plt.close(fig)

# 2. ten-year auctions
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.4))
ax.scatter(btc.index, btc.values, s=9, color=C1, alpha=.6, label='each auction')
ax.plot(btc.rolling(12, min_periods=6).mean(), color=C2, lw=1.6, label='average of last 12 auctions')
ax.set_ylabel('bid-to-cover ratio'); ax.set_title('Ten-year note auctions: bids received ÷ amount sold', fontsize=10); ax.legend(fontsize=8, loc='upper left')
oo = t10[t10.offering_amt > 0]
ax2 = ax.twinx(); ax2.step(oo.date, oo.offering_amt / 1e9, color=GR, lw=.9, where='post'); ax2.set_ylabel('amount offered, $ billion', color=GR)
ax2.spines['right'].set_visible(True); ax2.grid(False); ax2.set_ylim(0, 160); ax.set_ylim(1, 3.5)
sh = s[['ind', 'dir', 'pd']].rolling(12, min_periods=6).mean()
bx.stackplot(sh.index, sh['ind'], sh['dir'], sh['pd'], colors=[C1, C3, C2], alpha=.85,
             labels=['indirect bidders (via dealers: foreign central banks, funds)', 'direct bidders (bid on their own account)', 'primary dealers'])
bx.set_ylim(0, 100); bx.set_ylabel('% of competitive awards (average of last 12 auctions)')
bx.set_title('Who buys ten-year notes at auction', fontsize=10); bx.legend(fontsize=7.5, loc='lower left')
fig.tight_layout(); fig.savefig(P + 'fig_auctions.png'); plt.close(fig)

# 3. repo
fig, (ax, bx) = plt.subplots(2, 1, figsize=(11, 6.4), sharex=True, gridspec_kw={'height_ratios': [1.15, 1]})
ax.plot(spr.index, spr.values, color=C1, lw=.7)
ax.axhline(0, color=GR, lw=.6); ax.set_ylim(-30, 70)
ax.set_ylabel('SOFR minus interest on reserves, bp')
ax.annotate(f'17 Sep 2019: SOFR {sofr["2019-09-17"]:.2f}%,\n{spr["2019-09-17"]:.0f}bp above interest on reserves (off the scale)', (pd.Timestamp('2019-09-17'), 70), xytext=(pd.Timestamp('2020-03-01'), 52),
            fontsize=8, arrowprops=dict(arrowstyle='->', color='k', lw=.6))
ax.set_title('The price of overnight Treasury repo: the secured overnight financing rate (SOFR) against interest on reserve balances', fontsize=10)
bx.plot(vol.index, vol.values / 1e3, color=C2, lw=1.2, label='daily repo volume in SOFR')
bx.plot(rrp['2018-04':].index, rrp['2018-04':].values / 1e3, color=C3, lw=1.2, label="cash parked at the Fed's overnight reverse repo facility")
bx.set_ylabel('$ trillion'); bx.legend(fontsize=8, loc='upper left')
fig.tight_layout(); fig.savefig(P + 'fig_repo.png'); plt.close(fig)

# 4. futures
fig, ax = plt.subplots(figsize=(11, 4.4))
ax.plot(f.index, f.lev_net, color=C2, lw=1.4, label='leveraged funds (hedge funds): net position')
ax.plot(f.index, f.am_net, color=C1, lw=1.4, label='asset managers (pension, mutual and index funds): net position')
ax.plot(f.index, f.dl_net, color=GR, lw=1, label='dealers: net position')
ax.axhline(0, color='k', lw=.5)
for d, lab in [('2020-03-10', 'March 2020'), ('2025-04-08', 'April 2025')]:
    ax.axvline(pd.Timestamp(d), color=RD, lw=.7, ls=':'); ax.text(pd.Timestamp(d), ax.get_ylim()[1] * .92 if False else 1350, ' ' + lab, color=RD, fontsize=8)
ax.set_ylabel('$ billion face value'); ax.set_ylim(-1600, 1600)
ax.set_title('Net positions in US Treasury futures (2-, 5- and 10-year notes, ultra 10-year, bond and ultra bond), weekly', fontsize=10)
ax.legend(fontsize=8, loc='lower left')
fig.tight_layout(); fig.savefig(P + 'fig_futures.png'); plt.close(fig)

# 5. gilts
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.6))
for b_, col in [('Short (under 7 years)', C3), ('Medium (7–15 years)', C1), ('Long (over 15 years)', C2), ('Index-linked', PU)]:
    z = g[g.bucket == b_]; ax.scatter(z.date, z.cover, s=8, color=col, alpha=.6, label=b_)
ax.axhline(1, color=RD, lw=.7, ls=':'); ax.set_ylim(0, 6)
ax.annotate('25 Mar 2009: 4¼% 2049\nuncovered (0.93)', (pd.Timestamp('2009-03-25'), 0.93), xytext=(pd.Timestamp('2010-06-01'), 0.35), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.6)); ax.set_ylabel('cover ratio (bids ÷ amount sold)')
ax.set_title('Gilt auctions since 1998: cover ratio of each auction', fontsize=10); ax.legend(fontsize=7.5, loc='upper left', ncol=2)
by = byfy.loc[1998:2025]
bot = np.zeros(len(by))
for b_, col in [('Short (under 7 years)', C3), ('Medium (7–15 years)', C1), ('Long (over 15 years)', C2), ('Index-linked', PU)]:
    bx.bar(by.index, by[b_], bottom=bot, color=col, width=.85, label=b_); bot += by[b_].values
bx.set_ylabel('£ billion nominal a year'); bx.set_xlabel('financial year beginning April')
bx.set_title('Nominal amount sold at gilt auctions, by maturity', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_gilts.png'); plt.close(fig)
print(json.dumps(R, indent=1, default=str))
