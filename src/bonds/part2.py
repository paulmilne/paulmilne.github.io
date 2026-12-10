# Bonds, Part 2: the maths. Figures and numbers for economics/bonds-2-the-maths/.
# Inputs (run get_data.sh first): FRED constant-maturity Treasury yields; Federal Reserve Board GSW zero-coupon curve
# (Gurkaynak, Sack and Wright 2007, feds200628.csv).
import json, os, numpy as np, pandas as pd
from style import *
P = '../../economics/bonds-2-the-maths/'; os.makedirs(P, exist_ok=True)
D = 'data/'
def fred(s):
    x = pd.read_csv(D + f'fred_{s}.csv', na_values='.', parse_dates=[0]); x = x.set_index(x.columns[0]).iloc[:, 0].dropna()
    return x.astype(float)
R = {}

# ---------- bond analytics (semi-annual coupons, as for US Treasuries and gilts) ----------
def cashflows(T, c, f=2, F=100.0):
    n = int(round(T * f)); t = np.arange(1, n + 1) / f
    cf = np.full(n, F * c / f); cf[-1] += F
    return t, cf
def price(y, T, c, f=2):
    t, cf = cashflows(T, c, f); return float(np.sum(cf / (1 + y / f) ** (t * f)))
def analytics(y, T, c, f=2):
    t, cf = cashflows(T, c, f); df = (1 + y / f) ** (-t * f); p = np.sum(cf * df)
    mac = np.sum(t * cf * df) / p; mod = mac / (1 + y / f)
    conv = np.sum(cf * df * t * (t + 1 / f)) / (p * (1 + y / f) ** 2)
    return {'price': round(float(p), 3), 'macaulay': round(float(mac), 2), 'modified': round(float(mod), 2),
            'convexity': round(float(conv), 1), 'dv01_per_100': round(float(mod * p / 1e4), 4)}
def perp_price(y, c): return 100 * c / y
y0 = 0.05
R['table'] = {f'{T}y 5% coupon': analytics(y0, T, 0.05) for T in (2, 5, 10, 30)}
R['table']['10y zero'] = analytics(y0, 10, 0.0); R['table']['30y zero'] = analytics(y0, 30, 0.0)
R['table']['perpetual 5%'] = {'price': 100.0, 'macaulay': round((1 + y0) / y0, 2), 'modified': round(1 / y0, 2), 'convexity': round(2 / y0 ** 2, 1),
                              'dv01_per_100': round(100 / y0 / 1e4, 4), 'note': 'annual-pay perpetuity: modified duration 1/y, convexity 2/y^2'}
# duration vs convexity approximation for the 30-year bond
a30 = analytics(y0, 30, 0.05)
err = {}
for dy in (-0.03, -0.01, 0.01, 0.03):
    true = price(y0 + dy, 30, 0.05) / 100 - 1
    d1 = -a30['modified'] * dy; d2 = d1 + 0.5 * a30['convexity'] * dy ** 2
    err[f'{int(dy * 1e4):+d}bp'] = {'true_pct': round(true * 100, 2), 'duration_pct': round(d1 * 100, 2), 'dur_conv_pct': round(d2 * 100, 2)}
R['approx_30y'] = err

# ---------- 2022: what duration meant in practice (GSW zero-coupon yields) ----------
g = pd.read_csv(D + 'feds200628.csv', skiprows=9, parse_dates=['Date']).set_index('Date')
Y = g[[f'SVENY{m:02d}' for m in range(1, 31)]].dropna(); Y.columns = range(1, 31)
def zchange(T, d0, d1):
    y0_, y1_ = Y.loc[:d0, T].iloc[-1] / 100, Y.loc[:d1, T].iloc[-1] / 100
    true = np.exp(-T * (y1_ - y0_)) - 1          # continuously compounded zero, one year shorter ignored (pure yield effect)
    return {'y_start': round(y0_ * 100, 2), 'y_end': round(y1_ * 100, 2), 'dy_bp': round((y1_ - y0_) * 1e4),
            'price_change_pct': round(true * 100, 1), 'duration_approx_pct': round(-T * (y1_ - y0_) * 100, 1)}
R['y2022'] = {f'{T}y zero': zchange(T, '2021-12-31', '2022-12-31') for T in (2, 10, 30)}
# with roll-down/carry: actual holding-period return of a 30y zero bought end-2021 and held to end-2022
def hpr(T, d0, d1):
    p0 = np.exp(-T * Y.loc[:d0, T].iloc[-1] / 100); p1 = np.exp(-(T - 1) * Y.loc[:d1, T - 1].iloc[-1] / 100)
    return round(float((p1 / p0 - 1) * 100), 1)
R['y2022_hpr'] = {f'{T}y zero': hpr(T, '2021-12-31', '2022-12-31') for T in (2, 10, 30)}

# ---------- yield curves on selected dates (FRED par/constant-maturity yields) ----------
MATS = [('DGS1MO', 1 / 12), ('DGS3MO', .25), ('DGS6MO', .5), ('DGS1', 1), ('DGS2', 2), ('DGS3', 3), ('DGS5', 5), ('DGS7', 7), ('DGS10', 10), ('DGS20', 20), ('DGS30', 30)]
cm = pd.concat({m: fred(s) for s, m in MATS}, axis=1)
spr = (cm[10] - cm[.25]).dropna()
inv23 = spr['2023'].idxmin()
DATES = [('1981-09-30', 'Sep 1981: inflation fight, inverted'), ('2020-12-31', 'Dec 2020: zero rates, steep'),
         (str(inv23.date()), f'{inv23:%b %Y}: deepest inversion of the 2020s'), ('2026-02-27', 'Feb 2026: before the Iran war'),
         (str(cm[10].dropna().index[-1].date()), f"{cm[10].dropna().index[-1]:%d %b %Y}: latest")]
R['curves'] = {}
for d, lab in DATES:
    row = cm.loc[:d].ffill().iloc[-1]
    R['curves'][d] = {'label': lab, **{str(k): (round(float(v), 2) if pd.notna(v) else None) for k, v in row.items()}}
R['inv23'] = {'date': str(inv23.date()), 'spread_10y_3m': round(float(spr[inv23]), 2)}

# ---------- spot, par and forward curves (GSW, latest date) ----------
last = Y.index[-1]
par = g.loc[last, [f'SVENPY{m:02d}' for m in range(1, 31)]].astype(float).values
fwd = g.loc[last, [f'SVENF{m:02d}' for m in range(1, 31)]].astype(float).values
zer = Y.loc[last].values
R['gsw_latest'] = {'date': str(last.date()), 'zero': {str(m): round(float(zer[m - 1]), 2) for m in (1, 2, 5, 10, 20, 30)},
                   'par': {str(m): round(float(par[m - 1]), 2) for m in (1, 2, 5, 10, 20, 30)},
                   'inst_forward': {str(m): round(float(fwd[m - 1]), 2) for m in (1, 2, 5, 10, 20, 30)}}
# forward from zeros, check: f(9,10) one-year forward 9 years ahead, continuous compounding
f910 = 10 * zer[9] - 9 * zer[8]
R['gsw_latest']['fwd_9_10_from_zeros'] = round(float(f910), 2)

# ---------- principal components of daily yield changes, 1-30 years ----------
dY = Y.loc['1985-11-25':].diff().dropna() * 100            # basis points
C = np.cov(dY.values.T); w, V = np.linalg.eigh(C); idx = w.argsort()[::-1]; w, V = w[idx], V[:, idx]
for k in range(3):
    if V[:, k].sum() < 0 and k == 0: V[:, k] *= -1
    if k == 1 and V[-1, k] < 0: V[:, k] *= -1
    if k == 2 and V[0, k] < 0: V[:, k] *= -1
share = w / w.sum()
R['pca'] = {'sample': [str(dY.index[0].date()), str(dY.index[-1].date())], 'n_days': int(len(dY)),
            'variance_share_pct': [round(float(s * 100), 1) for s in share[:5]], 'cum3_pct': round(float(share[:3].sum() * 100), 1),
            'pc1_loadings': {str(m): round(float(V[m - 1, 0]), 3) for m in (1, 2, 5, 10, 20, 30)},
            'pc2_loadings': {str(m): round(float(V[m - 1, 1]), 3) for m in (1, 2, 5, 10, 20, 30)},
            'pc3_loadings': {str(m): round(float(V[m - 1, 2]), 3) for m in (1, 2, 5, 10, 20, 30)},
            'sd_daily_bp': {str(m): round(float(dY[m].std()), 1) for m in (1, 2, 10, 30)}}
# stability: PCA by decade
dec = {}
for a, b in [('1986', '1995'), ('1996', '2005'), ('2006', '2015'), ('2016', '2026')]:
    x = dY.loc[a:b]; ww = np.linalg.eigvalsh(np.cov(x.values.T))[::-1]; dec[f'{a}-{b}'] = [round(float(v / ww.sum() * 100), 1) for v in ww[:3]]
R['pca']['by_decade'] = dec
json.dump(R, open('part2_results.json', 'w'), indent=1)

# ---------- figures ----------
# Figure 1: price-yield curves
ys = np.linspace(0.005, 0.12, 200)
fig, ax = plt.subplots(figsize=(11, 4.8))
for T, col in [(2, C3), (10, C1), (30, C2)]:
    ax.plot(ys * 100, [price(y, T, .05) for y in ys], color=col, lw=1.5, label=f'{T}-year bond, 5% coupon')
ax.plot(ys * 100, [perp_price(y, .05) for y in ys], color=PU, lw=1.5, label='perpetual (consol), 5% coupon')
p30 = 100; d30 = a30['modified']
yy = np.linspace(.02, .08, 50); ax.plot(yy * 100, p30 * (1 - d30 * (yy - .05)), color='k', lw=.9, ls='--', label='duration approximation for the 30-year at 5% (tangent)')
ax.axhline(100, color=GR, lw=.6); ax.axvline(5, color=GR, lw=.6)
ax.set_xlim(0, 12); ax.set_ylim(30, 220); ax.set_xlabel('yield to maturity, %'); ax.set_ylabel('price per 100 face value')
ax.legend(fontsize=8); ax.set_title('Price against yield: longer bonds are more sensitive, and the curves bend (convexity)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_price_yield.png'); plt.close(fig)

# Figure 2: approximation errors for the 30-year
dys = np.linspace(-.03, .03, 121)
true = np.array([price(y0 + d, 30, .05) / 100 - 1 for d in dys]) * 100
d1 = -a30['modified'] * dys * 100; d2 = d1 + .5 * a30['convexity'] * dys ** 2 * 100
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.4))
ax.plot(dys * 1e4, true, color='k', lw=1.6, label='exact')
ax.plot(dys * 1e4, d1, color=C1, lw=1.2, ls='--', label='duration only')
ax.plot(dys * 1e4, d2, color=C2, lw=1.2, ls=':', label='duration + convexity')
ax.axhline(0, color=GR, lw=.6); ax.axvline(0, color=GR, lw=.6)
ax.set_xlabel('change in yield, basis points'); ax.set_ylabel('% change in price'); ax.legend(fontsize=8)
ax.set_title('30-year 5% bond, starting at a 5% yield', fontsize=10)
bx.plot(dys * 1e4, d1 - true, color=C1, lw=1.2, ls='--', label='duration only')
bx.plot(dys * 1e4, d2 - true, color=C2, lw=1.2, ls=':', label='duration + convexity')
bx.axhline(0, color=GR, lw=.6); bx.set_xlabel('change in yield, basis points'); bx.set_ylabel('approximation error, percentage points')
bx.legend(fontsize=8); bx.set_title('Error of each approximation', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_convexity.png'); plt.close(fig)

# Figure 3: yield curves on selected dates
fig, ax = plt.subplots(figsize=(11, 4.8))
cols = [RD, C3, PU, GR, 'k']
for (d, lab), col in zip(DATES, cols):
    row = cm.loc[:d].ffill().iloc[-1].dropna()
    ax.plot(row.index, row.values, marker='o', ms=3.5, color=col, lw=1.4 if col == 'k' else 1.1, label=lab)
ax.set_xscale('log'); ax.set_xticks([1 / 12, .25, .5, 1, 2, 3, 5, 7, 10, 20, 30]); ax.set_xticklabels(['1m', '3m', '6m', '1y', '2y', '3y', '5y', '7y', '10y', '20y', '30y'])
ax.minorticks_off(); ax.set_xlabel('maturity (log scale)'); ax.set_ylabel('yield, %'); ax.legend(fontsize=8, loc='center right')
ax.set_title('The US Treasury yield curve on five dates', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_curves.png'); plt.close(fig)

# Figure 4: zero, par and forward curves
m = np.arange(1, 31)
fig, ax = plt.subplots(figsize=(11, 4.4))
ax.plot(m, zer, color=C1, lw=1.5, label='zero-coupon (spot) yield')
ax.plot(m, par, color='k', lw=1.2, ls='--', label='par yield (coupon that prices the bond at 100)')
ax.plot(m, fwd, color=C2, lw=1.5, label='instantaneous forward rate')
ax.set_xlabel('maturity, years'); ax.set_ylabel('% a year'); ax.legend(fontsize=8)
ax.set_title(f'Spot, par and forward curves, US Treasuries, {last:%d %B %Y} (Federal Reserve GSW model)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_spot_forward.png'); plt.close(fig)

# Figure 5: principal components
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={'width_ratios': [1.6, 1]})
for k, (lab, col) in enumerate([('1: level', C1), ('2: slope', C2), ('3: curvature', C3)]):
    ax.plot(m, V[:, k], color=col, lw=1.6, label=f'component {lab} ({share[k] * 100:.1f}% of variance)')
ax.axhline(0, color=GR, lw=.6); ax.set_xlabel('maturity, years'); ax.set_ylabel('loading (eigenvector element)'); ax.legend(fontsize=8)
ax.set_title(f'Principal components of daily changes in zero-coupon yields, {dY.index[0]:%Y}–{dY.index[-1]:%Y}', fontsize=10)
bx.bar(range(1, 9), share[:8] * 100, color=[C1, C2, C3] + [GR] * 5)
bx.set_xlabel('component'); bx.set_ylabel('% of variance explained'); bx.set_title('Variance explained', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_pca.png'); plt.close(fig)
print(json.dumps(R, indent=1))
