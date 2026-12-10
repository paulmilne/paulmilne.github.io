"""Part 3: what the land is worth, and why. Area against value (ONS), land value by type, the planning uplift
(MHCLG land value estimates 2023), and land value capture and taxation.
Writes figures to economics/land-3-value/ and part3_results.json."""
from style import *
from common import *
import os, csv
from matplotlib.colors import BoundaryNorm
OUTD = OUT + 'land-3-value/'; os.makedirs(OUTD, exist_ok=True)
Rz = {}
p2 = json.load(open('part2_results.json'))

# CPIH, annual, 2015 = 100 (ONS L522, file shared with the productivity series)
cpih = {}
for r in csv.reader(open('../productivity/data/ons_l522.csv')):
    if len(r) == 2 and r[0].isdigit(): cpih[int(r[0])] = float(r[1])
cpih = pd.Series(cpih)

# ---------------------------------------------------------------- Figure 1: area against value, UK
# Area: UK land cover by broad habitat, 2019 (ONS, Habitat extent and condition, natural capital, UK: 2022), hectares
area = {'Built-up land (incl. gardens)': 1_843_901, 'Farmland, rough grazing and moorland': 12_694_693 + 2_584_348 + 2_493_388,
        'Woodland': 3_268_707, 'Water, wetland and coast': 1_330_499 + 390_796}
# Value: ONS national balance sheet land by type, 2020 (£bn). Land under buildings and structures from the ONS land series;
# agricultural and forestry land from ONS ad hoc 14396; the remainder of non-produced assets is 'other'.
lt = pd.read_csv(R + 'ons_land_by_type_1995_2021.csv', skiprows=6, sep=',', quotechar='"').dropna(how='all')
lt.columns = ['year', 'total', 'dwellings', 'other_bldg', 'other']
lt = lt[pd.to_numeric(lt.year, errors='coerce').notna()].astype(float).set_index('year'); lt.index = lt.index.astype(int)
adh = pc.CalamineWorkbook.from_path(R + 'ons_land_cultivation_adhoc_14396.xlsx')
agr_rows = adh.get_sheet_by_name('Agricultural land').to_python(); fo_rows = adh.get_sheet_by_name('Forestry land').to_python()
agv = pd.Series({int(y): num(v) / 1e3 for y, v in zip(agr_rows[1][1:], agr_rows[2][1:]) if num(y) > 0})      # £bn
fov = pd.Series({int(y): num(v) / 1e3 for y, v in zip(fo_rows[1][1:], fo_rows[4][1:]) if num(y) > 0})        # land under forests, £bn
Y0 = 2020
val = {'Built-up land (incl. gardens)': 1e3 * (lt.dwellings[Y0] + lt.other_bldg[Y0]),
       'Farmland, rough grazing and moorland': agv[Y0], 'Woodland': fov[Y0]}
val['Water, wetland and coast'] = max(1e3 * lt.total[Y0] - sum(val.values()), 0)   # remainder (incl. permits, recreational land)
A = pd.Series(area); V = pd.Series(val)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw={'width_ratios': [1.4, 1]})
cols = [C2, C3, '#1b6b4a', C1]
for yi, (lab, s) in enumerate([('Share of value', 100 * V / V.sum()), ('Share of area', 100 * A / A.sum())]):
    left = 0
    for (k, v), c in zip(s.items(), cols):
        a1.barh(yi, v, left=left, color=c, height=.55, label=k if yi == 0 else None)
        if v > 4: a1.text(left + v / 2, yi, f'{v:.0f}%', ha='center', va='center', color='white', fontsize=9)
        left += v
a1.set_yticks([0, 1]); a1.set_yticklabels(['Share of value\n(2020)', 'Share of area\n(2019)']); a1.set_xlim(0, 100)
a1.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(.5, -.14), ncol=2); a1.grid(axis='y', visible=False)
a1.set_title('UK land: where the area is and where the value is', fontsize=10.5, loc='left')
perha = (V * 1e9 / A).drop('Water, wetland and coast')
a2.barh(np.arange(len(perha))[::-1], perha, color=cols[:3]); a2.set_xscale('log')
for yi, (k, v) in zip(np.arange(len(perha))[::-1], perha.items()):
    a2.text(v * 1.15, yi, f'£{v / 1e3:,.0f}k' if v < 1e6 else f'£{v / 1e6:.1f}m', va='center', fontsize=8.5)
a2.set_yticks(np.arange(len(perha))[::-1]); a2.set_yticklabels(['Built-up', 'Farmland and\nmoorland', 'Woodland'], fontsize=8.5)
a2.set_xlim(1e3, 3e7); a2.set_xlabel('£ per hectare (log scale)'); a2.grid(axis='y', visible=False)
a2.set_title('Average value per hectare, 2020', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_area_value.png'); plt.close()
for k, short in zip(A.index, ['built', 'farm', 'wood', 'water']):
    Rz[f'area_share_{short}_pct'] = round(100 * A[k] / A.sum(), 1); Rz[f'value_share_{short}_pct'] = round(100 * V[k] / V.sum(), 1)
Rz['value_per_ha_built_m'] = round(perha.iloc[0] / 1e6, 1); Rz['value_per_ha_farm_k'] = round(perha.iloc[1] / 1e3, 1)
Rz['value_per_ha_wood_k'] = round(perha.iloc[2] / 1e3, 1); Rz['built_vs_farm_per_ha'] = int(round(perha.iloc[0] / perha.iloc[1], -1))
Rz['land_dwellings_tn_2020'] = lt.dwellings[2020]; Rz['land_total_tn_2020'] = lt.total[2020]
Rz['land_dwellings_share_2020_pct'] = round(100 * lt.dwellings[2020] / lt.total[2020])
Rz['agri_land_bn_2020'] = round(agv[2020]); Rz['forest_land_bn_2020'] = round(fov[2020], 1)

# ---------------------------------------------------------------- Figure 2: land value by type, and farmland value per hectare
uk = sheet('defra_ag_land_use_uk_2025.ods', 'Land_use'); ag = year_rows(uk, 2, 3, 27)
uaa = ag['Utilised agricultural area (UAA)']
real = lambda s: s * cpih[2020] / cpih.reindex(s.index)
agha = (agv * 1e9 / uaa.reindex(agv.index))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
a1.stackplot(lt.index, lt.dwellings, lt.other_bldg, lt.other, colors=[GO, C1, C3],
             labels=['Land under homes', 'Land under other buildings and structures', 'Farmland, forests and other'])
a1.set_ylabel('£ trillion, current prices'); a1.legend(fontsize=7.5, loc='upper left')
a1.set_title('Value of UK land, by what is on it', fontsize=10.5, loc='left')
a2.plot(agha.index, agha / 1e3, color=C3, lw=1.8, label='Current prices')
a2.plot(agha.index, real(agha) / 1e3, color=C3, lw=1.4, ls='--', label='At 2020 prices (CPIH)')
a2.set_ylim(0); a2.set_ylabel('£ thousand per hectare'); a2.legend(fontsize=8, loc='upper left')
a2.set_title('Average value of UK farmland per hectare', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_types.png'); plt.close()
Rz['land_dwellings_x_1995_2021'] = round(lt.dwellings[2021] / lt.dwellings[1995], 1)
Rz['land_other_bldg_x_1995_2021'] = round(lt.other_bldg[2021] / lt.other_bldg[1995], 1)
Rz['agri_per_ha_1995_k'] = round(agha[1995] / 1e3, 1); Rz['agri_per_ha_2020_k'] = round(agha[2020] / 1e3, 1)
Rz['agri_per_ha_real_x_1995_2020'] = round(real(agha)[2020] / real(agha)[1995], 1)
Rz['agri_value_real_x_1995_2020'] = round(real(agv)[2020] / real(agv)[1995], 1)

# ---------------------------------------------------------------- Figure 3: the planning uplift, England 2023
res = sheet('land_values_2023.xlsx', 'Residential'); agri = sheet('land_values_2023.xlsx', 'Agriculture')
ag_med = {r[0]: num(r[3]) for r in agri[5:] if str(r[0]).startswith('E12')}
reg_code = {'East Midlands': 'E12000004', 'East of England': 'E12000006', 'South East': 'E12000008', 'South West': 'E12000009',
            'West Midlands': 'E12000005', 'North East': 'E12000001', 'North West': 'E12000002', 'London': 'E12000007',
            'Yorkshire and The Humber': 'E12000003'}
recs = []
for r in res[4:]:
    if not str(r[1]).startswith('E0'): continue
    recs.append({'code': r[1], 'name': r[2], 'region': r[0].strip(), 'res': num(r[8]), 'dens': num(r[3])})
lv = pd.DataFrame(recs).set_index('code')
lv['agri'] = lv.region.map(lambda x: ag_med[reg_code[x]]); lv['uplift'] = lv.res / lv.agri
shapes = lad_shapes('lad_may2023_buc.geojson')
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 6), gridspec_kw={'width_ratios': [1.1, 1]})
bounds = [0, 1, 2, 3, 4, 6, 10, 40]
cmap = plt.get_cmap('YlOrRd', len(bounds) - 1); norm = BoundaryNorm(bounds, cmap.N)
choropleth(a1, shapes, (lv.res / 1e6).to_dict(), cmap, norm)
cb = fig.colorbar(plt.cm.ScalarMappable(cmap=cmap, norm=norm), ax=a1, orientation='horizontal', fraction=.04, pad=.01, ticks=bounds)
cb.ax.tick_params(labelsize=7.5); cb.ax.set_xticklabels([f'{b:g}' for b in bounds])
a1.set_title('Typical residential land value with\nplanning permission, 2023 (£ million per hectare)', fontsize=10, loc='left')
u = lv.uplift.dropna()
a2.hist(u, bins=np.logspace(1, 4, 31), color=C2, edgecolor='white'); a2.set_xscale('log')
a2.axvline(u.median(), color='k', lw=1, ls='--'); a2.text(u.median() + 4, a2.get_ylim()[1] * .92, f'median {u.median():.0f}x', fontsize=8.5)
a2.set_xlabel('Residential land value ÷ farmland value in the same region (log scale)'); a2.set_ylabel('Number of local authorities')
a2.set_title('How many times more a hectare is worth\nonce it can be built on, 2023', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_uplift.png'); plt.close()
Rz['lv_n'] = int(lv.res.notna().sum()); Rz['lv_n_nonviable'] = int(lv.res.isna().sum())
Rz['res_lv_median_m'] = round(lv.res.median() / 1e6, 2); Rz['res_lv_max_m'] = round(lv.res.max() / 1e6, 1)
Rz['res_lv_max_name'] = lv.loc[lv.res.idxmax(), 'name']; Rz['res_lv_min_m'] = round(lv.res.min() / 1e6, 2)
Rz['res_lv_min_name'] = lv.loc[lv.res.idxmin(), 'name']
Rz['agri_lv_eng_range_k'] = f"{min(ag_med.values()) / 1e3:.0f}-{max(ag_med.values()) / 1e3:.0f}"; Rz['agri_lv_eng_median_k'] = round(np.median(list(ag_med.values())) / 1e3, 1)
Rz['uplift_median'] = int(round(u.median())); Rz['uplift_p10'] = int(round(u.quantile(.1))); Rz['uplift_p90'] = int(round(u.quantile(.9)))
Rz['uplift_max'] = int(round(u.max())); Rz['uplift_max_name'] = lv.loc[u.idxmax(), 'name']
lon = lv[lv.region == 'London']; Rz['london_res_lv_median_m'] = round(lon.res.median() / 1e6, 1)
ne = lv[lv.region == 'North East']; Rz['ne_res_lv_median_m'] = round(ne.res.median() / 1e6, 2)
# a worked example: one hectare at the England median
gain = lv.res.median() - np.median(list(ag_med.values()))
Rz['example_gain_per_ha_m'] = round(gain / 1e6, 2)
dens = lv.dens.median(); Rz['example_homes_per_ha'] = int(dens)   # median 'low' site density across authorities (MHCLG)
Rz['example_gain_per_home_k'] = int(round(gain / dens / 1e3))

# ---------------------------------------------------------------- Figure 4: property taxes today, and what a land value tax could raise
ct, br, sdlt = 50.9, 34.0, 14.0   # OBR: council tax 2025-26, business rates 2025-26, property transaction taxes 2024-25 (£bn)
L = p2['land_value_tn_last'] * 1e3
fig, ax = plt.subplots(figsize=(9, 3.8))
bars = [('Council tax', ct, C1), ('Business rates', br, C1), ('Stamp duties', sdlt, C1),
        ('All three together', ct + br + sdlt, PU), ('Land value tax at 0.5%', .005 * L, C3),
        ('Land value tax at 1%', .01 * L, C3), ('Land value tax at 1.5%', .015 * L, C3)]
yy = np.arange(len(bars))[::-1]
for yi, (k, v, c) in zip(yy, bars):
    ax.barh(yi, v, color=c); ax.text(v + 1, yi, f'£{v:.0f}bn', va='center', fontsize=8.5)
ax.set_yticks(yy); ax.set_yticklabels([b[0] for b in bars], fontsize=9); ax.grid(axis='y', visible=False)
ax.set_xlabel('£ billion a year'); ax.set_xlim(0, 125)
ax.set_title(f'Property taxes now, and a tax on the value of all UK land (£{L / 1e3:.1f} trillion in {p2["nbs_last_year"]})',
             fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_tax.png'); plt.close()
Rz['prop_taxes_bn'] = round(ct + br + sdlt); Rz['lvt_rate_to_replace_pct'] = round(100 * (ct + br + sdlt) / L, 2)
Rz['lvt_1pct_bn'] = int(round(.01 * L)); Rz['land_value_bn'] = int(round(L))
Rz['lvt_rate_to_replace_ct_br_pct'] = round(100 * (ct + br) / L, 2)
save('part3_results.json', Rz)
