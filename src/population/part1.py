"""Part 1: a century of population, and the projections. Writes figures to economics/population-1-a-century/ and
part1_results.json."""
from style import *
from common import *
OUTD = OUT + 'population-1-a-century/'
import os; os.makedirs(OUTD, exist_ok=True)
h = history(); c = npp_components()
var = pd.read_csv(D + 'npp_variants.csv'); vint = pd.read_csv(D + 'npp_vintages.csv')
R = {}

# --- Figure 1: population 1871-2025 and 2024-based projections to 2100
fig, ax = plt.subplots(figsize=(9, 4.6))
hp = h.loc[1922:]; ax.plot(hp.index, hp['pop'] / 1e3, color='k', lw=2, label='Estimates (mid-year)')
names = {'ppp': ('Principal projection', C1, '-'), 'hhh': ('High population variant', C3, '--'),
         'lll': ('Low population variant', C2, '--'), 'ppz': ('Zero net migration variant', PU, ':')}
for k, (lab, col, ls) in names.items():
    q = var[(var.variant == k) & (var.year >= 2025) & (var.year <= 2100)]
    ax.plot(q.year, q['pop'] / 1e6, color=col, ls=ls, lw=1.6, label=lab)
    R[f'proj_{k}_2050_m'] = round(q.loc[q.year == 2050, 'pop'].item() / 1e6, 1)
    R[f'proj_{k}_2075_m'] = round(q.loc[q.year == 2075, 'pop'].item() / 1e6, 1)
    R[f'proj_{k}_2100_m'] = round(q.loc[q.year == 2100, 'pop'].item() / 1e6, 1)
ax.fill_between(var[var.variant == 'hhh'].query('2025<=year<=2100').year,
                var[var.variant == 'lll'].query('2025<=year<=2100')['pop'] / 1e6,
                var[var.variant == 'hhh'].query('2025<=year<=2100')['pop'] / 1e6, color=C1, alpha=.07)
for y, t in [(1940, 'Wartime series\nexcludes forces abroad')]:
    ax.annotate(t, (1941, 44.9), (1952, 41.5), fontsize=8, color=GR, arrowprops=dict(arrowstyle='-', color=GR))
ax.set_ylabel('Million people'); ax.set_xlim(1922, 2100); ax.set_ylim(40, 100)
ax.axvline(2025, color=GR, lw=.6); ax.text(2026, 41, 'Projections →', fontsize=8, color=GR)
ax.legend(loc='upper left', fontsize=8.5)
ax.set_title('UK population, 1922–2025, and ONS 2024-based projections to 2100', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_population.png'); plt.close()

for y in [1871, 1901, 1925, 1951, 1975, 2000, 2025]: R[f'pop_{y}_m'] = round(h.loc[y, 'pop'] / 1e3, 2)
R['growth_1925_2025_pct'] = round(100 * (h.loc[2025, 'pop'] / h.loc[1925, 'pop'] - 1), 1)
R['growth_1975_2000_m'] = round((h.loc[2000, 'pop'] - h.loc[1975, 'pop']) / 1e3, 1)
R['growth_2000_2025_m'] = round((h.loc[2025, 'pop'] - h.loc[2000, 'pop']) / 1e3, 1)
R['growth_2025_change_k'] = round(h.loc[2025, 'pop'] - h.loc[2024, 'pop'])
pp = c['Population at end']
R['ppp_peak_year'] = int(pp.idxmax()); R['ppp_peak_m'] = round(pp.max() / 1e3, 1)
R['ppp_2034_m'] = round(pp.loc[2034] / 1e3, 1); R['ppp_2050_m'] = round(pp.loc[2050] / 1e3, 1)
R['ppp_first_negative_nc_year'] = int((c['Natural Change'] < 0).idxmax())
R['ppp_nc_2035_k'] = round(c.loc[2035, 'Natural Change']); R['ppp_nc_2050_k'] = round(c.loc[2050, 'Natural Change'])
R['ppp_nc_2075_k'] = round(c.loc[2075, 'Natural Change'])
R['ppp_long_run_net_migration_k'] = round(c.loc[2030, 'Net migration'])
R['ppp_long_run_tfr'] = round(c.loc[2050, 'Total Fertility Rate (TFR)'], 2)
for k in ['ppz', 'hhh', 'lll', 'pph', 'ppl']:
    q = var[var.variant == k].set_index('year')['pop']
    R[f'{k}_peak_year'] = int(q.idxmax()); R[f'{k}_peak_m'] = round(q.max() / 1e6, 1)

# --- Figure 2: births and deaths, and natural change vs net migration
fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
hh = h.loc[1922:2025]
a1.plot(hh.index, hh.births, color=C1, lw=1.6, label='Live births'); a1.plot(hh.index, hh.deaths, color=C2, lw=1.6, label='Deaths')
cc = c.loc[2026:2075]
a1.plot(cc.index, cc.Births, color=C1, ls='--', lw=1.2); a1.plot(cc.index, cc.Deaths, color=C2, ls='--', lw=1.2)
a1.set_ylabel('Thousands a year'); a1.legend(loc='upper right', fontsize=9); a1.axvline(2025, color=GR, lw=.6)
a1.set_title('Births and deaths, UK (dashed: ONS principal projection)', fontsize=10.5, loc='left')
hh = h.loc[1925:2025]
a2.bar(hh.index - .2, hh.nc, width=.45, color=C3, label='Natural change (births − deaths)')
a2.bar(hh.index + .2, hh.nm, width=.45, color=PU, label='Net international migration')
a2.bar(cc.index - .2, cc['Natural Change'], width=.45, color=C3, alpha=.4)
a2.bar(cc.index + .2, cc['Net migration'], width=.45, color=PU, alpha=.4)
a2.axhline(0, color='k', lw=.6); a2.axvline(2025, color=GR, lw=.6)
a2.text(1939.5, 520, 'No migration\nestimates\n1939–46', fontsize=7.5, color=GR, ha='center')
a2.set_ylabel('Thousands a year'); a2.legend(loc='upper left', fontsize=9)
a2.set_title('Natural change and net migration, UK (pale: principal projection)', fontsize=10.5, loc='left')
a2.set_xlim(1921, 2076)
fig.tight_layout(); fig.savefig(OUTD + 'fig_components.png'); plt.close()

R['births_peak_1925_2025_year'] = int(h.loc[1925:2025, 'births'].idxmax()); R['births_peak_k'] = round(h.loc[1925:2025, 'births'].max())
R['births_1947_k'] = round(h.loc[1947, 'births']); R['births_2001_k'] = round(h.loc[2001, 'births'])
R['births_1964_k'] = round(h.loc[1964, 'births']); R['births_1977_k'] = round(h.loc[1977, 'births'])
R['births_2012_k'] = round(h.loc[2012, 'births']); R['births_2025_k'] = round(h.loc[2025, 'births'])
R['deaths_2025_k'] = round(h.loc[2025, 'deaths']); R['nc_2025_k'] = round(h.loc[2025, 'nc'])
R['nc_2023_k'] = round(h.loc[2023, 'nc']); R['nm_2023_k'] = round(h.loc[2023, 'nm']); R['nm_2025_k'] = round(h.loc[2025, 'nm'])
R['nc_1976_k'] = round(h.loc[1976, 'nc'])
R['years_net_emigration_1925_1993'] = int((h.loc[1925:1993, 'nm'] < 0).sum())
R['years_with_data_1925_1993'] = int(h.loc[1925:1993, 'nm'].notna().sum())
R['first_year_nm_exceeds_nc_since_1994'] = int(h.loc[1994:][h.loc[1994:, 'nm'] > h.loc[1994:, 'nc']].index.min())

# --- Figure 3: average annual growth by decade, split into natural change and net migration (1951-2025 + projected)
per = [(1951, 1961), (1961, 1971), (1971, 1981), (1981, 1991), (1991, 2001), (2001, 2011), (2011, 2021), (2021, 2025)]
rows = []
for a, b in per:
    s = h.loc[a + 1:b]; n = b - a
    rows.append(dict(label=f'{a}–{str(b)[2:]}', nc=s.nc.sum() / n, nm=s.nm.sum() / n,
                     other=(h.loc[b, 'pop'] - h.loc[a, 'pop'] - s.nc.sum() - s.nm.sum()) / n, proj=False))
for a, b in [(2025, 2035), (2035, 2045), (2045, 2055), (2055, 2065), (2065, 2075)]:
    s = c.loc[a + 1:b]; n = b - a
    rows.append(dict(label=f'{a}–{str(b)[2:]}', nc=s['Natural Change'].sum() / n, nm=s['Net migration'].sum() / n, other=0, proj=True))
dec = pd.DataFrame(rows)
fig, ax = plt.subplots(figsize=(9, 4.4)); x = np.arange(len(dec))
al = np.where(dec.proj, .45, 1)
for i, r in dec.iterrows():
    ax.bar(i, r.nc, color=C3, alpha=al[i], width=.7, label='Natural change' if i == 0 else None)
    base = max(r.nc, 0) if r.nm > 0 else min(r.nc, 0)
    ax.bar(i, r.nm, bottom=base, color=PU, alpha=al[i], width=.7, label='Net international migration' if i == 0 else None)
    ax.plot(i, r.nc + r.nm + r.other, 'k_', ms=18, mew=2, label='Total change (incl. other)' if i == 0 else None)
ax.axhline(0, color='k', lw=.6); ax.set_xticks(x); ax.set_xticklabels(dec.label, rotation=45, ha='right', fontsize=8.5)
ax.axvline(7.5, color=GR, lw=.6); ax.text(7.6, ax.get_ylim()[1] * .9, 'Principal projection →', fontsize=8, color=GR)
ax.set_ylabel('Thousands a year, average'); ax.legend(fontsize=8.5, loc='upper left')
ax.set_title('Where UK population growth came from, average a year by decade', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_decades.png'); plt.close()
for _, r in dec.iterrows():
    R[f'dec_{r.label}_nc_k'] = round(r.nc); R[f'dec_{r.label}_nm_k'] = round(r.nm)
s1 = h.loc[1952:1991]; s2 = h.loc[2002:2025]
R['share_growth_from_nm_1951_91_pct'] = round(100 * s1.nm.sum() / (h.loc[1991, 'pop'] - h.loc[1951, 'pop']))
R['share_growth_from_nm_2001_25_pct'] = round(100 * s2.nm.sum() / (h.loc[2025, 'pop'] - h.loc[2001, 'pop']))
R['nm_sum_2001_25_m'] = round(s2.nm.sum() / 1e3, 1); R['nc_sum_2001_25_m'] = round(s2.nc.sum() / 1e3, 1)
R['growth_2001_25_m'] = round((h.loc[2025, 'pop'] - h.loc[2001, 'pop']) / 1e3, 1)

# --- Figure 4: successive projections against the estimates
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.plot(h.loc[2010:2025].index, h.loc[2010:2025, 'pop'] / 1e3, color='k', lw=2.2, label='Estimates')
for b, col in zip([2016, 2018, 2022, 2024], [GO, C2, C3, C1]):
    q = vint[(vint.base == b) & (vint.year <= 2075)]
    ax.plot(q.year, q['pop'] / 1e3, color=col, lw=1.5, label=f'{b}-based principal projection')
    R[f'vintage_{b}_2050_m'] = round(q.loc[q.year == 2050, 'pop'].item() / 1e3, 1)
    if (q.year == 2025).any(): R[f'vintage_{b}_2025_m'] = round(q.loc[q.year == 2025, 'pop'].item() / 1e3, 2)
ax.set_xlim(2010, 2075); ax.set_ylabel('Million people'); ax.legend(fontsize=8.5, loc='upper left')
ax.set_title('Four successive ONS projections of the UK population', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_vintages.png'); plt.close()
R['pop_2025_estimate_m'] = round(h.loc[2025, 'pop'] / 1e3, 2)
# natural change in the fertility variants (births and deaths sheets of the open data files)
for k in ['hpp', 'rpp', 'hhh']:
    f = f'data/npp2024/uk_{k}_machine_readable.xlsx'
    nc = pd.read_excel(f, sheet_name='Births').iloc[:, 2:].sum() - pd.read_excel(f, sheet_name='Deaths').iloc[:, 2:].sum()
    nc.index = [int(str(i)[-4:]) for i in nc.index]
    neg = nc[nc < 0]
    R[f'{k}_first_negative_nc_year'] = int(neg.index.min()) if len(neg) else None
    tf = pd.read_excel(f, sheet_name='Fertility_assumptions').iloc[:, 2:].sum() / 1000
    R[f'{k}_tfr_2050'] = round(tf['2049 - 2050'], 2)
save('part1_results.json', R)
