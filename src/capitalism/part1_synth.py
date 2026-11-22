# Synthetic-control estimates for four episodes, using Maddison Project GDP per head (via Our World in Data).
# For each treated country, find non-negative donor weights summing to 1 that best reproduce its log GDP per head
# before the episode; the gap afterwards is the estimated effect. Inference: repeat for every donor as a placebo and
# rank the treated country's ratio of post- to pre-episode prediction error among placebos that fit about as well
# (Abadie, Diamond & Hainmueller 2010). Two donor pools: regional (the main estimate) and global (robustness).
import json, numpy as np, pandas as pd
from scipy.optimize import minimize
g = pd.read_csv('data/gdppc_maddison.csv').pivot_table(index='year', columns='entity', values='gdp_per_capita')
ep = pd.read_csv('data/extreme_poverty.csv'); POP = ep[ep.year == 1990].set_index('entity')['population_historical']
REG = ep.dropna(subset=['owid_region']).drop_duplicates('entity').set_index('entity')['owid_region']
keep = [c for c in g.columns if c in REG.index and POP.get(c, 0) >= 1e6 and c != 'USSR']   # countries of 1m+ people in 1990
g = g[keep]
OIL = ['Saudi Arabia', 'Iran', 'Iraq', 'Kuwait', 'Algeria', 'Nigeria', 'Libya', 'Oman', 'Angola', 'Gabon', 'Ecuador', 'Trinidad and Tobago', 'Norway', 'United Arab Emirates', 'Qatar']
LATAM = lambda c: REG[c] in ('South America', 'North America') and c not in ('United States', 'Canada')
CASES = {  # treated, episode year, pre-period start, end year, excluded donors (other reformers), regional pool
    'China (market reforms, 1978)': ('China', 1978, 1955, 2018, ['Vietnam', 'Taiwan', 'Hong Kong', 'Cambodia', 'Laos'], lambda c: REG[c] == 'Asia'),
    'India (liberalisation, 1991)': ('India', 1991, 1960, 2018, ['China', 'Vietnam'], lambda c: REG[c] == 'Asia'),
    'Chile (market reforms, 1975)': ('Chile', 1975, 1955, 2005, [], LATAM),
    'Venezuela (state-led turn, 1999)': ('Venezuela', 1999, 1970, 2018, [], lambda c: LATAM(c) or c in OIL),
}
def fit(Y0, y1):
    J = Y0.shape[1]
    r = minimize(lambda w: np.sum((y1 - Y0 @ w) ** 2), np.ones(J) / J, method='SLSQP', bounds=[(0, 1)] * J,
                 constraints=[{'type': 'eq', 'fun': lambda w: w.sum() - 1}], options={'maxiter': 500, 'ftol': 1e-12})
    return r.x
out = {}
for pool_name in ('regional', 'global'):
    for name, (tr, t0, ts, te, excl, reg) in CASES.items():
        yrs = list(range(ts, te + 1)); D = g.loc[yrs]
        donors = [c for c in D.columns if c != tr and c not in excl and D[c].notna().all() and (pool_name == 'global' or reg(c))]
        L = np.log(D[[tr] + donors]); pre = np.array([y < t0 for y in yrs]); post = ~pre
        def run(target, pool):
            w = fit(L.loc[pre, pool].values, L.loc[pre, target].values); synth = L[pool].values @ w; gap = L[target].values - synth
            return w, synth, gap, np.sqrt(np.mean(gap[pre] ** 2)), np.sqrt(np.mean(gap[post] ** 2))
        w, synth, gap, rp, rq = run(tr, donors)
        plac = []
        for d in donors:
            _, _, gp, a, b = run(d, [x for x in donors if x != d]); plac.append({'country': d, 'pre_rmspe': a, 'ratio': b / a, 'gap': gp.tolist()})
        ratio = rq / rp; good = [p for p in plac if p['pre_rmspe'] <= 2 * rp]; rank = 1 + sum(p['ratio'] >= ratio for p in good)
        mpost = gap[post].mean(); sgn = 1 if mpost > 0 else -1
        rank1 = 1 + sum(sgn * np.mean(np.array(p['gap'])[post]) >= sgn * mpost for p in good)   # one-sided: divergence this large, same sign
        k = yrs.index(t0 + 20) if t0 + 20 <= te else len(yrs) - 1
        key = pool_name + '|' + name
        out[key] = {'treated': tr, 't0': t0, 'years': yrs, 'actual': np.exp(L[tr]).tolist(), 'synth': np.exp(synth).tolist(), 'gap': gap.tolist(),
                    'pre_rmspe': float(rp), 'post_rmspe': float(rq), 'ratio': float(ratio), 'rank': int(rank), 'rank_signed': int(rank1), 'n': len(good) + 1, 'n_donors': len(donors), 'pool': pool_name,
                    'weights': [(c, float(x)) for c, x in sorted(zip(donors, w), key=lambda x: -x[1])[:6] if x > 0.01],
                    'effect_20y_pct': float(100 * (np.exp(gap[k]) - 1)), 'effect_year': yrs[k], 'effect_end_pct': float(100 * (np.exp(gap[-1]) - 1)),
                    'placebo_gaps': [p['gap'] for p in good]}
        o = out[key]
        print(f"[{pool_name}] {name}: donors {len(donors)}, pre-RMSPE {rp:.3f}, gap at {o['effect_year']} {o['effect_20y_pct']:+.0f}%, at {te} {o['effect_end_pct']:+.0f}%, rank {rank}/{o['n']}, signed rank {rank1}/{o['n']}, weights {[(c, round(x, 2)) for c, x in o['weights']]}")
json.dump(out, open('part1_synth.json', 'w'))
