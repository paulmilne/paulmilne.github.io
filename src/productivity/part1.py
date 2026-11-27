# The Productivity Puzzle, Part 1: sizing the UK's productivity gap and decomposing it by growth accounting.
# Inputs (see get_data.sh): data/ons_lzvb.csv (ONS LZVB), data/pwt110.xlsx (Penn World Table 11.0).
# Outputs: figures in economics/productivity-1-the-gap/ and every number quoted in the post in part1_results.json.
import csv, json, os, numpy as np, pandas as pd
from style import *
P = '../../economics/productivity-1-the-gap/'; os.makedirs(P, exist_ok=True)
R = {}
cagr = lambda a, b, n: 100 * ((b / a) ** (1 / n) - 1)
G7 = ['GBR', 'USA', 'DEU', 'FRA', 'ITA', 'JPN', 'CAN']
NAME = {'GBR': 'United Kingdom', 'USA': 'United States', 'DEU': 'Germany', 'FRA': 'France', 'ITA': 'Italy', 'JPN': 'Japan', 'CAN': 'Canada'}
COL = {'GBR': RD, 'USA': C1, 'DEU': 'k', 'FRA': C3, 'ITA': GO, 'JPN': PU, 'CAN': GR}

# ---------- 1. ONS LZVB: UK output per hour, annual, and the pre-2008 trend ----------
rows = list(csv.reader(open('data/ons_lzvb.csv')))
meta = {r[0]: r[1] for r in rows[:8] if len(r) > 1}
R['lzvb_meta'] = {'title': meta['Title'], 'release': meta['Release date']}
ann = {int(r[0]): float(r[1]) for r in rows if len(r) == 2 and r[0].isdigit() and r[1]}
qtr = {r[0]: float(r[1]) for r in rows if len(r) == 2 and ' Q' in r[0] and r[1]}
yrs = np.array(sorted(ann)); lz = np.array([ann[y] for y in yrs])
R['lzvb'] = ann; R['lzvb_last_quarter'] = list(qtr.items())[-1]
g_pre = cagr(ann[1997], ann[2007], 10); g_post = cagr(ann[2007], ann[2019], 12); g_since19 = cagr(ann[2019], ann[2025], 6); g_0725 = cagr(ann[2007], ann[2025], 18)
trend = ann[2007] * (1 + g_pre / 100) ** (yrs - 2007)
R['lzvb_growth'] = {'1997_2007': round(g_pre, 2), '2007_2019': round(g_post, 2), '2019_2025': round(g_since19, 2), '2007_2025': round(g_0725, 2)}
R['lzvb_gap_2025'] = {'trend': round(float(trend[yrs == 2025][0]), 1), 'actual': ann[2025],
                      'actual_pct_of_trend': round(100 * ann[2025] / float(trend[yrs == 2025][0]), 1),
                      'trend_pct_above_actual': round(100 * (float(trend[yrs == 2025][0]) / ann[2025] - 1), 1)}
fig, ax = plt.subplots(figsize=(9, 4.4))
m = yrs >= 2007
ax.fill_between(yrs[m], lz[m], trend[m], color=RD, alpha=.12, lw=0)
ax.plot(yrs, lz, color='k', lw=2, label='output per hour worked (ONS LZVB)')
ax.plot(yrs[m], trend[m], color=RD, lw=1.5, ls='--', label=f'1997–2007 trend ({g_pre:.1f}% a year) continued')
ax.annotate(f"2025: {R['lzvb_gap_2025']['actual_pct_of_trend']:.0f}% of the\npre-2008 trend", xy=(2025, ann[2025]), xytext=(2016.5, 117), fontsize=9, arrowprops=dict(arrowstyle='->', lw=.8))
ax.set_ylabel('index, 2024 = 100'); ax.set_xlim(1996, 2026); ax.legend(loc='upper left', fontsize=9)
ax.set_title('UK output per hour worked, whole economy', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_trend.png'); plt.close(fig)

# ---------- 2. Penn World Table 11.0 ----------
pwt = pd.read_excel('data/pwt110.xlsx', sheet_name='Data')
d = pwt[pwt.countrycode.isin(G7)][['countrycode', 'year', 'rgdpna', 'rgdpo', 'rnna', 'rkna', 'emp', 'avh', 'hc', 'labsh', 'rtfpna']].copy()
d['H'] = d.emp * d.avh                    # total hours worked (millions of hours)
d['y'] = d.rgdpna / d.H                   # real output per hour, national prices (for growth over time)
d['ylev'] = d.rgdpo / d.H                 # output per hour at 2021 PPPs (for comparing levels across countries)
d['k'] = d.rkna / d.H                     # capital services per hour (rkna, index): PWT's measure of capital input for productivity analysis
d = d.set_index(['countrycode', 'year']).sort_index()
R['pwt_last_year'] = int(d.index.get_level_values(1).max())

# 2a. levels in 2023 (US = 100) and growth before/after 2007
lev = {c: float(d.loc[(c, 2023), 'ylev']) for c in G7}
R['level_2023_usd_ppp_per_hour'] = {c: round(v, 1) for c, v in lev.items()}
R['level_2023_rel_us'] = {c: round(100 * v / lev['USA'], 1) for c, v in lev.items()}
R['pwt_growth'] = {c: {f'{a}_{b}': round(cagr(d.loc[(c, a), 'y'], d.loc[(c, b), 'y'], b - a), 2) for a, b in ((1970, 1997), (1997, 2007), (2007, 2019), (2019, 2023), (2007, 2023))} for c in G7}

# 2b. UK level relative to peers over time: 2023 PPP level carried back with national-price growth (constant-PPP series)
rel = {}
for c in ('USA', 'DEU', 'FRA'):
    s = {}
    for yr in range(1970, 2024):
        uk = lev['GBR'] * d.loc[('GBR', yr), 'y'] / d.loc[('GBR', 2023), 'y']
        pe = lev[c] * d.loc[(c, yr), 'y'] / d.loc[(c, 2023), 'y']
        s[yr] = 100 * uk / pe
    rel[c] = s
R['uk_rel_level'] = {c: {y: round(rel[c][y], 1) for y in (1970, 1980, 1990, 1991, 1995, 2000, 2004, 2007, 2019, 2023)} for c in rel}

fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={'width_ratios': [1.25, 1]})
for c, col in (('USA', C1), ('DEU', 'k'), ('FRA', C3)):
    yy = np.array(sorted(rel[c]))
    if c == 'DEU': yy = yy[yy >= 1991]   # PWT's Germany series before 1991 is spliced from West Germany: start at unification
    axs[0].plot(yy, [rel[c][y] for y in yy], color=col, lw=1.8, label=f'UK as % of {NAME[c]}' + (' (from 1991)' if c == 'DEU' else ''))
axs[0].axhline(100, color=GR, lw=.6); axs[0].axvline(2007, color=GR, lw=.6, ls=':')
axs[0].set_ylabel('UK output per hour as % of peer'); axs[0].legend(fontsize=8.5, loc='lower right'); axs[0].set_title('UK output per hour relative to peers, 1970–2023', fontsize=9.5)
order = sorted(G7, key=lambda c: lev[c])
axs[1].barh(range(7), [100 * lev[c] / lev['USA'] for c in order], color=[RD if c == 'GBR' else C1 for c in order])
axs[1].set_yticks(range(7)); axs[1].set_yticklabels([NAME[c] for c in order], fontsize=8.5)
for i, c in enumerate(order): axs[1].text(100 * lev[c] / lev['USA'] + 1, i, f"${lev[c]:.0f}", va='center', fontsize=8)
axs[1].set_xlim(0, 118); axs[1].set_xlabel('United States = 100 (label: 2021 PPP dollars per hour)'); axs[1].set_title('Output per hour worked in 2023', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_levels.png'); plt.close(fig)

# 2c. growth of output per hour before and after 2007
per = [('1997_2007', '1997–2007'), ('2007_2019', '2007–2019'), ('2019_2023', '2019–2023')]
fig, ax = plt.subplots(figsize=(9, 4.2)); w = .26
for j, (k, lab) in enumerate(per):
    ax.bar(np.arange(7) + (j - 1) * w, [R['pwt_growth'][c][k] for c in G7], w, color=(C1, C2, GR)[j], label=lab)
ax.set_xticks(range(7)); ax.set_xticklabels([NAME[c] for c in G7], fontsize=8.5); ax.axhline(0, color='k', lw=.6)
ax.set_ylabel('% a year'); ax.legend(fontsize=8.5); ax.set_title('Growth of real output per hour worked, G7', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_g7_growth.png'); plt.close(fig)


# 2d. how much the answer depends on hours: ONS LZVB (component approach) against PWT per hour and per worker, 2007 = 100
d['yw'] = d.rgdpna / d.emp
R['pwt_growth_worker'] = {c: {f'{a}_{b}': round(cagr(d.loc[(c, a), 'yw'], d.loc[(c, b), 'yw'], b - a), 2) for a, b in ((1997, 2007), (2007, 2019), (2007, 2023))} for c in G7}
R['pwt_uk_components'] = {f'{a}_{b}': {v: round(cagr(d.loc[('GBR', a), v], d.loc[('GBR', b), v], b - a), 2) for v in ('rgdpna', 'emp', 'avh', 'H')} for a, b in ((1997, 2007), (2007, 2019))}
fig, ax = plt.subplots(figsize=(9, 4.2))
yy = np.arange(1997, 2024)
ax.plot(yrs, 100 * lz / ann[2007], color='k', lw=2, label='ONS output per hour (LZVB, component approach for hours)')
ax.plot(yy, [100 * d.loc[('GBR', y), 'y'] / d.loc[('GBR', 2007), 'y'] for y in yy], color=RD, lw=1.6, label='Penn World Table GDP per hour')
ax.plot(yy, [100 * d.loc[('GBR', y), 'yw'] / d.loc[('GBR', 2007), 'yw'] for y in yy], color=C1, lw=1.6, ls='--', label='Penn World Table GDP per worker')
ax.axhline(100, color=GR, lw=.6); ax.set_ylabel('2007 = 100'); ax.legend(fontsize=8.5, loc='upper left')
ax.set_title('UK productivity on three measures', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_measures.png'); plt.close(fig)

# ---------- 3. Growth accounting per hour worked ----------
# ln y = ln A + a ln k + (1-a) ln hc, with a = 1 - labour share; Tornqvist weights (average of adjacent years).
def account(c, a, b):
    s = d.loc[c]; out = {'y': 0, 'k': 0, 'hc': 0, 'tfp': 0}
    for t in range(a + 1, b + 1):
        al = 1 - .5 * (s.loc[t, 'labsh'] + s.loc[t - 1, 'labsh'])
        dy = np.log(s.loc[t, 'y'] / s.loc[t - 1, 'y']); dk = np.log(s.loc[t, 'k'] / s.loc[t - 1, 'k']); dh = np.log(s.loc[t, 'hc'] / s.loc[t - 1, 'hc'])
        out['y'] += dy; out['k'] += al * dk; out['hc'] += (1 - al) * dh; out['tfp'] += dy - al * dk - (1 - al) * dh
    return {k: round(100 * v / (b - a), 2) for k, v in out.items()}
R['accounting'] = {c: {k: account(c, *map(int, k.split('_'))) for k, _ in per} for c in G7}
# check: with capital services, the residual should reproduce PWT's own TFP index (rtfpna)
R['check_rtfpna'] = {c: {f'{a}_{b}': round(100 * np.log(d.loc[(c, b), 'rtfpna'] / d.loc[(c, a), 'rtfpna']) / (b - a), 2) for a, b in ((1997, 2007), (2007, 2019))} for c in G7}
R['labsh'] = {c: {y: round(float(d.loc[(c, y), 'labsh']), 3) for y in (1997, 2007, 2019, 2023)} for c in G7}
fig, axs = plt.subplots(1, 3, figsize=(11.5, 4.3), sharey=True)
for ax, (k, lab) in zip(axs, per):
    A = R['accounting']; x = np.arange(7)
    kk = np.array([A[c][k]['k'] for c in G7]); hh = np.array([A[c][k]['hc'] for c in G7]); tt = np.array([A[c][k]['tfp'] for c in G7])
    for vals, col, nm in ((kk, C1, 'capital deepening'), (hh, C3, 'labour quality'), (tt, C2, 'TFP (residual)')):
        pos = np.where(vals > 0, vals, 0); neg = np.where(vals < 0, vals, 0)
        if nm == 'capital deepening': bp, bn = np.zeros(7), np.zeros(7)
        ax.bar(x, pos, .6, bottom=bp, color=col, label=nm); ax.bar(x, neg, .6, bottom=bn, color=col); bp += pos; bn += neg
    ax.plot(x, [A[c][k]['y'] for c in G7], 'D', color='k', ms=5, label='output per hour')
    ax.set_xticks(x); ax.set_xticklabels(G7, fontsize=8); ax.axhline(0, color='k', lw=.6); ax.set_title(lab, fontsize=9.5)
axs[0].set_ylabel('% a year'); axs[1].legend(fontsize=7.5, loc='upper right')
fig.suptitle('Where growth in output per hour came from (Penn World Table 11.0, own calculation)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_accounting.png'); plt.close(fig)

json.dump(R, open('part1_results.json', 'w'), indent=1, default=float)
print(json.dumps({k: R[k] for k in ('lzvb_meta', 'lzvb_growth', 'lzvb_gap_2025', 'level_2023_rel_us', 'level_2023_usd_ppp_per_hour', 'uk_rel_level', 'pwt_growth', 'accounting', 'labsh', 'lzvb_last_quarter')}, indent=0, default=float))
