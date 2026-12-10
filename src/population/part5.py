"""Part 5: an ageing country. Age structure 1971-2100, dependency ratios, the oldest old, validation of the
cohort-component model (model.py) against ONS variants, and the data file for the interactive calculator."""
from style import *
from common import *
import model as M
import warnings; warnings.filterwarnings('ignore')
OUTD = OUT + 'population-5-ageing/'
import os; os.makedirs(OUTD, exist_ok=True)
R = {}
def spa(y):   # State Pension age at mid-year, current law: 66 to 67 between 2026 and 2028, 67 to 68 between 2044 and 2046
    return 66 if y <= 2026 else 66.5 if y == 2027 else 67 if y <= 2044 else 67.5 if y == 2045 else 68

# historical single-year ages, UK, 1971-2025 (90+ grouped)
t3 = pd.read_excel('data/ukpopulationestimates18382025.xlsx', sheet_name='Table 3', header=1)
t3['a'] = pd.to_numeric(t3.Age.astype(str).str.extract(r'(\d+)')[0], errors='coerce')
t3 = t3[t3.Age.astype(str) != 'All Ages']
H = {}
for c in [c for c in t3.columns if str(c).startswith('Mid-')]:
    y = int(c[4:]); H[y] = {s: t3[t3.Sex == s].set_index('a')[c].astype(float) for s in ['Males', 'Females', 'Persons']}
def ratios(t, y):
    sp = int(np.ceil(spa(y)))
    return dict(pop=t.sum(), oadr=1000 * t.loc[65:].sum() / t.loc[16:64].sum(), spa_ratio=1000 * t.loc[sp:].sum() / t.loc[16:sp - 1].sum(),
                a65p_share=100 * t.loc[65:].sum() / t.sum(), a85p=t.loc[85:].sum() if t.index.max() > 90 else np.nan,
                u16_share=100 * t.loc[:15].sum() / t.sum())
hist = pd.DataFrame({y: ratios(H[y]['Persons'], y) for y in H}).T.sort_index()
def spa_hist(y, s):
    # approximate State Pension age at mid-year: men 65 and women 60 to 2010; women's age rose to 65 by 2018; both rose to 66 by October 2020
    if y <= 2010: return 65 if s == 'Males' else 60
    if y <= 2018: return 65 if s == 'Males' else 60 + 5 * (y - 2010) / 8
    return {2019: 65.5, 2020: 65.75}.get(y, 66)
for y in H:
    num = sum(H[y][s].loc[int(np.ceil(spa_hist(y, s))):].sum() for s in ['Males', 'Females'])
    den = sum(H[y][s].loc[16:int(np.ceil(spa_hist(y, s))) - 1].sum() for s in ['Males', 'Females'])
    hist.loc[y, 'spa_ratio'] = 1000 * num / den
# ONS projections by variant, single year of age
def var_pop(v):
    p = pd.read_excel(f'data/npp2024/uk_{v}_machine_readable.xlsx', sheet_name='Population')
    p = p.melt(id_vars=['Sex', 'Age'], var_name='year', value_name='pop'); p['a'] = pd.to_numeric(p.Age.astype(str).str.extract(r'(\d+)')[0])
    p['year'] = p.year.astype(int); return p
V = {v: var_pop(v) for v in ['ppp', 'lpp', 'hpp', 'ppl', 'pph', 'ppz', 'php', 'plp']}
def var_ratios(v):
    p = V[v]; out = {}
    for y, q in p.groupby('year'):
        t = q.groupby('a')['pop'].sum(); r = ratios(t, y); r['a85p'] = t.loc[85:].sum(); out[y] = r
    return pd.DataFrame(out).T
VR = {v: var_ratios(v) for v in V}
for y in [1971, 1991, 2011, 2025]:
    R[f'oadr_{y}'] = round(hist.loc[y, 'oadr']); R[f'share65_{y}'] = round(hist.loc[y, 'a65p_share'], 1); R[f'shareu16_{y}'] = round(hist.loc[y, 'u16_share'], 1)
R['spa_ratio_2025'] = round(hist.loc[2025, 'spa_ratio'])
for y in [1971, 2010, 2020]: R[f'spa_ratio_{y}'] = round(hist.loc[y, 'spa_ratio'])
for y in [2035, 2050, 2075, 2100]:
    R[f'ppp_oadr_{y}'] = round(VR['ppp'].loc[y, 'oadr']); R[f'ppp_spa_ratio_{y}'] = round(VR['ppp'].loc[y, 'spa_ratio'])
    R[f'ppp_share65_{y}'] = round(VR['ppp'].loc[y, 'a65p_share'], 1); R[f'ppp_85p_{y}_m'] = round(VR['ppp'].loc[y, 'a85p'] / 1e6, 2)
    for v in ['lpp', 'hpp', 'ppl', 'pph', 'ppz', 'php', 'plp']: R[f'{v}_oadr_{y}'] = round(VR[v].loc[y, 'oadr'])
R['ppp_85p_2024_m'] = round(VR['ppp'].loc[2024, 'a85p'] / 1e6, 2)
R['ppp_over65_2025_m'] = round(V['ppp'].query('year==2025 and a>=65')['pop'].sum() / 1e6, 1)
R['ppp_over65_2050_m'] = round(V['ppp'].query('year==2050 and a>=65')['pop'].sum() / 1e6, 1)
R['ppp_16_64_2025_m'] = round(V['ppp'].query('year==2025 and a>=16 and a<65')['pop'].sum() / 1e6, 1)
R['ppp_16_64_2050_m'] = round(V['ppp'].query('year==2050 and a>=16 and a<65')['pop'].sum() / 1e6, 1)
R['ppp_100p_2025_k'] = round(V['ppp'].query('year==2025 and a>=100')['pop'].sum() / 1e3, 1)
R['ppp_100p_2075_k'] = round(V['ppp'].query('year==2075 and a>=100')['pop'].sum() / 1e3, 1)

# ---- Figure 1: pyramids
fig, axs = plt.subplots(1, 4, figsize=(11, 4.6), sharey=True)
def pyr(ax, m, f, title, ref=None):
    a = np.arange(len(m)); ax.barh(a, -m / 1e3, height=1, color=C1, alpha=.8, lw=0); ax.barh(a, f / 1e3, height=1, color=C2, alpha=.8, lw=0)
    if ref is not None:
        ax.step(-ref[0] / 1e3, a, color='k', lw=.6, where='mid'); ax.step(ref[1] / 1e3, a, color='k', lw=.6, where='mid')
    ax.set_title(title, fontsize=10, loc='left'); ax.set_xlim(-560, 560); ax.set_xticks([-500, -250, 0, 250, 500]); ax.set_xticklabels(['500', '250', '0', '250', '500'], fontsize=8)
    ax.axhline(65, color=GR, lw=.6, ls=':')
g = lambda d, s: d[s].reindex(range(0, 90)).fillna(0).values
pyr(axs[0], g(H[1971], 'Males'), g(H[1971], 'Females'), '1971')
pyr(axs[1], g(H[2025], 'Males'), g(H[2025], 'Females'), '2025', ref=(g(H[1971], 'Males'), g(H[1971], 'Females')))
for ax, y in zip(axs[2:], [2050, 2075]):
    q = V['ppp'][V['ppp'].year == y].groupby(['Sex', 'a'])['pop'].sum()
    pyr(ax, q['Males'].reindex(range(90)).values, q['Females'].reindex(range(90)).values, f'{y} (ONS principal)', ref=(g(H[2025], 'Males'), g(H[2025], 'Females')))
axs[0].set_ylabel('Age (0 to 89)'); fig.text(.5, .01, 'Thousands of people at each age: men (blue, left), women (orange, right). Black outline: the earlier pyramid.', ha='center', fontsize=8.5)
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(OUTD + 'fig_pyramids.png'); plt.close()

# ---- Figure 2: dependency ratios
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
a1.plot(hist.index, hist.oadr, color='k', lw=2, label='Estimates')
lab = {'ppp': ('Principal', C1, '-'), 'lpp': ('Low fertility', C2, '--'), 'hpp': ('High fertility', C3, '--'), 'ppz': ('Zero net migration', PU, ':'),
       'pph': ('High migration', GO, '-.'), 'php': ('High life expectancy', RD, '--')}
for v, (l, c, ls) in lab.items():
    q = VR[v].loc[2025:2100]; a1.plot(q.index, q.oadr, color=c, ls=ls, lw=1.5, label=l)
a1.set_ylabel('People aged 65+ per 1,000 aged 16–64'); a1.legend(fontsize=7.5, loc='upper left'); a1.set_xlim(1971, 2100)
a1.set_title('Old-age dependency ratio, UK', fontsize=10.5, loc='left')
a2.plot(hist.index, hist.spa_ratio, color='k', lw=2, label='Estimates')
q = VR['ppp'].loc[2025:2100]; a2.plot(q.index, q.spa_ratio, color=C1, lw=1.8, label='Principal projection, current law')
a2.plot(q.index, q.oadr, color=C1, lw=1, ls=':', label='For comparison: fixed age 65')
a2.set_ylabel('Above State Pension age per 1,000 of working age'); a2.legend(fontsize=7.5, loc='upper left'); a2.set_xlim(1971, 2100)
a2.set_title('Using the State Pension age (approximate before 2025)', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_dependency.png'); plt.close()

# ---- Figure 3: the oldest old, and median age internationally
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
y85 = {y: H[y]['Persons'].loc[85:].sum() for y in H}
a1.plot(list(y85), np.array(list(y85.values())) / 1e6, color='k', lw=2, label='Estimates (85+)')
q = VR['ppp'].loc[2025:2100]; a1.plot(q.index, q.a85p / 1e6, color=C1, lw=1.8, label='Principal projection')
for v, c in [('php', RD), ('plp', GR)]:
    q = VR[v].loc[2025:2100]; a1.plot(q.index, q.a85p / 1e6, color=c, lw=1.2, ls='--', label=lab.get(v, ('Low life expectancy',))[0])
a1.set_ylabel('Million people aged 85 and over'); a1.legend(fontsize=8); a1.set_title('The oldest old', fontsize=10.5, loc='left')
o = pd.read_csv(D + 'owid_median-age.csv')
for k, c, lw in [('United Kingdom', 'k', 2.2), ('Japan', GR, 1.3), ('Italy', C3, 1.3), ('Germany', GO, 1.3), ('France', C1, 1.3), ('United States', RD, 1.3), ('South Korea', '#5aa9d6', 1.3)]:
    q = o[o.entity == k].set_index('year'); est = q.iloc[:, 2].dropna(); pr = q.iloc[:, 3].dropna()
    a2.plot(est.index, est, color=c, lw=lw, label=k); a2.plot(pr.loc[:2075].index, pr.loc[:2075], color=c, lw=lw * .7, ls='--')
    R[f'median_{k}_2023'] = round(est.iloc[-1], 1) if len(est) else None
    R[f'median_{k}_2075'] = round(pr.loc[2075], 1) if 2075 in pr.index else None
a2.set_ylabel('Median age, years'); a2.legend(fontsize=7.5, ncol=2, loc='upper left'); a2.set_title('Median age (dashed: UN projection)', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_oldest.png'); plt.close()
R['85p_1971_k'] = round(y85[1971] / 1e3); R['85p_2025_m'] = round(y85[2025] / 1e6, 2)

# ---- Model validation against ONS variants (scenario mode: long-run TFR, net migration, mortality improvement)
net_lr = {}
for v in ['ppp', 'ppl', 'pph']:
    i = pd.read_excel(f'data/npp2024/uk_{v}_machine_readable.xlsx', sheet_name='International_migration')
    net_lr[v] = i[i.Flow == 'Net']['2030 - 2031'].sum()
tfr_lr = {}
for v in ['ppp', 'lpp', 'hpp']:
    f = pd.read_excel(f'data/npp2024/uk_{v}_machine_readable.xlsx', sheet_name='Fertility_assumptions'); tfr_lr[v] = f['2049 - 2050'].sum() / 1000
scen = {'ppp': dict(tfr=tfr_lr['ppp'], net=net_lr['ppp'], improve=1.0), 'lpp': dict(tfr=tfr_lr['lpp'], net=net_lr['ppp'], improve=1.0),
        'hpp': dict(tfr=tfr_lr['hpp'], net=net_lr['ppp'], improve=1.0), 'ppl': dict(tfr=tfr_lr['ppp'], net=net_lr['ppl'], improve=1.0),
        'pph': dict(tfr=tfr_lr['ppp'], net=net_lr['pph'], improve=1.0)}
for v in scen: R[f'scen_{v}_tfr'] = round(scen[v]['tfr'], 2); R[f'scen_{v}_net_k'] = round(scen[v]['net'] / 1e3)
rows = []
out_ex, _ = M.project()
S_ex = M.summary(out_ex, spa)
for y in [2050, 2075, 2100]:
    R[f'exact_ppp_pop_{y}_m'] = round(S_ex.loc[y, 'pop'] / 1e6, 2)
    R[f'exact_ppp_err_{y}_pct'] = round(100 * (S_ex.loc[y, 'pop'] / VR['ppp'].loc[y, 'pop'] - 1), 2)
fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2))
names = {'ppp': 'Principal', 'lpp': 'Low fertility', 'hpp': 'High fertility', 'ppl': 'Low migration', 'pph': 'High migration'}
cols = {'ppp': C1, 'lpp': C2, 'hpp': C3, 'ppl': GR, 'pph': GO}
for v, sc in scen.items():
    out, _ = M.project(sc); S = M.summary(out, spa)
    q = VR[v].loc[2024:2100]
    axs[0].plot(q.index, q['pop'] / 1e6, color=cols[v], lw=1.2); axs[0].plot(S.index, S['pop'] / 1e6, color=cols[v], lw=2, ls='--', label=names[v])
    axs[1].plot(q.index, q.oadr, color=cols[v], lw=1.2); axs[1].plot(S.index, S.oadr, color=cols[v], lw=2, ls='--', label=names[v])
    for y in [2050, 2075, 2100]:
        rows.append(dict(variant=v, year=y, ons_pop=q.loc[y, 'pop'], model_pop=S.loc[y, 'pop'], ons_oadr=q.loc[y, 'oadr'], model_oadr=S.loc[y, 'oadr']))
axs[0].set_ylabel('Million people'); axs[0].set_title('Population: ONS (solid) and this model (dashed)', fontsize=10, loc='left'); axs[0].legend(fontsize=8)
axs[1].set_ylabel('65+ per 1,000 aged 16–64'); axs[1].set_title('Old-age dependency ratio', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_validation.png'); plt.close()
val = pd.DataFrame(rows); val['pop_err_pct'] = 100 * (val.model_pop / val.ons_pop - 1); val['oadr_err'] = val.model_oadr - val.ons_oadr
val.round(3).to_csv(D + 'model_validation.csv', index=False)
R['val_max_abs_pop_err_pct_2050'] = round(val[val.year == 2050].pop_err_pct.abs().max(), 1)
R['val_max_abs_pop_err_pct_2100'] = round(val[val.year == 2100].pop_err_pct.abs().max(), 1)
R['val_max_abs_oadr_err_2050'] = round(val[val.year == 2050].oadr_err.abs().max())
R['val_max_abs_oadr_err_2100'] = round(val[val.year == 2100].oadr_err.abs().max())
# what it takes to hold the old-age dependency ratio at today's level with migration alone (2050), and fertility alone
def oadr_2050(**kw):
    sc = dict(tfr=tfr_lr['ppp'], net=net_lr['ppp'], improve=1.0); sc.update(kw); out, _ = M.project(sc, end=2075); S = M.summary(out, spa)
    return S
target = hist.loc[2025, 'oadr']
lo, hi = 0, 3e6
for _ in range(40):
    mid = (lo + hi) / 2; S = oadr_2050(net=mid)
    if S.loc[2050, 'oadr'] > target: lo = mid
    else: hi = mid
S = oadr_2050(net=hi); R['net_to_hold_oadr_2050_k'] = round(hi / 1e3); R['pop_2050_if_hold_oadr_m'] = round(S.loc[2050, 'pop'] / 1e6, 1)
R['pop_2075_if_hold_oadr_2050_m'] = round(S.loc[2075, 'pop'] / 1e6, 1); R['oadr_2075_if_hold_2050'] = round(S.loc[2075, 'oadr'])
S = oadr_2050(tfr=2.1); R['oadr_2050_tfr21'] = round(S.loc[2050, 'oadr']); R['oadr_2075_tfr21'] = round(S.loc[2075, 'oadr'])
S = oadr_2050(); R['oadr_2050_scen_principal'] = round(S.loc[2050, 'oadr']); R['oadr_2075_scen_principal'] = round(S.loc[2075, 'oadr'])
S = oadr_2050(net=0); R['oadr_2050_net0'] = round(S.loc[2050, 'oadr'])

# ---- data for the JavaScript calculator
ex = M.export()
q = VR['ppp']; ex['ons'] = dict(years=list(map(int, q.loc[2024:2100].index)), pop=[round(x) for x in q.loc[2024:2100, 'pop']],
                                 oadr=[round(x, 1) for x in q.loc[2024:2100, 'oadr']])
ex['hist'] = dict(years=list(map(int, hist.index)), pop=[round(x) for x in hist['pop']], oadr=[round(x, 1) for x in hist.oadr])
ex['defaults'] = dict(tfr=round(tfr_lr['ppp'], 2), net=round(net_lr['ppp'] / 1e3) * 1000, improve=1.0)
open(OUTD + 'ageing.js', 'w').write('export const DATA = ' + json.dumps(ex, separators=(',', ':')) + ';\n' + open('ageing_template.js').read())
save('part5_results.json', R)
