# The Productivity Puzzle, Part 6: the long view. Figures and numbers for economics/productivity-6-the-long-view/.
# Inputs: Bank of England "A millennium of macroeconomic data for the UK" v3.1 (sheets A21 and A56, extracted to
# data/boe_a21.csv and data/boe_a56.csv by the code at the bottom of this file if missing); ONS IHXW and LZVB (to extend
# past 2016); Maddison Project Database 2023 (Bolt and van Zanden 2024).
import csv, json, os, numpy as np, pandas as pd
from style import *
P = '../../economics/productivity-6-the-long-view/'; os.makedirs(P, exist_ok=True)

def extract():
    import openpyxl
    wb = openpyxl.load_workbook('data/boe_millennium.xlsx', read_only=True, data_only=True)
    def num(v):
        try: return float(v)
        except (TypeError, ValueError): return None
    for sh, f, lo, ncol in [('A21. GDP per capita 1086+', 'data/boe_a21.csv', 1000, 34), ('A56. Productivity', 'data/boe_a56.csv', 1700, 22)]:
        rows = list(wb[sh].iter_rows(values_only=True)); out = []
        for r in rows[5:]:
            y = num(r[0])
            if y and lo < y < 2100: out.append([int(y)] + [num(r[j]) for j in range(1, ncol)])
        w = csv.writer(open(f, 'w')); w.writerow(['year'] + [f'c{j}' for j in range(1, ncol)]); w.writerows(out)
if not os.path.exists('data/boe_a56.csv'): extract()

a21 = pd.read_csv('data/boe_a21.csv').set_index('year')
a56 = pd.read_csv('data/boe_a56.csv').set_index('year')
gpc = a21['c8'].dropna()                         # England real GDP per head, 2013 £ (Broadberry et al. to 1700, then BoE splice)
def ons(fn):
    rows = list(csv.reader(open(fn)))
    return pd.Series({int(r[0]): float(r[1]) for r in rows if len(r) == 2 and r[0].isdigit() and r[1]})
ih = ons('data/ons_ihxw.csv'); lz = ons('data/ons_lzvb.csv')
for y in range(2017, 2026): gpc[y] = gpc[2016] * ih[y] / ih[2016]          # extend with UK GDP per head growth
lp = a56['c14'].dropna().copy()                  # labour productivity per hour, 2013=100 (GB to 1855)
cagr = lambda s, a, b: 100 * ((s[b] / s[a]) ** (1 / (b - a)) - 1)
ERAS = [(1270, 1700, 'Before industrialisation'), (1700, 1760, 'Early 18th century'), (1760, 1830, 'Industrial Revolution: textiles, early steam'),
        (1830, 1870, 'Railways and high-pressure steam'), (1870, 1913, 'Second industrial revolution abroad'), (1913, 1950, 'Wars and depression'),
        (1950, 1973, 'Golden Age'), (1973, 1995, 'Oil shocks and restructuring'), (1995, 2007, 'ICT boom'), (2007, 2025, 'After the financial crisis')]
R = {'gdppc_2013gbp': {str(y): round(float(gpc[y])) for y in (1270, 1500, 1700, 1760, 1830, 1870, 1913, 1950, 1973, 2007, 2025)}, 'eras': []}
for a, b, lab in ERAS:
    e = {'from': a, 'to': b, 'label': lab, 'gdppc_growth': round(cagr(gpc, a, b), 2)}
    if a >= 1760:
        bb = min(b, 2016)
        e['lp_hour_growth'] = round(cagr(lp, a, bb), 2); t = a56['c8'].loc[a + 1:bb].mean()
        e['tfp_growth_boe'] = round(float(t), 2); e['tfp_to'] = bb
        e['capital_deepening_resid'] = round(cagr(lp, a, bb) - float(t), 2)
    R['eras'].append(e)
R['gdppc_multiple_1270_1700'] = round(float(gpc[1700] / gpc[1270]), 2)
R['gdppc_multiple_1760_2025'] = round(float(gpc[2025] / gpc[1760]), 1)
R['lp_multiple_1760_2016'] = round(float(lp[2016] / lp[1760]), 1)
R['lzvb_2007_2025'] = round(cagr(lz, 2007, 2025), 2)

# Maddison: GDP per head relative to UK
m = pd.read_excel('data/mpd2023_web.xlsx', sheet_name='Full data')
C = {'GBR': 'United Kingdom', 'USA': 'United States', 'DEU': 'Germany', 'FRA': 'France', 'JPN': 'Japan'}
mp = m[m.countrycode.isin(C)].pivot(index='year', columns='countrycode', values='gdppc').loc[1820:2022]
rel = mp.div(mp['GBR'], axis=0) * 100
def overtake(c):
    yrs = rel.index[(rel[c] > 100)]
    for y in yrs:
        if (rel[c].loc[y:y + 9].dropna() > 100).all(): return int(y)
R['maddison_overtake_year'] = {c: overtake(c) for c in ['USA', 'DEU', 'FRA', 'JPN']}
R['maddison_rel_uk'] = {c: {str(y): round(float(rel[c][y]), 1) for y in (1870, 1913, 1950, 1973, 2007, 2022) if not np.isnan(rel[c][y])} for c in ['USA', 'DEU', 'FRA', 'JPN']}

# Figure 1: GDP per head since 1270, log scale, technology bands
fig, ax = plt.subplots(figsize=(11.5, 5))
ax.semilogy(gpc.index, gpc.values, color='k', lw=1.3)
for a, b, lab, c, yy in [(1760, 1830, 'early steam,\ntextiles', '#f2d4b6', 45000), (1830, 1913, 'railways,\nhigh-pressure steam', '#f6e3c8', 45000),
                         (1913, 1973, 'electricity,\nengines', '#d9e6f2', 45000), (1995, 2007, 'ICT', '#d6ecd2', 11000)]:
    ax.axvspan(a, b, color=c, alpha=.8, lw=0); ax.text((a + b) / 2, yy, lab, ha='center', va='top', fontsize=7.5, color='#444')
ax.set_ylim(500, 60000); ax.set_xlim(1270, 2030)
from matplotlib.ticker import FixedLocator, FuncFormatter
ax.yaxis.set_major_locator(FixedLocator([500, 1000, 2000, 5000, 10000, 20000, 50000])); ax.yaxis.set_minor_locator(FixedLocator([])); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f'£{v:,.0f}'))
ax.set_ylabel('real GDP per head, £ at 2013 prices (log scale)')
ax.set_title('England, then UK: real GDP per head, 1270–2025', fontsize=10)
for y in (1348, 1700, 1870, 1950, 2007):
    ax.annotate(f'{y}: £{gpc[y]:,.0f}', (y, gpc[y]), xytext=(0, -22), textcoords='offset points', fontsize=7.5, ha='center', arrowprops=dict(arrowstyle='-', color=GR, lw=.6))
fig.tight_layout(); fig.savefig(P + 'fig_millennium.png'); plt.close(fig)

# Figure 2: growth by era
lab = [f"{e['from']}–{e['to']}" for e in R['eras']]
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={'width_ratios': [1, 1.15]})
axs[0].bar(range(len(lab)), [e['gdppc_growth'] for e in R['eras']], color=C1)
axs[0].set_xticks(range(len(lab))); axs[0].set_xticklabels(lab, rotation=45, ha='right', fontsize=8)
axs[0].set_ylabel('% a year'); axs[0].set_title('Growth of real GDP per head', fontsize=9.5); axs[0].axhline(0, color='k', lw=.6)
E = [e for e in R['eras'] if 'tfp_growth_boe' in e]; x = np.arange(len(E))
tf = [e['tfp_growth_boe'] for e in E]; kd = [e['capital_deepening_resid'] for e in E]
axs[1].bar(x, tf, color=C1, label='TFP')
axs[1].bar(x, kd, bottom=[max(t, 0) if k >= 0 else min(t, 0) for t, k in zip(tf, kd)], color=GR, label='capital deepening and other')
axs[1].plot(x, [e['lp_hour_growth'] for e in E], 'kD', ms=5, label='output per hour')
axs[1].set_xticks(x); axs[1].set_xticklabels([f"{e['from']}–{e['tfp_to'] if e['to'] > 2016 else e['to']}" for e in E], rotation=45, ha='right', fontsize=8)
axs[1].axhline(0, color='k', lw=.6); axs[1].legend(fontsize=8); axs[1].set_title('Output per hour and its sources', fontsize=9.5); axs[1].set_ylabel('% a year')
fig.tight_layout(); fig.savefig(P + 'fig_eras.png'); plt.close(fig)

# Figure 3: Maddison relative to UK
fig, ax = plt.subplots(figsize=(11, 4.3))
col = {'USA': C1, 'DEU': RD, 'FRA': '#6a8f3f', 'JPN': '#8a5aa8'}
for c in col:
    s = rel[c].dropna(); s = s[s.index >= (1885 if c == 'JPN' else 1820)]; ax.plot(s.index, s.values, color=col[c], lw=1.6, label=C[c])
ax.axhline(100, color='k', lw=1, ls='--'); ax.text(1822, 103, 'United Kingdom = 100', fontsize=8)
ax.set_ylabel('GDP per head, UK = 100'); ax.legend(fontsize=8, ncol=4); ax.set_xlim(1820, 2023)
ax.set_title('GDP per head relative to the UK, 1820–2022', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_relative.png'); plt.close(fig)
json.dump(R, open('part6_results.json', 'w'), indent=1); print(json.dumps(R, indent=0))
