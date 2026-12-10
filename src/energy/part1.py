# UK Energy, Part 1: the mix. Production since 1900, consumption since 1965, electricity since 1985,
# import dependence, and the economic weight of coal and North Sea oil and gas.
# Inputs (see get_data.sh): data/owid_energy.csv (Our World in Data energy dataset, built on the Energy Institute
# Statistical Review and Ember), ../productivity/data/boe_millennium.xlsx (Bank of England, A millennium of macro data v3.1).
# Outputs: figures in economics/energy-1-the-mix/ and every number quoted in the post in part1_results.json.
import json, os, numpy as np, pandas as pd
from style import *
P = '../../economics/energy-1-the-mix/'; os.makedirs(P, exist_ok=True)
R = {}
d = pd.read_csv('data/owid_energy.csv'); u = d[d.country == 'United Kingdom'].set_index('year').sort_index()
r1 = lambda v: round(float(v), 1)

# ---------- 1. production since 1900 ----------
prod = u[['coal_production', 'oil_production', 'gas_production']].loc[1900:2024].fillna(0)
tot = prod.sum(axis=1)
R['coal_peak'] = {'year': int(prod.coal_production.idxmax()), 'twh': r1(prod.coal_production.max())}
R['fossil_prod_peak'] = {'year': int(tot.idxmax()), 'twh': r1(tot.max())}
R['prod_2024'] = {k: r1(prod.loc[2024, k]) for k in prod}
R['prod_2024_total'] = r1(tot.loc[2024]); R['prod_2024_pct_of_peak'] = r1(100 * tot.loc[2024] / tot.max())
R['coal_2024_pct_of_peak'] = round(100 * prod.loc[2024, 'coal_production'] / prod.coal_production.max(), 2)
R['prod_1913'] = r1(prod.loc[1913, 'coal_production']); R['prod_1960'] = {k: r1(prod.loc[1960, k]) for k in prod}
fig, ax = plt.subplots(figsize=(10, 4.4))
ax.stackplot(prod.index, prod.coal_production, prod.oil_production, prod.gas_production, colors=['#555555', C2, C1], labels=['coal', 'oil (incl. NGLs)', 'natural gas'], alpha=.9)
for yr, txt, fy in ((1913, 'coal peak\n1913', .98), (1967, 'first North Sea\ngas ashore', .62), (1975, 'first North\nSea oil', .98), (1999, 'oil and gas\npeak 1999', .98), (1984, 'miners\' strike\n1984–85', .72)):
    ax.axvline(yr, color=GR, lw=.6, ls=':'); ax.text(yr + .6, tot.max() * fy, txt, fontsize=7.5, va='top')
ax.set_xlim(1900, 2024); ax.set_ylabel('TWh of primary energy a year'); ax.legend(loc='upper left', fontsize=8.5, bbox_to_anchor=(0.0, 0.8))
ax.set_title('UK production of fossil fuels, 1900–2024', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_production.png'); plt.close(fig)

# ---------- 2. consumption by source since 1965 ----------
src = [('coal_consumption', 'coal', '#555555'), ('oil_consumption', 'oil', C2), ('gas_consumption', 'gas', C1), ('nuclear_consumption', 'nuclear', PU),
       ('hydro_consumption', 'hydro', '#6fa8dc'), ('wind_consumption', 'wind', C3), ('solar_consumption', 'solar', GO), ('biofuel_consumption', 'biofuels', '#8c6d31'), ('other_renewable_consumption', 'other renewables', '#b5cf6b')]
c = u[[s for s, _, _ in src]].loc[1965:2024].fillna(0)
R['primary_2024_twh'] = r1(u.loc[2024, 'primary_energy_consumption']); R['primary_peak'] = {'year': int(u.primary_energy_consumption.idxmax()), 'twh': r1(u.primary_energy_consumption.max())}
R['primary_2024_pct_of_peak'] = r1(100 * u.loc[2024, 'primary_energy_consumption'] / u.primary_energy_consumption.max())
R['share_energy_2024'] = {k: r1(u.loc[2024, k + '_share_energy']) for k in ('coal', 'oil', 'gas', 'nuclear', 'wind', 'solar', 'hydro', 'biofuel', 'other_renewables', 'fossil', 'low_carbon', 'renewables')}
R['share_energy_1965'] = {k: r1(u.loc[1965, k + '_share_energy']) for k in ('coal', 'oil', 'gas', 'nuclear', 'fossil')}
R['share_energy_2000'] = {k: r1(u.loc[2000, k + '_share_energy']) for k in ('coal', 'oil', 'gas', 'nuclear', 'fossil', 'renewables')}
R['electricity_share_energy_2024'] = r1(u.loc[2024, 'electricity_share_energy'])
R['energy_per_capita'] = {y: r1(u.loc[y, 'energy_per_capita']) for y in (1965, 1973, 2005, 2024)}
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={'width_ratios': [1.35, 1]})
axs[0].stackplot(c.index, *[c[s] for s, _, _ in src], colors=[col for _, _, col in src], labels=[l for _, l, _ in src], alpha=.92)
axs[0].set_xlim(1965, 2024); axs[0].set_ylabel('TWh a year (substitution method)'); axs[0].legend(fontsize=7.5, ncol=2, loc='lower left')
axs[0].set_title('UK primary energy consumption by source', fontsize=9.5)
for k, l, col in (('fossil', 'fossil fuels', 'k'), ('gas', 'gas', C1), ('oil', 'oil', C2), ('coal', 'coal', '#555555'), ('low_carbon', 'low-carbon', C3)):
    s = u[k + '_share_energy'].loc[1965:2024]; axs[1].plot(s.index, s.values, color=col, lw=2 if k == 'fossil' else 1.5, label=l)
axs[1].set_ylim(0, 100); axs[1].set_xlim(1965, 2024); axs[1].set_ylabel('% of primary energy'); axs[1].legend(fontsize=8, loc='center left')
axs[1].set_title('Shares of primary energy', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_consumption.png'); plt.close(fig)

# ---------- 3. import dependence ----------
dep = pd.DataFrame({k: 100 * (u[k + '_consumption'] - u[k + '_production']) / u[k + '_consumption'] for k in ('coal', 'oil', 'gas')}).loc[1965:2024]
fos_c = u[['coal_consumption', 'oil_consumption', 'gas_consumption']].sum(axis=1); fos_p = u[['coal_production', 'oil_production', 'gas_production']].sum(axis=1)
dep['fossil'] = (100 * (fos_c - fos_p) / fos_c).loc[1965:2024]
exp_years = [int(y) for y in dep.index if dep.loc[y, 'fossil'] < 0]
R['net_fossil_exporter_years'] = [min(exp_years), max(exp_years)] if exp_years else None
R['net_exporter_runs'] = []
run = []
for y in dep.index:
    if dep.loc[y, 'fossil'] < 0: run.append(int(y))
    elif run: R['net_exporter_runs'].append([run[0], run[-1]]); run = []
if run: R['net_exporter_runs'].append([run[0], run[-1]])
R['gas_net_import_since'] = int(next(y for y in dep.index if y > 1990 and all(dep.loc[y:, 'gas'] > 0)))
R['oil_net_import_since'] = int(next(y for y in dep.index if y > 1990 and all(dep.loc[y:, 'oil'] > 0)))
R['import_dependence_2024'] = {k: r1(dep.loc[2024, k]) for k in dep}
R['import_dependence_1974'] = {k: r1(dep.loc[1974, k]) for k in dep}
fig, ax = plt.subplots(figsize=(10, 4.2))
for k, col, l in (('fossil', 'k', 'all fossil fuels'), ('oil', C2, 'oil'), ('gas', C1, 'gas'), ('coal', '#555555', 'coal')):
    ax.plot(dep.index, dep[k], color=col, lw=2.2 if k == 'fossil' else 1.5, label=l)
ax.axhline(0, color='k', lw=.8); ax.fill_between(dep.index, -150, 0, color=C3, alpha=.06, lw=0)
ax.text(1966, -60, 'below the line: production exceeds consumption (net exporter)', fontsize=8)
ax.set_ylim(-100, 100); ax.set_xlim(1965, 2024); ax.set_ylabel('net imports, % of consumption'); ax.legend(fontsize=8.5, loc='upper center', ncol=4)
ax.set_title('UK net import dependence by fuel, 1965–2024', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_imports.png'); plt.close(fig)

# ---------- 4. electricity since 1985 ----------
el = [('coal_electricity', 'coal', '#555555'), ('gas_electricity', 'gas', C1), ('oil_electricity', 'oil', C2), ('nuclear_electricity', 'nuclear', PU), ('hydro_electricity', 'hydro', '#6fa8dc'),
      ('wind_electricity', 'wind', C3), ('solar_electricity', 'solar', GO), ('biofuel_electricity', 'bioenergy', '#8c6d31'), ('other_renewable_exc_biofuel_electricity', 'other renewables', '#b5cf6b')]
e = u[[s for s, _, _ in el]].loc[1985:2025].fillna(0)
R['elec_share'] = {y: {k: r1(u.loc[y, k + '_share_elec']) for k in ('coal', 'gas', 'nuclear', 'wind', 'solar', 'renewables', 'low_carbon', 'fossil')} for y in (1990, 2000, 2010, 2012, 2015, 2020, 2024, 2025)}
R['coal_elec_share_peak_since_2005'] = {'year': int(u.coal_share_elec.loc[2005:].idxmax()), 'pct': r1(u.coal_share_elec.loc[2005:].max())}
R['generation_twh'] = {y: r1(u.loc[y, 'electricity_generation']) for y in (1990, 2005, 2025)}
R['gen_peak'] = {'year': int(u.electricity_generation.idxmax()), 'twh': r1(u.electricity_generation.max())}
R['carbon_intensity'] = {y: r1(u.loc[y, 'carbon_intensity_elec']) for y in (1990, 2000, 2012, 2020, 2025)}
R['net_imports_share_2025'] = r1(u.loc[2025, 'net_elec_imports_share_demand'])
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={'width_ratios': [1.35, 1]})
axs[0].stackplot(e.index, *[e[s] for s, _, _ in el], colors=[col for _, _, col in el], labels=[l for _, l, _ in el], alpha=.92)
axs[0].set_xlim(1985, 2025); axs[0].set_ylabel('TWh generated'); axs[0].legend(fontsize=7.5, ncol=2, loc='lower left'); axs[0].set_title('UK electricity generation by source', fontsize=9.5)
ci = u.carbon_intensity_elec.loc[1990:2025]
axs[1].plot(ci.index, ci.values, color='k', lw=2); axs[1].set_ylim(0, 800); axs[1].set_xlim(1990, 2025)
axs[1].set_ylabel('g CO$_2$e per kWh (life-cycle basis)'); axs[1].set_title('Carbon intensity of UK electricity', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_electricity.png'); plt.close(fig)

# ---------- 5. economic weight: coal and oil & gas in GVA (Bank of England) ----------
x = pd.ExcelFile('../productivity/data/boe_millennium.xlsx')
g = pd.read_excel(x, 'A16. Industry GVA shares by SIC', header=None)[[1, 4, 5]]; g.columns = ['year', 'coal', 'oilgas']
g = g[pd.to_numeric(g.year, errors='coerce').notna()].astype(float); g = g[(g.year >= 1920)].groupby('year').last()  # overlapping SIC vintages: keep the later one
R['gva_oilgas_peak'] = {'year': int(g.oilgas.idxmax()), 'pct': r1(g.oilgas.max())}
R['gva_coal'] = {int(y): round(float(g.loc[y, 'coal']), 2) for y in (1920, 1955, 1984, 1990) if y in g.index and pd.notna(g.loc[y, 'coal'])}
R['gva_last'] = {'year': int(g.oilgas.dropna().index.max()), 'oilgas': round(float(g.oilgas.dropna().iloc[-1]), 2)}
fig, ax = plt.subplots(figsize=(10, 3.8))
ax.plot(g.index, g.coal, color='#555555', lw=1.8, label='coal and other mining')
ax.plot(g.index, g.oilgas, color=C2, lw=1.8, label='oil and gas extraction')
ax.set_xlim(1920, g.index.max()); ax.set_ylabel('% of UK gross value added'); ax.legend(fontsize=8.5)
ax.set_title('The economic weight of coal and North Sea oil and gas (no data 1939–47)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_gva.png'); plt.close(fig)

json.dump(R, open('part1_results.json', 'w'), indent=1); print(json.dumps(R, indent=1))
