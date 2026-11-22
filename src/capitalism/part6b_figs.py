# Part 6b figures: perception against reality, and the wealth-to-income model.
import json, numpy as np, pandas as pd
from scipy import stats
from style import *
P = OUT + 'capitalism-6b-perception/'
NAME = {'USA': 'United States', 'GBR': 'United Kingdom', 'DEU': 'Germany', 'FRA': 'France', 'ITA': 'Italy', 'ESP': 'Spain', 'NLD': 'Netherlands', 'SWE': 'Sweden', 'CAN': 'Canada', 'AUS': 'Australia', 'JPN': 'Japan', 'KOR': 'South Korea'}
ORDER = list(NAME); WEST = ORDER[:10]
S = {}
p = pd.read_csv('part6_pew_pip.csv')
p['grp'] = np.where(p.iso3.isin(WEST), 'west', np.where(p.iso3.isin(['JPN', 'KOR', 'ISR', 'SGP']), 'richother', 'other'))
# --- B1: pessimism vs growth
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.6), sharey=True)
for ax, x, lab in ((axs[0], 'g_med_04_23', 'annual growth of the median, 2004–2023 (household surveys, %)'), (axs[1], 'g_gdp_04_23', 'annual growth of GDP per head, 2004–2023 (%)')):
    q = p.dropna(subset=[x])
    for grp, col, nm in (('other', GR, 'other countries'), ('richother', PU, 'other rich: Japan, Korea, Israel, Singapore'), ('west', C1, 'the ten Western countries')):
        r = q[q.grp == grp]; ax.scatter(r[x], r.worse, s=34, color=col, label=nm, zorder=3, edgecolor='white', lw=.5)
    for _, r in q.iterrows():
        if r.iso3 in ('FRA', 'ITA', 'GBR', 'USA', 'SWE', 'DEU', 'IND', 'IDN', 'POL', 'KOR', 'JPN', 'GRC', 'KEN', 'ZAF', 'TUR', 'BGD', 'CAN', 'AUS', 'NLD', 'ESP'):
            ax.annotate(r.country.replace('United States', 'US').replace('United Kingdom', 'UK').replace('South Korea', 'Korea'), (r[x], r.worse), fontsize=6.5, xytext=(3, 2), textcoords='offset points')
    b = np.polyfit(q[x], q.worse, 1); xx = np.linspace(q[x].min(), q[x].max(), 10); ax.plot(xx, np.polyval(b, xx), color='k', lw=.8, ls='--')
    rho = stats.spearmanr(q.worse, q[x]); S[x] = {'n': len(q), 'rho': round(rho.statistic, 2), 'p': round(rho.pvalue, 4), 'slope': round(b[0], 1)}
    ax.set_xlabel(lab, fontsize=8.5); ax.set_title(f'rank correlation {rho.statistic:.2f} (n = {len(q)})', fontsize=9.5)
axs[0].set_ylabel('% saying children will be worse off than their parents'); axs[0].legend(fontsize=7.5, loc='lower left')
fig.suptitle('Where growth was slow, people expect their children to be worse off (Pew, spring 2024; World Bank)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_pessimism_growth.png'); plt.close(fig)
import statsmodels.formula.api as smf
q = p.dropna(subset=['g_med_04_23']).copy(); q['lg'] = np.log(q.gdppc23)
m = smf.ols('worse ~ g_med_04_23 + lg', q).fit(); S['ols_med'] = {k: round(v, 2) for k, v in m.params.items()} | {'p_g': round(m.pvalues['g_med_04_23'], 4), 'p_lg': round(m.pvalues['lg'], 4), 'r2': round(m.rsquared, 2)}
m2 = smf.ols('worse ~ g_gdp_04_23 + np.log(gdppc23)', p).fit(); S['ols_gdp'] = {k: round(v, 2) for k, v in m2.params.items()} | {'p_g': round(m2.pvalues['g_gdp_04_23'], 4), 'r2': round(m2.rsquared, 2)}
S['west_mean_worse'] = round(p[p.grp == 'west'].worse.mean(), 1); S['other_mean_worse'] = round(p[p.grp == 'other'].worse.mean(), 1)
S['west_mean_g'] = round(p[p.grp == 'west'].g_med_04_23.mean(), 2); S['other_mean_g'] = round(p[p.grp == 'other'].g_med_04_23.mean(), 2)
# --- B2: within the twelve rich countries
A = json.load(open('part6a_results.json')); R = json.load(open('part6_data.json')); pi = p.set_index('iso3')
rows = []
for i in ORDER:
    sh = A['shares'][i]; h = R['house_pti'][i]
    rows.append(dict(iso=i, worse=pi.loc[i, 'worse'], med0724=A['median_growth'][i]['07_24'], slow=A['median_growth'][i]['07_24'] - A['median_growth'][i]['80_07'],
                     top1chg=sh['sptinc992j_p99p100'][1] - sh['sptinc992j_p99p100'][0], top1lvl=sh['sptinc992j_p99p100'][1], w10chg=sh['shweal992j_p90p100'][1] - sh['shweal992j_p90p100'][0],
                     wr=R['wealth_ratio'][i]['wpweal999i']['2023'] - R['wealth_ratio'][i]['wpweal999i']['2000'], pti=100 * (h['2025'] / h['2000'] - 1)))
d = pd.DataFrame(rows); d.to_csv('part6b_within.csv', index=False)
labs = {'med0724': 'median growth since 2007', 'slow': 'slowdown in median growth (after 2007 vs before)', 'top1lvl': 'top 1% income share now', 'top1chg': 'rise in top 1% income share since 1980',
        'w10chg': 'rise in top 10% wealth share since 1980', 'wr': 'rise in wealth / national income since 2000', 'pti': 'rise in house price-to-income since 2000'}
rr = {k: stats.spearmanr(d.worse, d[k]) for k in labs}
S['within'] = {k: (round(v.statistic, 2), round(v.pvalue, 3)) for k, v in rr.items()}
fig, ax = plt.subplots(figsize=(8.5, 3.6))
ks = list(labs); vals = [rr[k].statistic for k in ks]
ax.barh(range(len(ks)), vals, color=[C1 if v > 0 else C2 for v in vals]); ax.set_yticks(range(len(ks))); ax.set_yticklabels([labs[k] for k in ks], fontsize=8.5); ax.invert_yaxis()
ax.axvline(0, color='k', lw=.6); ax.set_xlim(-1, 1); ax.set_xlabel('rank correlation with "children will be worse off" across 12 rich countries')
for j, k in enumerate(ks): ax.text(vals[j] + (0.03 if vals[j] >= 0 else -0.03), j, f'p = {rr[k].pvalue:.2f}', va='center', ha='left' if vals[j] >= 0 else 'right', fontsize=7.5)
ax.set_title('Within the rich world, none of these measures explains who is most pessimistic', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_within_rich.png'); plt.close(fig)
# --- B3: wealth model fits
F = pd.read_csv('r/wealth_fit.csv').set_index('iso'); W = pd.read_csv('r/wealth_paths.csv')
fig, axs = plt.subplots(3, 4, figsize=(11.5, 7.2), sharex=True); axs = axs.ravel()
for ax, i in zip(axs, ORDER):
    w = W[W.iso == i]
    ax.plot(w.year, w.obs, color='k', lw=1.6, label='data'); ax.plot(w.year, w.fit, color=C1, lw=1.4, label='model, fitted 1980–2024')
    m = w.year >= 2007; ax.plot(w.year[m], w.oos[m], color=C2, lw=1.4, ls='--', label='model fitted to 1980–2007, run forward')
    ax.plot(w.year, w.cf_g, color=C3, lw=1.2, ls=':', label='if growth had stayed at its 1971–90 rate')
    ax.set_title(f"{NAME[i]}  (q = {100 * F.loc[i, 'q']:.1f}%)", fontsize=9); ax.axvline(2007, color=GR, lw=.5)
axs[0].legend(fontsize=6.5, loc='upper left'); [axs[k].set_ylabel('wealth / income') for k in (0, 4, 8)]
fig.suptitle('Private wealth relative to national income: data and the stock-and-flow model (saving fixed at 10% of income; q = fitted real capital gains)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_wealth_model.png'); plt.close(fig)
F['share_growth'] = (F.fit24 - F.cf_g24) / (F.fit24 - F.beta80)
S['model'] = F[['q', 'q_in', 'err_in', 'err_out', 'beta80', 'beta24', 'fit24', 'cf_g24', 'cf_q24', 'g7090', 'g0824', 'share_growth']].round(4).to_dict('index')
S['model_med'] = {'err_in': round(F.err_in.median(), 1), 'err_out': round(F.err_out.median(), 1), 'share_growth_west': round(F.loc[WEST, 'share_growth'].median(), 2), 'q_med': round(F.q.median(), 4)}
for sx in ('0.07', '0.13'):
    G = pd.read_csv(f'r/wealth_fit_s{sx}.csv').set_index('iso'); G['sg'] = (G.fit24 - G.cf_g24) / (G.fit24 - G.beta80)
    S[f'model_s{sx}'] = {'q_med': round(G.q.median(), 4), 'share_growth_west': round(G.loc[WEST, 'sg'].median(), 2), 'err_out': round(G.err_out.median(), 1)}
json.dump(S, open('part6b_results.json', 'w'), indent=1)
print(json.dumps(S, indent=0)[:4000])
