"""Part 4: migration in and out. Long-run flows, the recent surge and fall by nationality and reason, ages of migrants,
and how the official estimates have been revised."""
from style import *
from common import *
import re, os, warnings; warnings.filterwarnings('ignore')
OUTD = OUT + 'population-4-migration/'
os.makedirs(OUTD, exist_ok=True)
R = {}
def per(s):
    """'YE Jun 26 P R' -> (2026.5 as float, 'YE Jun 26')."""
    m = re.match(r'YE (\w{3}) (\d{2})', str(s).strip())
    if not m: return np.nan
    mon = {'Mar': .25, 'Jun': .5, 'Sep': .75, 'Dec': 1.0}[m.group(1)]
    return 2000 + int(m.group(2)) + mon   # end of the rolling year
t1 = pd.read_csv(D + 'ltim_1.csv'); t1.columns = ['flow', 'period', 'all', 'british', 'eu', 'noneu']
t1['t'] = t1.period.map(per); t1['lab'] = t1.period.str.extract(r'(YE \w{3} \d{2})')[0]
w = t1.pivot_table(index='lab', columns='flow', values='all', aggfunc='first'); w['t'] = w.index.map(per); w = w.sort_values('t')
R['latest_period'] = w.index[-1]
for k, c in [('imm', 'Immigration'), ('emig', 'Emigration'), ('net', 'Net migration')]:
    R[f'{k}_latest_k'] = round(w[c].iloc[-1] / 1e3); R[f'{k}_peak_k'] = round(w[c].max() / 1e3); R[f'{k}_peak_period'] = w[c].idxmax()
R['net_YE_Jun_12_k'] = round(w.loc['YE Jun 12', 'Net migration'] / 1e3)
R['net_YE_Dec_19_k'] = round(w.loc['YE Dec 19', 'Net migration'] / 1e3)
R['net_YE_Jun_21_k'] = round(w.loc['YE Jun 21', 'Net migration'] / 1e3)
R['net_fall_from_peak_pct'] = round(100 * (1 - w['Net migration'].iloc[-1] / w['Net migration'].max()))
nat = t1[t1.flow == 'Net migration'].set_index('lab')
for k in ['british', 'eu', 'noneu']:
    R[f'net_{k}_latest_k'] = round(nat[k].iloc[-1] / 1e3); R[f'net_{k}_YE_Jun_16_k'] = round(nat.loc['YE Jun 16', k] / 1e3)
    R[f'net_{k}_peak_k'] = round(nat[k].max() / 1e3); R[f'net_{k}_peak_period'] = nat[k].idxmax()
R['net_eu_min_k'] = round(nat.eu.min() / 1e3); R['net_eu_min_period'] = nat.eu.idxmin()
R['net_british_min_k'] = round(nat.british.min() / 1e3)
R['british_net_negative_all_periods'] = bool((nat.british < 0).all())

# ---- Figure 1: long-run flows 1855-2026
L = pd.read_csv(D + 'migration_long.csv').set_index('year')
fig, ax = plt.subplots(figsize=(9.5, 4.6))
q = L.loc[1855:2011]
ax.plot(q.index + .5, q.imm, color=C1, lw=1.5, label='Immigration'); ax.plot(q.index + .5, q.emig, color=C2, lw=1.5, label='Emigration')
ax.plot(q.index + .5, q.net, color='k', lw=1.8, label='Net migration')
jj = w[w.index.str.startswith('YE Jun')]
ax.plot(jj.t - .5, jj.Immigration / 1e3, color=C1, lw=1.5, ls='--'); ax.plot(jj.t - .5, jj.Emigration / 1e3, color=C2, lw=1.5, ls='--')
ax.plot(jj.t - .5, jj['Net migration'] / 1e3, color='k', lw=1.8, ls='--', label='ONS current estimates, years to June 2012–2026')
ax.axhline(0, color=GR, lw=.6); ax.set_ylabel('Thousands a year'); ax.set_xlim(1855, 2027); ax.set_ylim(-420, 1550)
for y, txt in [(1914, 'First World War'), (1939, 'Second World War: no estimates'), (1948, 'British Nationality Act 1948'),
               (1962, 'Commonwealth Immigrants Act 1962'), (2004, 'EU enlargement 2004'), (2021, 'Free movement ends 2021')]:
    ax.axvline(y, color=GR, lw=.7, ls=':'); ax.text(y + (.8 if y < 2010 else -.6), 1530, txt, rotation=90, fontsize=7, color=GR, va='top', ha='left' if y < 2010 else 'right')
ax.legend(fontsize=8, loc='upper left', bbox_to_anchor=(0.0, 0.93)); ax.set_title('UK long-term migration flows, 1855–2026', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_longrun.png'); plt.close()
R['emig_peak_pre1914_k'] = round(L.loc[1855:1914, 'emig'].max()); R['emig_peak_pre1914_year'] = int(L.loc[1855:1914, 'emig'].idxmax())
R['net_1913_k'] = round(L.loc[1913, 'net'])
R['net_1964_1993_mean_k'] = round(L.loc[1964:1993, 'net'].mean())
R['net_1994_2003_mean_k'] = round(L.loc[1994:2003, 'net'].mean()); R['net_2004_2011_mean_k'] = round(L.loc[2004:2011, 'net'].mean())
R['net_british_1964_2016_mean_k'] = round(L.loc[1964:2016, 'net_uk'].mean())
R['years_british_net_emigration_1964_2016'] = int((L.loc[1964:2016, 'net_uk'] < 0).sum()); R['years_1964_2016'] = int(L.loc[1964:2016, 'net_uk'].notna().sum())

# ---- Figure 2: the recent surge and fall, by nationality
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
a1.plot(w.t, w.Immigration / 1e3, color=C1, lw=2, label='Immigration'); a1.plot(w.t, w.Emigration / 1e3, color=C2, lw=2, label='Emigration')
a1.plot(w.t, w['Net migration'] / 1e3, color='k', lw=2.2, label='Net migration'); a1.axhline(0, color=GR, lw=.6)
a1.set_ylabel('Thousands, rolling year'); a1.legend(fontsize=8.5); a1.set_title('All nationalities', fontsize=10.5, loc='left')
n2 = nat.copy(); n2['t'] = n2.index.map(per); n2 = n2.sort_values('t')
for k, lab, col in [('british', 'British', GR), ('eu', 'EU+', C3), ('noneu', 'Non-EU+', PU)]:
    a2.plot(n2.t, n2[k] / 1e3, color=col, lw=2, label=lab)
a2.axhline(0, color='k', lw=.6); a2.set_ylabel('Net migration, thousands, rolling year'); a2.legend(fontsize=8.5)
a2.set_title('Net migration by nationality', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_recent.png'); plt.close()

# ---- Figure 3: non-EU+ immigration by reason
t4 = pd.read_csv(D + 'ltim_4b.csv'); t4 = t4.rename(columns={t4.columns[0]: 'flow', t4.columns[1]: 'period'})
t4 = t4[t4.flow == 'Immigration'].copy(); t4['lab'] = t4.period.str.extract(r'(YE \w{3} \d{2})')[0]; t4['t'] = t4.lab.map(per)
cols = {c: c for c in t4.columns}
def col(s): return [c for c in t4.columns if c.replace('\n', ' ').strip().startswith(s)][0]
parts = [('Work: Main applicant', 'Work, main applicant', C1), ('Work: Dependant', 'Work, dependants', '#7fa7d9'),
         ('Study: Main applicant', 'Study, main applicant', C2), ('Study: Dependant', 'Study, dependants', '#efa57f'),
         ('Family', 'Family', C3), ('All Humanitarian', 'Humanitarian (incl. BN(O), Ukraine)', PU)]
fig, ax = plt.subplots(figsize=(9.5, 4.4)); base = np.zeros(len(t4)); t4 = t4.sort_values('t')
for k, lab, c in parts:
    v = pd.to_numeric(t4[col(k)], errors='coerce').fillna(0).values / 1e3
    ax.fill_between(t4.t, base, base + v, color=c, alpha=.85, label=lab, lw=0); base = base + v
    R[f'noneu_imm_{lab}_peak_k'] = round(v.max()); R[f'noneu_imm_{lab}_peak_period'] = t4.lab.iloc[int(v.argmax())]
    R[f'noneu_imm_{lab}_latest_k'] = round(v[-1])
tot = pd.to_numeric(t4[col('All reasons')], errors='coerce').values / 1e3
ax.plot(t4.t, tot, color='k', lw=1.5, label='All reasons (incl. other)')
R['noneu_imm_peak_k'] = round(tot.max()); R['noneu_imm_peak_period'] = t4.lab.iloc[int(tot.argmax())]; R['noneu_imm_latest_k'] = round(tot[-1])
ax.set_ylabel('Thousands, rolling year'); ax.legend(fontsize=8, loc='upper left')
ax.set_title('Immigration of non-EU+ nationals by reason', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_reasons.png'); plt.close()

# ---- Figure 4: ages of migrants compared with the resident population (latest year)
ages = ['Under 16', '16 - 24', '25 - 34', '35 - 44', '45 - 54', '55 - 64', '65+']
tot_imm = np.zeros(7); tot_emi = np.zeros(7); latest = None
for s in ['7a', '7b', '7c', '7d']:
    d = pd.read_csv(D + f'ltim_{s}.csv'); d.columns = [c.replace('\n', ' ') for c in d.columns]
    d['lab'] = d.Period.astype(str).str.extract(r'(YE \w{3} \d{2})')[0]
    latest = latest or sorted(set(d.lab.dropna()), key=per)[-1]
    for flow, acc in [('Immigration', tot_imm), ('Emigration', tot_emi)]:
        r = d[(d.Flow == flow) & (d.lab == latest)]
        if len(r): acc += np.array([pd.to_numeric(r[f'All {a}'].iloc[0], errors='coerce') for a in ages])
pa = pd.read_csv(D + 'pop_uk_age.csv'); pa = pa[pa.year == 2025].groupby('age')['pop'].sum()
bins = [0, 16, 25, 35, 45, 55, 65, 200]; popg = np.array([pa.loc[bins[i]:bins[i + 1] - 1].sum() for i in range(7)])
fig, ax = plt.subplots(figsize=(9, 4)); xx = np.arange(7)
ax.bar(xx - .27, 100 * tot_imm / tot_imm.sum(), width=.27, color=C1, label=f'Immigrants ({latest})')
ax.bar(xx, 100 * tot_emi / tot_emi.sum(), width=.27, color=C2, label=f'Emigrants ({latest})')
ax.bar(xx + .27, 100 * popg / popg.sum(), width=.27, color=GR, label='UK population, mid-2025')
ax.set_xticks(xx); ax.set_xticklabels(ages); ax.set_xlabel('Age'); ax.set_ylabel('% of group'); ax.legend(fontsize=8.5)
ax.set_title('Age of migrants compared with the population', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_ages.png'); plt.close()
R['age_period'] = latest
R['imm_share_16_34_pct'] = round(100 * tot_imm[1:3].sum() / tot_imm.sum()); R['pop_share_16_34_pct'] = round(100 * popg[1:3].sum() / popg.sum())
R['imm_share_65p_pct'] = round(100 * tot_imm[6] / tot_imm.sum(), 1); R['pop_share_65p_pct'] = round(100 * popg[6] / popg.sum())
R['emig_share_16_34_pct'] = round(100 * tot_emi[1:3].sum() / tot_emi.sum())
R['imm_total_age_tables_k'] = round(tot_imm.sum() / 1e3)

# ---- Figure 5: revisions. Net migration as published in each edition of the provisional estimates
V = 'data/ltim_vintages/'; vint = {}
for f in sorted(os.listdir(V)):
    x = pd.ExcelFile(V + f)
    s = [s for s in x.sheet_names if s.strip() in ('1', 'Table 1', '1. LTIM by nationality')][0]
    d = pd.read_excel(x, sheet_name=s, header=None)
    h = d.index[d.iloc[:, 0].astype(str).str.strip().str.startswith('Flow')][0]
    d = d.iloc[h + 1:, :3]; d.columns = ['flow', 'period', 'all']
    d = d[d.flow.astype(str).str.strip().str.lower().str.startswith(('net', 'balance'))]
    m = d.period.astype(str).str.extract(r'YE (\w{3}) (?:20)?(\d{2})\b')
    d['lab'] = 'YE ' + m[0] + ' ' + m[1]
    vint[f[:7]] = d.set_index('lab')['all'].apply(pd.to_numeric, errors='coerce')
VV = pd.DataFrame(vint); VV['t'] = VV.index.map(per); VV = VV.sort_values('t')
fig, ax = plt.subplots(figsize=(9.5, 4.4))
cm = plt.cm.viridis(np.linspace(0, .9, len(vint)))
for (k, c) in zip(vint, cm):
    q = VV[k].dropna(); ax.plot(VV.loc[q.index, 't'], q / 1e3, color=c, lw=1.5 if k != '2026-11' else 2.6, marker='o', ms=2.5, label=f'Published {k}')
ax.set_ylabel('Net migration, thousands, rolling year'); ax.legend(fontsize=7.5, ncol=2, loc='upper left'); ax.set_xlim(2018, 2026.6)
ax.set_title('Each new edition has revised the past: net migration as published, 2022–2026', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_revisions.png'); plt.close()
VV.drop(columns='t').to_csv(D + 'ltim_net_vintages.csv')
for p in ['YE Jun 22', 'YE Dec 22', 'YE Jun 23']:
    r = VV.loc[p].drop('t').dropna()
    R[f'rev_{p}_first_k'] = round(r.iloc[0] / 1e3); R[f'rev_{p}_first_pub'] = r.index[0]
    R[f'rev_{p}_latest_k'] = round(r.iloc[-1] / 1e3); R[f'rev_{p}_max_k'] = round(r.max() / 1e3); R[f'rev_{p}_max_pub'] = r.idxmax()
# uncertainty interval in the latest edition
t2 = pd.read_excel('data/ltim_nov2026.xlsx', sheet_name='2', header=None)
h = t2.index[t2.iloc[:, 0].astype(str).str.startswith('Flow')][0]; t2 = t2.iloc[h + 1:, :5]; t2.columns = ['flow', 'period', 'est', 'lo', 'hi']
r = t2[(t2.flow.astype(str).str.startswith('Net')) & t2.period.astype(str).str.startswith('YE Jun 26')].iloc[0]
R['net_latest_lo_k'] = round(float(r.lo) / 1e3); R['net_latest_hi_k'] = round(float(r.hi) / 1e3)
# mid-year estimates of net international migration (consistent with population estimates)
c = pd.read_csv(D + 'components_mye.csv').set_index('year')
for y in [2019, 2022, 2023, 2024, 2025]: R[f'mye_net_{y}_k'] = round(c.loc[y, 'international_net'] / 1e3)
R['mye_net_2022_2025_sum_m'] = round(c.loc[2022:2025, 'international_net'].sum() / 1e6, 2)
save('part4_results.json', R)
