# Part 6a figures: the four claims rerun for ten Western countries, with Japan and Korea as comparators.
import json, numpy as np
from style import *
R = json.load(open('part6_data.json')); P = OUT + 'capitalism-6a-the-west/'
ORDER = ['USA', 'GBR', 'DEU', 'FRA', 'ITA', 'ESP', 'NLD', 'SWE', 'CAN', 'AUS', 'JPN', 'KOR']
NAME = {'USA': 'United States', 'GBR': 'United Kingdom', 'DEU': 'Germany', 'FRA': 'France', 'ITA': 'Italy', 'ESP': 'Spain', 'NLD': 'Netherlands', 'SWE': 'Sweden', 'CAN': 'Canada', 'AUS': 'Australia', 'JPN': 'Japan', 'KOR': 'South Korea'}
WEST = ORDER[:10]
ser = lambda d: (np.array(sorted(map(int, d))), np.array([d[str(y)] for y in sorted(map(int, d))]))
cagr = lambda a, b, n: 100 * ((b / a) ** (1 / n) - 1)
S = {}
def grid(nr=3, nc=4, h=7.2):
    fig, axs = plt.subplots(nr, nc, figsize=(11.5, h), sharex=True); return fig, axs.ravel()
# --- A1: median post-tax income per adult, index 2000=100; and growth before/after 2007
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={'width_ratios': [1.5, 1]})
for iso in ORDER:
    y, v = ser(R['median'][iso]); m = (y >= 1980) & (y <= 2024); base = R['median'][iso]['2000']
    axs[0].plot(y[m], 100 * v[m] / base, color=GR if iso not in ('USA', 'GBR', 'ITA', 'SWE', 'KOR') else None, lw=1 if iso not in ('USA', 'GBR', 'ITA', 'SWE', 'KOR') else 2, alpha=.6 if iso not in ('USA', 'GBR', 'ITA', 'SWE', 'KOR') else 1, label=NAME[iso] if iso in ('USA', 'GBR', 'ITA', 'SWE', 'KOR') else None)
axs[0].axhline(100, color='k', lw=.5); axs[0].set_ylabel('median post-tax income per adult (2000 = 100)'); axs[0].legend(fontsize=8); axs[0].set_title('Median incomes: the other seven in grey', fontsize=9.5)
gA, gB = [], []
for iso in ORDER:
    m = R['median'][iso]; gA.append(cagr(m['1980'], m['2007'], 27)); gB.append(cagr(m['2007'], m['2024'], 17))
yy = np.arange(len(ORDER))
axs[1].barh(yy + .2, gA, .4, color=C1, label='1980–2007'); axs[1].barh(yy - .2, gB, .4, color=C2, label='2007–2024')
axs[1].set_yticks(yy); axs[1].set_yticklabels([NAME[i] for i in ORDER], fontsize=8); axs[1].invert_yaxis(); axs[1].axvline(0, color='k', lw=.6)
axs[1].set_xlabel('annual real growth of the median (%)'); axs[1].legend(fontsize=8); axs[1].set_title('Before and after the financial crisis', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_median.png'); plt.close(fig)
S['median_growth'] = {i: {'80_07': round(a, 2), '07_24': round(b, 2)} for i, a, b in zip(ORDER, gA, gB)}
S['median_west_avg'] = {'80_07': round(np.mean(gA[:10]), 2), '07_24': round(np.mean(gB[:10]), 2)}
# --- A2: growth-incidence curves, post-tax, 1980-2024 and 2007-2024
fig, axs = grid()
for ax, iso in zip(axs, ORDER):
    for k, col, lab in (('adiinc992j_1980_2024', C1, '1980–2024'), ('adiinc992j_2007_2024', C2, '2007–2024')):
        g = R['gic'][iso][k]; p = np.array([np.nan if v is None else v for v in g['p']])
        ax.plot(np.arange(100)[1:99], p[1:99], color=col, lw=1.5, label=lab); ax.plot([99.5], [g['top1']], 'o', color=col, ms=4)
    ax.axhline(0, color='k', lw=.5); ax.set_title(NAME[iso], fontsize=9); ax.set_ylim(-1.5, 5.5 if iso == 'KOR' else 3.5)
axs[0].legend(fontsize=7, loc='upper left'); [axs[i].set_xlabel('percentile') for i in range(8, 12)]; [axs[i].set_ylabel('% a year') for i in (0, 4, 8)]
fig.suptitle('Post-tax income growth at each percentile (dot = top 1%). World Inequality Database, real income per adult', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_gic_west.png'); plt.close(fig)
S['gic'] = {i: {k: {'p10': R['gic'][i][k]['p'][10], 'p50': R['gic'][i][k]['p'][50], 'p90': R['gic'][i][k]['p'][90], 'top1': R['gic'][i][k]['top1'], 'avg': R['gic'][i][k]['avg']} for k in ('adiinc992j_1980_2024', 'adiinc992j_2007_2024', 'aptinc992j_1980_2024')} for i in ORDER}
# --- A3: top 1% income share and top 10% wealth share, 1980 vs 2023
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.2), sharey=True)
for ax, (k, t) in zip(axs, (('sptinc992j_p99p100', 'Top 1% share of pre-tax income'), ('shweal992j_p90p100', 'Top 10% share of wealth'))):
    for j, iso in enumerate(ORDER):
        d = R['shares'][iso][k]; a, b = 100 * d['1980'], 100 * d['2023']
        ax.plot([a, b], [j, j], color=GR, lw=1.5); ax.plot(a, j, 'o', color=C1, ms=5); ax.plot(b, j, 'o', color=RD if b > a else C3, ms=6)
        S.setdefault('shares', {}).setdefault(iso, {})[k] = (round(a, 1), round(b, 1))
    ax.set_title(t + ' (blue 1980, red/green 2023)', fontsize=9.5); ax.set_xlabel('%')
axs[0].set_yticks(range(12)); axs[0].set_yticklabels([NAME[i] for i in ORDER], fontsize=8); axs[0].invert_yaxis()
fig.tight_layout(); fig.savefig(P + 'fig_shares.png'); plt.close(fig)
# --- A4: average real wage vs output per hour, 1995 = 100
fig, axs = grid()
for ax, iso in zip(axs, ORDER):
    y, w = ser(R['avwage'][iso]); y2, p = ser(R['prod_hour'][iso])
    m = y >= 1995; m2 = y2 >= 1995
    ax.plot(y2[m2], 100 * p[m2] / R['prod_hour'][iso]['1995'], color='k', lw=1.5, label='output per hour')
    ax.plot(y[m], 100 * w[m] / R['avwage'][iso]['1995'], color=C2, lw=1.5, label='average real wage')
    ax.set_title(NAME[iso], fontsize=9); ax.axhline(100, color='k', lw=.4)
    gp, gw = cagr(R['prod_hour'][iso]['1995'], R['prod_hour'][iso]['2023'], 28), cagr(R['avwage'][iso]['1995'], R['avwage'][iso]['2023'], 28)
    S.setdefault('paywage', {})[iso] = {'prod': round(gp, 2), 'wage': round(gw, 2)}
axs[0].legend(fontsize=7); fig.suptitle('Average real wage and output per hour, 1995 = 100 (OECD wages; Penn World Table productivity)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_pay_productivity.png'); plt.close(fig)
# --- A5: private wealth / national income, and house price-to-income
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.2))
for iso in ORDER:
    y, v = ser(R['wealth_ratio'][iso]['wpweal999i']); m = y >= 1970
    hl = iso in ('USA', 'GBR', 'FRA', 'SWE', 'JPN')
    axs[0].plot(y[m], 100 * v[m], color=None if hl else GR, lw=2 if hl else 1, alpha=1 if hl else .6, label=NAME[iso] if hl else None)
    y, v = ser(R['house_pti'][iso]); m = y >= 1980
    hl2 = iso in ('GBR', 'CAN', 'NLD', 'AUS', 'DEU')
    axs[1].plot(y[m], v[m], color=None if hl2 else GR, lw=2 if hl2 else 1, alpha=1 if hl2 else .6, label=NAME[iso] if hl2 else None)
axs[0].set_ylabel('% of national income'); axs[0].set_title('Private wealth as a share of national income', fontsize=9.5); axs[0].legend(fontsize=8)
axs[1].set_ylabel('index, 2015 = 100'); axs[1].set_ylim(40, 190); axs[1].set_title('House prices relative to household income (Korea and Japan fall from 400 and 180)', fontsize=9.5); axs[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(P + 'fig_wealth_housing.png'); plt.close(fig)
S['wealth_ratio'] = {i: {y: R['wealth_ratio'][i]['wpweal999i'].get(str(y)) for y in (1980, 2000, 2023)} for i in ORDER}
S['house_pti'] = {i: {y: R['house_pti'][i].get(str(y)) for y in (1995, 2000, 2007, 2015, 2025)} for i in ORDER}
# --- A6: young and old: mean income of age groups relative to the whole population
# one common scale for every panel, so the same slope means the same change everywhere
fig, axs = plt.subplots(3, 4, figsize=(11.5, 7.6), sharex=True, sharey=True); axs = axs.ravel()
for ax, iso in zip(axs, ORDER):
    d = R['age_rel'].get(iso, {})
    for ag, col, lab in (('From 18 to 25 years', C1, '18–25'), ('From 26 to 40 years', C3, '26–40'), ('From 66 to 75 years', C2, '66–75')):
        for mk, ls_ in (('old', '--'), ('new', '-')):
            if f'{ag}|{mk}' in d:
                y, v = ser(d[f'{ag}|{mk}']); ax.plot(y, v, ls_, color=col, lw=1.4, label=lab if mk == 'new' else None)
    ax.axhline(1, color='k', lw=.6); ax.set_title(NAME[iso], fontsize=9)
axs[0].set_ylim(0.6, 1.28); axs[0].set_yticks([0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2])
for k in (0, 4, 8): axs[k].set_ylabel('× national average', fontsize=8.5)
axs[0].text(1971, 1.012, 'average', fontsize=7, color='k', va='bottom')
axs[0].legend(fontsize=7, loc='lower right'); fig.suptitle('Mean disposable income by age as a multiple of the national average (1 = average; same scale in every panel).\nOECD Income Distribution Database; dashed lines use the pre-2012 income definition, so the step where dashed meets solid is partly definitional', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_age.png'); plt.close(fig)
def last_first(iso, ag):
    d = R['age_rel'].get(iso, {}); o = d.get(f'{ag}|old'); n = d.get(f'{ag}|new')
    return (o and (min(o, key=int), o[min(o, key=int)]), n and (max(n, key=int), n[max(n, key=int)]))
S['age'] = {i: {ag: last_first(i, ag) for ag in ('From 18 to 25 years', 'From 26 to 40 years', 'From 66 to 75 years')} for i in ORDER}
# --- A7: resources
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.1))
for iso in ORDER + ['CHN', 'OWID_WRL']:
    y, v = ser(R['co2_cons_pc'][iso]); hl = iso in ('USA', 'GBR', 'DEU', 'CHN', 'OWID_WRL')
    nm = {'CHN': 'China', 'OWID_WRL': 'World'}.get(iso, NAME.get(iso))
    axs[0].plot(y, v, color={'CHN': RD, 'OWID_WRL': 'k'}.get(iso) if hl else GR, lw=2 if hl else 1, alpha=1 if hl else .5, label=nm if hl else None, ls='--' if iso == 'OWID_WRL' else '-')
axs[0].set_ylabel('tonnes CO₂ per person'); axs[0].set_title('Consumption-based CO₂ (includes emissions in imports)', fontsize=9.5); axs[0].legend(fontsize=8)
for e, col, lab in (('Europe and Northern America (UN SDG)', C1, 'Europe and North America'), ('Australia and New Zealand (UN SDG)', PU, 'Australia and New Zealand'), ('Eastern and South-Eastern Asia (UN SDG)', RD, 'East and South-East Asia'), ('World', 'k', 'World'), ('Sub-Saharan Africa (UN SDG)', GO, 'Sub-Saharan Africa')):
    y, v = ser(R['matfoot'][e]); axs[1].plot(y, v, color=col, lw=1.8, label=lab)
axs[1].set_ylabel('tonnes per person'); axs[1].set_title('Material footprint per person (UN SDG 12.2.1)', fontsize=9.5); axs[1].legend(fontsize=8, loc='upper left', bbox_to_anchor=(0, 0.93), ncol=1); axs[1].set_ylim(0, 48)
fig.tight_layout(); fig.savefig(P + 'fig_resources.png'); plt.close(fig)
S['co2'] = {i: {y: R['co2_cons_pc'][i].get(str(y)) for y in (1990, 2007, 2022)} for i in ORDER + ['CHN', 'OWID_WRL']}
S['matfoot'] = {e: {y: R['matfoot'][e].get(str(y)) for y in (2000, 2010, 2022)} for e in R['matfoot']}
S['life'] = {i: {y: R['life_exp'][i].get(str(y)) for y in (1980, 2000, 2010, 2019, 2023)} for i in ORDER}
json.dump(S, open('part6a_results.json', 'w'), indent=1, default=str)
