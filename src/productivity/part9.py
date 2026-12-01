# The Productivity Puzzle, Part 9: tax. Figures and numbers for economics/productivity-9-tax/.
# Inputs: OECD Revenue Statistics (SDMX, dataflow DF_RSOECD, downloaded 30 November 2026): total tax revenue and five main
# categories as % of GDP, general government; Penn World Table 11.0 (rgdpna, pop); OBR public finances databank (October 2026).
import json, os, numpy as np, pandas as pd
from style import *
P = '../../economics/productivity-9-tax/'; os.makedirs(P, exist_ok=True)
tot = pd.read_csv('data/oecd_rev_total.csv').pivot_table(index='REF_AREA', columns='TIME_PERIOD', values='OBS_VALUE')
cat = pd.read_csv('data/oecd_rev.csv')
CN = {'T_1100': 'personal income', 'T_1200': 'corporate income', 'T_2000': 'social security contributions', 'T_4000': 'property', 'T_5000': 'goods and services'}
AGG = ['OECD_REP', 'FEDOECD', 'UNIOECD']
G7 = ['GBR', 'USA', 'DEU', 'FRA', 'ITA', 'JPN', 'CAN']
NAME = {'GBR': 'UK', 'USA': 'US', 'DEU': 'Germany', 'FRA': 'France', 'ITA': 'Italy', 'JPN': 'Japan', 'CAN': 'Canada', 'OECD_REP': 'OECD average'}
R = {}
yr = 2023                                                     # latest year with all members
lv = tot[yr].drop(AGG, errors='ignore').dropna().sort_values()
R['year'] = yr; R['n_countries'] = int(len(lv)); R['uk_rank_from_lowest'] = int(list(lv.index).index('GBR') + 1)
R['tax_gdp'] = {c: round(float(tot.loc[c, y]), 1) for c in G7 + ['OECD_REP', 'DNK', 'SWE', 'IRL', 'NLD', 'AUS'] for y in [yr] if not np.isnan(tot.loc[c, y])}
R['uk_tax_gdp_2024'] = round(float(tot.loc['GBR', 2024]), 1); R['oecd_tax_gdp_2024'] = round(float(tot.loc['OECD_REP', 2024]), 1)
R['median_oecd_2023'] = round(float(lv.median()), 1)
R['uk_history'] = {str(y): round(float(tot.loc['GBR', y]), 1) for y in (1965, 1979, 1990, 2000, 2007, 2019, 2023, 2024)}
eu = [c for c in ['DEU', 'FRA', 'ITA', 'NLD', 'BEL', 'AUT', 'DNK', 'SWE', 'FIN', 'ESP'] if c in lv.index]
R['uk_minus_eu_peers_mean'] = round(float(lv['GBR'] - lv[eu].mean()), 1)

# composition
cp = cat[cat.TIME_PERIOD == yr].pivot_table(index='REF_AREA', columns='STANDARD_REVENUE', values='OBS_VALUE').rename(columns=CN)
R['composition_pct_gdp'] = {c: {k: round(float(v), 1) for k, v in cp.loc[c].items()} for c in G7 + ['OECD_REP'] if c in cp.index}

# Figure 1: OECD ranking
fig, ax = plt.subplots(figsize=(12, 4.6))
cols = [RD if c == 'GBR' else (C1 if c in G7 else GR) for c in lv.index]
ax.bar(range(len(lv)), lv.values, color=cols)
ax.axhline(tot.loc['OECD_REP', yr], color='k', lw=.8, ls='--'); ax.text(0.2, tot.loc['OECD_REP', yr] + 0.6, f"OECD average {tot.loc['OECD_REP', yr]:.1f}%", fontsize=8)
ax.set_xticks(range(len(lv))); ax.set_xticklabels(lv.index, rotation=90, fontsize=7.5)
ax.set_ylabel('% of GDP'); ax.set_title(f'Total tax revenue, % of GDP, {yr} (red: UK; blue: other G7)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_oecd.png'); plt.close(fig)

# Figure 2: UK history (OBR) and G7 since 1965 (OECD)
d = pd.read_excel('data/obr_databank_oct2026.xlsx', sheet_name='Aggregates (per cent of GDP)', header=None)
d = d[d[1].astype(str).str.match(r'^\d{4}-\d{2}$')].copy(); d['y'] = d[1].str[:4].astype(int) + 1; d = d.set_index('y')
nat = pd.to_numeric(d[8], errors='coerce').dropna()
R['obr_nat_taxes'] = {f'{y-1}-{str(y)[2:]}': round(float(nat[y]), 1) for y in (1949, 1970, 1980, 2000, 2008, 2020, 2026, 2031) if y in nat.index}
R['obr_nat_taxes_max'] = {'year': int(nat.idxmax()), 'value': round(float(nat.max()), 1)}
fig, axs = plt.subplots(1, 2, figsize=(12, 4.3))
axs[0].plot(nat.index[nat.index <= 2026], nat[nat.index <= 2026], color='k', lw=1.8, label='outturn')
axs[0].plot(nat.index[nat.index >= 2026], nat[nat.index >= 2026], color=RD, lw=1.8, ls='--', label='OBR forecast')
axs[0].set_ylabel('% of GDP'); axs[0].set_xlabel('fiscal year ending'); axs[0].legend(fontsize=8)
axs[0].set_title('UK national accounts taxes, % of GDP, 1948-49 to 2031-32', fontsize=9.5)
for c in G7:
    s = tot.loc[c].dropna(); axs[1].plot(s.index, s.values, color=RD if c == 'GBR' else None, lw=2.2 if c == 'GBR' else 1.1, label=NAME[c])
axs[1].set_ylabel('% of GDP'); axs[1].legend(fontsize=7.5, ncol=2); axs[1].set_title('Total tax revenue, % of GDP, G7, 1965–2024 (OECD)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_history.png'); plt.close(fig)

# Figure 3: composition
cc = ['GBR', 'USA', 'DEU', 'FRA', 'ITA', 'JPN', 'CAN', 'OECD_REP']
fig, ax = plt.subplots(figsize=(11, 4.3)); bottom = np.zeros(len(cc))
colc = [C1, RD, '#8a5aa8', '#6a8f3f', '#e3a33b']
for k, cl in zip(['personal income', 'corporate income', 'social security contributions', 'goods and services', 'property'], colc):
    v = np.array([cp.loc[c, k] if c in cp.index else np.nan for c in cc]); v = np.nan_to_num(v)
    ax.bar(range(len(cc)), v, bottom=bottom, color=cl, label=k); bottom += v
ax.set_xticks(range(len(cc))); ax.set_xticklabels([NAME[c] for c in cc]); ax.set_ylabel('% of GDP'); ax.set_ylim(0, 49); ax.legend(fontsize=8, ncol=3, loc='upper right')
ax.set_title(f'Tax revenue by main category, % of GDP, {yr} (excludes payroll and other taxes)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_composition.png'); plt.close(fig)

# Figure 4 and regression: tax level vs growth across OECD countries, 1997-2019
pwt = pd.read_excel('data/pwt110.xlsx', sheet_name='Data')
pwt['gpc'] = pwt.rgdpna / pwt['pop']
g = pwt.pivot_table(index='countrycode', columns='year', values='gpc')
cs = [c for c in lv.index if c in g.index]
Y0 = 1997  # series convention: 1997 start, 2019 end (pre-Covid)
df = pd.DataFrame({'tax': tot.loc[cs, range(Y0, 2020)].mean(axis=1), 'dtax': tot.loc[cs, 2019] - tot.loc[cs, Y0],
                   'growth': 100 * np.log(g.loc[cs, 2019] / g.loc[cs, Y0]) / (2019 - Y0), 'lny0': np.log(g.loc[cs, Y0])}).dropna()
def ols(y, X):
    X = np.column_stack([np.ones(len(X))] + [X[:, i] for i in range(X.shape[1])]); b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b; s2 = e @ e / (len(y) - X.shape[1]); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return b, se, 1 - e @ e / ((y - y.mean()) @ (y - y.mean()))
out = {}
for lab, sub in [('all', df), ('excl_IRL', df.drop('IRL', errors='ignore'))]:
    b1, s1, r1 = ols(sub.growth.values, sub[['tax']].values)
    b2, s2, r2 = ols(sub.growth.values, sub[['tax', 'lny0']].values)
    b3, s3, r3 = ols(sub.growth.values, sub[['dtax', 'lny0']].values)
    out[lab] = {'n': int(len(sub)), 'simple': {'coef_tax': round(b1[1], 3), 'se': round(s1[1], 3), 'r2': round(r1, 2)},
                'with_initial_income': {'coef_tax': round(b2[1], 3), 'se': round(s2[1], 3), 'coef_lny0': round(b2[2], 2), 'r2': round(r2, 2)},
                'change_in_tax_with_initial_income': {'coef_dtax': round(b3[1], 3), 'se': round(s3[1], 3), 'r2': round(r3, 2)}}
R['cross_country_1997_2019'] = out
R['uk_1997_2019'] = {'tax_avg': round(float(df.loc['GBR', 'tax']), 1), 'growth': round(float(df.loc['GBR', 'growth']), 2)}
# partial-regression plot: residual growth (after initial income) vs residual tax
sub = df.drop('IRL', errors='ignore')
def resid(y, x):
    X = np.column_stack([np.ones(len(x)), x]); b, *_ = np.linalg.lstsq(X, y, rcond=None); return y - X @ b
ry = resid(sub.growth.values, sub.lny0.values); rx = resid(sub.tax.values, sub.lny0.values)
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
for ax, x, y, ttl, xl, yl in [(axs[0], sub.tax.values, sub.growth.values, 'Raw relationship', 'average tax revenue, % of GDP, 1997–2019', 'GDP per head growth, % a year, 1997–2019'),
                              (axs[1], rx, ry, 'Allowing for initial income (catch-up)', 'tax/GDP relative to expected given 1997 income', 'growth relative to expected given 1997 income')]:
    ax.scatter(x, y, s=18, color=GR)
    for c, xi, yi in zip(sub.index, x, y):
        if c in G7 or c in ('KOR', 'DNK', 'SWE', 'CHE', 'POL', 'GRC', 'MEX', 'LTU'): ax.annotate(c, (xi, yi), fontsize=7, xytext=(3, 2), textcoords='offset points', color=RD if c == 'GBR' else 'k')
    k = np.polyfit(x, y, 1); xs = np.linspace(x.min(), x.max(), 10); ax.plot(xs, np.polyval(k, xs), color=C1, lw=1.2)
    ax.set_xlabel(xl, fontsize=8.5); ax.set_ylabel(yl, fontsize=8.5); ax.set_title(ttl, fontsize=9.5)
ax = axs[0]; ax.plot(df.loc['GBR', 'tax'], df.loc['GBR', 'growth'], 'o', color=RD, ms=7)
fig.suptitle(f'OECD countries (excluding Ireland), n = {len(sub)}', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_growth.png'); plt.close(fig)
json.dump(R, open('part9_results.json', 'w'), indent=1); print(json.dumps(R, indent=0))
