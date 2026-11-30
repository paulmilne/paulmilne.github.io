# The Productivity Puzzle, Part 8: welfare, inactivity and growth. Figures and numbers for economics/productivity-8-welfare/.
# Inputs: ONS Labour Market Statistics dataset (LMS, lms.csv, released 17 November 2026); ONS ABMI (real GDP);
# OBR Economic and fiscal outlook October 2026, charts and tables, chapter 5, Chart 5.A (welfare spending by group, % of GDP).
import csv, json, os, zipfile, numpy as np, pandas as pd, openpyxl
from style import *
P = '../../economics/productivity-8-welfare/'; os.makedirs(P, exist_ok=True)

rows = list(csv.reader(open('data/ons_lms.csv', encoding='utf-8', errors='replace')))
idx = {x: i for i, x in enumerate(rows[1])}; lab = [r[0] for r in rows]
def get(cdid, period):
    v = rows[lab.index(period)][idx[cdid]]
    return float(v) if v not in ('', None) else np.nan
def annual(cdid, y0, y1): return pd.Series({y: get(cdid, str(y)) for y in range(y0, y1 + 1)})

# Inactivity by reason, 16-64 (thousands): annual 1993-2025, plus latest quarter
REASONS = [('LF69', 'long-term sick'), ('LF63', 'students'), ('LF65', 'looking after family or home'), ('LF6B', 'retired'), ('LF67', 'temporarily sick'), ('LF6D', 'other')]
inact = pd.DataFrame({n: annual(c, 1993, 2025) for c, n in REASONS})
latest_q = '2026 Q3'; pre_q = '2019 Q4'
R = {'latest_quarter': latest_q, 'pre_pandemic_quarter': pre_q}
for k, n in [('LF2S', 'inactivity_rate_16_64'), ('LF2M', 'inactive_16_64_k'), ('LF69', 'long_term_sick_k'), ('LF65', 'family_home_k'), ('LF63', 'students_k'),
             ('LF6B', 'retired_k'), ('MGSF', 'active_16plus_k'), ('LF2K', 'active_16_64_k'), ('MGRZ', 'employed_16plus_k'), ('LF2O', 'pop_16_64_k'), ('LF24', 'employment_rate_16_64')]:
    R[n] = {pre_q: get(k, pre_q), latest_q: get(k, latest_q)}
q_lf2s = {r[0]: float(r[idx['LF2S']]) for r in rows if ' Q' in r[0] and r[idx['LF2S']] not in ('',)}
pk = max((v, k) for k, v in q_lf2s.items() if k >= '2020'); R['inactivity_rate_peak_since_2020'] = {'quarter': pk[1], 'rate': pk[0]}
q_lf69 = {r[0]: float(r[idx['LF69']]) for r in rows if ' Q' in r[0] and r[idx['LF69']] not in ('',)}
pk = max((v, k) for k, v in q_lf69.items()); R['long_term_sick_peak'] = {'quarter': pk[1], 'k': pk[0]}
R['long_term_sick_1993_k'] = float(inact['long-term sick'][1993])
extra_lts = get('LF69', latest_q) - get('LF69', pre_q)
R['extra_long_term_sick_k'] = extra_lts

# Illustrative cost of the extra long-term sick: share who would otherwise work x relative productivity
emp = get('MGRZ', latest_q)
R['cost_scenarios_pct_gdp'] = {f'work{w}_rel{r}': round(100 * extra_lts * w * r / emp, 2) for w in (0.25, 0.5) for r in (0.5, 0.7)}

# Accounting split of GDP growth: Y = (Y/H)(H/E)(E/A)(A/P16)P16
ab = list(csv.reader(open('data/ons_abmi.csv')))
Y = pd.Series({int(r[0]): float(r[1]) for r in ab if len(r) == 2 and r[0].isdigit()})
H = annual('YBUS', 1992, 2025); E = annual('MGRZ', 1992, 2025); A = annual('MGSF', 1992, 2025); P16 = annual('MGSL', 1992, 2025)
comp = {'output per hour': np.log(Y / H), 'hours per worker': np.log(H / E), 'employment / active (1 - unemployment)': np.log(E / A),
        'participation (active / 16+)': np.log(A / P16), 'population 16+': np.log(P16)}
acc = {}
for a, b in [(1997, 2007), (2007, 2019), (2019, 2025)]:
    acc[f'{a}-{b}'] = {k: round(100 * (v[b] - v[a]) / (b - a), 2) for k, v in comp.items()}
    acc[f'{a}-{b}']['GDP'] = round(100 * np.log(Y[b] / Y[a]) / (b - a), 2)
R['accounting_pct_per_year'] = acc

# OBR welfare spending by group, % of GDP
zipfile.ZipFile('data/obr_efo_oct2026_charts.zip').extract('efo-october-2026-charts-and-tables-chapter-5.xlsx', 'data/obr_efo_oct2026')
ws = openpyxl.load_workbook('data/obr_efo_oct2026/efo-october-2026-charts-and-tables-chapter-5.xlsx', read_only=True, data_only=True)['C5.A']
raw = [r for r in ws.iter_rows(min_row=25, max_row=29, values_only=True)]
yrs = [x for x in raw[0] if isinstance(x, str) and '-' in x]
start = [i for i, x in enumerate(raw[0]) if x == yrs[0]][0]
W = pd.DataFrame({r[start - 1]: list(r[start:start + len(yrs)]) for r in raw[1:]}, index=yrs).astype(float)
W.index = [int(s[:4]) + 1 for s in W.index]                     # fiscal year ending
R['welfare_pct_gdp'] = {f'{y-1}-{str(y)[2:]}': {c: round(float(W.loc[y, c]), 2) for c in W.columns} for y in (1997, 2008, 2011, 2020, 2026, 2032) if y in W.index}
R['health_related_peak_history'] = round(float(W['Health-related'].loc[:2026].max()), 2)

# Figure 1: welfare by group
fig, ax = plt.subplots(figsize=(11, 4.4))
cols = {'Pensioner': GR, 'Health-related': RD, 'Other': C1}
ax.stackplot(W.index, *[W[c] for c in cols], labels=list(cols), colors=list(cols.values()), alpha=.8)
ax.axvline(2026.5, color='k', lw=.8, ls='--'); ax.text(2026.8, 13.3, 'OBR forecast', fontsize=8)
ax.set_ylabel('% of GDP'); ax.set_xlabel('fiscal year ending'); ax.legend(loc='upper left', fontsize=8); ax.set_xlim(W.index[0], W.index[-1])
ax.set_title('UK welfare spending by group, % of GDP (OBR, October 2026)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_welfare.png'); plt.close(fig)

# Figure 2: inactivity by reason and economically active
inact.loc[2026] = [get(c, latest_q) for c, _ in REASONS]
fig, axs = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={'width_ratios': [1.25, 1]})
colr = [RD, C1, '#8a5aa8', GR, '#e3a33b', '#6a8f3f']
for (c, n), cl in zip(REASONS, colr):
    axs[0].plot(inact.index, inact[n] / 1000, color=cl, lw=2 if n == 'long-term sick' else 1.4, label=n)
axs[0].set_ylabel('millions, aged 16–64'); axs[0].legend(fontsize=7.5); axs[0].set_title('Economically inactive by main reason (2026 = Jul–Sep)', fontsize=9.5)
act = annual('MGSF', 1992, 2025); act[2026] = get('MGSF', latest_q)
r = annual('LF2S', 1992, 2025); r[2026] = get('LF2S', latest_q)
axs[1].plot(act.index, act / 1000, color='k', lw=2); axs[1].set_ylabel('economically active, millions (aged 16+)', fontsize=8.5)
ax2 = axs[1].twinx(); ax2.plot(r.index, r, color=RD, lw=1.4, ls='--'); ax2.set_ylabel('inactivity rate, % of 16–64 (dashed)', color=RD, fontsize=8.5)
axs[1].set_title('Labour force size and inactivity rate', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_inactivity.png'); plt.close(fig)

# Figure 3: accounting split
keys = list(comp)
fig, ax = plt.subplots(figsize=(10.5, 4.3)); per = list(acc); x = np.arange(len(per)); w = 0.15
cl = [C1, '#8a5aa8', '#6a8f3f', RD, GR]
for j, k in enumerate(keys): ax.bar(x + (j - 2) * w, [acc[p][k] for p in per], w, color=cl[j], label=k)
ax.plot(x, [acc[p]['GDP'] for p in per], 'kD', ms=7, label='real GDP growth')
ax.axhline(0, color='k', lw=.6); ax.set_xticks(x); ax.set_xticklabels(per); ax.set_ylabel('% a year (log points)')
ax.legend(fontsize=7.5, ncol=2); ax.set_title('Where UK GDP growth came from: productivity, hours, jobs, participation and population', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_accounting.png'); plt.close(fig)
json.dump(R, open('part8_results.json', 'w'), indent=1); print(json.dumps(R, indent=0))
