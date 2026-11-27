# The Productivity Puzzle, Part 2: testing the suspects.
# Inputs (see get_data.sh): ONS output per hour by division (prodbydivoph.xlsx), ONS regional productivity (prodbyregaccessible.xlsx),
# Penn World Table 11.0, DESNZ international non-domestic electricity prices (table 5.4.1).
# Outputs: figures in economics/productivity-2-the-suspects/ and every number quoted in the post in part2_results.json.
import json, os, numpy as np, pandas as pd
from style import *
P = '../../economics/productivity-2-the-suspects/'; os.makedirs(P, exist_ok=True)
R = {}
cagr = lambda a, b, n: 100 * ((b / a) ** (1 / n) - 1)
PER = [(1997, 2007), (2007, 2019)]

# ---------- 1. Industries: shift-share decomposition of whole-economy output per hour ----------
x = pd.ExcelFile('data/ons_oph_division.xlsx')
R['division_release'] = str(pd.read_excel(x, 'Cover_sheet', header=None).iloc[4, 0])
def tab(sh):
    d = pd.read_excel(x, sh, header=None)
    hr = [i for i in range(10) if str(d.iloc[i, 0]).strip() == 'Year'][0]
    first = [i for i in range(hr, hr + 8) if str(d.iloc[i, 0]).strip().isdigit()][0]
    cols = [str(d.iloc[hr + 2, j]).strip() for j in range(d.shape[1])]
    t = d.iloc[first:, :].copy(); t.columns = ['year'] + cols[1:]; t['year'] = t.year.astype(int)
    return t.set_index('year').apply(pd.to_numeric, errors='coerce')
rv, nv, hv = tab('Table_8'), tab('Table_9'), tab('Table_11')     # real GVA index (2023=100), current-price GVA (£m), weekly hours
TOT = rv.columns[0]                                               # whole economy excluding imputed rental
def group(code):
    k = int(code[:2])
    if k <= 3 or k >= 90: return 'Agriculture, arts and other services'
    if k <= 9: return 'Mining and quarrying (incl. oil and gas)'
    if k <= 33: return 'Manufacturing'
    if k <= 39: return 'Utilities'
    if k <= 43: return 'Construction'
    if k <= 56: return 'Distribution, transport and hospitality'
    if k <= 63: return 'Information and communication'
    if k <= 66: return 'Finance and insurance'
    if k == 68: return 'Real estate (excl. imputed rent)'
    if k <= 82: return 'Professional, scientific and admin'
    return 'Public administration, education and health'
G = {}
for c in rv.columns[1:]: G.setdefault(group(c), []).append(c)
real = pd.DataFrame({g: sum(rv[c] / 100 * nv.loc[2023, c] for c in cs) for g, cs in G.items()})   # approx. real GVA, 2023 prices
nom = pd.DataFrame({g: nv[cs].sum(axis=1) for g, cs in G.items()})
hrs = pd.DataFrame({g: hv[cs].sum(axis=1) for g, cs in G.items()})
prod = real / hrs
agg = (rv[TOT] / 100 * nv.loc[2023, TOT]) / hv[TOT]
share = nom.div(nom.sum(axis=1), axis=0)
dec = {}
for a, b in PER:
    n = b - a; w = {}
    for g in G:
        w[g] = 100 * sum(.5 * (share.loc[t, g] + share.loc[t - 1, g]) * np.log(prod.loc[t, g] / prod.loc[t - 1, g]) for t in range(a + 1, b + 1)) / n
    tot = 100 * np.log(agg[b] / agg[a]) / n
    dec[f'{a}_{b}'] = {'total': round(tot, 3), 'within': {g: round(v, 3) for g, v in w.items()}, 'reallocation': round(tot - sum(w.values()), 3),
                       'growth': {g: round(cagr(prod.loc[a, g], prod.loc[b, g], n), 2) for g in G},
                       'share_start': {g: round(100 * share.loc[a, g], 1) for g in G}}
R['industry'] = dec
ch = {g: dec['2007_2019']['within'][g] - dec['1997_2007']['within'][g] for g in G}
R['industry_change'] = {g: round(v, 3) for g, v in sorted(ch.items(), key=lambda z: z[1])}
R['industry_change_total'] = round(dec['2007_2019']['total'] - dec['1997_2007']['total'], 3)
R['industry_change_realloc'] = round(dec['2007_2019']['reallocation'] - dec['1997_2007']['reallocation'], 3)
order = sorted(G, key=lambda g: ch[g])
fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.0), gridspec_kw={'width_ratios': [1, 1]})
yy = np.arange(len(order))
axs[0].barh(yy + .2, [dec['1997_2007']['within'][g] for g in order], .4, color=C1, label='1997–2007')
axs[0].barh(yy - .2, [dec['2007_2019']['within'][g] for g in order], .4, color=C2, label='2007–2019')
axs[0].set_yticks(yy); axs[0].set_yticklabels(order, fontsize=8); axs[0].invert_yaxis(); axs[0].axvline(0, color='k', lw=.6)
axs[0].set_xlabel('contribution to growth in output per hour (points a year)'); axs[0].legend(fontsize=8); axs[0].set_title('Contribution of each industry', fontsize=9.5)
labs = order + ['Reallocation between industries']; vals = [ch[g] for g in order] + [R['industry_change_realloc']]
axs[1].barh(np.arange(len(labs)), vals, color=[RD if v < 0 else C3 for v in vals]); axs[1].set_yticks(np.arange(len(labs))); axs[1].set_yticklabels(labs, fontsize=8)
axs[1].invert_yaxis(); axs[1].axvline(0, color='k', lw=.6); axs[1].set_xlabel('2007–2019 minus 1997–2007 (points a year)')
axs[1].set_title(f"Where the slowdown came from (total {R['industry_change_total']:.2f})", fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_industries.png'); plt.close(fig)

# ---------- 2. Regions ----------
xr = pd.ExcelFile('data/ons_prodbyreg.xlsx')
R['regional_release'] = str(pd.read_excel(xr, 'Cover sheet', header=None).iloc[4, 0])[:10]
def rtab(sh):
    d = pd.read_excel(xr, sh, header=None)
    hr = [i for i in range(12) if str(d.iloc[i, 0]).strip() == 'Region'][0]
    first = [i for i in range(hr, hr + 8) if str(d.iloc[i, 0]).strip().isdigit()][0]
    t = d.iloc[first:, :].copy(); t.columns = ['year'] + [str(v).strip() for v in d.iloc[hr, 1:]]
    t['year'] = t.year.astype(int); return t.set_index('year').apply(pd.to_numeric, errors='coerce')
lev, vol = rtab('Table_2'), rtab('Table_4')            # current-price level (UK = 100); CVM index (2019 = 100), output per hour
REG = ['London', 'South East', 'East of England', 'Scotland', 'North West', 'South West', 'West Midlands', 'East Midlands', 'Yorkshire and the Humber', 'North East', 'Northern Ireland', 'Wales']
R['region_level'] = {r: {y: float(lev.loc[y, r]) for y in (1998, 2007, 2019, 2024)} for r in REG}
RP = [(1998, 2007), (2007, 2019), (2019, 2024)]
R['region_growth'] = {r: {f'{a}_{b}': round(cagr(vol.loc[a, r], vol.loc[b, r], b - a), 2) for a, b in RP} for r in ['UK'] + REG}
slow = {r: R['region_growth'][r]['2007_2019'] - R['region_growth'][r]['1998_2007'] for r in ['UK'] + REG}
R['region_slowdown'] = {r: round(v, 2) for r, v in slow.items()}
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw={'width_ratios': [1, 1.2]})
ro = sorted(REG, key=lambda r: lev.loc[2024, r])
axs[0].barh(range(len(ro)), [lev.loc[2024, r] - 100 for r in ro], left=100, color=[C1 if lev.loc[2024, r] >= 100 else C2 for r in ro])
axs[0].set_yticks(range(len(ro))); axs[0].set_yticklabels(ro, fontsize=8); axs[0].axvline(100, color='k', lw=.6)
axs[0].set_xlabel('output per hour, UK = 100'); axs[0].set_title('Productivity levels by region, 2024', fontsize=9.5)
lab = ['UK'] + ro[::-1]; yy = np.arange(len(lab))
axs[1].barh(yy + .2, [R['region_growth'][r]['1998_2007'] for r in lab], .4, color=C1, label='1998–2007')
axs[1].barh(yy - .2, [R['region_growth'][r]['2007_2019'] for r in lab], .4, color=C2, label='2007–2019')
axs[1].set_yticks(yy); axs[1].set_yticklabels(lab, fontsize=8); axs[1].invert_yaxis(); axs[1].axvline(0, color='k', lw=.6)
axs[1].set_xlabel('real output per hour, % a year'); axs[1].legend(fontsize=8); axs[1].set_title('Growth before and after 2007', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_regions.png'); plt.close(fig)

# ---------- 3. Capital: investment, capital per hour, and whether capital or hours drove capital deepening ----------
G7 = ['GBR', 'USA', 'DEU', 'FRA', 'ITA', 'JPN', 'CAN']
NAME = {'GBR': 'United Kingdom', 'USA': 'United States', 'DEU': 'Germany', 'FRA': 'France', 'ITA': 'Italy', 'JPN': 'Japan', 'CAN': 'Canada'}
pwt = pd.read_excel('data/pwt110.xlsx', sheet_name='Data')
d = pwt[pwt.countrycode.isin(G7)].set_index(['countrycode', 'year']).sort_index()
d['H'] = d.emp * d.avh
kl = {c: float(d.loc[(c, 2023), 'ck'] / d.loc[(c, 2023), 'H']) for c in G7}
R['capital_per_hour_2023_rel_us'] = {c: round(100 * v / kl['USA'], 1) for c, v in kl.items()}
R['capital_per_hour_2023_usd'] = {c: round(v, 1) for c, v in kl.items()}
R['inv_share'] = {c: {y: round(100 * float(d.loc[(c, y), 'csh_i']), 1) for y in (1990, 2000, 2007, 2019, 2023)} for c in G7}
R['inv_share_avg'] = {c: {f'{a}_{b}': round(100 * float(d.loc[(c, slice(a, b)), 'csh_i'].mean()), 1) for a, b in ((1990, 2007), (2008, 2023))} for c in G7}
R['kdeep'] = {c: {f'{a}_{b}': {'K': round(cagr(d.loc[(c, a), 'rkna'], d.loc[(c, b), 'rkna'], b - a), 2), 'H': round(cagr(d.loc[(c, a), 'H'], d.loc[(c, b), 'H'], b - a), 2),
                                'k': round(cagr(d.loc[(c, a), 'rkna'] / d.loc[(c, a), 'H'], d.loc[(c, b), 'rkna'] / d.loc[(c, b), 'H'], b - a), 2)} for a, b in PER} for c in G7}
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.4))
ko = sorted(G7, key=lambda c: kl[c])
axs[0].barh(range(7), [100 * kl[c] / kl['USA'] for c in ko], color=[RD if c == 'GBR' else C1 for c in ko])
axs[0].set_yticks(range(7)); axs[0].set_yticklabels([NAME[c] for c in ko], fontsize=8.5); axs[0].axvline(100, color='k', lw=.6)
axs[0].set_xlabel('United States = 100'); axs[0].set_title('Capital services per hour worked, 2023 (current PPPs)', fontsize=9.5)
x2 = np.arange(len(G7)); w = .2
for j, (key, col, lab) in enumerate((('K', C1, 'capital services'), ('H', GR, 'hours worked'), ('k', C2, 'capital per hour'))):
    axs[1].bar(x2 + (j - 1) * w, [R['kdeep'][c]['2007_2019'][key] for c in G7], w, color=col, label=lab)
axs[1].set_xticks(x2); axs[1].set_xticklabels(G7, fontsize=8); axs[1].axhline(0, color='k', lw=.6); axs[1].legend(fontsize=8)
axs[1].set_ylabel('% a year'); axs[1].set_title('Growth 2007–2019: capital services, hours, and capital per hour', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_capital.png'); plt.close(fig)

# ---------- 4. Energy: non-domestic electricity prices, medium consumers, including taxes ----------
e = pd.read_excel('data/desnz_table_541.xlsx', sheet_name='Annual incl tax', header=None)
hr = [i for i in range(30) if str(e.iloc[i, 0]).strip() == 'Customer size'][0]
e.columns = [str(v).strip() for v in e.iloc[hr]]; e = e.iloc[hr + 1:]
e = e[e['Customer size'].astype(str).str.strip() == 'Medium'].copy()
e['Year'] = e['Year'].astype(str).str.extract(r'(\d{4})')[0].astype(int); e = e.set_index('Year')
mcol = [c for c in e.columns if c.startswith('EU 14 plus UK median')][0]
el = {k: {int(y): round(float(v), 2) for y, v in pd.to_numeric(e[col], errors='coerce').dropna().items()} for k, col in (('UK', 'UK'), ('Germany', 'Germany'), ('France', 'France'), ('median', mcol))}
R['electricity_medium_incl_tax_p_per_kwh'] = el
R['electricity_uk_rel_median'] = {y: round(100 * el['UK'][y] / el['median'][y], 0) for y in sorted(el['UK']) if y in el['median']}
fig, ax = plt.subplots(figsize=(9, 4.2))
for k, col, lw in (('UK', RD, 2.2), ('Germany', 'k', 1.3), ('France', C3, 1.3), ('median', C1, 1.6)):
    yy = sorted(el[k]); ax.plot(yy, [el[k][y] for y in yy], color=col, lw=lw, ls='--' if k == 'median' else '-', label='EU-14 + UK median' if k == 'median' else k)
ax.set_ylabel('pence per kWh, incl. taxes, excl. VAT'); ax.set_xticks(range(2008, 2026, 2)); ax.legend(fontsize=8.5); ax.set_title('Electricity prices for medium-sized industrial users', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_energy.png'); plt.close(fig)

json.dump(R, open('part2_results.json', 'w'), indent=1, default=float)
for k in ('division_release', 'regional_release', 'industry_change', 'industry_change_total', 'industry_change_realloc', 'region_growth', 'region_slowdown', 'capital_per_hour_2023_rel_us', 'inv_share_avg', 'kdeep', 'electricity_uk_rel_median'):
    print(k, json.dumps(R[k], default=float))
for p in R['industry']: print(p, json.dumps(R['industry'][p], default=float))
