"""Part 2: births. Period and cohort fertility, the shift to later childbearing, a Bongaarts-Feeney tempo adjustment,
international comparison and parents' country of birth. England and Wales unless stated."""
from style import *
from common import *
import warnings; warnings.filterwarnings('ignore')
OUTD = OUT + 'population-2-births/'
import os; os.makedirs(OUTD, exist_ok=True)
X = 'data/'; R = {}

# ---- period TFR (E&W) from ONS Table 10, 1938-2025, and mean ages (Table 11)
a = pd.read_csv(D + 'asfr_ew.csv'); tfr = a.groupby('year').asfr.sum() * 5 / 1000
ma = pd.read_csv(D + 'meanage_ew.csv').set_index('year')
for y in [1938, 1947, 1964, 1977, 2001, 2010, 2012, 2020, 2024, 2025]: R[f'tfr_{y}'] = round(tfr[y], 2)
R['tfr_peak_year'] = int(tfr.idxmax()); R['tfr_peak'] = round(tfr.max(), 2)
R['tfr_min_year'] = int(tfr.idxmin()); R['tfr_min'] = round(tfr.min(), 2)
R['tfr_fall_2010_2025_pct'] = round(100 * (tfr[2025] / tfr[2010] - 1))
R['years_below_replacement_since'] = int(tfr[tfr >= 2.075].index.max() + 1)

# ---- cohort tables (ONS 'Fertility for those born in different years', 2024 edition)
def ct(sheet):
    d = pd.read_excel(X + 'cohort_fertility_2024.xlsx', sheet_name=sheet, header=None)
    h = d.index[d.iloc[:, 0].astype(str).str.startswith('Year of birth')][0]
    d = d.iloc[h + 1:].reset_index(drop=True)
    d = d[pd.to_numeric(d.iloc[:, 0], errors='coerce').notna()]
    return d.apply(pd.to_numeric, errors='coerce').set_index(0)
cum = ct('Table 1a'); cum.columns = list(range(16, 46)) + ['final'][:len(cum.columns) - 30]  # cumulative births by exact age
asf = ct('Table 4a'); asf.columns = [15] + list(range(16, 46))        # rates per 1,000 by age completed (15 = under 16)
p1 = ct('Table 2'); p1.columns = list(range(16, 46)) + ['final', 'childless']  # share with >=1 birth by exact age
dist = pd.read_excel(X + 'cohort_fertility_2024.xlsx', sheet_name='Table 3', header=None).iloc[9:]
dist.columns = ['cohort', 'age', 'c0', 'c1', 'c2', 'c3', 'c4p']; dist = dist[dist.age.astype(str) == 'Final'].apply(pd.to_numeric, errors='coerce').set_index('cohort')
cfr = cum[45].dropna()
R['cfr_1920'] = cfr[1920]; R['cfr_peak_cohort'] = int(cfr.idxmax()); R['cfr_peak'] = cfr.max()
for c in [1935, 1945, 1955, 1965, 1975, 1979]: R[f'cfr_{c}'] = cfr[c]
R['childless_1920'] = round(p1.childless[1920] * 100); R['childless_1945'] = round(p1.childless[1945] * 100)
R['childless_1970'] = round(p1.childless[1970] * 100); R['childless_1979'] = round(p1.childless[1979] * 100)
R['childless_max_cohort'] = int(p1.childless.idxmax()); R['childless_max'] = round(p1.childless.max() * 100)
for c in [1935, 1945, 1979]:
    for k in ['c0', 'c1', 'c2', 'c3', 'c4p']: R[f'dist_{c}_{k}'] = dist.loc[c, k]
# women born in 1990: births by 34 compared with earlier cohorts at the same age
for c in [1960, 1970, 1980, 1990]: R[f'cum34_{c}'] = cum.loc[c, 34] if 34 in cum.columns else None

# ---- period single-age rates from cohort tables: year Y, age a, cohort Y - a
years = range(1966, 2025)
rows = []
for Y in years:
    tot, first = {}, {}
    for aa in range(15, 46):
        c = Y - aa
        if c not in asf.index: continue
        tot[aa] = asf.loc[c, aa] / 1000
        if aa == 15: first[aa] = p1.loc[c, 16]
        elif aa < 45: first[aa] = p1.loc[c, aa + 1] - p1.loc[c, aa]
        else: first[aa] = 0
    tot, first = pd.Series(tot).fillna(0), pd.Series(first).fillna(0)
    hi = (tot - first).clip(lower=0)
    m = lambda s: ((s.index + .5) * s).sum() / s.sum()
    rows.append(dict(year=Y, tfr=tot.sum(), tfr1=first.sum(), tfrh=hi.sum(), mab=m(tot), mab1=m(first), mabh=m(hi)))
P = pd.DataFrame(rows).set_index('year')
# Bongaarts-Feeney (1998): adjusted TFR_i = TFR_i / (1 - r_i), r_i = annual change in mean age at birth of order i
for k in ['1', 'h']:
    r = (P[f'mab{k}'].shift(-1) - P[f'mab{k}'].shift(1)) / 2
    P[f'r{k}'] = r.rolling(3, center=True).mean()
P['tfr_bf'] = P.tfr1 / (1 - P.r1) + P.tfrh / (1 - P.rh)
P.round(4).to_csv(D + 'period_fertility_from_cohorts.csv')
R['check_tfr_2024_from_cohorts'] = round(P.loc[2024, 'tfr'], 2)
R['mab1_1970'] = round(P.loc[1970, 'mab1'], 1); R['mab1_2024'] = round(P.loc[2024, 'mab1'], 1)
R['tfr1_1970'] = round(P.loc[1970, 'tfr1'], 2); R['tfr1_2024'] = round(P.loc[2024, 'tfr1'], 2)
for span in [(1975, 1999), (2000, 2009), (2010, 2019), (2015, 2022)]:
    s = P.loc[span[0]:span[1]].dropna()
    R[f'bf_{span[0]}_{span[1]}'] = round(s.tfr_bf.mean(), 2); R[f'obs_{span[0]}_{span[1]}'] = round(s.tfr.mean(), 2)
    R[f'r1_{span[0]}_{span[1]}'] = round(s.r1.mean(), 3)
R['bf_last_year'] = int(P.tfr_bf.dropna().index.max()); R['bf_last'] = round(P.tfr_bf.dropna().iloc[-1], 2)
R['obs_last'] = round(P.tfr.loc[R['bf_last_year']], 2)

# ---- Figure 1: period TFR 1938-2025 and completed cohort fertility
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.plot(tfr.index, tfr, color=C1, lw=2, label='Period total fertility rate (TFR)')
mac = ma['all']  # place each cohort at the year its women were, on average, giving birth
ax.plot(cfr.index + 29, cfr, color=C2, lw=2, ls='--', label='Completed family size of women born 29 years earlier')
ax.axhline(2.075, color=GR, lw=1, ls=':'); ax.text(1939, 2.10, 'Replacement level, about 2.07', fontsize=8, color=GR)
for y, dy in [(1947, .08), (1964, .07), (1977, -.15), (2001, -.13), (2012, .07), (2025, -.13)]:
    ax.annotate(f'{y}: {tfr[y]:.2f}', (y, tfr[y]), (y - 4, tfr[y] + dy), fontsize=8)
ax.set_ylim(1.2, 3.1); ax.set_xlim(1937, 2027); ax.set_ylabel('Children per woman'); ax.legend(loc='upper right', fontsize=8.5)
ax.set_title('Fertility in England and Wales: period and cohort', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_tfr.png'); plt.close()

# ---- Figure 2: age-specific fertility rates and mean age
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
cols = {'Under 20': GR, '20 to 24': C2, '25 to 29': GO, '30 to 34': C3, '35 to 39': C1, '40 and over': PU}
for k, col in cols.items():
    q = a[a.age == k].sort_values('year'); a1.plot(q.year, q.asfr, color=col, lw=1.6, label=k)
a1.set_ylabel('Births per 1,000 women in the age group'); a1.legend(fontsize=8, title="Mother's age", title_fontsize=8)
a1.set_title('Age-specific fertility rates', fontsize=10.5, loc='left')
a2.plot(ma.index, ma['all'], color='k', lw=2, label='All births'); a2.plot(ma.index, ma.b1, color=C1, lw=1.6, label='First births')
a2.plot(ma.index, ma.b2, color=C3, lw=1.3, label='Second births'); a2.plot(ma.index, ma.father, color=C2, lw=1.3, ls='--', label='Fathers, all births')
a2.set_ylabel('Standardised mean age, years'); a2.legend(fontsize=8); a2.set_title('Mean age of parents', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_ages.png'); plt.close()
g = a.pivot(index='year', columns='age', values='asfr')
for k in cols: 
    R[f'asfr_{k}_1990'] = g.loc[1990, k]; R[f'asfr_{k}_2025'] = g.loc[2025, k]
R['asfr_peak_group_2025'] = g.loc[2025, list(cols)].idxmax(); R['asfr_peak_group_1990'] = g.loc[1990, list(cols)].idxmax()
R['asfr_under20_peak'] = g['Under 20'].max(); R['asfr_under20_peak_year'] = int(g['Under 20'].idxmax())
R['meanage_1974'] = ma.loc[1974, 'all']; R['meanage_2025'] = ma.loc[2025, 'all']; R['meanage_min_year'] = int(ma['all'].idxmin()); R['meanage_min'] = ma['all'].min()
R['meanage_b1_1974'] = ma.loc[1974, 'b1']; R['meanage_b1_2025'] = ma.loc[2025, 'b1']; R['meanage_father_2025'] = ma.loc[2025, 'father']

# ---- Figure 3: tempo adjustment
fig, ax = plt.subplots(figsize=(9, 4.2)); q = P.loc[1968:2023]
ax.plot(q.index, q.tfr, color=C1, lw=2, label='Observed period TFR')
ax.plot(q.index, q.tfr_bf, color=C2, lw=2, label='Tempo-adjusted TFR (Bongaarts–Feeney, by birth order)')
ax.plot(q.index, q.tfr1, color=C1, lw=1.2, ls=':', label='Observed first-birth TFR')
ax.plot(q.index, q.tfr1 / (1 - q.r1), color=C2, lw=1.2, ls=':', label='Tempo-adjusted first-birth TFR')
ax.axhline(2.075, color=GR, lw=1, ls=':'); ax.set_ylabel('Children per woman'); ax.legend(fontsize=8.5, loc='center left', bbox_to_anchor=(0.01, 0.42))
ax.set_title('How much of the fall is postponement? England and Wales', fontsize=11, loc='left'); ax.set_ylim(.5, 2.6)
fig.tight_layout(); fig.savefig(OUTD + 'fig_tempo.png'); plt.close()

# ---- Figure 4: cohort completed fertility, childlessness and family size
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
a1.plot(cfr.index, cfr, color=C1, lw=2, label='Average children by age 45'); a1.set_ylabel('Children per woman', color=C1)
b1 = a1.twinx(); b1.plot(p1.index, p1.childless * 100, color=C2, lw=2, label='Childless at 45 (%)'); b1.set_ylabel('% childless', color=C2)
b1.spines['right'].set_visible(True); a1.set_xlabel('Year of birth of woman'); b1.grid(False)
a1.set_title('Completed fertility by year of birth', fontsize=10.5, loc='left')
sel = [1925, 1935, 1945, 1955, 1965, 1975, 1979]; bottom = np.zeros(len(sel))
for k, lab, col in [('c0', 'None', GR), ('c1', 'One', GO), ('c2', 'Two', C3), ('c3', 'Three', C1), ('c4p', 'Four or more', PU)]:
    v = dist.loc[sel, k].values; a2.bar([str(s) for s in sel], v, bottom=bottom, color=col, label=lab); bottom += v
a2.set_ylabel('% of women'); a2.legend(fontsize=8, loc='upper left', bbox_to_anchor=(1, 1), title='Children'); a2.set_xlabel('Year of birth of woman')
a2.set_title('Family size at 45', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_cohorts.png'); plt.close()

# ---- Figure 5: international comparison (OWID, UN WPP 2024)
o = pd.read_csv(D + 'owid_children-born-per-woman.csv')
fig, ax = plt.subplots(figsize=(9, 4.4))
pal = {'United Kingdom': ('k', 2.4), 'France': (C1, 1.3), 'Germany': (GO, 1.3), 'Italy': (C3, 1.3), 'Spain': (C2, 1.3),
       'Sweden': (PU, 1.3), 'United States': (RD, 1.3), 'Japan': (GR, 1.3), 'South Korea': ('#5aa9d6', 1.3)}
vu = pd.read_csv(D + 'vital_uk.csv').set_index('year').tfr_uk.dropna()
for k, (col, lw) in pal.items():
    if k == 'United Kingdom':
        q = vu.loc[1950:]; ax.plot(q.index, q, color=col, lw=lw, label='United Kingdom (ONS)')
        ax.plot(tfr.loc[2021:].index, tfr.loc[2021:], color=col, lw=1.6, ls='--', label='England and Wales (ONS), 2021–25')
        continue
    q = o[(o.entity == k) & (o.year >= 1950)]; ax.plot(q.year, q.fertility_rate_hist, color=col, lw=lw, label=k)
    R[f'owid_tfr_{k}_{int(q.year.max())}'] = round(q.fertility_rate_hist.iloc[-1], 2)
R['tfr_uk_ons_2021'] = vu[2021]; R['tfr_uk_ons_1964'] = vu[1964]
R['owid_last_year'] = int(o.year.max())
ax.axhline(2.075, color=GR, lw=1, ls=':'); ax.set_ylabel('Children per woman'); ax.legend(fontsize=8, ncol=3, loc='upper right')
ax.set_title('Total fertility rate, 1950 onwards: the UK and comparators', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_international.png'); plt.close()

# ---- Figure 6: parents' country of birth
t4 = pd.read_excel(X + 'births_parentscob_2025.xlsx', sheet_name='Table_4', header=None)
hdr = t4.iloc[5]; body = t4.iloc[6:14].set_index(0)
pct = {int(str(h)[:4]): body[i] for i, h in enumerate(hdr) if 'Percent' in str(h)}
pct = pd.DataFrame(pct).T.apply(pd.to_numeric, errors='coerce').sort_index()
one_or_both = pct[['Mother and father non-UK-born', 'Mother non-UK-born, father born in the UK',
                   'Mother non-UK-born, father not recorded or not stated', 'Mother born in the UK, father non-UK-born']].sum(axis=1)
mother = pct[['Mother and father non-UK-born', 'Mother non-UK-born, father born in the UK', 'Mother non-UK-born, father not recorded or not stated']].sum(axis=1)
t7 = pd.read_excel(X + 'births_parentscob_2025.xlsx', sheet_name='Table_7', header=None).iloc[6:].set_index(0)
t7.columns = [2001, 2011, 2021]; t7 = t7.apply(pd.to_numeric, errors='coerce')
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
a1.plot(one_or_both.index, one_or_both, color=PU, lw=2, label='One or both parents born outside the UK')
a1.plot(mother.index, mother, color=C1, lw=2, label='Mother born outside the UK')
a1.set_ylabel('% of live births'); a1.legend(fontsize=8.5, loc='lower right'); a1.set_ylim(20, 45)
a1.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
a1.set_title("Births by parents' country of birth", fontsize=10.5, loc='left')
grp = ['UK', 'Total outside United Kingdom', 'EU', 'Poland', 'Romania', 'India', 'Pakistan', 'Bangladesh', 'Nigeria']
grp = [g for g in grp if g in t7.index]; xx = np.arange(len(grp))
for j, (y, col) in enumerate([(2001, GR), (2011, C1), (2021, C2)]):
    a2.bar(xx + (j - 1) * .27, t7.loc[grp, y], width=.27, color=col, label=str(y))
a2.set_xticks(xx); a2.set_xticklabels(['UK-born' if g == 'UK' else 'All non-UK-born' if g.startswith('Total') else g for g in grp], rotation=40, ha='right', fontsize=8.5)
a2.set_ylabel('TFR, children per woman'); a2.legend(fontsize=8); a2.set_title("TFR by mother's country of birth", fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_parents.png'); plt.close()
R['births_one_or_both_nonuk_2025_pct'] = round(one_or_both[2025], 1); R['births_one_or_both_nonuk_2008_pct'] = round(one_or_both[2008], 1)
R['births_mother_nonuk_2025_pct'] = round(mother[2025], 1); R['births_mother_nonuk_2008_pct'] = round(mother[2008], 1)
for g_ in grp:
    for y in [2001, 2011, 2021]: R[f'tfr_cob_{g_}_{y}'] = t7.loc[g_, y]
b = pd.read_csv(D + 'births_mother_cob.csv').set_index('year')
R['births_ew_2025'] = int(b.loc[2025, 'Total']); R['births_ew_2012_from_t10'] = int(a[(a.year == 2012)].births.sum())
R['births_uk_mother_2025'] = int(b.loc[2025, 'UK']); R['births_uk_mother_2012_approx'] = None
R['births_uk_mother_fall_2015_2025_pct'] = round(100 * (b.loc[2025, 'UK'] / b.loc[2015, 'UK'] - 1))
R['births_nonuk_mother_change_2015_2025_pct'] = round(100 * (b.loc[2025, 'Total outside United Kingdom'] / b.loc[2015, 'Total outside United Kingdom'] - 1))
save('part2_results.json', R)
