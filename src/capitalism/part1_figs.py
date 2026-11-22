import json, glob, re, numpy as np, pandas as pd
from style import *
P = OUT + 'capitalism-1-what-it-delivered/'
gd = pd.read_csv('data/gdppc_maddison.csv'); le = pd.read_csv('data/life_expectancy.csv'); cm = pd.read_csv('data/child_mortality.csv')
ser = lambda d, e, col: d[d.entity == e].set_index('year')[col].dropna()
# ---- long run ----
fig, axs = plt.subplots(1, 3, figsize=(12, 3.9))
ax = axs[0]
for e, c in (('United Kingdom', C1), ('United States', C2), ('World', 'k'), ('China', RD), ('India', C3)):
    s = ser(gd, e, 'gdp_per_capita'); s = s[s.index >= 1820]; ax.semilogy(s.index, s.values, color=c, lw=2 if e == 'World' else 1.5, label=e)
ax.set_title('GDP per head (2011 international $)', fontsize=9.5); ax.legend(fontsize=8); ax.set_xlim(1820, 2023)
ax = axs[1]
for e, c in (('United Kingdom', C1), ('United States', C2), ('World', 'k'), ('China', RD), ('India', C3)):
    s = ser(le, e, 'life_expectancy_0'); s = s[s.index >= 1820]; ax.plot(s.index, s.values, color=c, lw=2 if e == 'World' else 1.5)
ax.set_title('life expectancy at birth (years)', fontsize=9.5); ax.set_xlim(1820, 2023)
ax = axs[2]
for e, c in (('United Kingdom', C1), ('United States', C2), ('World', 'k'), ('China', RD), ('India', C3)):
    s = ser(cm, e, 'child_mortality_rate'); s = s[s.index >= 1820]; ax.plot(s.index, s.values, color=c, lw=2 if e == 'World' else 1.5)
ax.set_title('children dying before age 5 (%)', fontsize=9.5); ax.set_xlim(1820, 2023)
fig.suptitle('Two centuries of material progress (Maddison Project; Our World in Data from UN, Gapminder and others)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_longrun.png'); plt.close(fig)
w = ser(gd, 'World', 'gdp_per_capita'); print('world gdppc 1820,1950,2022', w[1820], w[1950], w[2022], 'x', w[2022] / w[1820])
print('LE world 1820/1950/2023', ser(le, 'World', 'life_expectancy_0').reindex([1820, 1950, 2023]).round(1).tolist(), 'CM', ser(cm, 'World', 'child_mortality_rate').reindex([1820, 1950, 2024]).round(1).tolist())
# ---- poverty at many lines (PIP) ----
rows = []
for f in glob.glob('data/pipgrp2/*.json'):
    y, z = re.findall(r'pl_(\d+)_([\d.]+)\.json', f)[0]
    try: d = json.load(open(f))[0]
    except Exception: continue
    rows.append((int(y), float(z), d['headcount'], d['reporting_pop'], d.get('mean')))
pv = pd.DataFrame(rows, columns=['year', 'line', 'h', 'pop', 'mean']).sort_values(['year', 'line'])
pv.to_csv('pip_world_cdf.csv', index=False); print('pip rows', len(pv), sorted(pv.year.unique()))
def H(y, line): s = pv[pv.year == y]; return float(np.interp(np.log(line), np.log(s.line), s.h))
LINES = [3.0, 4.2, 8.3, 30.0]
tab = {L: {y: H(y, L) for y in sorted(pv.year.unique())} for L in LINES}
for L in LINES: print(L, {y: round(100 * v, 1) for y, v in tab[L].items()}, 'people (bn)', {y: round(v * pv[pv.year == y]['pop'].iloc[0] / 1e9, 2) for y, v in tab[L].items()})
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4))
ax = axs[0]; cols = [RD, C2, C1, C3]
for L, c in zip(LINES, cols):
    ys = sorted(tab[L]); ax.plot(ys, [100 * tab[L][y] for y in ys], 'o-', color=c, label=f'below ${L:g} a day')
ax.set_ylabel('% of the world population'); ax.set_ylim(0, 100); ax.legend(fontsize=8.5); ax.set_title('Share of people below each line', fontsize=9.5)
ax = axs[1]
for L, c in zip(LINES, cols):
    ys = sorted(tab[L]); ax.plot(ys, [tab[L][y] * pv[pv.year == y]['pop'].iloc[0] / 1e9 for y in ys], 'o-', color=c)
ax.set_ylabel('billions of people'); ax.set_title('Number of people below each line', fontsize=9.5); ax.set_ylim(0, 8)
fig.suptitle('Global poverty depends on where you draw the line (World Bank PIP, 2021 PPP $ per person per day; 2024 is a nowcast)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_poverty_lines.png'); plt.close(fig)
json.dump({str(L): {str(y): v for y, v in tab[L].items()} for L in LINES}, open('part1_poverty.json', 'w'))
# ---- natural-experiment pairs ----
pairs = [('South Korea', 'North Korea', 1950, 'Korea divided, 1945–53'), ('Poland', 'Ukraine', 1985, 'Fast vs slow transition after 1990'), ('Chile', 'Argentina', 1950, ''), ('United Kingdom', 'USSR', 1913, '')]
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4))
for ax, (a, b, y0, t) in zip(axs, pairs[:2]):
    for e, c in ((a, C1), (b, RD)):
        s = ser(gd, e, 'gdp_per_capita'); s = s[s.index >= y0]; ax.semilogy(s.index, s.values, 'o-' if len(s) < 40 else '-', ms=3, color=c, label=e)
    ax.set_title(t, fontsize=9.5); ax.legend(fontsize=8.5)
axs[0].set_ylabel('GDP per head (2011 int. $, log scale)'); axs[1].axvline(1990, color=GR, ls=':')
fig.tight_layout(); fig.savefig(P + 'fig_pairs.png'); plt.close(fig)
for a, b, y in (('South Korea', 'North Korea', 2022), ('Poland', 'Ukraine', 2022), ('South Korea', 'North Korea', 1960), ('Poland', 'Ukraine', 1990)):
    print(a, b, y, round(ser(gd, a, 'gdp_per_capita').get(y, np.nan)), round(ser(gd, b, 'gdp_per_capita').get(y, np.nan)) if not np.isnan(ser(gd, b, 'gdp_per_capita').get(y, np.nan)) else None)
# ---- synthetic controls ----
S = json.load(open('part1_synth.json'))
fig, axs = plt.subplots(2, 4, figsize=(13, 6.2))
for j, name in enumerate([k.split('|')[1] for k in S if k.startswith('regional')]):
    o = S['regional|' + name]; yrs = o['years']
    ax = axs[0, j]; ax.semilogy(yrs, o['actual'], color=C1, lw=2, label=o['treated']); ax.semilogy(yrs, o['synth'], color=C2, ls='--', lw=1.6, label='synthetic control')
    ax.axvline(o['t0'], color=GR, ls=':'); ax.set_title(name, fontsize=9); ax.legend(fontsize=7.5)
    ax = axs[1, j]
    for gp in o['placebo_gaps']: ax.plot(yrs, 100 * (np.exp(gp) - 1), color='#ccc', lw=.7)
    ax.plot(yrs, 100 * (np.exp(np.array(o['gap'])) - 1), color=C1, lw=2); ax.axhline(0, color='k', lw=.6); ax.axvline(o['t0'], color=GR, ls=':')
    gl = S['global|' + name]
    ax.set_title(f"gap {o['effect_20y_pct']:+.0f}% after 20 yrs; rank {o['rank_signed']}/{o['n']}\n(global pool: {gl['effect_20y_pct']:+.0f}%, rank {gl['rank_signed']}/{gl['n']})", fontsize=8)
    ax.set_ylim(-100, 400 if o['treated'] == 'China' else 150)
axs[0, 0].set_ylabel('GDP per head (log)'); axs[1, 0].set_ylabel('gap vs synthetic (%)\ngrey: placebo countries')
fig.suptitle('Synthetic controls: each country against a weighted blend of regional peers that matched it before the episode', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_synth.png'); plt.close(fig)
# ---- the state grew too ----
gs = pd.read_csv('data/owid_historical-gov-spending-gdp.csv'); ss = pd.read_csv('data/owid_social-spending-oecd-longrun.csv')
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4))
for e, c in (('United Kingdom', C1), ('United States', C2), ('France', C3), ('Sweden', PU)):
    s = ser(gs, e, 'expenditure'); axs[0].plot(s.index, s.values, color=c, label=e)
    s2 = ser(ss, e, 'share_gdp'); axs[1].plot(s2.index, s2.values, 'o-', ms=2.5, color=c)
axs[0].set_title('government spending (% of GDP)', fontsize=9.5); axs[0].legend(fontsize=8.5); axs[0].set_xlim(1880, 2024)
axs[1].set_title('public social spending (% of GDP)', fontsize=9.5); axs[1].set_xlim(1880, 2024)
fig.suptitle('The economies that grew rich were mixed economies: the state grew alongside the market (IMF, Mauro et al.; OECD, Lindert)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_state.png'); plt.close(fig)
for e in ('United Kingdom', 'United States', 'Sweden'): print(e, ser(gs, e, 'expenditure').reindex([1900, 1950, 2023]).round(1).tolist())
