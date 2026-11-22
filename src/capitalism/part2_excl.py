# Global poverty and the global growth-incidence curve with and without China and India.
# Rest of world = world headcount count minus China's and India's (World Bank PIP line-up estimates) at each poverty line.
import json, glob, re, numpy as np, pandas as pd
from style import *
P = OUT + 'capitalism-2-who-gets-the-gains/'
w = pd.read_csv('pip_world_cdf.csv'); w['n'] = w.h * w['pop']
rows = []
for f in glob.glob('data/pipcty/*.json'):
    c, y, z = re.findall(r'([A-Z]{3})_(\d+)_([\d.]+)\.json', f)[0]
    d = [r for r in json.load(open(f)) if r['reporting_level'] == 'national']
    if not d: continue
    r = d[0]; rows.append((c, int(y), float(z), r['headcount'], r['reporting_pop']))
cty = pd.DataFrame(rows, columns=['c', 'year', 'line', 'h', 'pop']); cty['n'] = cty.h * cty['pop']
m = w.merge(cty[cty.c == 'CHN'][['year', 'line', 'n', 'pop']].rename(columns={'n': 'n_chn', 'pop': 'pop_chn'}), on=['year', 'line'])
m = m.merge(cty[cty.c == 'IND'][['year', 'line', 'n', 'pop']].rename(columns={'n': 'n_ind', 'pop': 'pop_ind'}), on=['year', 'line'])
m['n_row'] = m.n - m.n_chn - m.n_ind; m['pop_row'] = m['pop'] - m.pop_chn - m.pop_ind; m['h_row'] = m.n_row / m.pop_row
m['h_chn'] = m.n_chn / m.pop_chn; m['h_ind'] = m.n_ind / m.pop_ind
def at(df, y, col, L): s = df[df.year == y].sort_values('line'); return float(np.interp(np.log(L), np.log(s.line), s[col]))
R = {}
for L in (3.0, 4.2, 8.3, 30.0):
    R[L] = {}
    for y in (1990, 2000, 2010, 2019, 2024):
        R[L][y] = {k: at(m, y, k, L) for k in ('h', 'h_row', 'h_chn', 'h_ind', 'n', 'n_row', 'n_chn', 'n_ind')}
for L in (3.0, 8.3, 30.0):
    a, b = R[L][1990], R[L][2024]
    print(f"${L}: world {100*a['h']:.1f}->{100*b['h']:.1f}% ({a['n']/1e9:.2f}->{b['n']/1e9:.2f}bn); excl CN+IN {100*a['h_row']:.1f}->{100*b['h_row']:.1f}% ({a['n_row']/1e9:.2f}->{b['n_row']/1e9:.2f}bn); China {100*a['h_chn']:.1f}->{100*b['h_chn']:.1f}%; India {100*a['h_ind']:.1f}->{100*b['h_ind']:.1f}%")
    drop = a['n'] - b['n']; print('   share of fall in number poor due to China, India:', round((a['n_chn'] - b['n_chn']) / drop * 100) if drop > 0 else None, round((a['n_ind'] - b['n_ind']) / drop * 100) if drop > 0 else None)
def quant(df, y, col, popcol):
    s = df[df.year == y].sort_values('line'); F = np.maximum.accumulate(np.clip(s[col].values, 0, 1)); return np.exp(np.interp(np.arange(1, 100) / 100, F, np.log(s.line.values)))
G = {}
for lab, col in (('world', 'h'), ('excluding China and India', 'h_row'), ('China', 'h_chn'), ('India', 'h_ind')):
    q0, q1 = quant(m, 1990, col, None), quant(m, 2019, col, None); G[lab] = 100 * ((q1 / q0) ** (1 / 29) - 1)
    print(lab, {p: round(G[lab][p - 1], 2) for p in (10, 25, 50, 75, 90)}, 'median $/day', round(q0[49], 2), '->', round(q1[49], 2))
# Sub-Saharan Africa at $3 from OWID/PIP
ep = pd.read_csv('data/extreme_poverty.csv'); c = ep.columns[3]
ssa = ep[ep.entity.str.contains('Sub-Saharan', na=False)].set_index('year')[c].dropna(); print('SSA $3', ssa.reindex([1990, 2000, 2010, 2019, 2024]).round(1).to_dict())
# figure
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.1)); ys = [1990, 2000, 2010, 2019, 2024]
for L, ls_ in ((3.0, '-'), (8.3, '--')):
    for k, col, lab in (('h', 'k', 'world'), ('h_row', C1, 'world excluding China and India'), ('h_chn', RD, 'China'), ('h_ind', C2, 'India')):
        axs[0].plot(ys, [100 * R[L][y][k] for y in ys], ls_, color=col, marker='o', ms=3, label=f'{lab}' if L == 3.0 else None)
axs[0].set_ylabel('% below the line'); axs[0].set_title(r'Below \$3 a day (solid) and \$8.30 a day (dashed)', fontsize=9.5); axs[0].legend(fontsize=8, ncol=2, loc='upper center', bbox_to_anchor=(0.5, -0.1)); axs[0].set_ylim(0, 100)
ps = np.arange(1, 100)
for lab, col in (('world', 'k'), ('excluding China and India', C1), ('China', RD), ('India', C2)): axs[1].plot(ps, G[lab], color=col, lw=2 if lab in ('world', 'excluding China and India') else 1.3, label=lab)
axs[1].axhline(0, color='k', lw=.6); axs[1].set_xlabel('percentile within each group'); axs[1].set_ylabel('annual real growth 1990–2019 (%)'); axs[1].legend(fontsize=8)
axs[1].set_title('Growth-incidence curves, 1990–2019', fontsize=9.5)
fig.suptitle('Taking China and India out: poverty still falls, but much more slowly (World Bank PIP, 2021 PPP)', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_excl_china_india.png'); plt.close(fig)
json.dump({str(L): {str(y): v for y, v in d.items()} for L, d in R.items()} | {'gic': {k: v.tolist() for k, v in G.items()}}, open('part2_excl.json', 'w'))
