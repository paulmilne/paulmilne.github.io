"""World, Limits to Growth Part 1: World3 rebuilt and compared with data, 1970-2025.
Needs derived/ from model72.py and model03.py. Writes figures to world/limits-1-world3/ and numbers to part1_results.json."""
from style import *
import json, os, subprocess, numpy as np, pandas as pd
OUTD = OUT + 'limits-1-world3/'; os.makedirs(OUTD, exist_ok=True)
D = 'data/'; R = {}
def save():
    json.dump(R, open('part1_results.json', 'w'), indent=1, default=lambda o: float(o) if isinstance(o, np.floating) else int(o))
# ---------------- model runs ----------------
M = {'1972': pd.read_csv('derived/w3_72_standard.csv', index_col=0)}
for k in ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'R23']:
    M[k] = pd.read_csv(f'derived/w3_03_{k}.csv', index_col=0)
for m in M.values(): m.index = m.index.astype(int)
NAME = {'1972': 'Standard run (1972)', 'S1': 'BAU (2004 scenario 1)', 'S2': 'BAU2: double resources (scenario 2)', 'S6': 'CT: comprehensive technology (scenario 6)',
        'S9': 'SW: stabilised world (scenario 9)', 'R23': 'Recalibrated (Nebel et al. 2024)'}
SHORT = {'1972': '1972 standard', 'S1': 'BAU', 'S2': 'BAU2', 'S6': 'CT', 'S9': 'SW', 'R23': 'Recalibrated'}
COL = {'1972': GR, 'S1': RD, 'S2': C2, 'S6': C1, 'S9': GO, 'R23': PU}
R['validation_stella'] = json.load(open('derived/validation_stella.json'))
for k, m in M.items():
    p = m['pop']; R[f'{k}_pop_peak'] = {'year': int(p.idxmax()), 'bn': round(p.max() / 1e9, 2)}
    R[f'{k}_pop_2100_bn'] = round(p.loc[2100] / 1e9, 2)
    R[f'{k}_iopc_peak_year'] = int(m['iopc'].idxmax()); R[f'{k}_fpc_peak_year'] = int(m['fpc'].idxmax())
    R[f'{k}_ppolx_peak_year'] = int(m['ppolx'].idxmax()); R[f'{k}_nrfr_2025'] = round(m.loc[2025, 'nrfr'], 2)
    R[f'{k}_iopc_2050_vs_peak_pct'] = round(100 * (m.loc[2050, 'iopc'] / m['iopc'].max() - 1), 0)
# ---------------- data ----------------
def wb(code):
    d = json.load(open(f'{D}wb_{code}.json'))[1]; return pd.Series({int(x['date']): x['value'] for x in d if x['value'] is not None}).sort_index()
pop = wb('SP.POP.TOTL'); cbr = wb('SP.DYN.CBRT.IN'); cdr = wb('SP.DYN.CDRT.IN'); le = wb('SP.DYN.LE00.IN')
ind = wb('NV.IND.TOTL.KD')
kc = pd.read_csv(D + 'owid_calories.csv'); kc = kc[kc.entity == 'World'].set_index('year').daily_calories
en = pd.read_csv(D + 'owid_energy.csv', usecols=['country', 'year', 'fossil_fuel_consumption'])
ff = en[en.country == 'World'].dropna().set_index('year').fossil_fuel_consumption
co2 = pd.read_csv(D + 'noaa_co2_mlo.csv', comment='#').set_index('year')['mean']; co2.index = co2.index.astype(int)
h = pd.read_csv(D + 'hdr25.csv', encoding='latin1'); h = h[h.iso3 == 'ZZK.WORLD'].iloc[0]
hdi = pd.Series({int(c[4:]): h[c] for c in h.index if c.startswith('hdi_') and c[4:].isdigit()}).astype(float)
edu = pd.Series({y: (h[f'mys_{y}'] / 15 + h[f'eys_{y}'] / 18) / 2 for y in range(1990, 2030) if f'mys_{y}' in h.index}).astype(float)
DATA = {  # model variable: (data series, needs scaling, label, units, source)
    'pop': (pop, False, 'Population', 'billion', 'World Bank'),
    'cbr': (cbr, False, 'Crude birth rate', 'per 1,000', 'World Bank'),
    'cdr': (cdr, False, 'Crude death rate', 'per 1,000', 'World Bank'),
    'le': (le, False, 'Life expectancy', 'years', 'World Bank'),
    'fpc': (kc, True, 'Food per person', 'index', 'FAO via OWID, kcal/day'),
    'iopc': (ind / pop, True, 'Industrial output per person', 'index', 'World Bank industry value added, constant prices'),
    'sopc': (edu, True, 'Services per person', 'index', 'UNDP education index'),
    'ppolx': (co2 - 297, True, 'Persistent pollution', 'index', 'NOAA CO2 above 297 ppm'),
    'nrur': (ff, True, 'Resource use', 'index', 'Fossil fuel consumption, Energy Institute via OWID'),
    'hwi': (hdi, True, 'Human welfare', 'index', 'UNDP Human Development Index'),
}
DATA = {k: (v[0].dropna(),) + v[1:] for k, v in DATA.items()}
R['data_last_year'] = {k: int(v[0].index.max()) for k, v in DATA.items()}
R['data_first_year'] = {k: int(v[0].index.min()) for k, v in DATA.items()}
Y0 = 1990
def scaled(var, k):
    s, sc = DATA[var][0], DATA[var][1]
    if not sc: return s
    y0 = max(Y0, int(s.index.min())); return s * M[k].loc[y0, var] / s.loc[y0]
def score(var, k):
    if var not in M[k]: return None
    d = scaled(var, k).loc[Y0:]; m = M[k][var].reindex(d.index)
    nrmsd = float(np.sqrt(((m - d) ** 2).mean()) / d.mean())
    last = int(d.index.max()); vd = float((m.loc[last] - d.loc[last]) / d.loc[last])
    # 5-year rate of change at the end, as in Herrington (2021)
    rm = m.loc[last] / m.loc[last - 5] - 1; rd = d.loc[last] / d.loc[last - 5] - 1
    return dict(nrmsd=round(100 * nrmsd, 1), value_diff=round(100 * vd, 1), model_5y=round(100 * rm, 1), data_5y=round(100 * rd, 1), last=last)
CMP = ['1972', 'S1', 'S2', 'S6', 'S9', 'R23']
S = {k: {v: score(v, k) for v in DATA} for k in CMP}
R['scores'] = S
tab = pd.DataFrame({SHORT[k]: {DATA[v][2]: (S[k][v]['nrmsd'] if S[k][v] else np.nan) for v in DATA} for k in CMP})
R['mean_nrmsd_common'] = tab.drop(columns=['1972 standard']).dropna().mean().round(1).to_dict()
R['mean_nrmsd_1972_vars'] = tab.drop(index='Human welfare').mean().round(1).to_dict()
t2 = tab.drop(columns=['1972 standard'])
R['best_by_var'] = t2.idxmin(axis=1).to_dict()
R['best_count'] = t2.idxmin(axis=1).value_counts().to_dict()
W = {'Population': 1, 'Food per person': .7, 'Human welfare': .7, 'Industrial output per person': .5, 'Resource use': .5, 'Services per person': .5, 'Persistent pollution': .5}
w = pd.Series(W); tw = tab.loc[w.index].drop(columns=['1972 standard'])
R['weighted_nrmsd_nebel_weights'] = (tw.mul(w, axis=0).sum() / w.sum()).round(1).to_dict()
# data facts used in the text
R['data_pop_2025_bn'] = round(pop.loc[2025] / 1e9, 2)
R['data_cbr'] = {str(y): round(cbr.loc[y], 1) for y in [1970, 1990, 2024]}; R['data_cdr'] = {str(y): round(cdr.loc[y], 1) for y in [1970, 1990, 2024]}
R['data_le'] = {str(y): round(le.loc[y], 1) for y in [1970, 1990, 2024]}
R['data_kcal'] = {str(y): round(kc.loc[y]) for y in [1970, 1990, int(kc.index.max())]}
R['data_co2'] = {str(y): round(co2.loc[y], 1) for y in [1970, 1990, 2025]}
R['data_fossil_twh'] = {str(y): round(ff.loc[y]) for y in [1970, 1990, int(ff.index.max())]}
R['data_ind_per_cap_growth_1992_2025_pa'] = round(100 * ((ind.loc[2025] / pop.loc[2025]) / (ind.loc[1992] / pop.loc[1992])) ** (1 / 33) - 100, 2)
R['data_ind_per_cap_5y_to_2025'] = round(100 * ((ind.loc[2025] / pop.loc[2025]) / (ind.loc[2020] / pop.loc[2020]) - 1), 1)
R['model_pop_2025_bn'] = {k: round(M[k].loc[2025, 'pop'] / 1e9, 2) for k in CMP}
save()
print(tab.round(1).to_string()); print(R['mean_nrmsd_common'], R['best_count'], R['weighted_nrmsd_nebel_weights'])

# ---------------- extra checks used in the text ----------------
ipc = (ind / pop).dropna()
R['data_iopc_record_year'] = int(ipc.idxmax()); R['data_iopc_2019_2025_pct'] = round(100 * (ipc.loc[2025] / ipc.loc[2019] - 1), 1)
for k in ['S1', 'S2', 'R23', '1972']:
    R[f'{k}_iopc_2025_vs_own_peak_pct'] = round(100 * (M[k].loc[2025, 'iopc'] / M[k].loc[:2025, 'iopc'].max() - 1), 1)
    R[f'{k}_fpc_change_peak_to_2024_pct'] = round(100 * (M[k].loc[2024, 'fpc'] / M[k].loc[:2024, 'fpc'].max() - 1), 1)
R['S1_nrur_peak_year'] = int(M['S1']['nrur'].idxmax()); R['data_fossil_record_year'] = int(ff.idxmax())
R['S1_le_peak'] = {'year': int(M['S1']['le'].idxmax()), 'years': round(M['S1']['le'].max(), 1)}
R['data_kcal_change_1995_2024_pct'] = round(100 * (kc.loc[2024] / kc.loc[1995] - 1), 1)
save()

# ---------------- Figure 1: causal loop diagram ----------------
dot = r'''digraph W3 { rankdir=LR; splines=true; nodesep=0.35; ranksep=0.55;
 node [shape=box, style="rounded,filled", fillcolor="#f4f4f4", color="#999999", fontname="Helvetica", fontsize=11];
 edge [fontname="Helvetica", fontsize=10, color="#555555"];
 P [label="Population"]; B [label="Births"]; Dth [label="Deaths"]; K [label="Industrial\ncapital"]; IO [label="Industrial\noutput"];
 INV [label="Investment"]; F [label="Food per\nperson"]; L [label="Arable land\nand yields"]; NR [label="Non-renewable\nresources"];
 FC [label="Capital needed to\nobtain resources"]; PP [label="Persistent\npollution"]; SV [label="Services\n(health, education)"];
 B -> P [label="+"]; P -> B [label="+"]; P -> Dth [label="+"]; Dth -> P [label="−"];
 K -> IO [label="+"]; IO -> INV [label="+"]; INV -> K [label="+"];
 IO -> L [label="+ (inputs)"]; L -> F [label="+"]; P -> F [label="−"]; F -> Dth [label="−"];
 IO -> NR [label="− (use)"]; NR -> FC [label="−"]; FC -> INV [label="−"];
 IO -> PP [label="+"]; PP -> L [label="−"]; PP -> Dth [label="+"];
 IO -> SV [label="+"]; SV -> Dth [label="−"]; SV -> B [label="− (birth control)"];
 { rank=same; B; P; Dth } }'''
subprocess.run(['dot', '-Tpng', '-Gdpi=170', '-o', OUTD + 'fig_loops.png'], input=dot.encode(), check=True)

# ---------------- Figure 2: the 1972 standard run, the classic chart ----------------
m = M['1972']; fig, ax = plt.subplots(figsize=(10.5, 4.6))
series = [('nrfr', 'Resources remaining', C1, 1.0), ('fpc', 'Food per person', GO, None), ('iopc', 'Industrial output per person', RD, None),
          ('pop', 'Population', 'k', None), ('ppolx', 'Pollution', PU, None)]
for v, lab, c, top in series:
    y = m[v] / (top or m[v].max()); ax.plot(m.index, y, color=c, lw=2, label=lab)
    if v in DATA and v != 'pop':
        d = scaled(v, '1972').loc[1960:] / (top or m[v].max()); ax.plot(d.index, d, 'o', ms=2.5, color=c, alpha=.8)
    if v == 'pop':
        d = pop / m[v].max(); ax.plot(d.index, d, 'o', ms=2.5, color='k', alpha=.8)
ax.axvline(2025, color=GR, lw=.7, ls=':'); ax.text(2027, 1.52, '2025', fontsize=8, color=GR)
ax.set_xlim(1900, 2100); ax.set_ylim(0, 1.6); ax.axhline(1, color=GR, lw=.5); ax.set_ylabel('Share of the run\'s peak (resources: share left)')
ax.legend(fontsize=8.5, loc='upper left', ncol=1); ax.set_title('The 1972 standard run, with what actually happened (dots)', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_standard_run.png'); plt.close()

# ---------------- Figure 3: scenarios against data, 1960-2060 ----------------
order = ['pop', 'cbr', 'cdr', 'le', 'fpc', 'iopc', 'sopc', 'ppolx', 'nrur', 'hwi']
fig, axs = plt.subplots(2, 5, figsize=(12, 5.6)); axs = axs.ravel()
for a, v in zip(axs, order):
    for k in CMP:
        if v not in M[k]: continue
        y = M[k][v].loc[1960:2060]; y = y / 1e9 if v == 'pop' else (y / M['S1'].loc[1990, 'nrur'] if v == 'nrur' else y)
        a.plot(y.index, y, color=COL[k], lw=1.5 if k != '1972' else 1.2, ls='--' if k == '1972' else '-', label=SHORT[k])
    d = scaled(v, 'S1').loc[1960:]; d = d / 1e9 if v == 'pop' else (d / M['S1'].loc[1990, 'nrur'] if v == 'nrur' else d)
    a.plot(d.index, d, 'o', ms=2, color='k', label='Data (scaled to BAU in 1990)' if DATA[v][1] else 'Data')
    a.set_title(DATA[v][2], fontsize=9, loc='left'); a.tick_params(labelsize=7.5); a.axvline(2025, color=GR, lw=.6, ls=':')
    a.set_ylim(bottom=0)
axs[0].set_ylabel('billion', fontsize=8); axs[1].set_ylabel('per 1,000 a year', fontsize=8); axs[3].set_ylabel('years', fontsize=8); axs[8].set_title('Resource use (BAU 1990 = 1)', fontsize=9, loc='left')
h_, l_ = axs[0].get_legend_handles_labels(); fig.legend(h_, l_, loc='lower center', ncol=7, fontsize=8, frameon=False)
fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(OUTD + 'fig_scenarios_vs_data.png'); plt.close()

# ---------------- Figure 4: scorecard ----------------
t = tab.copy(); fig, ax = plt.subplots(figsize=(8.5, 4.6))
im = ax.imshow(t.values.astype(float), cmap='RdYlGn_r', vmin=0, vmax=40, aspect='auto')
ax.set_xticks(range(t.shape[1])); ax.set_xticklabels(t.columns, fontsize=8.5, rotation=20, ha='right'); ax.set_yticks(range(t.shape[0])); ax.set_yticklabels(t.index, fontsize=8.5)
for i in range(t.shape[0]):
    for j in range(t.shape[1]):
        v = t.values[i, j]; ax.text(j, i, '–' if np.isnan(v) else f'{v:.0f}', ha='center', va='center', fontsize=8.5,
                                    fontweight='bold' if (not np.isnan(v) and j > 0 and v == np.nanmin(t.values[i, 1:])) else 'normal')
cb = fig.colorbar(im, ax=ax, fraction=.03); cb.set_label('Error, % of the data mean (NRMSD)', fontsize=8)
ax.set_title('How far each run is from the data, 1990 to latest year', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_scorecard.png'); plt.close()

# ---------------- Figure 5: the 2004 scenarios to 2100 ----------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
cm = plt.get_cmap('viridis')
for i, k in enumerate(['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9']):
    c = cm(i / 8); lw = 2.2 if k in ('S1', 'S2', 'S6', 'S9') else 1.0
    a1.plot(M[k].index, M[k]['pop'] / 1e9, color=c, lw=lw, label=f'{k[1]}'); a2.plot(M[k].index, M[k]['iopc'], color=c, lw=lw)
a1.plot(pop.index, pop / 1e9, 'o', ms=2, color='k'); a1.set_xlim(1950, 2100); a2.set_xlim(1950, 2100)
a1.set_ylabel('Population, billion'); a2.set_ylabel('Industrial output per person (1968 $)')
a1.legend(title='2004 scenario', fontsize=7.5, title_fontsize=8, ncol=3, loc='lower left')
a1.set_title('Population in the nine 2004 scenarios', fontsize=10, loc='left'); a2.set_title('Industrial output per person', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_2004_scenarios.png'); plt.close()
print('figs done', {k: R[k] for k in R if k.startswith(('data_iopc', 'data_kcal_change')) or k.endswith(('vs_own_peak_pct', 'peak_to_2024_pct'))})
