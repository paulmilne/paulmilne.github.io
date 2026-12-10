"""Part 3: deaths and life expectancy. Long-run life expectancy, the post-2011 stall, international comparison,
inequality by area deprivation, and a Lee-Carter model fitted to UK national life tables."""
from style import *
from common import *
import warnings; warnings.filterwarnings('ignore')
OUTD = OUT + 'population-3-deaths/'
import os; os.makedirs(OUTD, exist_ok=True)
R = {}
lt = pd.read_csv(D + 'lifetables_uk.csv')      # year = middle year of the three-year period
e0 = lt[lt.age == 0].pivot(index='year', columns='sex', values='ex')
e65 = lt[lt.age == 65].pivot(index='year', columns='sex', values='ex')
owid = pd.read_csv(D + 'owid_life-expectancy.csv')
uk = owid[owid.entity == 'United Kingdom'].set_index('year').life_expectancy_0
v = pd.read_csv(D + 'vital_uk.csv').set_index('year')

# ---------- Figure 1: the long view
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
q = uk.loc[1850:]; a1.plot(q.index, q, color='k', lw=1.6, label='Both sexes (Our World in Data)')
a1.plot(e0.index, e0.F, color=C2, lw=1.6, label='Women (ONS life tables)'); a1.plot(e0.index, e0.M, color=C1, lw=1.6, label='Men (ONS life tables)')
a1.set_ylabel('Years'); a1.legend(fontsize=8); a1.set_title('Life expectancy at birth, UK', fontsize=10.5, loc='left')
q = v.imr_uk.dropna(); a2.semilogy(q.index, q, color=C3, lw=1.8)
a2.set_ylabel('Deaths under age 1 per 1,000 live births (log scale)'); a2.set_title('Infant mortality, UK', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_longrun.png'); plt.close()
for y in [1850, 1900, 1925, 1950, 2000]: R[f'e0_owid_{y}'] = round(uk[y], 1)
R['e0_owid_1918'] = round(uk[1918], 1)
R['imr_first_year'] = int(q.index.min()); R['imr_first'] = q.iloc[0]; R['imr_1925'] = q[1925]; R['imr_1950'] = q[1950]; R['imr_2021'] = q[2021]
for s in 'MF':
    for y in [1981, 2011, 2019, 2021, 2023]: R[f'e0_{s}_{y}'] = round(e0.loc[y, s], 2)
    for y in [1981, 2011, 2023]: R[f'e65_{s}_{y}'] = round(e65.loc[y, s], 2)
R['gap_FM_1981'] = round(e0.loc[1981, 'F'] - e0.loc[1981, 'M'], 1); R['gap_FM_2023'] = round(e0.loc[2023, 'F'] - e0.loc[2023, 'M'], 1)

# ---------- Figure 2: the stall
fig, axs = plt.subplots(1, 2, figsize=(10, 4.2))
for ax, s, col, name in [(axs[0], 'M', C1, 'Men'), (axs[1], 'F', C2, 'Women')]:
    ax.plot(e0.index, e0[s], color=col, lw=2, label='Observed (three-year life tables)')
    t = e0.loc[1981:2011, s]; b = np.polyfit(t.index, t.values, 1)
    yy = np.arange(1981, 2024); ax.plot(yy, np.polyval(b, yy), color=GR, ls='--', lw=1.3, label='1981–2011 trend continued')
    R[f'trend_gain_{s}_per_decade'] = round(b[0] * 10, 2)
    R[f'gain_{s}_2011_2019_per_decade'] = round((e0.loc[2019, s] - e0.loc[2011, s]) / 8 * 10, 2)
    R[f'shortfall_{s}_2019'] = round(np.polyval(b, 2019) - e0.loc[2019, s], 2); R[f'shortfall_{s}_2023'] = round(np.polyval(b, 2023) - e0.loc[2023, s], 2)
    ax.set_title(name, fontsize=10.5, loc='left'); ax.set_ylabel('Life expectancy at birth, years'); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUTD + 'fig_stall.png'); plt.close()

# ---------- Figure 3: international
fig, ax = plt.subplots(figsize=(9, 4.3))
pal = {'United Kingdom': ('k', 2.4), 'France': (C1, 1.3), 'Germany': (GO, 1.3), 'Italy': (C3, 1.3), 'Spain': (C2, 1.3),
       'Sweden': (PU, 1.3), 'United States': (RD, 1.3), 'Japan': (GR, 1.3), 'Canada': ('#5aa9d6', 1.3)}
for k, (col, lw) in pal.items():
    q = owid[(owid.entity == k) & (owid.year >= 1990)]; ax.plot(q.year, q.life_expectancy_0, color=col, lw=lw, label=k)
    R[f'e0_owid_{k}_2010'] = round(q.set_index('year').life_expectancy_0[2010], 1)
    R[f'e0_owid_{k}_2023'] = round(q.set_index('year').life_expectancy_0[2023], 1)
ax.set_ylabel('Years'); ax.legend(fontsize=8, ncol=3, loc='lower right'); ax.set_xlim(1990, 2023)
ax.set_title('Life expectancy at birth, both sexes, 1990–2023', fontsize=11, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_international.png'); plt.close()
w = owid[(owid.year.isin([2010, 2023])) & owid.entity.isin(pal)].pivot(index='entity', columns='year', values='life_expectancy_0')
R['rank_uk_2010'] = int((w[2010] > w.loc['United Kingdom', 2010]).sum() + 1); R['rank_uk_2023'] = int((w[2023] > w.loc['United Kingdom', 2023]).sum() + 1)
R['n_comparators'] = len(w)

# ---------- Figure 4: deprivation (England)
X = 'data/hle_imd_england.xlsx'
le = pd.read_excel(X, sheet_name='1', header=6); hl = pd.read_excel(X, sheet_name='4', header=None)
h4 = hl.index[hl.iloc[:, 0].astype(str).str.startswith('Period')][0]; hl.columns = hl.iloc[h4]; hl = hl.iloc[h4 + 1:]
le = le[(le['Age group'] == '<1')]; hl = hl[hl['Age group'] == '<1']
last = '2022 to 2024'
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2)); xx = np.arange(1, 11)
for j, (s, col) in enumerate([('Male', C1), ('Female', C2)]):
    l = le[(le.Period == last) & (le.Sex == s)].sort_values('IMD decile')
    hcol = [c for c in hl.columns if str(c).strip() == 'HLE'][0]
    hh = hl[(hl.Period == last) & (hl.Sex == s)].sort_values('IMD decile')
    a1.bar(xx + (j - .5) * .4, l.LE, width=.4, color=col, alpha=.35, label=f'{s}s: life expectancy')
    a1.bar(xx + (j - .5) * .4, pd.to_numeric(hh[hcol]), width=.4, color=col, label=f'{s}s: years in good health')
    R[f'imd_le_{s}_d1'] = l.LE.iloc[0]; R[f'imd_le_{s}_d10'] = l.LE.iloc[-1]
    R[f'imd_hle_{s}_d1'] = float(pd.to_numeric(hh[hcol]).iloc[0]); R[f'imd_hle_{s}_d10'] = float(pd.to_numeric(hh[hcol]).iloc[-1])
a1.set_xticks(xx); a1.set_xlabel('Deprivation decile (1 = most deprived)'); a1.set_ylabel('Years at birth'); a1.set_ylim(40, 90)
a1.legend(fontsize=7.5, loc='upper left'); a1.set_title('Life expectancy and healthy life expectancy, 2022–24', fontsize=10, loc='left')
sii = pd.read_excel(X, sheet_name='3', header=6); sii = sii[sii['Age group'] == '<1']
for s, col in [('Male', C1), ('Female', C2)]:
    q = sii[sii.Sex == s]; yrs = q.Period.str[:4].astype(int) + 1
    a2.plot(yrs, q.SII, color=col, lw=2, marker='o', ms=3, label=s + 's')
    R[f'sii_{s}_first'] = q.SII.iloc[0]; R[f'sii_{s}_last'] = q.SII.iloc[-1]; R['sii_first_period'] = q.Period.iloc[0]
a2.set_ylabel('Years'); a2.legend(fontsize=8); a2.set_title('Gap in life expectancy at birth across deprivation\n(slope index of inequality), England', fontsize=10, loc='left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_deprivation.png'); plt.close()

# ---------- Lee-Carter
def life_exp(m, age0=0):
    """Period life expectancy from single-year death rates m (ages 0..100, last age open)."""
    n = len(m); a = np.full(n, .5); a[0] = .1
    q = m / (1 + (1 - a) * m); q[-1] = 1; l = np.ones(n)
    for i in range(1, n): l[i] = l[i - 1] * (1 - q[i - 1])
    d = l * q; L = l - (1 - a) * d; L[-1] = l[-1] / m[-1]
    T = L[::-1].cumsum()[::-1]; return T[age0] / l[age0]
fit_years = range(1981, 2020); ages = np.arange(0, 101)
LC = {}
for s in 'MF':
    M = lt[lt.sex == s].pivot(index='age', columns='year', values='mx').loc[ages]
    lm = np.log(M[list(fit_years)].values)
    ax_ = lm.mean(axis=1); U, S, Vt = np.linalg.svd(lm - ax_[:, None], full_matrices=False)
    bx = U[:, 0] / U[:, 0].sum(); kt = S[0] * Vt[0] * U[:, 0].sum()
    R[f'lc_var_explained_{s}'] = round(100 * S[0] ** 2 / (S ** 2).sum(), 1)
    # second stage: re-estimate k_t so fitted life expectancy matches observed life expectancy each year
    def brentq(f, lo, hi, n=80):
        flo = f(lo)
        for _ in range(n):
            mid = (lo + hi) / 2; fm = f(mid)
            if (fm > 0) == (flo > 0): lo, flo = mid, fm
            else: hi = mid
        return (lo + hi) / 2
    obs = e0[s].loc[list(fit_years)].values
    kt2 = np.array([brentq(lambda k: life_exp(np.exp(ax_ + bx * k)) - o, kt.min() - 200, kt.max() + 200) for o in obs])
    drift = (kt2[-1] - kt2[0]) / (len(kt2) - 1); sig = np.std(np.diff(kt2) - drift, ddof=1)
    H = np.arange(1, 52); yrsP = 2019 + H
    kc = kt2[-1] + drift * H
    e0c = np.array([life_exp(np.exp(ax_ + bx * k)) for k in kc]); e65c = np.array([life_exp(np.exp(ax_ + bx * k), 65) for k in kc])
    rng = np.random.default_rng(1729); nsim = 2000
    se_drift = sig / np.sqrt(len(kt2) - 1)
    sims = kt2[-1] + (drift + se_drift * rng.standard_normal((nsim, 1))) * H + np.cumsum(sig * rng.standard_normal((nsim, len(H))), axis=1)
    lo, hi = np.percentile(sims, [97.5, 2.5], axis=0)   # k falling = mortality falling, so high k gives low e0
    e0lo = np.array([life_exp(np.exp(ax_ + bx * k)) for k in lo]); e0hi = np.array([life_exp(np.exp(ax_ + bx * k)) for k in hi])
    i11 = list(fit_years).index(2011); dS = (kt2[-1] - kt2[i11]) / (len(kt2) - 1 - i11)
    e0s = np.array([life_exp(np.exp(ax_ + bx * (kt2[-1] + dS * h))) for h in H])
    R[f'lc_short_e0_{s}_2050'] = round(e0s[list(yrsP).index(2050)], 1); R[f'lc_short_drift_{s}'] = round(dS, 2)
    LC[s] = dict(e0s=e0s, ax=ax_, bx=bx, kt=kt2, yrsP=yrsP, kc=kc, e0c=e0c, e0lo=e0lo, e0hi=e0hi, e65c=e65c, drift=drift, sig=sig)
    for y in [2023, 2030, 2049, 2050, 2070]:
        i = list(yrsP).index(y)
        R[f'lc_e0_{s}_{y}'] = round(e0c[i], 1); R[f'lc_e0_{s}_{y}_lo'] = round(e0lo[i], 1); R[f'lc_e0_{s}_{y}_hi'] = round(e0hi[i], 1)
    R[f'lc_e65_{s}_2050'] = round(e65c[list(yrsP).index(2050)], 1)
    R[f'lc_drift_{s}'] = round(drift, 2); R[f'lc_sigma_{s}'] = round(sig, 2)
    R[f'lc_mortality_decline_pct_{s}'] = round(100 * (1 - np.exp(drift * (bx * 1).sum() / len(bx))), 2)
    # implied average annual fall in death rates (mean over ages of b_x times drift)
    R[f'lc_avg_rate_fall_pct_{s}'] = round(-100 * drift * bx.mean(), 2)
    R[f'lc_obs_minus_proj_e0_{s}_2023'] = round(e0.loc[2023, s] - e0c[list(yrsP).index(2023)], 2)
    # fit 1981-2011 only, to show what the pre-stall trend implied
    kk = kt2[:31]; d2 = (kk[-1] - kk[0]) / 30
    R[f'lc_8111_e0_{s}_2023'] = round(life_exp(np.exp(ax_ + bx * (kt2[30] + d2 * 12))), 1)
# ONS 2024-based principal projection, life expectancy at birth
c = npp_components()
for s, k in [('M', 'EOLB males'), ('F', 'EOLB females')]:
    for y in [2030, 2050, 2070]: R[f'ons_e0_{s}_{y}'] = round(c.loc[y, k], 1)

fig, axs = plt.subplots(1, 3, figsize=(11, 3.8))
for s, col in [('M', C1), ('F', C2)]:
    L = LC[s]; lab = 'Men' if s == 'M' else 'Women'
    axs[0].plot(ages, L['ax'], color=col, lw=1.5, label=lab)
    axs[1].plot(ages, L['bx'], color=col, lw=1.5, label=lab)
    axs[2].plot(list(fit_years), L['kt'], color=col, lw=1.8, label=lab); axs[2].plot(L['yrsP'][:31], L['kc'][:31], color=col, ls='--', lw=1.2)
axs[0].set_title('$a_x$: average log death rate', fontsize=10, loc='left'); axs[0].set_xlabel('Age')
axs[1].set_title('$b_x$: how fast each age improves', fontsize=10, loc='left'); axs[1].set_xlabel('Age')
axs[2].set_title('$k_t$: mortality index (dashed: drift)', fontsize=10, loc='left'); axs[2].set_xlabel('Year')
for a_ in axs: a_.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUTD + 'fig_leecarter.png'); plt.close()

fig, axs = plt.subplots(1, 2, figsize=(10, 4.2))
for ax, s, col, k, name in [(axs[0], 'M', C1, 'EOLB males', 'Men'), (axs[1], 'F', C2, 'EOLB females', 'Women')]:
    L = LC[s]
    ax.plot(e0.index, e0[s], color='k', lw=2, label='Observed (ONS life tables)')
    ax.plot(L['yrsP'], L['e0c'], color=col, lw=2, label='Lee–Carter, fitted 1981–2019')
    ax.fill_between(L['yrsP'], L['e0lo'], L['e0hi'], color=col, alpha=.15, label='95% interval')
    ax.plot(L['yrsP'], L['e0s'], color=col, lw=1.4, ls=':', label='Lee–Carter, drift from 2011–2019 only')
    q = c.loc[2025:2070, k]; ax.plot(q.index, q, color=GR, lw=1.6, ls='--', label='ONS 2024-based principal projection')
    ax.set_xlim(1980, 2070); ax.set_title(name, fontsize=10.5, loc='left'); ax.set_ylabel('Life expectancy at birth, years'); ax.legend(fontsize=7.5, loc='upper left')
fig.tight_layout(); fig.savefig(OUTD + 'fig_projection.png'); plt.close()

# deaths: COVID excess in national data, ages at death
R['deaths_2019_k'] = round(v.deaths[2019] / 1e3); R['deaths_2020_k'] = round(v.deaths[2020] / 1e3); R['deaths_2021_k'] = round(v.deaths[2021] / 1e3)
R['e0_M_dip_2019_2021'] = round(e0.loc[2021, 'M'] - e0.loc[2019, 'M'], 2); R['e0_F_dip_2019_2021'] = round(e0.loc[2021, 'F'] - e0.loc[2019, 'F'], 2)
# modal age at death and share of deaths over 85 from the latest life table
for s in 'MF':
    d = lt[(lt.sex == s) & (lt.year == 2023)].set_index('age').dx
    R[f'modal_age_death_{s}_2023'] = int(d.loc[5:].idxmax()); R[f'share_dying_after_85_{s}_2023'] = round(d.loc[85:].sum() / d.sum() * 100)
    d = lt[(lt.sex == s) & (lt.year == 1981)].set_index('age').dx
    R[f'modal_age_death_{s}_1981'] = int(d.loc[5:].idxmax()); R[f'share_dying_after_85_{s}_1981'] = round(d.loc[85:].sum() / d.sum() * 100)
save('part3_results.json', R)
