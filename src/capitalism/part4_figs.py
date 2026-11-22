# Part 4: resources. Material footprint (UN SDG 12.2.1), decadal growth rates for resource use, land and water,
# minerals (USGS/BGS via OWID), and decoupling of consumption-based CO2 from GDP (Global Carbon Project via OWID).
import json, numpy as np, pandas as pd
from style import *
P = OUT + 'capitalism-4-resources/'; R = {}
def sdg(f):
    d = pd.DataFrame(json.load(open(f'data/{f}'))['data']); d['type'] = d.dimensions.apply(lambda x: x.get('Type of product')); d['y'] = d.timePeriodStart.astype(int); d['v'] = pd.to_numeric(d.value); return d
mt, mp = sdg('sdg_EN_MAT_FTPRTN.json'), sdg('sdg_EN_MAT_FTPRPC.json')
w = mt[mt.geoAreaName == 'World'].pivot_table(index='y', columns='type', values='v') / 1e9
gd = pd.read_csv('data/gdppc_maddison.csv'); co = pd.read_csv('data/co2.csv')
wgdp = co[co.country == 'World'].set_index('year')['gdp']; wpop = co[co.country == 'World'].set_index('year')['population']
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.1)); ax = axs[0]
names = {'BIM': 'biomass', 'FOF': 'fossil fuels', 'MEO': 'metal ores', 'NMM': 'non-metallic minerals (sand, gravel, clay…)'}
ax.stackplot(w.index, *[w[k] for k in names], labels=list(names.values()), colors=[C3, 'k', RD, GO], alpha=.8); ax.legend(fontsize=7.5, loc='upper left'); ax.set_ylabel('billion tonnes'); ax.set_title('World material footprint by type', fontsize=9.5)
ax = axs[1]; y0, y1 = 2000, int(w.index.max())
wpop = wpop.copy()
ix = pd.DataFrame({'material footprint': w['ALP'] / w.loc[y0, 'ALP'], 'GDP (constant $)': wgdp / wgdp[y0], 'population': wpop / wpop[y0]}).loc[y0:y1] * 100
for c, col in zip(ix.columns, [RD, C1, GR]): ax.plot(ix.index, ix[c], color=col, lw=2, label=c)
ax.set_title('World, index 2000 = 100', fontsize=9.5); ax.legend(fontsize=8.5)
fig.suptitle('Material use keeps growing roughly in step with the world economy (UN Global Material Flows via SDG 12.2.1; Maddison GDP)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_materials.png'); plt.close(fig)
gg = (ix.loc[y1] / 100) ** (1 / (y1 - y0)) - 1; R['materials'] = {'years': [y0, y1], 'ALP_Gt': [round(w.loc[y0, 'ALP'], 1), round(w.loc[y1, 'ALP'], 1)], 'cagr': {k: round(100 * v, 2) for k, v in gg.items()},
     'elasticity': round(float(np.log(ix.loc[y1, 'material footprint'] / 100) / np.log(ix.loc[y1, 'GDP (constant $)'] / 100)), 2), 'nmm_2019_2022': [round(w.loc[2019, 'NMM'], 1), round(w.loc[2022, 'NMM'], 1)]}
R['materials_2019'] = {'elasticity_2000_2019': round(float(np.log(w.loc[2019, 'ALP'] / w.loc[2000, 'ALP']) / np.log(wgdp[2019] / wgdp[2000])), 2)}
# regional per capita
reg = mp[mp.type == 'ALP'].pivot_table(index='y', columns='geoAreaName', values='v')
R['region_pc'] = {r: [round(reg.loc[2000, r], 1), round(reg.loc[y1, r], 1)] for r in reg.columns if r in ('World', 'Europe and Northern America', 'Eastern and South-Eastern Asia', 'Sub-Saharan Africa', 'Latin America and the Caribbean', 'Central and Southern Asia')}
# ---------- growth rates by decade ----------
mn = pd.read_csv('data/owid_global-mine-production-minerals.csv').pivot_table(index='year', columns='entity', values='mine_production')
wl = pd.read_csv('data/owid_global-freshwater-use-over-the-long-run.csv'); wa = wl[wl.entity == 'World'].set_index('year')['freshwater_use']
al = pd.read_csv('data/agri_land_long.csv'); al = al[al.entity == 'World'].set_index('year')['agriculture_c']
wco = co[co.country == 'World'].set_index('year')
series = {'population': wpop, 'GDP': wgdp, 'CO₂ (fossil)': wco['co2'], 'agricultural land': al, 'freshwater withdrawals': wa,
          'iron ore': mn['Iron ore (crude ore)'], 'copper': mn['Copper'], 'nickel': mn['Nickel'], 'cobalt': mn['Cobalt'], 'lithium': mn['Lithium'], 'rare earths': mn['Rare earths'],
          'material footprint': w['ALP']}
decs = [(1950, 1960), (1960, 1970), (1970, 1980), (1980, 1990), (1990, 2000), (2000, 2010), (2010, 2020), (2015, 2023)]
tab = pd.DataFrame(index=list(series), columns=[f'{a}s' if b - a == 10 else f'{a}–latest' for a, b in decs], dtype=float)
for k, s in series.items():
    s = s.dropna()
    for (a, b), col in zip(decs, tab.columns):
        bb = min(b, int(s.index.max())) if b == 2023 else b
        if a in s.index and bb in s.index and s[a] > 0: tab.loc[k, col] = 100 * ((s[bb] / s[a]) ** (1 / (bb - a)) - 1)
fig, ax = plt.subplots(figsize=(11, 5.2)); vals = tab.values.astype(float)
im = ax.imshow(np.clip(vals, -4, 12), cmap='RdBu_r', vmin=-12, vmax=12, aspect='auto')
for i in range(vals.shape[0]):
    for j in range(vals.shape[1]):
        if not np.isnan(vals[i, j]): ax.text(j, i, f'{vals[i, j]:+.1f}', ha='center', va='center', fontsize=8.5, color='white' if abs(vals[i, j]) > 7 else 'k')
ax.set_xticks(range(len(tab.columns))); ax.set_xticklabels(tab.columns); ax.set_yticks(range(len(tab.index))); ax.set_yticklabels(tab.index); ax.grid(False)
ax.set_title('Average annual growth rate (%) by decade: constant or rising rates mean exponential growth; falling rates mean it is slowing', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_growthrates.png'); plt.close(fig)
R['growth_table'] = tab.round(2).to_dict(orient='index')
# ---------- land and water ----------
fl = pd.read_csv('data/agri_land.csv'); fl = fl[fl.entity == 'World'].set_index('year')[fl.columns[3]] / 1e9
fig, axs = plt.subplots(1, 2, figsize=(11.5, 3.9))
a2 = al[al.index >= 1700] / 1e9; axs[0].plot(a2.index, a2.values, color=C3, lw=2, label='HYDE long-run reconstruction'); axs[0].plot(fl.index, fl.values, color=C1, lw=1.6, label='FAO (from 1961)')
axs[0].set_title('world agricultural land (billion hectares)', fontsize=9.5); axs[0].legend(fontsize=8)
R['land_fao_peak'] = [int(fl.idxmax()), round(float(fl.max()), 3), int(fl.index.max()), round(float(fl.iloc[-1]), 3)]
wpc = (wa / wpop.reindex(wa.index)).dropna()
axs[1].plot(wa.index, wa / 1e12, color=C1, lw=2, label='total (trillion m³)'); ax2 = axs[1].twinx(); ax2.plot(wpc.index, wpc.values, color=C2, lw=1.6, label='per person (m³)'); ax2.grid(False); ax2.spines['right'].set_visible(True)
axs[1].set_title('world freshwater withdrawals (Shiklomanov, FAO AQUASTAT via OWID)', fontsize=9.5); axs[1].legend(fontsize=8, loc='upper left'); ax2.legend(fontsize=8, loc='lower right')
R['water'] = {int(y): round(float(wa[y] / 1e12), 2) for y in (1900, 1950, 1980, 2000, 2010, int(wa.index.max())) if y in wa.index}; R['water_pc'] = {int(y): round(float(wpc[y]), 0) for y in (1950, 1980, 2000, int(wpc.index.max())) if y in wpc.index}
fig.suptitle('Land and water: growth has slowed sharply; farmland has plateaued and water use per person is falling', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_land_water.png'); plt.close(fig)
# ---------- minerals ----------
fig, ax = plt.subplots(figsize=(10, 4.2))
for k, c in (('Iron ore (crude ore)', 'k'), ('Copper', C2), ('Nickel', C3), ('Cobalt', C1), ('Rare earths', PU), ('Lithium', RD)):
    s = mn[k].dropna(); s = s[s.index >= 1950]; ax.semilogy(s.index, s.values, color=c, lw=1.8, label=k.replace(' (crude ore)', ''))
ax.set_ylabel('tonnes mined per year (log)'); ax.legend(fontsize=8, ncol=3); ax.set_title('World mine production, 1950–2025 (USGS and BGS via Our World in Data)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_minerals.png'); plt.close(fig)
R['minerals_2025'] = {k: float(mn[k].dropna().iloc[-1]) for k in ('Copper', 'Lithium', 'Cobalt', 'Nickel', 'Rare earths', 'Iron ore (crude ore)')}
# ---------- decoupling ----------
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.1))
for c, col in (('United Kingdom', C1), ('United States', C2), ('Germany', C3), ('China', RD)):
    d = co[(co.country == c) & (co.year >= 1990)].set_index('year'); g = d.gdp.dropna(); e = d.consumption_co2.dropna(); yy = g.index.intersection(e.index)
    axs[0].plot(yy, 100 * g[yy] / g[1990], color=col, lw=2, label=f'{c} GDP'); axs[0].plot(yy, 100 * e[yy] / e[1990], color=col, lw=1.6, ls='--')
    R[f'dec_{c}'] = {'years': [1990, int(yy.max())], 'gdp_pct': round(float(100 * (g[yy.max()] / g[1990] - 1)), 0), 'co2c_pct': round(float(100 * (e[yy.max()] / e[1990] - 1)), 0)}
axs[0].set_yscale('log'); axs[0].set_title('GDP (solid) and consumption-based CO₂ (dashed), 1990 = 100', fontsize=9.5); axs[0].legend(fontsize=7.5)
# count countries with absolute decoupling 2005 -> latest common year
cc = co[(co.iso_code.str.len() == 3) & co.gdp.notna() & co.consumption_co2.notna()]
last = int(cc.year.max()); a = cc[cc.year == 2005].set_index('country'); b = cc[cc.year == last].set_index('country'); idx = a.index.intersection(b.index)
dg = 100 * (b.loc[idx, 'gdp'] / a.loc[idx, 'gdp'] - 1); de = 100 * (b.loc[idx, 'consumption_co2'] / a.loc[idx, 'consumption_co2'] - 1)
abs_dec = ((dg > 0) & (de < 0)); R['decoupled'] = {'n': int(abs_dec.sum()), 'of': int(len(idx)), 'last': last, 'share_world_co2_2005': round(float(a.loc[idx[abs_dec], 'consumption_co2'].sum() / a.loc[idx, 'consumption_co2'].sum() * 100), 0), 'examples': sorted(idx[abs_dec])[:60]}
axs[1].scatter(dg, de, s=12, color=[C3 if x else GR for x in abs_dec]); axs[1].axhline(0, color='k', lw=.6); axs[1].axvline(0, color='k', lw=.6)
OFF = {'United Kingdom': (30, -24), 'United States': (40, 25), 'Germany': (-75, -14), 'France': (-70, 18), 'Sweden': (35, -30), 'China': (4, 4), 'India': (4, 4)}
for c, o in OFF.items():
    if c in idx: axs[1].annotate(c, (dg[c], de[c]), fontsize=7.5, xytext=o, textcoords='offset points', arrowprops=dict(arrowstyle='-', color='#999', lw=.6))
axs[1].set_xlabel(f'GDP change 2005–{last} (%)'); axs[1].set_ylabel('consumption CO₂ change (%)'); axs[1].set_xlim(-50, 250); axs[1].set_ylim(-70, 200)
axs[1].set_title(f'{abs_dec.sum()} of {len(idx)} countries grew while cutting consumption CO₂ (green)', fontsize=9.5)
fig.suptitle('Absolute decoupling is real for carbon in many rich countries, including emissions embodied in imports (Global Carbon Project via OWID)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_decoupling.png'); plt.close(fig)
json.dump(R, open('part4_results.json', 'w'), indent=1, default=str)
for k, v in R.items(): print(k, str(v)[:600])
# ---------- copper stock-flow model (R, deSolve) ----------
hist = pd.read_csv('r/copper_history.csv'); sc = pd.read_csv('r/copper_scenarios.csv'); fit = pd.read_csv('r/copper_fit.csv').iloc[0]
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.2))
ax = axs[0]; h = hist[hist.time >= 1950]
ax.plot(h.time, h.observed, 'o', ms=3, color='k', label='observed mine production (USGS/BGS)'); ax.plot(h.time, h.mined, color=C1, lw=2, label='model, fitted 1950–1999')
ax.axvspan(2000, 2025.5, color='#f3f3f3'); ax.text(2001, 3, f'out of sample:\nmean error {fit.mape_oos:.0f}%', fontsize=8.5)
ax.set_ylabel('million tonnes a year'); ax.legend(fontsize=8); ax.set_title(f'Copper: fit and test (in-sample error {fit.mape_in:.0f}%)', fontsize=9.5)
ax = axs[1]; cols = [C1, RD, C3, GR]
for (name, d), c in zip(sc.groupby('scenario', sort=False), cols):
    d = d[d.time >= 2015]; c15 = d[d.time == 2015].C.iloc[0]; ax.plot(d.time, (d.C - c15) / 1000, color=c, lw=2, label=name)
    R.setdefault('copper_sc', {})[name] = {'mined_2050': round(float(d[d.time == 2050].mined.iloc[0]), 1), 'mined_2100': round(float(d[d.time == 2100].mined.iloc[0]), 1),
        'cum_2100_bt': round(float((d[d.time == 2100].C.iloc[0] - c15) / 1000), 2), 'recycled_share_2100': round(float(d[d.time == 2100].recycled.iloc[0] / d[d.time == 2100].D.iloc[0]), 2),
        'year_identified_used': next((int(t) for t, cc in zip(d.time, d.C) if cc - c15 > 1500), None), 'year_all_used': next((int(t) for t, cc in zip(d.time, d.C) if cc - c15 > 5000), None)}
ax.axhline(1.5, color='k', ls='--', lw=1); ax.text(2016, 1.6, 'identified resources, unmined (USGS, 2015)', fontsize=8)
ax.axhline(5.0, color='k', ls=':', lw=1); ax.text(2016, 5.1, '+ estimated undiscovered resources', fontsize=8)
ax.set_ylabel('cumulative copper mined since 2015 (billion tonnes)'); ax.legend(fontsize=7, loc='center left', bbox_to_anchor=(0, .5)); ax.set_ylim(0, 6.5)
ax.set_title('Projections to 2100 under four scenarios', fontsize=9.5)
fig.suptitle('A stock-and-flow model of copper (R, deSolve): demand = GDP × falling intensity; supply = mining + recycled scrap', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_copper.png'); plt.close(fig)
R['copper_fit'] = fit.to_dict(); R['copper_2025'] = {'model': round(float(hist[hist.time == 2025].mined.iloc[0]), 1), 'observed': 23.0, 'recycled_share_model': round(float(hist[hist.time == 2025].recycled.iloc[0] / hist[hist.time == 2025].D.iloc[0]), 2)}
# data for the JS simulator
gi = pd.read_csv('r/copper_inputs.csv').dropna(subset=['gdp_tn'])
json.dump({'gdp_years': gi.year.tolist(), 'gdp': [round(x, 4) for x in gi.gdp_tn], 'fit': {k: float(fit[k]) for k in ('I0', 'a', 'rho')},
           'obs': {int(y): float(v) for y, v in zip(hist.time, hist.observed) if not np.isnan(v)}, 'check': {int(t): round(float(m), 4) for t, m in zip(sc[sc.scenario.str.startswith('trend')].time, sc[sc.scenario.str.startswith('trend')].mined) if t % 25 == 0}},
          open(P + 'copper_data.json', 'w'))
json.dump(R, open('part4_results.json', 'w'), indent=1, default=str)
print(R['copper_sc'], R['copper_2025'])
