"""World, Limits to Growth Part 2: sensitivity of World3-03 to its uncertain parameters, filtered against data to 2025,
and the effect of when the stabilising policies start. Needs derived/ from model03.py, run_mc.sh and validate_js.py.
Writes figures to world/limits-2-simulator/ and numbers to part2_results.json."""
from style import *
import json, os, numpy as np, pandas as pd
from scipy.stats import spearmanr
OUTD = OUT + 'limits-2-simulator/'; os.makedirs(OUTD, exist_ok=True)
R = {}
def save(): json.dump(R, open('part2_results.json', 'w'), indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else int(o))
R['js_validation'] = json.load(open('derived/js_validation.json'))
R['js_max_rel_diff'] = max(v['max_rel_diff'] for v in R['js_validation'].values())
R['tries'] = json.load(open('derived/tries.json'))  # from tries.mjs, run through the page's own simulator module
# ---------------- Monte Carlo ----------------
runs, ranges = [], None
for f in ['derived/mc_runs.json', 'derived/mc_runs_b.json', 'derived/mc_runs_c.json']:
    d = json.load(open(f)); runs += d['runs']; ranges = d['RANGES']; years = d['years']
P = pd.DataFrame([r['p'] for r in runs])
O = pd.DataFrame([{k: r[k] for k in r if k not in ('p', 'pop', 'iopc', 'fpc')} for r in runs])
POP = np.array([r['pop'] for r in runs]); IOPC = np.array([r['iopc'] for r in runs]); FPC = np.array([r['fpc'] for r in runs])
yrs = np.array(years)
R['mc_n'] = len(runs); R['mc_ranges'] = ranges
pop_wb = json.load(open('data/wb_SP.POP.TOTL.json'))[1]; pop_wb = pd.Series({int(x['date']): x['value'] for x in pop_wb if x['value']}).sort_index()
POP25 = pop_wb.loc[2025]
c_pop = (O.pop2025 / POP25 - 1).abs() < 0.10; c_ind = O.iopc2025 > O.iopc2019; c_food = O.fpc2024 > O.fpc2015
ok = c_pop & c_ind
R['mc_pass'] = {'population_within_10pct': int(c_pop.sum()), 'industry_rising_2019_2025': int(c_ind.sum()), 'both': int(ok.sum()),
                'both_and_food_rising_2015_2024': int((ok & c_food).sum()), 'food_rising_any': int(c_food.sum())}
R['mc_pop2025_median_bn'] = round(O.pop2025.median() / 1e9, 2); R['mc_le2024_median'] = round(O.le2024.median(), 1)
coll = (O.pop2100 < 0.75 * O.popPeak) | (O.iopc2100 < 0.5 * O.iopcPeak)
R['mc_decline_share'] = {'all': round(100 * coll.mean(), 0), 'consistent': round(100 * coll[ok].mean(), 0)}
q = lambda s: [round(float(x), 1) for x in s.quantile([.05, .5, .95])]
R['mc_consistent'] = {'iopc_peak_year': q(O.iopcPeakYear[ok]), 'pop_peak_year': q(O.popPeakYear[ok]), 'pop_peak_bn': q(O.popPeak[ok] / 1e9),
                      'pop2100_bn': q(O.pop2100[ok] / 1e9), 'le2100': q(O.le2100[ok])}
R['mc_all'] = {'iopc_peak_year': q(O.iopcPeakYear), 'pop2100_bn': q(O.pop2100 / 1e9)}
names = {'nri': 'Non-renewable resources', 'alic': 'Industrial capital lifetime', 'pptd': 'Pollution delay', 'ppgf1': 'Pollution per unit of output',
         'lyf1': 'Land yield factor', 'palt': 'Potentially arable land', 'mtfn': 'Maximum fertility', 'icor': 'Capital–output ratio', 'dcfsn': 'Desired family size'}
rho = {out: {k: round(float(spearmanr(P[k], O[out])[0]), 2) for k in P} for out in ['iopcPeakYear', 'pop2100']}
R['spearman'] = rho
R['consistent_param_means_vs_range_mid'] = {k: [round(float(P[k][ok].mean()) / (1e12 if k == 'nri' else 1e9 if k == 'palt' else 1), 2),
                                               round((ranges[k][0] + ranges[k][1]) / 2 / (1e12 if k == 'nri' else 1e9 if k == 'palt' else 1), 2)] for k in P}
# world food per person in consistent runs, 2025 -> 2050
i25, i50 = list(yrs).index(2025), list(yrs).index(2050)
R['mc_consistent_fpc_2050_vs_2025_pct'] = q(pd.Series(100 * (FPC[ok.values, i50] / FPC[ok.values, i25] - 1)))
save()
fig, ax = plt.subplots(figsize=(9, 4.2))
ks = sorted(P.columns, key=lambda k: abs(rho['iopcPeakYear'][k])); yv = np.arange(len(ks))
ax.barh(yv + .2, [rho['iopcPeakYear'][k] for k in ks], height=.4, color=C1, label='Year industrial output per person peaks')
ax.barh(yv - .2, [rho['pop2100'][k] for k in ks], height=.4, color=C2, label='Population in 2100')
ax.set_yticks(yv); ax.set_yticklabels([names[k] for k in ks], fontsize=9); ax.axvline(0, color='k', lw=.6)
ax.set_xlabel('Rank correlation with the parameter across 12,000 runs'); ax.legend(fontsize=8.5, loc='lower right')
ax.set_title('Which assumptions move the outcome', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_sensitivity.png'); plt.close()
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
for a, M, lab, sc in [(a1, POP, 'Population, billion', 1e-9), (a2, IOPC, 'Industrial output per person (1968 $)', 1)]:
    lo, mid, hi = np.nanpercentile(M * sc, [5, 50, 95], axis=0)
    a.fill_between(yrs, lo, hi, color=GR, alpha=.18, lw=0, label='All runs, 5–95%')
    l2, m2, h2 = np.nanpercentile(M[ok.values] * sc, [5, 50, 95], axis=0)
    a.fill_between(yrs, l2, h2, color=C1, alpha=.35, lw=0, label='Runs consistent with the data, 5–95%'); a.plot(yrs, m2, color=C1, lw=2, label='Consistent runs, median')
    a.axvline(2025, color=GR, lw=.7, ls=':'); a.set_xlim(1900, 2100); a.set_ylabel(lab); a.set_ylim(0, 13 if sc < 1 else 1000)
a1.plot(pop_wb.index, pop_wb / 1e9, 'o', ms=2, color='k', label='Data')
a1.legend(fontsize=7.5, loc='upper left'); a1.set_title('Population', fontsize=10, loc='left'); a2.set_title('Industrial output per person', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_mc_fan.png'); plt.close()
# ---------------- policy timing (deterministic, Python model) ----------------
from model03 import run
SWPOL = dict(pyear_pp_tech=None, pyear_y_tech=None, pyear=None, pyear_res_tech=None)
tim = {}
for y in [1982, 2002, 2025, 2040]:
    pol = {k: y for k in SWPOL}; con = dict(nri=2e12, zpgt=y, fcest=y, iet=y, iopcd=350)
    m = run(pol, con); m.index = m.index.astype(int)
    tim[y] = {'pop_peak_bn': round(m['pop'].max() / 1e9, 2), 'pop_2100_bn': round(m.loc[2100, 'pop'] / 1e9, 2), 'hwi_2100': round(m.loc[2100, 'hwi'], 2),
              'ppolx_peak': round(m['ppolx'].max(), 1), 'nrfr_2100': round(m.loc[2100, 'nrfr'], 2), 'le_2100': round(m.loc[2100, 'le'], 1), 'series': m}
R['policy_timing'] = {str(k): {a: b for a, b in v.items() if a != 'series'} for k, v in tim.items()}
save()
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.6))
cm = plt.get_cmap('viridis')
for i, (y, v) in enumerate(tim.items()):
    m = v['series']; c = cm(i / 3.3)
    axs[0].plot(m.index, m['pop'] / 1e9, color=c, lw=2, label=f'Policies from {y}'); axs[1].plot(m.index, m['hwi'], color=c, lw=2); axs[2].plot(m.index, m['ppolx'], color=c, lw=2)
for a, t in zip(axs, ['Population, billion', 'Human welfare index', 'Persistent pollution (1970 = 1)']):
    a.set_title(t, fontsize=9.5, loc='left'); a.set_xlim(1950, 2100); a.tick_params(labelsize=8)
axs[0].legend(fontsize=7.5, loc='lower left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_policy_timing.png'); plt.close()
print(json.dumps({k: R[k] for k in R if k not in ('js_validation', 'mc_ranges')}, indent=0)[:3500])
