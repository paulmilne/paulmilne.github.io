"""Part 1: what the land is used for. Land use in England (2022), farmland and woodland in the UK over time, how land
changes use, and the demands the Land Use Framework expects to 2050.
Writes figures to economics/land-1-use/ and part1_results.json."""
from style import *
from common import *
import os
from matplotlib.colors import BoundaryNorm, ListedColormap
OUTD = OUT + 'land-1-use/'; os.makedirs(OUTD, exist_ok=True)
Rz = {}
lu = land_use_2022(); E = lu.loc['E92000001']; T = E['Total']
pct = lambda v: 100 * v / T

# ---------------------------------------------------------------- Figure 1: what England's land is used for, 2022
groups = [  # (label, columns, developed?)
    ('Residential buildings', ['Residential buildings', 'Institutional and communal accommodation'], True),
    ('Roads', ['Roads'], True),
    ('Rail, other transport and utilities', ['Other transport', 'Utilities'], True),
    ('Community, business and industry', ['Community buildings', 'Leisure and recreational buildings', 'Industry', 'Offices',
                                          'Retail', 'Storage and warehousing', 'Defence'], True),
    ('Mines, quarries and landfill', ['Minerals and mining', 'Landfill and waste disposal'], True),
    ('Other buildings and hard surfaces', ['Unidentified buildings', 'Unidentified man-made surface', 'Unidentified structures'], True),
    ('Agriculture', ['Agricultural land', 'Agricultural buildings'], False),
    ('Forestry and woodland', ['Forestry and woodland'], False),
    ('Natural land and rough grassland', ['Natural land', 'Rough grassland'], False),
    ('Residential gardens', ['Residential gardens'], False),
    ('Outdoor recreation', ['Outdoor recreation'], False),
    ('Water', ['Water'], False),
    ('Undeveloped and vacant land', ['Undeveloped land', 'Vacant'], False)]
vals = [(g, pct(E[c].sum()), dev) for g, c, dev in groups]
assert abs(sum(v for _, v, _ in vals) - 100) < 0.05
fig, ax = plt.subplots(figsize=(10, 5.2))
y = np.arange(len(vals))[::-1]
for yi, (g, v, dev) in zip(y, vals):
    col = C2 if dev else (GO if g == 'Residential gardens' else C3)
    ax.barh(yi, v, color=col, height=.7)
    ax.text(v + .4, yi, f'{v:.1f}%', va='center', fontsize=8.5)
ax.set_yticks(y); ax.set_yticklabels([g for g, _, _ in vals], fontsize=9); ax.set_xlim(0, 72)
ax.set_xlabel('Share of the land area of England, April 2022 (%)'); ax.grid(axis='y', visible=False)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=C2, label=f'Developed use ({pct(E["Developed total"]):.1f}% in all)'),
                   Patch(color=C3, label=f'Non-developed use ({pct(E["Non-developed total"] - E["Residential gardens"]):.1f}%, excluding gardens)'),
                   Patch(color=GO, label='Residential gardens (counted as non-developed)')], fontsize=8.5, loc='lower right')
ax.set_title('What the land of England is used for', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_use.png'); plt.close()
for g, v, _ in vals: Rz['pct_' + g.lower().replace(' ', '_').replace(',', '')] = round(v, 1)
Rz['eng_total_ha'] = int(round(T)); Rz['developed_pct'] = round(pct(E['Developed total']), 1)
Rz['nondeveloped_pct'] = round(pct(E['Non-developed total']), 1); Rz['vacant_pct'] = round(pct(E['Vacant']), 1)
Rz['res_buildings_pct'] = round(pct(E['Residential buildings']), 2); Rz['gardens_pct'] = round(pct(E['Residential gardens']), 1)
Rz['homes_and_gardens_pct'] = round(pct(E['Residential buildings'] + E['Residential gardens']), 1)
Rz['roads_pct'] = round(pct(E['Roads']), 1); Rz['roads_vs_res_buildings'] = round(E['Roads'] / E['Residential buildings'], 1)
Rz['gardens_vs_res_buildings'] = round(E['Residential gardens'] / E['Residential buildings'], 1)
Rz['res_buildings_ha'] = int(round(E['Residential buildings'], -3)); Rz['developed_ha'] = int(round(E['Developed total'], -3))

# ---------------------------------------------------------------- Figure 2: where England is built on, by local authority
lad = lu[lu.index.str[:3].isin(['E06', 'E07', 'E08', 'E09'])].copy()
lad['dev'] = 100 * lad['Developed total'] / lad['Total']
lad['homes'] = 100 * (lad['Residential buildings'] + lad['Residential gardens']) / lad['Total']
lad['agri'] = 100 * (lad['Agricultural land'] + lad['Agricultural buildings']) / lad['Total']
shapes = lad_shapes('lad_dec2022_buc.geojson')
fig, axs = plt.subplots(1, 2, figsize=(10, 6.2))
for ax, col, bounds, cmapname, title in [
        (axs[0], 'dev', [0, 2.5, 5, 10, 20, 40, 60, 100], 'Oranges', 'Share of land in developed use (%)'),
        (axs[1], 'agri', [0, 10, 30, 50, 60, 70, 80, 100], 'Greens', 'Share of land in agriculture (%)')]:
    cmap = plt.get_cmap(cmapname, len(bounds) - 1); norm = BoundaryNorm(bounds, cmap.N)
    choropleth(ax, shapes, lad[col].to_dict(), cmap, norm)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    cb = fig.colorbar(sm, ax=ax, orientation='horizontal', fraction=.04, pad=.01, ticks=bounds); cb.ax.tick_params(labelsize=7.5)
    cb.ax.set_xticklabels([f'{b:g}' for b in bounds])
    ax.set_title(title, fontsize=10, loc='left')
fig.tight_layout(rect=(0, 0, 1, .97)); fig.savefig(OUTD + 'fig_map.png'); plt.close()
Rz['lad_n'] = len(lad); Rz['lad_dev_median'] = round(lad.dev.median(), 1)
Rz['lad_dev_under10_n'] = int((lad.dev < 10).sum()); Rz['lad_dev_over50_n'] = int((lad.dev > 50).sum())
Rz['lad_dev_max_name'] = lad.loc[lad.dev.idxmax(), 'name']; Rz['lad_dev_max'] = round(lad.dev.max(), 1)
Rz['lad_dev_min_name'] = lad.loc[lad.dev.idxmin(), 'name']; Rz['lad_dev_min'] = round(lad.dev.min(), 1)
lon = lu.loc['E12000007']; Rz['london_dev_pct'] = round(100 * lon['Developed total'] / lon['Total'], 1)
Rz['london_gardens_pct'] = round(100 * lon['Residential gardens'] / lon['Total'], 1)
Rz['london_green_pct'] = round(100 * (lon['Non-developed total'] - lon['Residential gardens']) / lon['Total'], 1)
for code, nm in [('E12000009', 'sw'), ('E12000001', 'ne'), ('E12000008', 'se')]:
    r_ = lu.loc[code]; Rz[f'{nm}_dev_pct'] = round(100 * r_['Developed total'] / r_['Total'], 1)

# ---------------------------------------------------------------- Figure 3: farmland and woodland in the UK
rows = sheet('defra_ag_land_use_uk_2025.ods', 'Land_use')
ag = year_rows(rows, 2, 3, 27)
ag.columns = [c[:40] for c in ag.columns]
uaa = ag['Utilised agricultural area (UAA)'] / 1e6; crop = ag['Total croppable area'] / 1e6
pg = ag['Total permanent grassland'] / 1e6; tg = ag['Temporary grass under 5 years old'] / 1e6
cereals = ag['Cereals'] / 1e6; uaa_share = ag['UAA as a proportion of total UK area']
wrows = sheet('fr_woodland_area_2026.ods', 'Table_5')
wd = {int(float(r[0])): num(r[5]) / 1e3 for r in wrows[6:] if str(r[0])[:2] in ('19', '20') and num(r[5]) > 0}
wd = pd.Series(wd)
wpub = {int(float(r[0])): (num(r[2]) + num(r[4])) / 1e3 for r in wrows[6:] if str(r[0])[:2] in ('19', '20') and num(r[5]) > 0}
fr = sheet('defra_land_for_animal_feed_2025.ods', 'Land_use_percent_summary')
feed = year_rows(fr, 1, 3, 7)
feed_uaa = 100 * feed.iloc[:, 0]; feed_crop = 100 * feed.iloc[:, 3]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3), gridspec_kw={'width_ratios': [1.5, 1]})
a1.plot(uaa.index, uaa, color=C3, lw=1.8, label='All farmland (utilised agricultural area)')
a1.plot(pg.index, pg + tg, color=GO, lw=1.4, label='Grass (permanent and temporary) and rough grazing')
a1.plot(crop.index, crop - tg, color=C2, lw=1.4, label='Arable land in crops or fallow')
a1.plot(wd.index, wd, color=C1, lw=1.8, label='Woodland (all owners)')
a1.set_ylim(0, 25); a1.set_ylabel('Million hectares'); a1.legend(fontsize=7.5, loc='upper left', ncol=2)
a1.set_title('Farmland and woodland, UK', fontsize=10.5, loc='left')
a2.plot(feed_uaa.index, feed_uaa, color=PU, lw=1.8, marker='o', ms=3, label='Share of all farmland')
a2.plot(feed_crop.index, feed_crop, color=C2, lw=1.8, marker='o', ms=3, label='Share of land that can be cropped')
a2.set_ylim(0, 100); a2.set_ylabel('%'); a2.legend(fontsize=8, loc='lower left'); a2.set_xticks(range(2010, 2025, 2))
a2.set_title('Farmland used to feed livestock, UK', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_farm.png'); plt.close()
Rz['uk_uaa_2025_mha'] = round(uaa[2025], 1); Rz['uk_uaa_share_2025_pct'] = round(100 * uaa_share[2025])
Rz['uk_uaa_1984_mha'] = round(uaa[1984], 1); Rz['uk_uaa_change_1984_2025_pct'] = round(100 * (uaa[2025] / uaa[1984] - 1))
Rz['uk_grass_2025_mha'] = round(pg[2025] + tg[2025], 1); Rz['uk_grass_share_uaa_2025_pct'] = round(100 * (pg[2025] + tg[2025]) / uaa[2025])
Rz['uk_arable_2025_mha'] = round(crop[2025] - tg[2025], 1); Rz['uk_cereals_2025_mha'] = round(cereals[2025], 1)
Rz['uk_woodland_2026_mha'] = round(wd[2026], 2); Rz['uk_woodland_1998_mha'] = round(wd[1998], 2)
Rz['uk_woodland_change_1998_2026_pct'] = round(100 * (wd[2026] / wd[1998] - 1))
Rz['uk_woodland_share_2026_pct'] = round(100 * wd[2026] * 1e6 / UK_AREA_HA, 1)
Rz['uk_woodland_public_share_2026_pct'] = round(100 * wpub[2026] / wd[2026])
Rz['feed_share_uaa_2024_pct'] = round(feed_uaa[2024]); Rz['feed_share_crop_2024_pct'] = round(feed_crop[2024])
Rz['feed_share_uaa_2010_pct'] = round(feed_uaa[2010]); Rz['feed_share_crop_2021_pct'] = round(feed_crop[2021])
er = sheet('defra_ag_land_use_england_2026.ods', 'Land_use')
eng = year_rows(er, 2, 3, 28); eng.columns = [c[:40] for c in eng.columns]
solar = eng[[c for c in eng.columns if c.startswith('Land for solar')]].sum(axis=1)
Rz['eng_farm_solar_2026_ha'] = int(round(solar[2026], -2)); Rz['eng_farm_solar_2024_ha'] = int(round(solar[2024], -2))
Rz['eng_uaa_2026_mha'] = round(eng['Utilised agricultural area (3)'][2026] / 1e6, 2)
Rz['eng_farm_solar_share_uaa_pct'] = round(100 * solar[2026] / eng['Utilised agricultural area (3)'][2026], 2)

# ---------------------------------------------------------------- Figure 4: how land changes use, and what is expected to 2050
p350 = sheet('lucs_hectarage_2019_22.ods', 'P350')
i = [k for k, r in enumerate(p350) if str(r[1]).startswith('2019-20')][-1]
row = p350[i]
prev = {'Agriculture': row[12], 'Forest, open land, water': row[13], 'Outdoor recreation': row[14],
        'Residential gardens': row[15], 'Undeveloped land': row[16], 'Vacant (never developed)': row[17],
        'Previously developed land': row[10]}
prev = {k: num(v) / 3 for k, v in prev.items()}   # three-year total to a yearly average
tot_dev = num(row[20]) / 3
p351 = sheet('lucs_hectarage_2019_22.ods', 'P351')
j = [k for k, r in enumerate(p351) if str(r[1]).startswith('2019-20')][-1]
new_res = num(p351[j][6]) / 3
luf = {'Urban expansion, including housing': 168, 'Renewable energy (2050)': 155,
       'Changes in farming practice': 480, 'Change towards climate and nature': 788}   # Land Use Framework Table 1, kha
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3), gridspec_kw={'width_ratios': [1, 1.05]})
ks = list(prev); yy = np.arange(len(ks))[::-1]
a1.barh(yy, [prev[k] / 1e3 for k in ks], color=[GR if k.startswith('Previously') else C3 for k in ks])
for yi, k in zip(yy, ks): a1.text(prev[k] / 1e3 + .1, yi, f'{prev[k] / 1e3:.1f}', va='center', fontsize=8)
a1.set_yticks(yy); a1.set_yticklabels(ks, fontsize=8.5); a1.grid(axis='y', visible=False)
a1.set_xlabel('Thousand hectares a year, 2019-20 to 2021-22')
a1.set_title('Land changing to developed use, England,\nby what it was before', fontsize=10, loc='left')
ks2 = list(luf); y2 = np.arange(len(ks2))[::-1]
a2.barh(y2, [luf[k] for k in ks2], color=[C2, GO, C3, C1])
for yi, k in zip(y2, ks2): a2.text(luf[k] + 10, yi, f'{luf[k]}', va='center', fontsize=8)
a2.set_yticks(y2); a2.set_yticklabels(ks2, fontsize=8.5); a2.grid(axis='y', visible=False)
a2.set_xlim(0, 1000); a2.set_xlabel('Thousand hectares of farmland, by 2050')
a2.set_title('Farmland expected to change use or\nmanagement by 2050, England', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_change.png'); plt.close()
Rz['dev_change_ha_pa'] = int(round(tot_dev, -2)); Rz['dev_change_pct_pa'] = round(100 * tot_dev / T, 2)
Rz['dev_from_agri_ha_pa'] = int(round(prev['Agriculture'], -2)); Rz['dev_from_agri_share_pct'] = round(100 * prev['Agriculture'] / tot_dev)
Rz['dev_from_prevdev_share_pct'] = round(100 * prev['Previously developed land'] / tot_dev)
Rz['new_residential_ha_pa'] = int(round(new_res, -2))
Rz['years_to_double_developed_at_rate'] = int(round(E['Developed total'] / (tot_dev - prev['Previously developed land']), -1))
Rz['luf_total_change_kha'] = sum(luf.values()); Rz['luf_urban_share_uaa_pct'] = round(100 * 168e3 / eng['Utilised agricultural area (3)'][2026], 1)
Rz['luf_urban_vs_developed_pct'] = round(100 * 168e3 / E['Developed total'])
Rz['luf_renewables_vs_solar_now'] = round(155e3 / solar[2026])

# ---------------------------------------------------------------- green belt and designations
gb = sheet('green_belt_2024_25.ods', 'Land_designations_by_LA')
er_ = [r for r in gb if r[0] == 'England'][0]
Rz['green_belt_ha'] = int(num(er_[2])); Rz['green_belt_pct'] = num(er_[3]); Rz['protected_any_pct'] = num(er_[7])
gbt = sheet('green_belt_2024_25.ods', 'Area_since_1997')
Rz['green_belt_1997_ha'] = int(num(gbt[3][1])); Rz['green_belt_change_1997_2025_pct'] = round(100 * (num(er_[2]) / num(gbt[3][1]) - 1), 1)
Rz['green_belt_vs_developed'] = round(num(er_[2]) / E['Developed total'], 1)
save('part1_results.json', Rz)
