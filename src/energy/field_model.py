# Stylised discounted cash flow model of a new UK North Sea oil field, calibrated to the published figures for
# Rosebank phase 1. Mirrors economics/energy-4-north-sea/field.js line for line (the post's calculator).
import numpy as np
YEARS = np.arange(2023, 2066)
BASE = dict(reserves=245.0,          # million barrels (Equinor: phase 1 targets about 245 MMbbl)
            capex=3800.0,           # $ million (phase 1 investment of $3.8bn)
            capex_profile={2023: .15, 2024: .25, 2025: .30, 2026: .25, 2027: .05},
            first_year=2027, plateau=69.0,  # thousand barrels a day (peak 69,000 bopd)
            plateau_years=3, opex=23.6,      # $ per barrel (NSTA UKCS average unit operating cost 2025: £17.81/boe at $1.3256/£)
            decom_share=0.10, price=75.0, rate=0.10,
            ogrl_threshold=90.0, group=True)   # group=True: tax losses used at once against other UK profits; False: a stand-alone company carries losses forward
REGIMES = {'current': 'Current law: EPL to March 2030, then OGRL', 'none': 'No windfall tax (40% only)', 'epl': 'EPL made permanent (78%)', 'ogrl': 'OGRL instead of EPL from 2023'}

def production(p=BASE):
    """Annual production, million barrels. Half a plateau year in the first year, a plateau, then exponential decline
    at the rate that makes cumulative output equal the reserves."""
    q0 = p['plateau'] * 365 / 1000.0
    early = 0.5 * q0 + p['plateau_years'] * q0
    rest = p['reserves'] - early
    n_dec = YEARS[-1] - (p['first_year'] + p['plateau_years'])      # number of decline years available
    lo, hi = 1e-4, 2.0                                                # solve q0 * sum_{k=1..n} exp(-r k) = rest by bisection
    for _ in range(200):
        r = 0.5 * (lo + hi)
        s = q0 * sum(np.exp(-r * k) for k in range(1, n_dec + 1))
        lo, hi = (r, hi) if s > rest else (lo, r)
    q = np.zeros(len(YEARS))
    for i, y in enumerate(YEARS):
        if y == p['first_year']: q[i] = 0.5 * q0
        elif p['first_year'] < y <= p['first_year'] + p['plateau_years']: q[i] = q0
        elif y > p['first_year'] + p['plateau_years']: q[i] = q0 * np.exp(-r * (y - p['first_year'] - p['plateau_years']))
    return q, r

def cashflows(p=BASE, regime='current', prices=None):
    q, r = production(p)
    price = np.full(len(YEARS), p['price']) if prices is None else np.asarray(prices, float)
    capex = np.array([p['capex'] * p['capex_profile'].get(int(y), 0.0) for y in YEARS])
    last = int(YEARS[np.nonzero(q > 1.0)[0][-1]])                     # last year with output above 1 MMbbl (economic limit)
    q[YEARS > last] = 0.0
    decom = np.where(YEARS == last + 1, p['decom_share'] * p['capex'], 0.0)
    rev = q * price; opex = q * p['opex']
    pre = rev - opex - capex - decom                                    # pre-tax cash flow, $ million
    profit = pre                                                        # 100% first-year allowances
    epl_w = np.where(YEARS <= 2029, 1.0, np.where(YEARS == 2030, 0.25, 0.0))
    ogrl_w = 1.0 - epl_w
    ogrl = 0.35 * np.maximum(price - p['ogrl_threshold'], 0.0) * q
    if regime == 'epl': epl_on = np.ones(len(YEARS))
    elif regime == 'current': epl_on = epl_w
    else: epl_on = np.zeros(len(YEARS))
    if p.get('group', True):                                            # losses relieved at once against the group's other profits
        base_tax = 0.40 * profit; epl = 0.38 * profit * epl_on
    else:                                                               # stand-alone: losses carried forward, no uplift; EPL losses die with the levy
        base_tax = np.zeros(len(YEARS)); epl = np.zeros(len(YEARS)); pool = 0.0; epool = 0.0
        for i in range(len(YEARS)):
            x = profit[i] - pool
            if x > 0: base_tax[i] = 0.40 * x; pool = 0.0
            else: pool = -x
            if epl_on[i] > 0:
                e = profit[i] - epool
                if e > 0: epl[i] = 0.38 * e * epl_on[i]; epool = 0.0
                else: epool = -e
    if regime == 'none': wind = np.zeros(len(YEARS))
    elif regime == 'epl': wind = epl
    elif regime == 'ogrl': wind = ogrl
    else: wind = epl + ogrl * ogrl_w
    tax = base_tax + wind
    df = (1 + p['rate']) ** -(YEARS - YEARS[0])
    return dict(years=YEARS, q=q, r=r, rev=rev, opex=opex, capex=capex, decom=decom, pre=pre, tax=tax, post=pre - tax,
                npv_pre=float((pre * df).sum()), npv_post=float(((pre - tax) * df).sum()), pv_tax=float((tax * df).sum()), last=last)
