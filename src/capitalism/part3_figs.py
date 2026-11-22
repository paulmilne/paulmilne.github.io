import json, numpy as np, pandas as pd
from style import *
P = OUT + 'capitalism-3-concentration-of-power/'; R = {}
def fred(s):
    d = pd.read_csv(f'data/fred_{s}.csv'); d.columns = ['date', 'v']; d['date'] = pd.to_datetime(d['date']); d['v'] = pd.to_numeric(d['v'], errors='coerce'); return d.dropna().set_index('date')['v']
ann = lambda s: s.groupby(s.index.year).mean()
cp, gdp = ann(fred('CP')), ann(fred('GDP')); sh = (100 * cp / gdp).dropna(); sh = sh[sh.index <= 2025]
b = pd.read_csv('data/bds.csv')
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4))
axs[0].plot(sh.index, sh.values, color=RD, lw=2); axs[0].set_title('US corporate profits after tax (% of GDP)', fontsize=9.5)
for d in (1950, 1980, 2000): axs[0].axhline(sh.loc[d - 2:d + 2].mean(), color=GR, ls=':', lw=.8)
axs[1].plot(b.year, b.estabs_entry_rate, color=C1, lw=2, label='establishment entry rate'); axs[1].plot(b.year, b.estabs_exit_rate, color=C2, lw=2, label='exit rate')
axs[1].set_title('US business dynamism (% of establishments per year)', fontsize=9.5); axs[1].legend(fontsize=8.5)
fig.suptitle('Profits up, entry down: two classic signs of weakening competition (BEA via FRED; Census Business Dynamics Statistics)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_profits_dynamism.png'); plt.close(fig)
R['profit_share'] = {int(y): round(float(sh.loc[y]), 1) for y in (1950, 1965, 1980, 2000, 2010, 2019, int(sh.index.max()))}
R['profit_share_avg'] = {'1950-79': round(float(sh.loc[1950:1979].mean()), 1), '1980-99': round(float(sh.loc[1980:1999].mean()), 1), '2000-19': round(float(sh.loc[2000:2019].mean()), 1), '2020-': round(float(sh.loc[2020:].mean()), 1)}
R['entry'] = {int(y): float(b.set_index('year').loc[y, 'estabs_entry_rate']) for y in (1978, 1990, 2000, 2010, 2019, int(b.year.max()))}
# AI compute
e = pd.read_csv('data/epoch_notable.csv'); e['date'] = pd.to_datetime(e['Publication date'], errors='coerce'); e['y'] = e.date.dt.year; e['C'] = e['Training compute (FLOP)']
ind = e.groupby('y')['Organization categorization'].apply(lambda s: 100 * s.str.contains('Industry', na=False).mean()).loc[2010:2026]
mx = e[e.C.notna()].groupby('y').C.max().loc[2012:2026]
big = e[e.C >= 1e25]; nb = big.groupby('y').Organization.nunique().reindex(range(2023, 2027), fill_value=0)
cost = e[e.C.notna()].groupby('y')['Training compute cost (2023 USD)'].max().loc[2016:2026]
fig, axs = plt.subplots(1, 3, figsize=(12.5, 3.9))
axs[0].plot(ind.index, ind.values, 'o-', color=C1); axs[0].set_title('notable AI models from industry (%)', fontsize=9.5); axs[0].set_ylim(0, 105); axs[0].xaxis.set_major_locator(plt.MaxNLocator(integer=True))
axs[1].semilogy(mx.index, mx.values, 'o-', color=RD); axs[1].set_title('largest training run each year (FLOP)', fontsize=9.5)
k = np.polyfit(mx.index.values, np.log10(mx.values), 1)[0]; R['compute_growth_x_per_year'] = float(10 ** k)
cs = cost.dropna(); axs[1].text(.03, .9, f'×{10 ** k:.1f} a year', transform=axs[1].transAxes, fontsize=9)
cc = big['Country (of organization)'].value_counts()
axs[2].bar(range(len(cc)), cc.values, color=[C1, RD, GR, GR][:len(cc)]); axs[2].set_xticks(range(len(cc))); axs[2].set_xticklabels([c.replace('United States of America', 'USA') for c in cc.index], fontsize=8.5)
axs[2].set_title(f'models trained with ≥10²⁵ FLOP, by country\n({len(big)} models from {big.Organization.nunique()} organisations, 2023–26)', fontsize=9)
fig.suptitle('Frontier AI: dominated by industry and by the US, but contested by several firms (Epoch AI, Notable AI Models)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_ai.png'); plt.close(fig)
R['ai_industry_share'] = {int(y): round(float(ind[y]), 0) for y in (2010, 2015, 2020, 2024, 2026)}; R['ai_big'] = {'n': len(big), 'orgs': int(big.Organization.nunique()), 'countries': cc.to_dict(), 'orgs_per_year': nb.to_dict(), 'top_orgs': big.Organization.value_counts().head(5).to_dict()}
R['ai_max_cost'] = {int(y): float(v) for y, v in cs.items()}
# model
runs = pd.read_csv('r/concentration_runs.csv'); fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.1)); cols = [RD, C2, C3, C1]
for (name, d), c in zip(runs.groupby('case', sort=False), cols): axs[0].plot(d.time, d.S, color=c, lw=2, label=name)
axs[0].axhline(0.2, color=GR, ls=':'); axs[0].set_xlabel('years'); axs[0].set_ylabel('share of the leading firms'); axs[0].legend(fontsize=7.5); axs[0].set_ylim(0, 1.02)
axs[0].set_title('Path dependence: the same policy, a slightly different start', fontsize=9.5)
for f, ls_, lab in (('r/concentration_hysteresis_delta0.30.csv', '-', 'slow technological change (δ = 0.30)'), ('r/concentration_hysteresis_delta0.45.csv', '--', 'fast technological change (δ = 0.45)')):
    h = pd.read_csv(f); axs[1].plot(h.A, h.S_from_high, color=RD, ls=ls_, lw=2, label=f'starting entrenched, {lab}'); axs[1].plot(h.A, h.S_from_low, color=C1, ls=ls_, lw=2, label=f'starting contestable, {lab}')
    hi = h[h.S_from_high < 0.5].A.min(); lo = h[h.S_from_low < 0.5].A.min(); R[f'hyst_{f[-8:-4]}'] = {'dislodge_A': float(hi), 'prevent_A': float(lo)}
axs[1].set_xlabel('strength of competition policy, A'); axs[1].set_ylabel('long-run share'); axs[1].legend(fontsize=7, loc='center left', bbox_to_anchor=(0.06, 0.62)); axs[1].set_title('Hysteresis: preventing entrenchment is cheaper than reversing it', fontsize=9.5)
fig.suptitle('An illustrative stock-and-flow model of concentration (R, deSolve)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_model.png'); plt.close(fig)
json.dump(R, open('part3_results.json', 'w'), indent=1, default=str); print(json.dumps(R, indent=0, default=str)[:3000])
