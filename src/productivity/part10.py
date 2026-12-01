# The Productivity Puzzle, Part 10: regulation. Figures and numbers for economics/productivity-10-regulation/.
# Inputs (downloaded 30 November 2026): OECD Product Market Regulation indicators 2018 and 2023 (DF_PMR); OECD strictness of
# employment protection (DF_EPL, version 1); OECD analytical house price indicators (DF_HOUSE_PRICES); Penn World Table 11.0.
import json, os, numpy as np, pandas as pd
from style import *
P = '../../economics/productivity-10-regulation/'; os.makedirs(P, exist_ok=True)
G7 = ['GBR', 'USA', 'DEU', 'FRA', 'ITA', 'JPN', 'CAN']
NAME = {'GBR': 'UK', 'USA': 'US', 'DEU': 'Germany', 'FRA': 'France', 'ITA': 'Italy', 'JPN': 'Japan', 'CAN': 'Canada'}
OECD38 = ['AUS','AUT','BEL','CAN','CHE','CHL','COL','CRI','CZE','DEU','DNK','ESP','EST','FIN','FRA','GBR','GRC','HUN','IRL','ISL','ISR','ITA','JPN','KOR','LTU','LUX','LVA','MEX','NLD','NOR','NZL','POL','PRT','SVK','SVN','SWE','TUR','USA']
R = {}
pmr = pd.read_csv('data/oecd_pmr.csv').pivot_table(index=['REF_AREA', 'TIME_PERIOD'], columns='MEASURE', values='OBS_VALUE')
p23 = pmr.xs(2023, level='TIME_PERIOD'); p18 = pmr.xs(2018, level='TIME_PERIOD')
lv = p23.loc[[c for c in OECD38 if c in p23.index], 'PMR'].dropna().sort_values()
R['pmr2023'] = {'uk': round(float(lv['GBR']), 2), 'oecd_mean': round(float(lv.mean()), 2), 'n': int(len(lv)),
                'uk_rank_least_restrictive': int(list(lv.index).index('GBR') + 1), 'g7': {NAME[c]: round(float(lv[c]), 2) for c in G7 if c in lv.index}}
R['pmr2018_uk'] = round(float(p18.loc['GBR', 'PMR']), 2)
sub = ['ADREG_BURDEN', 'BARRIER_TRADE', 'SERVBARRIER', 'BARRIER_SECT', 'DISTORT_PUBLIC', 'INVOL_BUSINESS', 'STAKEHOLDER_ENGAG', 'REGULATIONS', 'ROAD', 'LAWYERS', 'ECOMM_MOB']
R['pmr2023_components'] = {k: {'uk': round(float(p23.loc['GBR', k]), 2), 'oecd_mean': round(float(p23.loc[lv.index, k].mean()), 2)} for k in sub}
epl = pd.read_csv('data/oecd_epl.csv'); epl = epl[(epl.VERSION == 'VERSION1') & (epl.MEASURE == 'EPL_OV')].pivot_table(index='REF_AREA', columns='TIME_PERIOD', values='OBS_VALUE')
e = epl[2019].reindex(OECD38).dropna().sort_values()
R['epl2019'] = {'uk': round(float(e['GBR']), 2), 'oecd_mean': round(float(e.mean()), 2), 'n': int(len(e)), 'uk_rank_least_strict': int(list(e.index).index('GBR') + 1),
                'g7': {NAME[c]: round(float(e[c]), 2) for c in G7 if c in e.index}}

# Figure 1: rankings
fig, axs = plt.subplots(2, 1, figsize=(12, 7.2))
for ax, s, ttl, avg in [(axs[0], lv, 'Product market regulation, economy-wide indicator, 2023 (0 = least restrictive, 6 = most)', lv.mean()),
                        (axs[1], e, 'Strictness of employment protection, individual dismissals and temporary contracts, 2019 (0–6)', e.mean())]:
    ax.bar(range(len(s)), s.values, color=[RD if c == 'GBR' else (C1 if c in G7 else GR) for c in s.index])
    ax.axhline(avg, color='k', lw=.8, ls='--'); ax.text(0.2, avg * 1.04, f'OECD average {avg:.2f}', fontsize=8)
    ax.set_xticks(range(len(s))); ax.set_xticklabels(s.index, rotation=90, fontsize=7.5); ax.set_title(ttl, fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_indices.png'); plt.close(fig)

# Cross-country test: regulation vs growth in GDP per hour worked, with catch-up control
pwt = pd.read_excel('data/pwt110.xlsx', sheet_name='Data'); pwt['yph'] = pwt.rgdpna / (pwt.emp * pwt.avh)
y = pwt.pivot_table(index='countrycode', columns='year', values='yph')
def ols(yv, X):
    X = np.column_stack([np.ones(len(X))] + [X[:, i] for i in range(X.shape[1])]); b, *_ = np.linalg.lstsq(X, yv, rcond=None)
    u = yv - X @ b; s2 = u @ u / (len(yv) - X.shape[1]); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return [round(float(v), 3) for v in b], [round(float(v), 3) for v in se], round(float(1 - u @ u / ((yv - yv.mean()) @ (yv - yv.mean()))), 2)
tests = {}
specs = [('pmr2018_vs_2007_19', p18['PMR'], 2007, 2019), ('epl1997_vs_1997_2019', epl[1997], 1997, 2019), ('epl2007_vs_2007_19', epl[2007], 2007, 2019)]
panels = []
for lab, reg, a, b in specs:
    cs = [c for c in OECD38 if c in reg.index and c in y.index and c != 'IRL']
    d = pd.DataFrame({'reg': reg.reindex(cs), 'g': 100 * np.log(y.loc[cs, b] / y.loc[cs, a]) / (b - a), 'y0': np.log(y.loc[cs, a])}).dropna()
    b1, s1, r1 = ols(d.g.values, d[['reg']].values); b2, s2, r2 = ols(d.g.values, d[['reg', 'y0']].values)
    tests[lab] = {'n': int(len(d)), 'simple': {'coef': b1[1], 'se': s1[1], 'r2': r1}, 'with_initial_productivity': {'coef': b2[1], 'se': s2[1], 'coef_y0': b2[2], 'r2': r2},
                  'uk_growth': round(float(d.loc['GBR', 'g']), 2) if 'GBR' in d.index else None}
    panels.append((lab, d, a, b))
R['cross_country_tests'] = tests
def resid(v, x):
    X = np.column_stack([np.ones(len(x)), x]); bb, *_ = np.linalg.lstsq(X, v, rcond=None); return v - X @ bb
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
for ax, (lab, d, a, b), xl in [(axs[0], panels[0], 'product market regulation, 2018 (relative to expected)'), (axs[1], panels[1], 'employment protection, 1997 (relative to expected)')]:
    rx = resid(d.reg.values, d.y0.values); ry = resid(d.g.values, d.y0.values)
    ax.scatter(rx, ry, s=18, color=GR)
    for c, xi, yi in zip(d.index, rx, ry):
        if c in G7 or c in ('KOR', 'DNK', 'SWE', 'CHE', 'POL', 'GRC', 'MEX', 'NLD', 'TUR'): ax.annotate(c, (xi, yi), fontsize=7, xytext=(3, 2), textcoords='offset points', color=RD if c == 'GBR' else 'k')
    if 'GBR' in d.index:
        i = list(d.index).index('GBR'); ax.plot(rx[i], ry[i], 'o', color=RD, ms=7)
    k = np.polyfit(rx, ry, 1); xs = np.linspace(rx.min(), rx.max(), 10); ax.plot(xs, np.polyval(k, xs), color=C1, lw=1.2)
    ax.set_xlabel(xl, fontsize=8.5); ax.set_ylabel(f'GDP per hour growth {a}–{b}, relative to expected', fontsize=8.5)
    ax.set_title(f'{len(d)} OECD countries, allowing for productivity in {a}', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_growth.png'); plt.close(fig)

# Figure 3: real house prices
h = pd.read_csv('data/oecd_hpi.csv'); h = h[h.MEASURE == 'RHP']
h = h.sort_values('ADJUSTMENT').drop_duplicates(['REF_AREA', 'TIME_PERIOD']).pivot_table(index='REF_AREA', columns='TIME_PERIOD', values='OBS_VALUE')
base = 1975; hh = h.div(h[base], axis=0) * 100
R['real_house_prices_1975_100_2025'] = {NAME[c]: round(float(hh.loc[c, 2025]), 0) for c in G7 if c in hh.index and not np.isnan(hh.loc[c, 2025])}
pi = pd.read_csv('data/oecd_hpi.csv'); pi = pi[pi.MEASURE == 'HPI_YDH_AVG'].sort_values('ADJUSTMENT').drop_duplicates(['REF_AREA', 'TIME_PERIOD']).pivot_table(index='REF_AREA', columns='TIME_PERIOD', values='OBS_VALUE')
fig, axs = plt.subplots(1, 2, figsize=(12, 4.3))
for c in G7:
    s = hh.loc[c].dropna(); s = s[s.index >= base]
    axs[0].plot(s.index, s.values, color=RD if c == 'GBR' else None, lw=2.2 if c == 'GBR' else 1.1, label=NAME[c])
    if c in pi.index:
        t = pi.loc[c].dropna(); t = t[t.index >= 1990]
        axs[1].plot(t.index, t.values, color=RD if c == 'GBR' else None, lw=2.2 if c == 'GBR' else 1.1, label=NAME[c])
axs[0].set_title(f'Real house prices, {base} = 100', fontsize=9.5); axs[0].legend(fontsize=7.5, ncol=2)
axs[1].axhline(100, color='k', lw=.8, ls='--'); axs[1].set_title('House price to income ratio, long-run average = 100', fontsize=9.5); axs[1].legend(fontsize=7.5, ncol=2)
R['price_to_income_vs_longrun_avg_latest'] = {NAME[c]: [int(pi.loc[c].dropna().index[-1]), round(float(pi.loc[c].dropna().iloc[-1]), 0)] for c in G7 if c in pi.index}
fig.tight_layout(); fig.savefig(P + 'fig_housing.png'); plt.close(fig)
json.dump(R, open('part10_results.json', 'w'), indent=1); print(json.dumps(R, indent=0))
