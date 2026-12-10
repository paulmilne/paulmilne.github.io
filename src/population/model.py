"""Cohort-component projection of the UK population by single year of age and sex (ages 0 to 105+), from the ONS
mid-2024 base. With assumptions=None it uses the ONS 2024-based principal projection's year-by-year fertility,
mortality and international migration assumptions. With a scenario it uses:
  tfr      long-run total fertility rate, reached linearly by 2034-35 from 1.39 in 2024-25 (ONS long-run age pattern);
  net      long-run net international migration a year from 2026-27 (ONS long-run age and sex pattern);
  improve  annual fall in death rates, % a year, at ages up to 90, tapering to zero at 105 (applied to 2024-25 rates).
The same calculation is implemented in JavaScript in economics/population-5-ageing/ageing.js."""
import json, numpy as np, pandas as pd
D = 'data/derived/'; A = 106; SEXES = ['Males', 'Females']; SRB = 1.05   # boys per girl at birth
pop = pd.read_csv(D + 'npp_ppp_pop.csv')
fert = pd.read_csv(D + 'npp_ppp_fertility_assumptions.csv')
mort = pd.read_csv(D + 'npp_ppp_mortality_assumptions.csv')
mig = pd.read_csv(D + 'npp_ppp_international_migration.csv')
def col(y): return f'{y} - {y + 1}'
def base():
    P = {}
    for s in SEXES:
        q = pop[(pop.year == 2024) & (pop.Sex == s)].groupby('age')['pop'].sum()
        v = np.zeros(A); v[:105] = q.reindex(range(105)).fillna(0).values; v[105] = q.loc[105:].sum(); P[s] = v
    return P
def q_rates(y, s):
    m = mort[mort.Sex == s].set_index('Age')[col(y)]
    qb = m['Birth'] / 1e5; q = np.array([m[str(a)] for a in range(A)]) / 1e5
    return qb, np.clip(q, 0, 1)
def asfr(y):
    f = fert[fert.Sex == 'Females'].set_index('Age')[col(y)] / 1000
    v = np.zeros(A); v[15:47] = f.reindex(range(15, 47)).fillna(0).values; return v
def net_mig(y, s):
    i = mig[(mig.Sex == s) & (mig.Flow == 'Net')].copy(); i['a'] = pd.to_numeric(i.Age.astype(str).str.replace('+', ''), errors='coerce')
    i = i.set_index('a')[col(y)]; v = np.zeros(A); v[:105] = i.reindex(range(105)).fillna(0).values; v[105] = i.loc[105:].sum(); return v
# fixed inputs for scenarios
SHAPE = asfr(2049); SHAPE = SHAPE / SHAPE.sum()
TFR0 = asfr(2024).sum()
NETP = {s: net_mig(2030, s) for s in SEXES}; NTOT = sum(v.sum() for v in NETP.values()); NETP = {s: v / NTOT for s, v in NETP.items()}
Q0 = {s: q_rates(2024, s) for s in SEXES}
def taper(r):
    a = np.arange(A); w = np.where(a <= 90, 1.0, np.clip((105 - a) / 15, 0, 1)); return 1 - r * w
def project(scenario=None, end=2100):
    P = base(); out = {2024: {s: P[s].copy() for s in SEXES}}; births = {}
    for y in range(2024, end):
        if scenario is None:
            F = asfr(y); Q = {s: q_rates(y, s) for s in SEXES}; N = {s: net_mig(y, s) for s in SEXES}
        else:
            t = min(1, (y - 2024) / 10); F = SHAPE * (TFR0 + (scenario['tfr'] - TFR0) * t)
            k = y - 2024; Q = {}
            for s in SEXES:
                fac = taper(scenario['improve'] / 100) ** k; qb, q = Q0[s]; Q[s] = (qb * fac[0], q * fac)
            lvl = {2024: 204000, 2025: 138000}.get(y, scenario['net'])
            N = {s: NETP[s] * lvl for s in SEXES}
        new = {}
        for s in SEXES:
            qb, q = Q[s]; v = np.zeros(A); surv = P[s] * (1 - q)
            v[1:105] = surv[:104]; v[105] = surv[104] + surv[105]; new[s] = v
        Fexp = (P['Females'] + np.concatenate([[0], P['Females'][:-1]])) / 2   # women passing through each age during the year
        Fexp = (P['Females'] + new['Females']) / 2
        B = (F * Fexp).sum(); births[y + 1] = B
        for s, share in [('Males', SRB / (1 + SRB)), ('Females', 1 / (1 + SRB))]:
            new[s][0] = B * share * (1 - Q[s][0])
            new[s] = np.maximum(new[s] + N[s], 0)
        P = new; out[y + 1] = {s: P[s].copy() for s in SEXES}
    return out, births
def summary(out, spa=None):
    rows = []
    for y, P in out.items():
        t = P['Males'] + P['Females']; a = np.arange(A)
        sp = spa(y) if spa else 65
        rows.append(dict(year=y, pop=t.sum(), u16=t[:16].sum(), a16_64=t[16:65].sum(), a65p=t[65:].sum(), a85p=t[85:].sum(),
                         oadr=1000 * t[65:].sum() / t[16:65].sum(),
                         spa_ratio=1000 * (t[int(np.ceil(sp)):].sum()) / t[16:int(np.ceil(sp))].sum(),
                         median=np.interp(t.sum() / 2, t.cumsum(), a + 1)))
    return pd.DataFrame(rows).set_index('year')
def export():
    """Data the JavaScript calculator needs."""
    P = base()
    return dict(base={s: [round(x) for x in P[s]] for s in SEXES}, shape=[round(x, 6) for x in SHAPE], tfr0=round(TFR0, 4),
                netp={s: [round(x, 7) for x in NETP[s]] for s in SEXES},
                qb={s: round(Q0[s][0], 7) for s in SEXES}, q={s: [round(x, 7) for x in Q0[s][1]] for s in SEXES}, srb=SRB)
