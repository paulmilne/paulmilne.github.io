"""Part 4: the system. A causal loop diagram, housing wealth, the regional picture, and the data for the interactive
stock-flow and user-cost model (housing.js). Writes figures to economics/property-4-the-system/ and part4_results.json."""
from style import *
from common import *
import os, subprocess
OUTD = OUT + 'property-4-the-system/'; os.makedirs(OUTD, exist_ok=True)
R = {}

# ---------- Figure 1: causal loop diagram (Graphviz)
subprocess.run(['dot', '-Kneato', '-Tpng', '-Gdpi=150', 'property_cld.gv', '-o', OUTD + 'fig_cld.png'], check=True)

# ---------- Figure 2: housing wealth relative to household income, 1920-2015
w = boe_a65()['housing_wealth_to_gdi'].dropna()
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(w.index, w, color=C1, lw=2)
for x, t in [(1939, 'War'), (1971, 'CCC'), (1980, 'Right to Buy'), (1989, '1989 peak'), (2007, '2007')]:
    ax.axvline(x, color=GR, lw=.6, ls=':'); ax.text(x + .5, 4.25, t, fontsize=7.5, color=GR)
ax.set_ylabel('Housing wealth ÷ household disposable income'); ax.set_ylim(0, 4.6)
ax.set_title('Housing wealth relative to household disposable income, UK, 1920–2015', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_wealth.png'); plt.close()
for y in [1920, 1938, 1950, 1970, 1980, 1990, 1995, 2007, 2015]: R[f'hw_gdi_{y}'] = round(w.loc[y], 2)

# ---------- Figure 3: the regional picture: how old the stock is and how much is new
vin = pd.read_csv(D + 'ctsop40_build_period_2026.csv').set_index('area')
yrs = [str(y) for y in range(2009, 2027)]
reg = vin.drop(index=['England and Wales', 'England'])
pre1919 = 100 * (reg.pre1900 + reg['1900_1918']) / reg['all']
p1945_64 = 100 * (reg['1945_1954'] + reg['1955_1964']) / reg['all']
post2000 = 100 * (reg['2000_2008'] + reg[yrs].sum(axis=1)) / reg['all']
dfr = pd.DataFrame({'Before 1919': pre1919, '1945–64': p1945_64, 'Since 2000': post2000}).sort_values('Since 2000')
fig, ax = plt.subplots(figsize=(9, 4.4)); yy = np.arange(len(dfr)); h = .27
for i, (col, c_) in enumerate(zip(dfr.columns, [RD, GR, C1])):
    ax.barh(yy + (i - 1) * h, dfr[col], height=h, color=c_, label=col)
ax.set_yticks(yy); ax.set_yticklabels(dfr.index); ax.set_xlabel('% of dwellings standing in 2026'); ax.legend(fontsize=8.5, loc='lower right')
ax.set_title('How old the stock is, by region: England and Wales, 2026', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_regions.png'); plt.close()
for r_ in dfr.index:
    R[f'pre1919_{r_}'] = round(dfr.loc[r_, 'Before 1919'], 1); R[f'post2000_{r_}'] = round(dfr.loc[r_, 'Since 2000'], 1)
R['dwellings_pre1919_ew_m'] = round((vin.loc['England and Wales', 'pre1900'] + vin.loc['England and Wales', '1900_1918']) / 1e6, 2)

# ---------- Data for the interactive model
pop = population()
st = pd.read_csv(D + 'lt104_england_stock.csv').drop_duplicates('year', keep='last').set_index('year')['all']
sc = pd.read_csv(D + 'scotland_stock_by_tenure.csv').set_index('year')['all']
ni = pd.read_csv(D + 'ni_housing_stock.csv').set_index('year')['all']
comp = pd.read_csv(D + 'lt120_england_components.csv')
WALES_2025, WALES_2015 = 1487200, 1416000      # Welsh Government: 1,487,200 at 31 March 2025, up 71,200 since 2015
uk_stock = st.loc[2025] + WALES_2025 + sc.loc[2025] + ni.loc[2025]
net_add = comp.net_additions.iloc[-1] + (sc.loc[2025] - sc.loc[2024]) + (ni.loc[2026] - ni.loc[2025]) + (WALES_2025 - WALES_2015) / 10
var = pd.read_csv('../population/data/derived/npp_variants.csv')
paths = {}
for k, lab in [('ppp', 'Principal projection'), ('hhh', 'High population'), ('lll', 'Low population'), ('ppz', 'Zero net migration')]:
    q = var[(var.variant == k) & (var.year >= 2025) & (var.year <= 2050)].sort_values('year')
    paths[k] = dict(label=lab, pop=[round(v) for v in q['pop']])
dem = comp.demolitions.iloc[-1] / st.loc[2025]
data = dict(years=list(range(2025, 2051)), stock0=round(uk_stock), pop0=round(pop.loc[2025, 'uk']), net_add0=round(net_add, -3),
            demol_rate0=round(100 * dem, 3), scotland_density=round(1000 * sc.loc[2025] / pop.loc[2025, 'scotland']),
            uk_density=round(1000 * uk_stock / pop.loc[2025, 'uk']), paths=paths)
open(OUTD + 'housing.js', 'w').write('export const DATA = ' + json.dumps(data, separators=(',', ':')) + ';\n' + open('housing_template.js').read())
R['uk_stock_2025_m'] = round(uk_stock / 1e6, 2); R['uk_net_add_k'] = round(net_add / 1e3); R['eng_demol_rate_pct'] = round(100 * dem, 3)
R['uk_density_2025'] = data['uk_density']; R['scotland_density_2025'] = data['scotland_density']
# what it takes: net additions a year needed for the UK to reach Scotland's 2025 density by 2050 on the principal projection
p50 = paths['ppp']['pop'][-1]
need = (data['scotland_density'] / 1000 * p50 - uk_stock * (1 - dem) ** 25) / sum((1 - dem) ** t for t in range(25))
R['need_net_add_to_scot_density_k'] = round(need / 1e3); R['uk_pop_2050_ppp_m'] = round(p50 / 1e6, 1)
keep = (data['uk_density'] / 1000 * p50 - uk_stock * (1 - dem) ** 25) / sum((1 - dem) ** t for t in range(25))
R['need_net_add_to_hold_density_k'] = round(keep / 1e3)
dens50 = 1000 * (uk_stock * (1 - dem) ** 25 + net_add * sum((1 - dem) ** t for t in range(25))) / p50
R['density_2050_at_current_rate'] = round(dens50)
save('part4_results.json', R)
