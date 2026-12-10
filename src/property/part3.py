"""Part 3: commercial and public property. Writes figures to economics/property-3-commercial-and-public/ and part3_results.json."""
from style import *
from common import *
import os
OUTD = OUT + 'property-3-commercial-and-public/'; os.makedirs(OUTD, exist_ok=True)
R = {}
m = macro(); p32 = boe_a32()

# ---------- Figure 1: commercial property over the long run
g = p32.comm_cap_growth.loc[1921:1993]
infl = m.inflation.loc[1921:1993]
nom = (1 + g / 100).cumprod(); real = ((1 + g / 100) / (1 + infl / 100)).cumprod()
nom = 100 * nom / nom.iloc[0]; real = 100 * real / real.iloc[0]
land = p32[['land_commercial', 'land_industrial', 'land_residential', 'land_agri']].loc[1892:1969].div(m.cpi.loc[1892:1969], axis=0) * m.cpi.loc[1969]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
a1.semilogy(nom.index, nom, color=C1, lw=1.6, label='Nominal'); a1.semilogy(real.index, real, color=C2, lw=1.6, label='After inflation')
for x, t in [(1974, '1973–74\nsecondary\nbanking crisis'), (1990, '1990 crash')]:
    a1.axvline(x, color=GR, lw=.6, ls=':'); a1.text(x - 1, 600 if x == 1974 else 300, t, fontsize=7, color=GR, ha='right')
a1.set_ylabel('Index, 1920 = 100 (log scale)'); a1.set_ylim(30, 1500); a1.legend(fontsize=8.5, loc='upper left')
a1.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter()); a1.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
a1.set_title('Commercial property capital values, UK, 1920–1993', fontsize=10.5, loc='left')
rh = m.real_hpi.loc[1925:1993]; rh = 100 * rh / rh.loc[1925]; rc = 100 * real.loc[1925:] / real.loc[1925]
a2.semilogy(rh.index, rh, color=C3, lw=1.7, label='House prices')
a2.semilogy(rc.index, rc, color=C2, lw=1.7, label='Commercial property capital values')
a2.axhline(100, color='k', lw=.5); a2.legend(fontsize=8.5, loc='upper left'); a2.set_ylabel('Real index, 1925 = 100 (log scale)')
a2.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter()); a2.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); a2.set_yticks([50, 100, 200, 500])
a2.set_title('Houses against offices and shops, after inflation', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_commercial_long.png'); plt.close()
R['comm_real_x_1920_1993'] = round(real.iloc[-1] / 100, 2); R['house_real_x_1925_1993'] = round(rh.iloc[-1] / 100, 2); R['comm_real_x_1925_1993'] = round(rc.iloc[-1] / 100, 2); R['comm_nom_x_1920_1993'] = round(nom.iloc[-1] / 100, 1)
R['comm_real_fall_1973_77_pct'] = round(100 * (real.loc[1977] / real.loc[1973] - 1))
R['comm_real_fall_1989_93_pct'] = round(100 * (real.loc[1993] / real.loc[1989] - 1))
R['comm_growth_1974_pct'] = round(g.loc[1974], 1); R['comm_growth_1991_pct'] = round(g.loc[1991], 1)
lr = land.loc[1965] / land.loc[1913]
R['land_real_x_1913_1965_commercial'] = round(lr.land_commercial, 1); R['land_real_x_1913_1965_residential'] = round(lr.land_residential, 1)
R['land_real_x_1913_1965_industrial'] = round(lr.land_industrial, 1); R['land_real_x_1913_1965_agri'] = round(lr.land_agri, 1)
R['land_ratio_comm_to_resi_1965'] = round(land.loc[1965, 'land_commercial'] / land.loc[1965, 'land_residential'])
R['land_ratio_resi_to_agri_1965'] = round(land.loc[1965, 'land_residential'] / land.loc[1965, 'land_agri'])

# ---------- Figure 2: floorspace and rental values by sector, England and Wales, 2011-2026
f = pd.read_csv(D + 'voa_ndr_floorspace_2026.csv')
yrs = [str(y) for y in range(2011, 2027)]
fs = f[f.table == 'floorspace_000m2'].set_index(['sector', 'area'])[yrs].astype(float)
rv = f[f.table == 'rv_per_m2'].set_index(['sector', 'area'])[yrs].astype(float)
comp = pd.read_csv(D + 'lt120_england_components.csv'); comp['y'] = comp.year.str[:4].astype(int) + 1
fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(12, 4.1))
cl = {'retail': C2, 'office': C1, 'industrial': GO, 'other': GR}
for sct, c_ in cl.items():
    s = fs.loc[(sct, 'England and Wales')]; a1.plot([int(y) for y in yrs], 100 * s / s.iloc[0], color=c_, lw=1.7, label=sct.capitalize())
s = fs.loc[('office', 'London')]; a1.plot([int(y) for y in yrs], 100 * s / s.iloc[0], color=C1, ls='--', lw=1.3, label='Office, London')
a1.axhline(100, color='k', lw=.5); a1.set_ylabel('Floorspace, 2011 = 100'); a1.legend(fontsize=7.5)
a1.set_title('Business floorspace, E&W', fontsize=10.5, loc='left')
for a_ in (a1, a2): a_.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5))
for sct, c_ in [('retail', C2), ('office', C1), ('industrial', GO)]:
    s = rv.loc[(sct, 'England and Wales')]; a2.plot([int(y) for y in yrs], s, 'o-', ms=2.5, color=c_, lw=1.5, label=sct.capitalize())
a2.set_ylabel('Rateable value, £ per m²'); a2.legend(fontsize=7.5)
a2.set_title('Rateable value per m², E&W', fontsize=10.5, loc='left')
for x in [2017, 2023]: a2.axvline(x, color=GR, lw=.6, ls=':')
a2.text(2017.2, 190, 'revaluations', fontsize=7, color=GR)
pdo = comp.dropna(subset=['pd_office_to_residential'])
a3.bar(pdo.y, pdo.pd_office_to_residential / 1e3, color=C1, label='Office to residential')
a3.bar(pdo.y, (pdo.pd_change_of_use_total - pdo.pd_office_to_residential) / 1e3, bottom=pdo.pd_office_to_residential / 1e3, color=C3, label='Other')
a3.set_ylabel('Thousand homes a year'); a3.legend(fontsize=7.5)
a3.set_title('Homes from permitted\ndevelopment changes of use, England', fontsize=10.5, loc='left')
a3.set_xlabel('Year to March')
fig.tight_layout(); fig.savefig(OUTD + 'fig_floorspace.png'); plt.close()
for sct in ['all', 'retail', 'office', 'industrial', 'other']:
    s = fs.loc[(sct, 'England and Wales')]; R[f'fs_{sct}_2026_m2_m'] = round(s.iloc[-1] / 1e3); R[f'fs_{sct}_chg_2011_26_pct'] = round(100 * (s.iloc[-1] / s.iloc[0] - 1), 1)
s = fs.loc[('office', 'London')]; R['fs_office_london_chg_pct'] = round(100 * (s.iloc[-1] / s.iloc[0] - 1), 1)
s = fs.loc[('industrial', 'London')]; R['fs_industrial_london_chg_pct'] = round(100 * (s.iloc[-1] / s.iloc[0] - 1), 1)
s = fs.loc[('all', 'London')]; R['fs_all_london_chg_pct'] = round(100 * (s.iloc[-1] / s.iloc[0] - 1), 1)
R['fs_industrial_share_2026_pct'] = round(100 * fs.loc[('industrial', 'England and Wales')].iloc[-1] / fs.loc[('all', 'England and Wales')].iloc[-1])
for sct in ['retail', 'office', 'industrial']:
    s = rv.loc[(sct, 'England and Wales')]; R[f'rv_{sct}_2011'] = int(s.iloc[0]); R[f'rv_{sct}_2026'] = int(s.iloc[-1])
R['rv_office_london_2026'] = int(rv.loc[('office', 'London')].iloc[-1]); R['rv_office_wales_2026'] = int(rv.loc[('office', 'Wales')].iloc[-1])
R['pd_office_resi_total'] = int(pdo.pd_office_to_residential.sum()); R['pd_cou_total'] = int(pdo.pd_change_of_use_total.sum())
R['office_fs_lost_000m2'] = round(fs.loc[('office', 'England and Wales')].iloc[0] - fs.loc[('office', 'England and Wales')].iloc[-1])

# ---------- Figure 3: the public sector as house builder and landlord
uk_c = pd.read_csv(D + 'lt241_uk_completions.csv').set_index('year')
st = pd.read_csv(D + 'lt104_england_stock.csv').drop_duplicates('year', keep='last').set_index('year')
sc = pd.read_csv(D + 'scotland_stock_by_tenure.csv').set_index('year')
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
pub = 100 * (uk_c.local_authority + uk_c.housing_association) / uk_c['all']
a1.plot(pub.index, pub, color=C3, lw=1.8, label='Public and housing association share of completions (UK)')
a1.set_ylabel('% of completions'); a1.set_ylim(0, 100)
a1b = a1.twinx(); s = st.local_authority.dropna().loc[1961:]
a1b.plot(s.index, s / 1e6, 'o-', ms=2.5, color=C2, lw=1.4, label='Council-owned dwellings, England (right)')
a1b.set_ylabel('Million dwellings'); a1b.spines['right'].set_visible(True); a1b.set_ylim(0, 6)
h1, l1 = a1.get_legend_handles_labels(); h2, l2 = a1b.get_legend_handles_labels(); a1.legend(h1 + h2, l1 + l2, fontsize=7.5, loc='lower left')
a1.set_title('The state as builder and landlord', fontsize=10.5, loc='left')
WAL = dict(oo=1061000, prs=184900, rsl=151900, la=89400, all=1487200)  # Welsh Government, 31 March 2025
e = st.loc[2025]; s2 = sc.loc[2025]
nat = pd.DataFrame({'England': [e.owner_occupied, e.private_rented, e.housing_association + e.other_public, e.local_authority],
                    'Wales': [WAL['oo'], WAL['prs'], WAL['rsl'], WAL['la']],
                    'Scotland': [s2.owner_occupied, s2.private_rented, s2.housing_association, s2.local_authority]},
                   index=['Owner-occupied', 'Private rented', 'Housing association', 'Local authority'])
sh = 100 * nat / nat.sum()
left = np.zeros(3)
for row, c_ in zip(sh.index, [C1, C2, C3, GO]):
    a2.barh(sh.columns, sh.loc[row], left=left, color=c_, label=row)
    for i, v_ in enumerate(sh.loc[row]): a2.text(left[i] + v_ / 2, i, f'{v_:.0f}%', ha='center', va='center', fontsize=8, color='w')
    left += sh.loc[row].values
a2.set_xlabel('% of dwellings, 2025'); a2.legend(fontsize=7.5, ncol=2, loc='upper center', bbox_to_anchor=(.5, -.18))
a2.set_title('Tenure by nation, 2025', fontsize=10.5, loc='left'); a2.grid(False)
fig.tight_layout(); fig.savefig(OUTD + 'fig_public_housing.png'); plt.close()
R['pub_share_1949_53'] = round(pub.loc[1949:1953].mean()); R['pub_share_1980'] = round(pub.loc[1980]); R['pub_share_2000s'] = round(pub.loc[2000:2009].mean())
R['pub_share_2018'] = round(pub.loc[2018])
for c_ in sh.columns:
    R[f'social_share_{c_}_2025'] = round(sh.loc[['Housing association', 'Local authority'], c_].sum(), 1)
    R[f'la_share_{c_}_2025'] = round(sh.loc['Local authority', c_], 1); R[f'oo_share_{c_}_2025'] = round(sh.loc['Owner-occupied', c_], 1)
    R[f'prs_share_{c_}_2025'] = round(sh.loc['Private rented', c_], 1)
R['sco_la_1993'] = round(sc.loc[1993, 'local_authority'] / sc.loc[1993, 'all'] * 100, 1)
save('part3_results.json', R)
