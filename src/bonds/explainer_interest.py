# Explainer: interest, compounding and present value. Figures and numbers for explainers/interest-and-present-value/.
# Everything is calculated except the returns in the last section, which use Shiller's ie_data.xls (data/, from get_data.sh).
import json, os, numpy as np
from style import *
P = '../../explainers/interest-and-present-value/'; os.makedirs(P, exist_ok=True)
R = {}

# simple vs compound
P0, r = 100.0, 0.05
R['simple_compound'] = {str(t): {'simple': round(P0 * (1 + r * t), 2), 'annual': round(P0 * (1 + r) ** t, 2),
                                 'monthly': round(P0 * (1 + r / 12) ** (12 * t), 2), 'continuous': round(P0 * np.exp(r * t), 2)}
                        for t in (1, 10, 30, 50, 100)}
# Bernoulli's problem: 100% a year compounded m times
R['bernoulli'] = {str(m): round((1 + 1 / m) ** m, 6) for m in (1, 2, 4, 12, 52, 365, 8760)}
R['bernoulli']['e'] = round(float(np.e), 6)
# effective annual rate for 5% nominal
R['ear_5pct'] = {lab: round(((1 + r / m) ** m - 1) * 100, 4) for lab, m in [('annual', 1), ('semi-annual', 2), ('quarterly', 4), ('monthly', 12), ('daily', 365)]}
R['ear_5pct']['continuous'] = round((np.exp(r) - 1) * 100, 4)
# rule of 72
rates = np.array([1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25])
exact = np.log(2) / np.log(1 + rates / 100)
R['doubling'] = {str(int(x)): {'exact': round(float(e), 2), 'r72': round(72 / x, 2), 'r70': round(70 / x, 2), 'r69_3': round(69.3 / x, 2)} for x, e in zip(rates, exact)}
# discounting
R['pv_100'] = {f'{int(rr * 100)}%': {str(t): round(100 / (1 + rr) ** t, 2) for t in (1, 10, 30, 50, 100)} for rr in (0.02, 0.05, 0.10)}
# annuity: repayment mortgage
L, n, i = 200000, 25 * 12, 0.05 / 12
pay = L * i / (1 - (1 + i) ** -n)
R['mortgage'] = {'loan': L, 'years': 25, 'rate': '5% a year, monthly', 'payment': round(pay, 2), 'total_paid': round(pay * n), 'total_interest': round(pay * n - L)}
# perpetuity and growing perpetuity
R['perpetuity'] = {'c5_r5': 100.0, 'c5_r2.5': 200.0, 'gordon_c5_r6_g2': round(5 / (0.06 - 0.02), 2), 'gordon_c5_r6_g4': round(5 / (0.06 - 0.04), 2)}
# NPV and IRR of a project: invest 1,000, receive 150 a year for 10 years
cf = np.array([-1000] + [150] * 10, dtype=float)
npv = lambda rr: float(np.sum(cf / (1 + rr) ** np.arange(len(cf))))
lo, hi = 0.0, 0.5
for _ in range(200):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if npv(mid) > 0 else (lo, mid)
irr = (lo + hi) / 2
R['project'] = {'npv_at': {f'{int(x * 100)}%': round(npv(x), 2) for x in (0.0, 0.03, 0.05, 0.08, 0.10)}, 'irr_pct': round(irr * 100, 3)}
# a bond's yield is its IRR: 10-year 5% annual coupon bought at 95
bcf = np.array([-95] + [5] * 9 + [105], dtype=float)
bnpv = lambda rr: float(np.sum(bcf / (1 + rr) ** np.arange(len(bcf))))
lo, hi = 0.0, 0.5
for _ in range(200):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if bnpv(mid) > 0 else (lo, mid)
R['bond_irr'] = {'price': 95, 'coupon': 5, 'years': 10, 'ytm_pct': round((lo + hi) / 2 * 100, 3), 'current_yield_pct': round(5 / 95 * 100, 3)}
# Fisher: nominal 5%, inflation 3%
R['fisher'] = {'nominal': 5, 'inflation': 3, 'real_exact': round((1.05 / 1.03 - 1) * 100, 3), 'real_approx': 2.0}
R['fisher_purchasing_power_30y_3pct'] = round(100 / 1.03 ** 30, 2)
# the Bank of England's 1694 loan, as a thought experiment
R['boe_1694'] = {'principal_m': 1.2, 'rate': 8, 'years': 332, 'simple_m': round(1.2 * (1 + 0.08 * 332), 1), 'compound_m': float(f'{1.2 * 1.08 ** 332:.3g}')}
json.dump(R, open('explainer_interest_results.json', 'w'), indent=1)

# ---------- figures ----------
t = np.linspace(0, 100, 401)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.4))
for z, logy in ((ax, False), (bx, True)):
    z.plot(t, P0 * (1 + r * t), color=GR, lw=1.5, label='simple interest: 100(1 + 0.05t)')
    z.plot(t, P0 * (1 + r) ** t, color=C1, lw=1.5, label='compound, annually: 100(1.05)$^t$')
    z.plot(t, P0 * np.exp(r * t), color=C2, lw=1.2, ls='--', label='compound, continuously: 100e$^{0.05t}$')
    z.set_xlabel('years')
    if logy: z.set_yscale('log'); z.set_title('Same, logarithmic scale: compounding is a straight line', fontsize=10)
    else: z.set_title('£100 at 5% a year', fontsize=10); z.set_ylabel('£')
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(P + 'fig_compound.png'); plt.close(fig)

ms = np.unique(np.round(np.logspace(0, 4, 60))).astype(int)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.2))
ax.semilogx(ms, (1 + 1 / ms) ** ms, color=C1, marker='o', ms=3, lw=1)
ax.axhline(np.e, color=C2, ls='--', lw=1); ax.text(1.2, np.e + .03, 'e = 2.71828…', color=C2, fontsize=9)
for m, lab in [(1, 'annual'), (12, 'monthly'), (365, 'daily')]:
    ax.annotate(f'{lab}: {(1 + 1 / m) ** m:.4f}', (m, (1 + 1 / m) ** m), xytext=(10, 2) if m == 1 else (8, -14), textcoords='offset points', fontsize=8)
ax.set_xlabel('compounding periods a year, m (log scale)'); ax.set_ylabel('value of £1 after one year')
ax.set_title("Bernoulli's question: 100% a year, compounded m times", fontsize=10)
ear = ((1 + r / ms) ** ms - 1) * 100
bx.semilogx(ms, ear, color=C1, marker='o', ms=3, lw=1); bx.axhline((np.exp(r) - 1) * 100, color=C2, ls='--', lw=1)
bx.text(1.2, (np.exp(r) - 1) * 100 + .002, f'continuous: {(np.exp(r) - 1) * 100:.4f}%', color=C2, fontsize=9)
bx.set_xlabel('compounding periods a year, m (log scale)'); bx.set_ylabel('effective annual rate (AER), %')
bx.set_title('A 5% nominal rate, compounded m times', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_frequency.png'); plt.close(fig)

rr = np.linspace(0.5, 30, 300)
ex = np.log(2) / np.log(1 + rr / 100)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.2))
ax.plot(rr, ex, color='k', lw=1.6, label='exact: ln 2 / ln(1 + r)')
ax.plot(rr, 72 / rr, color=C1, lw=1, ls='--', label='rule of 72'); ax.plot(rr, 70 / rr, color=C2, lw=1, ls=':', label='rule of 70')
ax.set_ylim(0, 40); ax.set_xlabel('interest rate, % a year'); ax.set_ylabel('years to double'); ax.legend(fontsize=8)
ax.set_title('Doubling time', fontsize=10)
for k, col, lab in [(72, C1, 'rule of 72'), (70, C2, 'rule of 70'), (69.3, C3, 'rule of 69.3')]:
    bx.plot(rr, (k / rr - ex) / ex * 100, color=col, lw=1.2, label=lab)
bx.axhline(0, color=GR, lw=.6); bx.set_xlabel('interest rate, % a year'); bx.set_ylabel('error, % of exact doubling time'); bx.legend(fontsize=8)
bx.set_title('Error of each rule', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_rule72.png'); plt.close(fig)

yrs = np.linspace(0, 100, 401)
fig, ax = plt.subplots(figsize=(11, 4.2))
for rate, col in [(0.02, C3), (0.05, C1), (0.10, C2)]:
    ax.plot(yrs, 100 / (1 + rate) ** yrs, color=col, lw=1.5, label=f'discount rate {int(rate * 100)}%')
    ax.plot(30, 100 / (1 + rate) ** 30, 'o', color=col, ms=4); ax.annotate(f'£{100 / (1 + rate) ** 30:.2f}', (30, 100 / (1 + rate) ** 30), xytext=(6, 4), textcoords='offset points', fontsize=8, color=col)
ax.axvline(30, color=GR, lw=.6, ls=':'); ax.set_xlabel('years until the payment'); ax.set_ylabel('present value of £100, £')
ax.legend(fontsize=8); ax.set_title('Present value of £100 received in the future', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_discount.png'); plt.close(fig)

xs = np.linspace(0, 0.2, 201)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.2))
ax.plot(xs * 100, [npv(x) for x in xs], color=C1, lw=1.6); ax.axhline(0, color=GR, lw=.6)
ax.plot(irr * 100, 0, 'o', color=C2); ax.annotate(f'IRR = {irr * 100:.2f}%', (irr * 100, 0), xytext=(8, 10), textcoords='offset points', color=C2, fontsize=9)
ax.set_xlabel('discount rate, %'); ax.set_ylabel('NPV, £'); ax.set_title('Project: pay £1,000 now, receive £150 a year for 10 years', fontsize=10)
yb = R['bond_irr']['ytm_pct'] / 100
bx.plot(xs * 100, [bnpv(x) for x in xs], color=C1, lw=1.6); bx.axhline(0, color=GR, lw=.6)
bx.plot(yb * 100, 0, 'o', color=C2); bx.annotate(f'IRR = yield to maturity = {yb * 100:.2f}%', (yb * 100, 0), xytext=(8, 10), textcoords='offset points', color=C2, fontsize=9)
bx.set_xlabel('discount rate, %'); bx.set_ylabel('NPV per 100 face value'); bx.set_title('Bond: pay 95 for a 10-year 5% bond', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_npv.png'); plt.close(fig)
print(json.dumps(R, indent=1))

# ---------- arithmetic and geometric growth rates ----------
import pandas as pd
# two-period example and the multiplicative coin game (+50% / -40%)
R['two_period'] = {'returns': [50, -50], 'arith': 0.0, 'geom': round((np.sqrt(1.5 * 0.5) - 1) * 100, 2)}
up, dn = 0.5, -0.4
A_c, G_c = (up + dn) / 2, np.sqrt((1 + up) * (1 + dn)) - 1
rng = np.random.default_rng(1)
N, T = 100000, 50
W = np.cumprod(np.where(rng.random((N, T)) < 0.5, 1 + up, 1 + dn), axis=1)
W = np.hstack([np.ones((N, 1)), W])
R['coin'] = {'up_pct': 50, 'down_pct': -40, 'arith_pct': round(A_c * 100, 2), 'geom_pct': round(G_c * 100, 2),
             'rounds': T, 'expected_wealth': round((1 + A_c) ** T, 2), 'typical_wealth': round((1 + G_c) ** T, 4),
             'sim_players': N, 'sim_mean': round(float(W[:, -1].mean()), 2), 'sim_median': round(float(np.median(W[:, -1])), 4),
             'sim_share_below_start_pct': round(float((W[:, -1] < 1).mean() * 100), 1),
             'sim_share_above_expected_pct': round(float((W[:, -1] > (1 + A_c) ** T).mean() * 100), 2)}
# Shiller: real total returns on US stocks and long government bonds, January to January
x = pd.read_excel('data/shiller_ie_data.xls', sheet_name='Data', header=None).iloc[8:, [0, 9, 18]]
x.columns = ['date', 'stock', 'bond']; x = x[pd.to_numeric(x.date, errors='coerce').notna()].astype(float)
jan = x[np.isclose(x.date % 1, 0.01)].set_index(x.date[np.isclose(x.date % 1, 0.01)].astype(int))
ann = (jan.shift(-1) / jan - 1)[['stock', 'bond']].dropna()
ann = ann.loc[1871:2022]
R['shiller'] = {'years': f'{ann.index[0]}-{ann.index[-1]}', 'n': len(ann)}
for k in ('stock', 'bond'):
    rr_ = ann[k].values; a = rr_.mean(); g = np.prod(1 + rr_) ** (1 / len(rr_)) - 1; s = rr_.std()
    R['shiller'][k] = {'arith_pct': round(a * 100, 2), 'geom_pct': round(g * 100, 2), 'sd_pct': round(s * 100, 2),
                       'approx_pct': round((a - s ** 2 / 2) * 100, 2), 'mean_log_pct': round(np.log(1 + rr_).mean() * 100, 2),
                       'growth_actual': round(float(np.prod(1 + rr_)), 1), 'growth_at_arith': round(float((1 + a) ** len(rr_)), 1),
                       'worst_pct': round(rr_.min() * 100, 1), 'worst_year': int(ann[k].idxmin()), 'best_pct': round(rr_.max() * 100, 1), 'best_year': int(ann[k].idxmax())}
json.dump(R, open('explainer_interest_results.json', 'w'), indent=1)

fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.6))
tt = np.arange(T + 1)
for i in range(150): ax.plot(tt, W[i], color=GR, lw=.4, alpha=.5)
ax.plot(tt, (1 + A_c) ** tt, color=C1, lw=1.8, label=f'expected value: grows at the arithmetic mean, +{A_c * 100:.0f}% a round')
ax.plot(tt[::2], np.median(W, axis=0)[::2], color=C2, lw=1.8, label=f'median of {N:,} players (even rounds)')
ax.plot(tt, (1 + G_c) ** tt, color='k', lw=1, ls='--', label=f'geometric mean, −{abs(G_c) * 100:.2f}% a round')
ax.set_yscale('log'); ax.set_ylim(1e-4, 1e3); ax.set_xlabel('round'); ax.set_ylabel('wealth, starting at 1 (log scale)')
ax.set_title('A coin game: +50% on heads, −40% on tails', fontsize=10); ax.legend(fontsize=7.5, loc='lower left')
yrs_ = np.r_[ann.index[0], ann.index + 1]
for k, col, lab in (('stock', C1, 'US stocks'), ('bond', C3, 'US long government bonds')):
    d = R['shiller'][k]; n_ = np.arange(len(ann) + 1)
    bx.plot(yrs_, np.r_[1, np.cumprod(1 + ann[k].values)], color=col, lw=1.6, label=f'{lab}: actual (geometric {d["geom_pct"]:.2f}%)')
    bx.plot(yrs_, (1 + d['arith_pct'] / 100) ** n_, color=col, lw=1, ls=':', label=f'{lab}: compounded at the arithmetic mean, {d["arith_pct"]:.2f}%')
bx.set_yscale('log'); bx.set_xlabel('year'); bx.set_ylabel('real value of $1 invested in January 1871 (log scale)')
bx.set_title('US real total returns, 1871–2022', fontsize=10); bx.legend(fontsize=7.5, loc='upper left')
fig.tight_layout(); fig.savefig(P + 'fig_arith_geom.png'); plt.close(fig)
print(json.dumps({k: R[k] for k in ('two_period', 'coin', 'shiller')}, indent=1))
