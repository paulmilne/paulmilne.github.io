"""Reduce the downloaded ONS, Bank of England and OWID files to tidy CSVs in data/derived/.
Run after get_data.sh. Every later script reads only data/derived/."""
import re, warnings, pandas as pd, numpy as np, openpyxl
warnings.filterwarnings('ignore')
D, O = 'data/', 'data/derived/'
import os; os.makedirs(O, exist_ok=True)
num = lambda s: pd.to_numeric(s, errors='coerce')

def table(f, sheet, header_row):
    d = pd.read_excel(D + f, sheet_name=sheet, header=None)
    d.columns = [str(c).strip() for c in d.iloc[header_row]]
    return d.iloc[header_row + 1:].reset_index(drop=True)

# 1. UK population, mid-1871 to mid-2025 (ONS)
t = table('ukpopulationestimates18382025.xlsx', 'Table 1', 1)
pop = pd.DataFrame({'year': t.iloc[:, 0].str.extract(r'(\d{4})')[0].astype(int), 'pop': num(t.iloc[:, 1])})
pop.sort_values('year').to_csv(O + 'pop_uk.csv', index=False)

# 2. UK births, deaths, TFR, infant mortality by calendar year, 1887-2021 (ONS vital statistics)
b = table('vital_statistics_uk.xlsx', '2', 5); dd = table('vital_statistics_uk.xlsx', '3', 5)
v = pd.DataFrame({'year': num(b['Year']), 'births': num(b.iloc[:, 1]), 'tfr_uk': num(b.iloc[:, 13]), 'tfr_ew': num(b.iloc[:, 14]),
                  'meanage_uk': num(b.iloc[:, 25])})
w = pd.DataFrame({'year': num(dd['Year']), 'deaths': num(dd.iloc[:, 1]), 'imr_uk': num(dd.iloc[:, 43]), 'imr_ew': num(dd.iloc[:, 44])})
v.merge(w, on='year', how='outer').dropna(subset=['year']).astype({'year': int}).sort_values('year').to_csv(O + 'vital_uk.csv', index=False)

# 3. UK components of change, mid-2011 to mid-2025 (ONS MYEB5)
wb = openpyxl.load_workbook(D + 'myebtablesuk20112025.xlsx', read_only=True)
rows = list(wb['MYEB5'].iter_rows(values_only=True)); hdr = rows[1]
uk = [r for r in rows if r[0] == 'K02000001'][0]
rec = {}
for h, x in zip(hdr, uk):
    m = re.match(r'(\w+?)_(\d{4})$', str(h))
    if m: rec.setdefault(int(m.group(2)), {})[m.group(1)] = x
comp = pd.DataFrame.from_dict(rec, orient='index').rename_axis('year').reset_index()
comp = comp.apply(num); comp.to_csv(O + 'components_mye.csv', index=False)
# UK population by sex and single year of age, mid-2011 to mid-2025 (MYEB4)
hdr4 = None; out = []
for i, r in enumerate(wb['MYEB4'].iter_rows(values_only=True)):
    if i == 1: hdr4 = r
    elif r[0] == 'K02000001': out.append(r)
a = pd.DataFrame(out, columns=[str(h) for h in hdr4])
a = a[['code', 'name', 'sex', 'age'] + [h for h in a.columns if h.startswith('population_')]]
a = a.melt(id_vars=['code', 'name', 'sex', 'age'], var_name='y', value_name='pop')
a['year'] = a.y.str[-4:].astype(int); a['age'] = num(a.age.astype(str).str.replace('+', ''))
a[['year', 'sex', 'age', 'pop']].to_csv(O + 'pop_uk_age.csv', index=False)

# 4. Long-run migration, UK, 1855-2016 (Bank of England millennium dataset, A19a and A20; ONS IPS/LTIM-based)
boe = D + '../../productivity/data/boe_millennium.xlsx'
m = pd.read_excel(boe, sheet_name='A19a. UK Migration flows', header=None).iloc[7:, [0, 1, 2, 3]]
m.columns = ['year', 'imm', 'emig', 'net']; m = m.apply(num).dropna(subset=['year'])
c = pd.read_excel(boe, sheet_name='A20. Migration by citizenship', header=None).iloc[5:, [0, 2, 3, 8, 9, 13]]
c.columns = ['year', 'imm_uk', 'imm_nonuk', 'emig_uk', 'emig_nonuk', 'net_uk']; c = c.apply(num)
m.merge(c, on='year', how='left').astype({'year': int}).to_csv(O + 'migration_long.csv', index=False)

# 5. ONS long-term international migration, provisional, year ending June 2026
def ltim(sheet):
    d = pd.read_excel(D + 'ltim_nov2026.xlsx', sheet_name=sheet, header=None)
    h = d.index[d.iloc[:, 0].astype(str).str.startswith(('Flow', 'Period'))][0]
    d.columns = [re.sub(r'\s*\[.*?\]|\n', ' ', str(x)).strip() for x in d.iloc[h]]
    return d.iloc[h + 1:].reset_index(drop=True)
for s in ['1', '4a', '4b', '5', '7a', '7b', '7c', '7d']: ltim(s).to_csv(O + f'ltim_{s}.csv', index=False)

# 6. Fertility, England and Wales: age-specific rates and mean age of mother 1938-2025; cohort fertility; mothers' country of birth
t = table('births_2025.xlsx', 'Table_10', 5)
t = t[(t.Parent == 'Mother') & t.Country.str.startswith('England, Wales') & ~t.iloc[:, 3].isin(['40 to 44', '45 and over'])]
pd.DataFrame({'year': num(t.Year), 'age': t.iloc[:, 3], 'births': num(t.iloc[:, 4]), 'asfr': num(t.iloc[:, 5])}).to_csv(O + 'asfr_ew.csv', index=False)
t = table('births_2025.xlsx', 'Table_11', 5); t = t[t.iloc[:, 2].astype(str).str.startswith('England, Wales')]
ma = pd.DataFrame({'year': num(t.Year)}); 
for i, k in zip(range(3, 9), ['all', 'b1', 'b2', 'b3', 'b4', 'father']): ma[k] = num(t.iloc[:, i])
ma.sort_values('year').to_csv(O + 'meanage_ew.csv', index=False)
t = table('cohort_fertility_2024.xlsx', 'Table 1a', 7)
t = t.rename(columns={t.columns[0]: 'cohort'}); t.columns = ['cohort'] + [str(int(float(re.findall(r'\d+', str(x))[0]))) for x in t.columns[1:]]
t.apply(num).dropna(subset=['cohort']).to_csv(O + 'cohort_cumfert_ew.csv', index=False)
t = table('births_parentscob_2025.xlsx', 'Table_1', 5); t = t.set_index(t.columns[0]).T.reset_index()
t = t.rename(columns={'index': 'year'}); t['year'] = num(t.year)
t[['year', 'Total', 'UK', 'Total outside United Kingdom', 'EU']].apply(num).to_csv(O + 'births_mother_cob.csv', index=False)

# 7. National life tables, UK, 1980-82 to 2022-24: mx, qx, ex by single year of age and sex
wb = pd.ExcelFile(D + 'nltuk.xlsx'); out = []
for s in [s for s in wb.sheet_names if re.match(r'\d{4}-\d{4}', s)]:
    d = pd.read_excel(wb, sheet_name=s, header=None).iloc[6:]
    for sex, off in [('M', 0), ('F', 7)]:
        x = d.iloc[:, off:off + 6].apply(num).dropna(); x.columns = ['age', 'mx', 'qx', 'lx', 'dx', 'ex']
        x['sex'] = sex; x['year'] = int(s[:4]) + 1; out.append(x)
pd.concat(out).to_csv(O + 'lifetables_uk.csv', index=False)

# 8. Our World in Data international series
keep = ['United Kingdom', 'France', 'Germany', 'Italy', 'Spain', 'Sweden', 'United States', 'Japan', 'South Korea', 'Canada']
for g in ['children-born-per-woman', 'life-expectancy', 'median-age']:
    d = pd.read_csv(D + f'owid_{g}.csv'); d[d.entity.isin(keep)].to_csv(O + f'owid_{g}.csv', index=False)

# 9. 2024-based national population projections: every variant, UK
z = D + 'npp2024/'; tot = []
for f in sorted(os.listdir(z)):
    if not f.endswith('_machine_readable.xlsx'): continue
    var = f.split('_')[1]
    p = pd.read_excel(z + f, sheet_name='Population')
    p = p.melt(id_vars=['Sex', 'Age'], var_name='year', value_name='pop'); p['age'] = num(p.Age.astype(str).str.extract(r'(\d+)')[0])
    p['year'] = p.year.astype(int)
    g = p.groupby('year').apply(lambda q: pd.Series({'pop': q['pop'].sum(), 'u16': q.loc[q.age < 16, 'pop'].sum(),
            'a16_64': q.loc[(q.age >= 16) & (q.age < 65), 'pop'].sum(), 'a65p': q.loc[q.age >= 65, 'pop'].sum(),
            'a85p': q.loc[q.age >= 85, 'pop'].sum(), 'median_age': np.interp(q['pop'].sum() / 2, q.groupby('age')['pop'].sum().cumsum(), q.groupby('age')['pop'].sum().index + .5)}))
    g['variant'] = var; tot.append(g.reset_index())
    if var == 'ppp':
        p[['Sex', 'age', 'year', 'pop']].to_csv(O + 'npp_ppp_pop.csv', index=False)
        for s in ['Fertility_assumptions', 'Mortality_assumptions', 'International_migration']:
            pd.read_excel(z + f, sheet_name=s).to_csv(O + f'npp_ppp_{s.lower()}.csv', index=False)
pd.concat(tot).to_csv(O + 'npp_variants.csv', index=False)
# components and TFR / life expectancy assumptions by variant, from each summary table
# earlier principal projections: total UK population by year
def summary_total(f):
    d = pd.read_excel(D + f, sheet_name='PERSONS', header=None)
    lab = d.iloc[:, 0].astype(str).str.strip().str.lower()
    r = d.index[lab == 'all ages'][0]
    h = max(i for i in range(r) if lab[i] in ('ages', 'age groups', 'ages groups'))
    yrs = num(pd.Series([str(x)[:4] for x in d.iloc[h, 1:]])); vals = num(d.iloc[r, 1:])
    return pd.DataFrame({'year': yrs.values, 'pop': vals.values}).dropna()
pp = []
for b, f in [(2016, 'ukpppsummary_2016.xls'), (2018, 'ukpppsummary_2018.xls'), (2022, 'ukpppsummary_2022.xlsx'), (2024, 'ukpppsummary_2024.xlsx')]:
    x = summary_total(f); x['base'] = b; pp.append(x)
pd.concat(pp).to_csv(O + 'npp_vintages.csv', index=False)
d = pd.read_excel(D + 'ukpppsummary_2024.xlsx', sheet_name='PERSONS', header=None).iloc[6:24]
d.to_csv(O + 'npp_ppp_components.csv', index=False, header=False)
print('done', sorted(os.listdir(O)))
