# UK Energy, Part 4: is the North Sea still viable? Field-by-field production, cohorts and field sizes, Hubbert linearisation
# and decline projections, a stylised field model under four tax regimes, Monte Carlo prices, and security and emissions checks.
# Inputs (see get_data.sh and get_nsta.py): data/nsta_pprs_*.csv and .json, data/brent_daily.csv. Model: field_model.py.
# Outputs: figures in economics/energy-4-north-sea/ and every number quoted in the post in part4_results.json.
import json, os, numpy as np, pandas as pd
from style import *
from field_model import BASE, REGIMES, YEARS, production, cashflows
P = '../../economics/energy-4-north-sea/'; os.makedirs(P, exist_ok=True)
R = {}; r1 = lambda v: round(float(v), 1)
A = pd.read_csv('data/nsta_pprs_annual.csv').set_index('year'); A['total'] = A.oil_cond_mboe + A.gas_mboe
C = pd.read_csv('data/nsta_pprs_cohorts.csv').set_index('year')
FC = pd.read_csv('data/nsta_pprs_field_cohorts.csv').set_index('cohort')
S = json.load(open('data/nsta_pprs_summary.json'))
NSTA = dict(produced_end2025=48.1, p2=2.5, c2=6.5, prospective_end2024=4.6, decom_bn_gbp=43.4, uoc_gbp=17.81, brent_gbp_2025=52.33, brent_usd_2025=69.37, output_2025=401)
R['nsta'] = NSTA; R['pprs'] = S
months_2026 = 9; ann2026 = A.loc[2026, 'total'] * 12 / months_2026

# ---------- 1. the basin ----------
R['peak'] = {'year': int(A.total.loc[:2025].idxmax()), 'mboe': r1(A.total.max())}
R['oil_peak'] = {'year': int(A.oil_cond_mboe.idxmax()), 'mboe': r1(A.oil_cond_mboe.max())}
R['gas_peak'] = {'year': int(A.gas_mboe.idxmax()), 'mboe': r1(A.gas_mboe.max())}
R['total_2025'] = r1(A.loc[2025, 'total']); R['kboed_2025'] = r1(A.loc[2025, 'total'] / 0.365); R['pct_of_peak_2025'] = r1(100 * A.loc[2025, 'total'] / A.total.max())
R['annualised_2026'] = r1(ann2026); R['change_2026_vs_2025_pct'] = r1(100 * (ann2026 / A.loc[2025, 'total'] - 1))
R['fields_peak'] = {'year': int(A.n_fields.idxmax()), 'n': int(A.n_fields.max())}; R['fields_2025'] = int(A.loc[2025, 'n_fields'])
R['flare_vent_change_2018_2025_pct'] = r1(100 * ((A.loc[2025, 'flare_ksm3'] + A.loc[2025, 'vent_ksm3']) / (A.loc[2018, 'flare_ksm3'] + A.loc[2018, 'vent_ksm3']) - 1))
fig, ax = plt.subplots(figsize=(10, 4.4)); yy = A.index[A.index <= 2025]
ax.stackplot(yy, A.oil_cond_mboe.loc[yy], A.gas_mboe.loc[yy], colors=[C2, C1], labels=['oil and condensate', 'gas (associated and dry, gross)'], alpha=.9)
ax.plot([2026], [ann2026], 'o', color='k', ms=5); ax.annotate('2026, January–September\nannualised', (2026, ann2026), xytext=(2012.5, 900), fontsize=8, arrowprops=dict(arrowstyle='->', lw=.7))
ax2 = ax.twinx(); ax2.plot(A.index[A.index <= 2025], A.n_fields.loc[:2025], color='k', lw=1.2, ls='--', label='producing fields (right axis)'); ax2.set_ylim(0, 350); ax2.grid(False); ax2.set_ylabel('producing fields')
ax.set_xlim(1975, 2026.5); ax.set_ylabel('million boe a year'); ax.legend(loc='upper left', fontsize=8.5); ax2.legend(loc='upper right', fontsize=8.5)
ax.set_title('UK offshore oil and gas production, 1975–2026', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_basin.png'); plt.close(fig)

# ---------- 2. cohorts and field sizes ----------
cols = list(C.columns); colours = ['#3b3b3b', '#6b4f2a', C2, GO, C1, C3]
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={'width_ratios': [1.45, 1]})
yy = C.index[C.index <= 2025]
axs[0].stackplot(yy, *[C.loc[yy, c] for c in cols], colors=colours, labels=[f'fields starting {c}' for c in cols], alpha=.92)
axs[0].set_xlim(1975, 2025); axs[0].set_ylabel('million boe a year'); axs[0].legend(fontsize=7.5, loc='upper right'); axs[0].set_title('Production by the decade each field started', fontsize=9.5)
x = np.arange(len(FC)); axs[1].bar(x, FC.median_cum_mmboe, color=colours, edgecolor='k', lw=.4)
for i, (c, row) in enumerate(FC.iterrows()): axs[1].text(i, row.median_cum_mmboe * 1.15, f'{row.median_cum_mmboe:.0f}\n({int(row.n_fields)} fields)', ha='center', fontsize=7.5)
axs[1].set_yscale('log'); axs[1].set_ylim(1, 3000); axs[1].set_xticks(x); axs[1].set_xticklabels(FC.index, fontsize=8); axs[1].set_ylabel('median cumulative output per field, MMboe (log)')
axs[1].set_title('Fields have got smaller: the creaming curve', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_cohorts.png'); plt.close(fig)
R['cohort_share_2025'] = {c: r1(100 * C.loc[2025, c] / C.loc[2025].sum()) for c in cols}
R['cohort_median_field'] = {c: r1(FC.loc[c, 'median_cum_mmboe']) for c in FC.index}
R['ratio_median_1970s_to_2010s'] = r1(FC.loc['1975-79', 'median_cum_mmboe'] / FC.loc['2010s', 'median_cum_mmboe'])

# ---------- 3. how much is left: Hubbert linearisation and decline ----------
P_ = A.total.loc[1975:2025]; Q = P_.cumsum()
m = (P_.index >= 2000)
slope, intercept = np.polyfit(Q[m] / 1000, (P_ / Q)[m], 1)          # P/Q = a + b Q (Q in bn boe)
URR = -intercept / slope; k = intercept
R['hubbert'] = {'a_per_yr': round(float(intercept), 4), 'b': round(float(slope), 5), 'urr_bn': round(float(URR), 1), 'cum_2025_bn': round(float(Q.loc[2025] / 1000), 1), 'remaining_bn': round(float(URR - Q.loc[2025] / 1000), 1)}
Rr = (P_ / Q)[m]; fitted = intercept + slope * Q[m] / 1000; R['hubbert']['r2'] = round(float(1 - ((Rr - fitted) ** 2).sum() / ((Rr - Rr.mean()) ** 2).sum()), 3)
d_slope, d_int = np.polyfit(np.arange(2019, 2026), np.log(A.total.loc[2019:2025].values), 1)
dec = 1 - np.exp(d_slope); R['decline_2019_2025_pct'] = r1(100 * dec)
yrs = np.arange(2026, 2061); proj = A.loc[2025, 'total'] * np.exp(d_slope * (yrs - 2025))
R['decline_projection'] = {'cum_2026_2060_bn': round(float(proj.sum() / 1000), 2), 'mboe_2030': r1(proj[yrs == 2030][0]), 'mboe_2035': r1(proj[yrs == 2035][0]), 'mboe_2040': r1(proj[yrs == 2040][0])}
R['decline_years_to_use_2p'] = int(yrs[np.argmax(np.cumsum(proj) >= NSTA['p2'] * 1000)])
# a hand-off: production needed to use 2P and half the contingent resource at the same decline rate
def scaled(total_bn):
    base = np.exp(d_slope * (yrs - 2025)); return total_bn * 1000 * base / base.sum()
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.3))
ax = axs[0]; ax.scatter(Q / 1000, P_ / Q * 100, s=12, c=np.where(P_.index >= 2000, C1, GR))
qq = np.linspace(20, URR, 50); ax.plot(qq, (intercept + slope * qq) * 100, color=C1, lw=1.4)
ax.axvline(URR, color=RD, ls=':', lw=1); ax.text(URR - 0.4, 6, f'fitted ultimate\nrecovery ≈ {URR:.0f} bn boe', ha='right', fontsize=8, color=RD)
ax.axvline(NSTA['produced_end2025'] + NSTA['p2'], color='k', ls='--', lw=.8); ax.text(NSTA['produced_end2025'] + NSTA['p2'] - .3, 9, 'produced\n+ 2P (NSTA)', fontsize=7.5, ha='right')
ax.axvline(NSTA['produced_end2025'] + NSTA['p2'] + NSTA['c2'], color='k', ls='-.', lw=.8); ax.text(NSTA['produced_end2025'] + NSTA['p2'] + NSTA['c2'] + .3, 9, '+ 2C', fontsize=7.5)
ax.set_xlim(0, 60); ax.set_ylim(0, 12); ax.set_xlabel('cumulative production since 1975, bn boe'); ax.set_ylabel('annual production ÷ cumulative, %')
ax.set_title('Hubbert linearisation (fit to 2000–2025, blue)', fontsize=9.5)
ax = axs[1]
bars = [('Hubbert fit\n(statistical)', URR - Q.loc[2025] / 1000, C1), ('2P reserves\n(NSTA)', NSTA['p2'], C2), ('2019–25 decline\ncontinued to 2060', proj.sum() / 1000, GR),
        ('2P + contingent\n(2C, NSTA)', NSTA['p2'] + NSTA['c2'], C3), ('+ prospective\n(yet to find)', NSTA['p2'] + NSTA['c2'] + NSTA['prospective_end2024'], PU)]
for i, (l, v, col) in enumerate(bars):
    ax.barh(i, v, color=col, alpha=.85); ax.text(v + .2, i, f'{v:.1f}', va='center', fontsize=8.5)
ax.set_yticks(range(len(bars))); ax.set_yticklabels([b[0] for b in bars], fontsize=8); ax.invert_yaxis(); ax.set_xlim(0, 16)
ax.set_xlabel('billion boe still to produce (48 bn produced to date)'); ax.grid(axis='y', alpha=0); ax.set_title('How much is left? Five measures', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_outlook.png'); plt.close(fig)
R['scaled'] = {'p2_2030': r1(scaled(NSTA['p2'])[yrs == 2030][0]), 'p2c_2030': r1(scaled(NSTA['p2'] + 0.5 * NSTA['c2'])[yrs == 2030][0])}

# ---------- 4. a new field under four tax regimes ----------
q, rdec = production(); R['field'] = {'decline_rate_pct': r1(100 * (1 - np.exp(-rdec))), 'plateau_mmbbl': r1(BASE['plateau'] * .365), 'first_year': BASE['first_year'], 'opex': BASE['opex'], 'opex_check_usd': round(NSTA['uoc_gbp'] * NSTA['brent_usd_2025'] / NSTA['brent_gbp_2025'], 1)}
cf0 = cashflows(); R['field']['last_year'] = cf0['last']; R['field']['cum_mmbbl'] = r1(cf0['q'].sum())
R['field']['plateau_share_of_ukcs_oil_2025_pct'] = r1(100 * BASE['plateau'] * .365 / A.loc[2025, 'oil_cond_mboe'])
R['field']['reserves_share_of_2p_pct'] = r1(100 * BASE['reserves'] / (NSTA['p2'] * 1000))
prices = np.arange(40, 131, 5)
grid = {reg: [cashflows(dict(BASE, price=float(pp)), reg) for pp in prices] for reg in REGIMES}
R['npv_grid'] = {reg: {int(pp): {'pre': r1(c['npv_pre']), 'post': r1(c['npv_post']), 'take_pct': r1(100 * c['pv_tax'] / c['npv_pre']) if c['npv_pre'] > 0 else None} for pp, c in zip(prices, grid[reg])} for reg in REGIMES}
def breakeven(reg, key='npv_post'):
    lo, hi = 10.0, 200.0
    for _ in range(60):
        mid = (lo + hi) / 2; v = cashflows(dict(BASE, price=mid), reg)[key]
        lo, hi = (mid, hi) if v < 0 else (lo, mid)
    return round(mid, 1)
R['breakeven'] = {'pre_tax': breakeven('none', 'npv_pre'), **{reg: breakeven(reg) for reg in REGIMES}}
_b = dict(BASE)
def breakeven_sa(reg):
    lo, hi = 10.0, 200.0
    for _ in range(60):
        mid = (lo + hi) / 2; v = cashflows(dict(BASE, price=mid, group=False), reg)['npv_post']
        lo, hi = (mid, hi) if v < 0 else (lo, mid)
    return round(mid, 1)
R['breakeven_standalone'] = {reg: breakeven_sa(reg) for reg in REGIMES}
R['at_75_standalone'] = {reg: r1(cashflows(dict(BASE, price=75.0, group=False), reg)['npv_post']) for reg in REGIMES}
def be_pre(opex):
    lo, hi = 10.0, 200.0
    for _ in range(60):
        mid = (lo + hi) / 2; v = cashflows(dict(BASE, price=mid, opex=opex), 'none')['npv_pre']
        lo, hi = (mid, hi) if v < 0 else (lo, mid)
    return round(mid, 1)
R['breakeven_pre_by_opex'] = {o: be_pre(float(o)) for o in (15, 20, 23.6, 30)}
for pp in (65, 75, 95):
    R[f'at_{pp}'] = {reg: {'post': r1(cashflows(dict(BASE, price=float(pp)), reg)['npv_post']), 'pv_tax': r1(cashflows(dict(BASE, price=float(pp)), reg)['pv_tax'])} for reg in REGIMES}
    R[f'at_{pp}']['pre'] = r1(cashflows(dict(BASE, price=float(pp)), 'none')['npv_pre'])
# Treasury revenue, undiscounted, after 2030 only: EPL rate vs OGRL
R['post2030_tax_epl_vs_ogrl'] = {int(pp): {'epl_38': r1((0.38 * cashflows(dict(BASE, price=float(pp)), 'none')['pre'] * (YEARS >= 2031)).sum()), 'ogrl': r1((0.35 * max(pp - 90, 0) * cashflows(dict(BASE, price=float(pp)), 'none')['q'] * (YEARS >= 2031)).sum())} for pp in (75, 90, 110, 130, 150)}
cols4 = {'current': 'k', 'none': C3, 'epl': RD, 'ogrl': C1}
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.4))
ax = axs[0]; ax.plot(prices, [c['npv_pre'] / 1000 for c in grid['none']], color=GR, lw=2, ls=':', label='before tax')
for reg in REGIMES: ax.plot(prices, [c['npv_post'] / 1000 for c in grid[reg]], color=cols4[reg], lw=1.8, label=REGIMES[reg])
ax.axhline(0, color='k', lw=.6); ax.axvline(90, color=GR, lw=.6, ls='--'); ax.text(91, -1.4, 'OGRL\nthreshold', fontsize=7.5)
ax.set_xlabel('Brent price, $ a barrel (flat, real)'); ax.set_ylabel('net present value at 10%, $ billion'); ax.legend(fontsize=7.2, loc='upper left'); ax.set_title('Value of a Rosebank-sized field to its owners', fontsize=9.5)
ax = axs[1]; cf = cashflows(dict(BASE, price=75.0), 'current')
ax.bar(YEARS, cf['pre'] / 1000, color=GR, alpha=.6, label='pre-tax cash flow'); ax.bar(YEARS, cf['post'] / 1000, color=C1, alpha=.8, width=.5, label='post-tax, current law')
ax.axhline(0, color='k', lw=.6); ax.axvline(2030.25, color=RD, ls=':', lw=1); ax.text(2030.6, -0.95, 'EPL ends\nMarch 2030', fontsize=7.5, color=RD)
ax.set_xlim(2022, 2050); ax.set_ylabel('$ billion a year'); ax.legend(fontsize=8); ax.set_title('Cash flows at $75 under current law', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_field.png'); plt.close(fig)

# ---------- 5. Monte Carlo prices ----------
b = pd.read_csv('data/brent_daily.csv'); b.columns = ['date', 'price']; b['date'] = pd.to_datetime(b.date); b = b.set_index('date').price
ann = b.resample('YE').mean(); ann.index = ann.index.year
sig = float(np.log(ann).diff().loc[1988:2025].std()); mu = float(np.log(ann.loc[2010:2025]).mean()); kappa = 0.3
R['mc'] = {'sigma': round(sig, 3), 'long_run_price': r1(np.exp(mu)), 'kappa': kappa, 'start_2026': r1(ann.loc[2026]), 'n': 5000, 'brent_2025': r1(ann.loc[2025])}
rng = np.random.default_rng(20261205); N = 5000
paths = np.zeros((N, len(YEARS)))
hist = {2023: ann.loc[2023], 2024: ann.loc[2024], 2025: ann.loc[2025], 2026: ann.loc[2026]}
for i, y in enumerate(YEARS):
    if y in hist: paths[:, i] = hist[y]
    else:
        lp = np.log(paths[:, i - 1]); paths[:, i] = np.exp(lp + kappa * (mu - lp) + sig * rng.standard_normal(N))
mc = {reg: np.array([cashflows(BASE, reg, prices=paths[j])['npv_post'] for j in range(N)]) for reg in REGIMES}
mct = {reg: np.array([cashflows(BASE, reg, prices=paths[j])['pv_tax'] for j in range(N)]) for reg in REGIMES}
R['mc']['results'] = {reg: {'mean_npv': r1(mc[reg].mean()), 'p10': r1(np.percentile(mc[reg], 10)), 'p50': r1(np.percentile(mc[reg], 50)), 'p90': r1(np.percentile(mc[reg], 90)), 'prob_loss_pct': r1(100 * (mc[reg] < 0).mean()), 'mean_pv_tax': r1(mct[reg].mean())} for reg in REGIMES}
R['mc']['price_2035_p10_p50_p90'] = [r1(np.percentile(paths[:, YEARS == 2035], p)) for p in (10, 50, 90)]
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.2))
ax = axs[0]
for p_lo, p_hi, al in ((5, 95, .15), (25, 75, .3)): ax.fill_between(YEARS, np.percentile(paths, p_lo, axis=0), np.percentile(paths, p_hi, axis=0), color=C1, alpha=al, lw=0)
ax.plot(YEARS, np.percentile(paths, 50, axis=0), color=C1, lw=1.8, label='median'); ax.plot(ann.loc[2000:2026].index, ann.loc[2000:2026].values, color='k', lw=1.5, label='Brent, annual average')
ax.axhline(90, color=RD, ls=':', lw=1); ax.text(2001, 93, 'OGRL threshold $90', fontsize=7.5, color=RD)
ax.set_xlim(2000, 2055); ax.set_ylabel('$ a barrel'); ax.legend(fontsize=8); ax.set_title('Simulated Brent prices (50% and 90% bands)', fontsize=9.5)
ax = axs[1]; bins_ = np.linspace(-3, 6, 46)
for reg in ('none', 'current', 'epl'): ax.hist(mc[reg] / 1000, bins=bins_, histtype='step', lw=1.8, color=cols4[reg], label=REGIMES[reg])
ax.axvline(0, color='k', lw=.6); ax.set_xlabel('net present value at 10%, $ billion'); ax.set_ylabel('simulations'); ax.legend(fontsize=7.5); ax.set_title('Field value across 5,000 price paths', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_montecarlo.png'); plt.close(fig)

# ---------- 6. security and emissions arithmetic ----------
JD = 40.0                                              # Jackdaw peak, thousand boe a day (Shell)
jd = JD * .365                                         # million boe a year
SUPPLY_2024 = 417.0                                    # NSTA: UK total gas supply 2024, million boe
SUPPLY_2025_bcm = 72.0; supply_2025 = SUPPLY_2025_bcm * 1000 / 164.2   # DESNZ NRA: ~72 bcm in 2025 -> million boe
R['jackdaw'] = {'mmboe_yr': r1(jd), 'share_uk_supply_2024_pct': r1(100 * jd / SUPPLY_2024), 'share_uk_supply_2025_pct': r1(100 * jd / supply_2025), 'share_ukcs_gas_2025_pct': r1(100 * jd / A.loc[2025, 'gas_mboe'])}
I_UK, I_NO, I_LNG = 28.0, 8.0, 85.0                    # kgCO2e per boe, NSTA 2024
COMB = 1.70 * 1000 * 0.183 / 1000                      # t CO2e per boe burnt: 1.70 MWh/boe x ~0.183 kg/kWh (DESNZ, gas, gross CV)
R['emissions'] = {'combustion_t_per_boe': round(COMB, 3), 'jd_combustion_mt': round(jd * COMB, 2),
                  'jd_vs_lng_saving_mt': round(jd * (I_LNG - I_UK) / 1000, 2), 'jd_vs_norway_extra_mt': round(jd * (I_UK - I_NO) / 1000, 2),
                  'saving_share_of_combustion_pct': r1(100 * (I_LNG - I_UK) / 1000 / COMB)}
json.dump(R, open('part4_results.json', 'w'), indent=1, default=float); print(json.dumps(R, indent=1, default=float))
