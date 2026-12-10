# The Productivity Puzzle, Part 11: what the energy and population series mean for productivity.
# Inputs (see get_data.sh): ONS output per hour by division; ONS LMS; ONS ASHE Table 6 (2026 provisional); HMRC PAYE RTI pay by
# nationality; ONS GDP (ABMI) and GDP per head (IHXW); DESNZ electricity prices (via part2_results.json); and, from
# src/population, ONS population estimates by single year of age and the 2024-based projections.
# Outputs: figures in economics/productivity-11-energy-and-people/ and every quoted number in part11_results.json.
import csv, glob, json, os, warnings, numpy as np, pandas as pd
from style import *
import matplotlib.ticker
warnings.filterwarnings('ignore')
P = '../../economics/productivity-11-energy-and-people/'; os.makedirs(P, exist_ok=True)
POP = '../population/data/'
R = {}
cagr = lambda a, b, n: 100 * ((b / a) ** (1 / n) - 1)

# ---------------- 1. Demography and hours per head ----------------
rows = list(csv.reader(open('data/ons_lms.csv', encoding='utf-8', errors='replace')))
idx = {x: i for i, x in enumerate(rows[1])}; lab = [r[0] for r in rows]
def get(cdid, period):
    v = rows[lab.index(period)][idx[cdid]]; return float(v) if v not in ('', None) else np.nan
QS = ['2025 Q4', '2026 Q1', '2026 Q2', '2026 Q3']
BANDS = [('16-24', 16, 24, 'AIVZ'), ('25-34', 25, 34, 'YBUG'), ('35-49', 35, 49, 'YBUJ'), ('50-64', 50, 64, 'LF2U'), ('65+', 65, 200, 'LFK6')]
er = {b: np.nanmean([get(c, q) for q in QS]) / 100 for b, lo, hi, c in BANDS}
R['employment_rate_by_age_pct'] = {b: round(100 * v, 1) for b, v in er.items()}; R['employment_rate_quarters'] = f'{QS[0]} to {QS[-1]}'
a6 = pd.read_excel(glob.glob('data/ashe6/*6.9a*')[0], sheet_name='All', header=None).iloc[5:13, [0, 2, 5]]
a6.columns = ['band', 'jobs', 'mean']; a6 = a6.set_index(a6.band.astype(str).str.replace('b', '', regex=False).str.strip()).apply(pd.to_numeric, errors='coerce')
h = lambda parts: sum(a6.loc[k, 'mean'] * a6.loc[k, 'jobs'] * w for k, w in parts) / sum(a6.loc[k, 'jobs'] * w for k, w in parts)
hrs = {'16-24': h([('16-17', 1), ('18-21', 1), ('22-29', 3 / 8)]), '25-34': h([('22-29', 5 / 8), ('30-39', .5)]),
       '35-49': h([('30-39', .5), ('40-49', 1)]), '50-64': h([('50-59', 1), ('60+', .6)]), '65+': a6.loc['60+', 'mean']}
R['paid_hours_by_age'] = {k: round(v, 1) for k, v in hrs.items()}; R['paid_hours_all_employees'] = float(a6.loc['All employees', 'mean'])
def hours_per_head(pop_by_age, shift=None):
    """pop_by_age: Series indexed by single year of age. Weekly hours per head of the whole population at fixed rates."""
    tot = pop_by_age.sum(); s = 0
    for b, lo, hi, c in BANDS:
        e = er[b] + (shift.get(b, 0) if shift else 0)
        s += pop_by_age.loc[lo:hi].sum() * e * hrs[b]
    return s / tot
t3 = pd.read_excel(POP + 'ukpopulationestimates18382025.xlsx', sheet_name='Table 3', header=1)
t3 = t3[(t3.Sex == 'Persons') & (t3.Age.astype(str) != 'All Ages')]
t3['a'] = pd.to_numeric(t3.Age.astype(str).str.extract(r'(\d+)')[0])
hist = {int(c[4:]): hours_per_head(t3.set_index('a')[c].astype(float)) for c in t3.columns if str(c).startswith('Mid-')}
hist = pd.Series(hist).sort_index()
def var_pop(v):
    p = pd.read_excel(POP + f'npp2024/uk_{v}_machine_readable.xlsx', sheet_name='Population')
    p = p.melt(id_vars=['Sex', 'Age'], var_name='year', value_name='pop'); p['a'] = pd.to_numeric(p.Age.astype(str).str.extract(r'(\d+)')[0])
    p['year'] = p.year.astype(int); return p.groupby(['year', 'a'])['pop'].sum()
VN = {'ppp': 'Principal', 'ppz': 'Zero net migration', 'pph': 'High migration', 'ppl': 'Low migration', 'lpp': 'Low fertility', 'hpp': 'High fertility', 'php': 'High life expectancy'}
V = {v: var_pop(v) for v in VN}
proj = {v: pd.Series({y: hours_per_head(V[v].loc[y]) for y in range(2025, 2076)}) for v in V}
# older workers scenario: employment rates of 50-64 and 65+ rise by 5 points by 2050, linearly from 2025
older = pd.Series({y: hours_per_head(V['ppp'].loc[y], {'50-64': .05 * min(1, (y - 2025) / 25), '65+': .05 * min(1, (y - 2025) / 25)}) for y in range(2025, 2076)})
base = hist[2025]
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.plot(hist.index, 100 * hist / base, color='k', lw=2.2, label='Estimates, 1971–2025')
cols = {'ppp': C1, 'ppz': PU, 'pph': GO, 'ppl': GR, 'lpp': C2, 'hpp': C3}
for v, c in cols.items():
    ax.plot(proj[v].index, 100 * proj[v] / base, color=c, lw=1.8 if v == 'ppp' else 1.2, ls='-' if v == 'ppp' else '--', label=f'ONS {VN[v].lower()}' if v != 'ppp' else 'ONS principal projection')
ax.plot(older.index, 100 * older / base, color=C1, lw=1.2, ls=':', label='Principal, with 5 points more employment at 50+ by 2050')
ax.axhline(100, color=GR, lw=.6); ax.set_ylabel('Index, 2025 = 100'); ax.legend(fontsize=7.8, loc='lower left'); ax.set_xlim(1971, 2075)
ax.set_title('Hours worked per head of population if employment and hours by age stayed at 2025–26 levels', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(P + 'fig_hours_per_head.png'); plt.close()
g = lambda s, a, b: round(100 * ((s[b] / s[a]) ** (1 / (b - a)) - 1), 2)
R['hph_growth_pct_a_year'] = {'1971_1991': g(hist, 1971, 1991), '1991_2011': g(hist, 1991, 2011), '2011_2025': g(hist, 2011, 2025)}
R['hph_peak_year_hist'] = int(hist.idxmax())
for v in V:
    R[f'hph_{v}_2025_2050_pct_a_year'] = g(proj[v], 2025, 2050); R[f'hph_{v}_2050_index'] = round(100 * proj[v][2050] / base, 1)
    R[f'hph_{v}_2075_index'] = round(100 * proj[v][2075] / base, 1)
R['hph_ppp_2050_2075_pct_a_year'] = g(proj['ppp'], 2050, 2075)
R['hph_older_2025_2050_pct_a_year'] = g(older, 2025, 2050); R['hph_older_2050_index'] = round(100 * older[2050] / base, 1)
R['weekly_hours_per_head_2025'] = round(base, 2)

# ---------------- 2. Ageing and productivity (Maestas, Mullen and Powell, 2023) ----------------
share60 = lambda p: p.loc[60:].sum() / p.sum()
s_hist = pd.Series({int(c[4:]): share60(t3.set_index('a')[c].astype(float)) for c in t3.columns if str(c).startswith('Mid-')}).sort_index()
s_proj = pd.Series({y: share60(V['ppp'].loc[y]) for y in range(2025, 2076)})
EL_GDP, EL_PROD = -0.55, -0.55 * 2 / 3        # elasticity of GDP per head / labour productivity to the 60+ share (MMP 2023)
drag = lambda s, a, b: round(100 * EL_PROD * np.log(s[b] / s[a]) / (b - a), 2)
R['share60_pct'] = {str(y): round(100 * s_hist[y], 1) for y in [1971, 1991, 2011, 2025]}
R['share60_proj_pct'] = {str(y): round(100 * s_proj[y], 1) for y in [2035, 2050, 2075]}
R['mmp_prod_drag_pct_a_year'] = {'1971_1991': drag(s_hist, 1971, 1991), '1991_2011': drag(s_hist, 1991, 2011), '2011_2025': drag(s_hist, 2011, 2025),
                                 '2025_2050': drag(s_proj, 2025, 2050), '2050_2075': drag(s_proj, 2050, 2075)}
R['mmp_prod_level_effect_2025_2050_pct'] = round(100 * (np.exp(EL_PROD * np.log(s_proj[2050] / s_proj[2025])) - 1), 1)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4))
a1.plot(s_hist.index, 100 * s_hist, color='k', lw=2, label='Estimates'); a1.plot(s_proj.index, 100 * s_proj, color=C1, lw=1.8, label='ONS principal projection')
a1.set_ylabel('% of population aged 60 and over'); a1.legend(fontsize=8.5); a1.set_title('Share of the population aged 60+', fontsize=10.5, loc='left')
per = [('1971–91', s_hist, 1971, 1991), ('1991–2011', s_hist, 1991, 2011), ('2011–25', s_hist, 2011, 2025), ('2025–50', s_proj, 2025, 2050), ('2050–75', s_proj, 2050, 2075)]
vals = [drag(s, a, b) for _, s, a, b in per]
a2.bar([p[0] for p in per], vals, color=[GR, GR, GR, C1, C1]); a2.axhline(0, color='k', lw=.6)
for i, v in enumerate(vals): a2.text(i, v / 2, f'{v:.2f}', ha='center', va='center', fontsize=9, color='white')
a2.set_ylabel('Percentage points a year'); a2.set_title('Implied effect on productivity growth\n(US estimate of Maestas, Mullen and Powell applied to the UK)', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(P + 'fig_ageing.png'); plt.close()

# ---------------- 3. Migration: who added the hours, and what are they paid? ----------------
rt = pd.read_excel('data/hmrc_rti_nationality_pay.ods', engine='odf'); rt['Date'] = pd.to_datetime(rt.Date)
w = rt[rt.Nationality.isin(['UK', 'EU', 'Non-EU'])].pivot_table(index='Date', columns='Nationality', values=['Employments', 'Median Monthly Pay (£)'])
pay = w['Median Monthly Pay (£)']; emp = w['Employments']
dec = lambda y: pd.Timestamp(f'{y}-12-01')
R['rti_last'] = str(pay.index.max().date())
for y in [2019, 2025]:
    R[f'rti_pay_{y}'] = {k: int(pay.loc[dec(y), k]) for k in ['UK', 'EU', 'Non-EU']}
    R[f'rti_emp_{y}_m'] = {k: round(emp.loc[dec(y), k] / 1e6, 2) for k in ['UK', 'EU', 'Non-EU']}
R['rti_pay_ratio_nonEU_UK_min'] = round((pay['Non-EU'] / pay['UK']).min(), 3); R['rti_pay_ratio_nonEU_UK_min_date'] = str((pay['Non-EU'] / pay['UK']).idxmin().date())
R['rti_pay_ratio_nonEU_UK_2025'] = round(pay.loc[dec(2025), 'Non-EU'] / pay.loc[dec(2025), 'UK'], 3)
R['rti_pay_ratio_nonEU_UK_2019'] = round(pay.loc[dec(2019), 'Non-EU'] / pay.loc[dec(2019), 'UK'], 3)
d_emp = emp.loc[dec(2025)] - emp.loc[dec(2019)]
R['rti_emp_change_2019_2025_k'] = {k: round(d_emp[k] / 1e3) for k in ['UK', 'EU', 'Non-EU']}
R['rti_nonEU_share_of_growth_pct'] = round(100 * d_emp['Non-EU'] / d_emp.sum())
# composition effect on average pay per job (a proxy for output per job) of the 2019-25 change in the nationality mix
s19 = emp.loc[dec(2019)] / emp.loc[dec(2019)].sum(); s25 = emp.loc[dec(2025)] / emp.loc[dec(2025)].sum()
rel = pay.loc[dec(2025)] / pay.loc[dec(2025), 'UK']
R['composition_effect_pay_2019_2025_pct'] = round(100 * ((s25 * rel).sum() / (s19 * rel).sum() - 1), 2)
k_low = 0.8   # sensitivity: if the extra non-EU workers were 20% less productive per job than average
R['composition_effect_if_80pct_pct'] = round(100 * (d_emp['Non-EU'] / emp.loc[dec(2025)].sum()) * (k_low - 1), 2)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4))
for k, c in [('UK', 'k'), ('EU', C3), ('Non-EU', PU)]:
    a1.plot(pay.index, pay[k], color=c, lw=1.8, label=f'{k} nationals')
    a2.plot(emp.index, emp[k] / 1e6, color=c, lw=1.8, label=f'{k} nationals')
a1.set_ylabel('Median monthly pay, £ (nominal)'); a1.legend(fontsize=8.5); a1.set_title('Median monthly pay of payrolled employees', fontsize=10.5, loc='left')
a2.set_ylabel('Payrolled employments, million'); a2.legend(fontsize=8.5); a2.set_title('Payrolled employments', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(P + 'fig_migrant_pay.png'); plt.close()

# ---------------- 4. Energy: the North Sea and energy-intensive industry in aggregate productivity ----------------
x = pd.ExcelFile('data/ons_oph_division.xlsx')
def tab(sh):
    d = pd.read_excel(x, sh, header=None)
    hr = [i for i in range(10) if str(d.iloc[i, 0]).strip() == 'Year'][0]
    first = [i for i in range(hr, hr + 8) if str(d.iloc[i, 0]).strip().isdigit()][0]
    cols = [str(d.iloc[hr + 2, j]).strip() for j in range(d.shape[1])]
    t = d.iloc[first:, :].copy(); t.columns = ['year'] + cols[1:]; t['year'] = t.year.astype(int)
    return t.set_index('year').apply(pd.to_numeric, errors='coerce')
rv, nv, hv = tab('Table_8'), tab('Table_9'), tab('Table_11')
TOT = rv.columns[0]; divs = list(rv.columns[1:])
real = pd.DataFrame({c: rv[c] / 100 * nv.loc[2023, c] for c in divs})
MIN = ['05 to 08', '09']; EI = ['17', '19', '20', '23', '24']
MAN = [c for c in divs if c[:2].isdigit() and 10 <= int(c[:2]) <= 33]
ALL = divs; yrs = int(rv.index.max()); R['division_last_year'] = yrs
agg = (rv[TOT] / 100) / hv[TOT]                               # whole-economy output per hour (index ratio)
nsh = nv[ALL].div(nv[ALL].sum(axis=1), axis=0); hsh = hv[ALL].div(hv[ALL].sum(axis=1), axis=0)
def contrib(cols, a, b):
    """Contribution of a group of divisions to whole-economy output per hour growth, % a year: its own productivity growth
    weighted by its share of value added (within), plus the effect of its hours share changing when its productivity level
    differs from the average (reallocation: (value-added share - hours share) x growth of its relative hours)."""
    Y = real[cols].sum(axis=1); H = hv[cols].sum(axis=1); s = nsh[cols].sum(axis=1); hs = hsh[cols].sum(axis=1)
    HT = hv[ALL].sum(axis=1); w = r_ = 0
    for t in range(a + 1, b + 1):
        sb, hb = .5 * (s[t] + s[t - 1]), .5 * (hs[t] + hs[t - 1])
        w += sb * np.log((Y[t] / H[t]) / (Y[t - 1] / H[t - 1])); r_ += (sb - hb) * (np.log(H[t] / H[t - 1]) - np.log(HT[t] / HT[t - 1]))
    return 100 * w / (b - a), 100 * r_ / (b - a)
for a, b in [(1997, 2007), (2007, 2019), (2019, yrs)]:
    R[f'oph_growth_{a}_{b}'] = round(100 * np.log(agg[b] / agg[a]) / (b - a), 2)
    for name, cols in [('mining', MIN), ('ei', EI)]:
        w_, r_ = contrib(cols, a, b)
        R[f'{name}_within_{a}_{b}'] = round(w_, 3); R[f'{name}_realloc_{a}_{b}'] = round(r_, 3); R[f'{name}_contrib_{a}_{b}'] = round(w_ + r_, 3)
for y in [1997, 2007, 2019, yrs]:
    R[f'mining_share_gva_{y}_pct'] = round(100 * nsh.loc[y, MIN].sum(), 2); R[f'mining_share_hours_{y}_pct'] = round(100 * hsh.loc[y, MIN].sum(), 3)
    R[f'mining_rel_oph_nominal_{y}'] = round(nsh.loc[y, MIN].sum() / hsh.loc[y, MIN].sum(), 1)
    R[f'ei_share_gva_{y}_pct'] = round(100 * nsh.loc[y, EI].sum(), 2); R[f'ei_share_hours_{y}_pct'] = round(100 * hsh.loc[y, EI].sum(), 2)
# forward ten years: mining output falls 8% a year (the 2019-25 basin decline in the energy series), its hours fall at their 2015-25
# rate, its relative price stays constant, and total hours grow 0.5% a year
gh = (hv.loc[yrs, MIN].sum() / hv.loc[2015, MIN].sum()) ** (1 / (yrs - 2015)) - 1
s_m, h_m, tot = nsh.loc[yrs, MIN].sum(), hsh.loc[yrs, MIN].sum(), 0
for t in range(10):
    s1 = s_m * .92 / 1.015; h1 = h_m * (1 + gh) / 1.005          # value-added share falls with output relative to a 1.5%-growing economy
    sb, hb = .5 * (s_m + s1), .5 * (h_m + h1)
    tot += sb * (np.log(.92) - np.log(1 + gh)) + (sb - hb) * (np.log(1 + gh) - np.log(1.005)); s_m, h_m = s1, h1
R['mining_hours_trend_2015_on_pct'] = round(100 * gh, 1); R['mining_proj_contrib_next10_pct_a_year'] = round(100 * tot / 10, 3)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4))
a1.plot(nv.index, 100 * nv[MIN].sum(axis=1) / nv[ALL].sum(axis=1), color='k', lw=2, label='Share of GVA (current prices)')
a1.plot(hv.index, 100 * hv[MIN].sum(axis=1) / hv[ALL].sum(axis=1), color=GR, lw=2, label='Share of hours worked')
a1.set_ylabel('% of whole economy'); a1.legend(fontsize=8.5); a1.set_title('Mining and quarrying, incl. oil and gas', fontsize=10.5, loc='left')
base_y = 2019
eim = real[EI].sum(axis=1); oth = real[[c for c in MAN if c not in EI]].sum(axis=1)
a2.plot(eim.loc[2010:].index, 100 * eim.loc[2010:] / eim[base_y], color=C2, lw=2, label='Energy-intensive manufacturing (paper, refining, chemicals, minerals, metals)')
a2.plot(oth.loc[2010:].index, 100 * oth.loc[2010:] / oth[base_y], color=C1, lw=2, label='Rest of manufacturing')
b2 = a2.twinx(); el = pd.Series(json.load(open('part2_results.json'))['electricity_uk_rel_median']); el.index = el.index.astype(int)
b2.bar(el.index, el, color=GR, alpha=.25, width=.6); b2.set_ylabel('UK industrial electricity price, % of EU median', color=GR); b2.grid(False); b2.spines['right'].set_visible(True); b2.set_ylim(0, 450)
a2.set_ylabel(f'Real GVA, {base_y} = 100'); a2.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=1); a2.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True)); a2.set_title('Energy-intensive industry and electricity prices', fontsize=10.5, loc='left'); a2.set_zorder(b2.get_zorder() + 1); a2.patch.set_visible(False)
fig.tight_layout(); fig.savefig(P + 'fig_energy.png'); plt.close()
for y in [2021, yrs]: R[f'ei_real_gva_{y}_idx2019'] = round(100 * eim[y] / eim[2019], 1); R[f'other_manuf_real_gva_{y}_idx2019'] = round(100 * oth[y] / oth[2019], 1)
R['ei_real_gva_2010_idx2019'] = round(100 * eim[2010] / eim[2019], 1)
eio = real[EI].sum(axis=1) / hv[EI].sum(axis=1); R['ei_oph_change_2019_last_pct'] = round(100 * (eio[yrs] / eio[2019] - 1), 1)
R['ei_hours_change_2019_last_pct'] = round(100 * (hv.loc[yrs, EI].sum() / hv.loc[2019, EI].sum() - 1), 1)

# ---------------- 5. Putting it together: GDP per head arithmetic to 2050 ----------------
def ons(fn, y0, y1):
    d = pd.read_csv(fn, header=None, skiprows=8); d = d[d[0].astype(str).str.fullmatch(r'\d{4}')]
    s = pd.Series(d[1].astype(float).values, index=d[0].astype(int).values); return s.loc[y0:y1]
gdp, gph = ons('data/ons_abmi.csv', 1997, 2025), ons('data/ons_ihxw.csv', 1997, 2025)
for a, b in [(1997, 2007), (2007, 2019), (2019, 2025)]:
    R[f'gdp_growth_{a}_{b}'] = round(cagr(gdp[a], gdp[b], b - a), 2); R[f'gdp_per_head_growth_{a}_{b}'] = round(cagr(gph[a], gph[b], b - a), 2)
dem = R['hph_ppp_2025_2050_pct_a_year']
scen = [('0.5% a year (roughly the post-2008 rate)', 0.5), ('1.0% a year', 1.0), ('1.5% a year (OBR long-run assumption)', 1.5)]
yy = np.arange(2025, 2051)
fig, ax = plt.subplots(figsize=(9, 4.2))
hph = proj['ppp'].loc[2025:2050] / proj['ppp'][2025]
for (lab_, gr), c in zip(scen, [C2, GO, C3]):
    path = 100 * (1 + gr / 100) ** (yy - 2025) * hph.values
    ax.plot(yy, path, color=c, lw=2, label=f'Output per hour {lab_}')
    R[f'gph_2050_index_prod_{gr}'] = round(path[-1], 1); R[f'gph_growth_2025_2050_prod_{gr}'] = round(cagr(100, path[-1], 25), 2)
    p2 = 100 * (1 + gr / 100 + R['mmp_prod_drag_pct_a_year']['2025_2050'] / 100) ** (yy - 2025) * hph.values
    ax.plot(yy, p2, color=c, lw=1.2, ls='--')
    R[f'gph_growth_2025_2050_prod_{gr}_with_ageing_drag'] = round(cagr(100, p2[-1], 25), 2)
ax.set_ylabel('GDP per head, 2025 = 100'); ax.legend(fontsize=8, loc='upper left')
ax.set_title('GDP per head to 2050: productivity growth plus the demographic effect on hours per head\n(dashed: also subtracting the US-based ageing drag on productivity)', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(P + 'fig_scenarios.png'); plt.close()
R['prod_needed_for_gph_1pct'] = round(1 - dem, 2); R['prod_needed_for_gph_1997_2007'] = round(R['gdp_per_head_growth_1997_2007'] - dem, 2)
json.dump(R, open('part11_results.json', 'w'), indent=1, default=float)
for k, v in R.items(): print(k, v)
