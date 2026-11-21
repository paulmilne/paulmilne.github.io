import json, math, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon, FancyArrowPatch, Patch
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 150, 'legend.frameon': False})
B = '../../'; P1, P2, P3, P4, EX = B + 'maths/monster-1-periodic-table/', B + 'maths/monster-2-building/', B + 'maths/monster-3-moonshine/', B + 'maths/monster-4-impact/', B + 'explainers/group-theory-basics/'
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
spor = json.load(open('sporadic.json')); D = json.load(open('monster.json'))
DISP = {'F3+': "Fi24'", 'ON': "O'N"}
nm = lambda s: DISP.get(s, s)
GEN = {'M11': 1, 'M12': 1, 'M22': 1, 'M23': 1, 'M24': 1, 'Co1': 2, 'Co2': 2, 'Co3': 2, 'HS': 2, 'McL': 2, 'Suz': 2, 'J2': 2,
       'M': 3, 'B': 3, 'F3+': 3, 'Fi23': 3, 'Fi22': 3, 'Th': 3, 'HN': 3, 'He': 3, 'J1': 0, 'J3': 0, 'J4': 0, 'ON': 0, 'Ru': 0, 'Ly': 0}
GCOL = {1: C3, 2: C1, 3: C2, 0: PU}; GNAME = {1: 'first generation: Mathieu groups', 2: 'second generation: Leech lattice', 3: 'third generation: inside the Monster', 0: 'pariahs'}
YEAR = {'M11': 1861, 'M12': 1861, 'M22': 1873, 'M23': 1873, 'M24': 1873, 'J1': 1965, 'J2': 1968, 'J3': 1968, 'J4': 1976, 'HS': 1968, 'McL': 1969, 'Suz': 1969,
        'Co3': 1968, 'Co2': 1968, 'Co1': 1968, 'He': 1969, 'Fi22': 1971, 'Fi23': 1971, 'F3+': 1971, 'Ly': 1972, 'Ru': 1972, 'ON': 1976, 'HN': 1976, 'Th': 1976, 'B': 1973, 'M': 1973}
# ---------- periodic table ----------
fig, ax = plt.subplots(figsize=(12, 6.2)); ax.set_xlim(0, 24); ax.set_ylim(0, 12.4); ax.axis('off')
fams = [('ℤₚ', 'cyclic, p prime'), ('Aₙ', 'alternating, n ≥ 5'), ('Aₙ(q)', 'PSL(n+1,q)'), ('Bₙ(q)', 'orthogonal'), ('Cₙ(q)', 'symplectic'), ('Dₙ(q)', 'orthogonal'),
        ('E₆(q)', 'exceptional'), ('E₇(q)', 'exceptional'), ('E₈(q)', 'exceptional'), ('F₄(q)', 'exceptional'), ('G₂(q)', 'exceptional'),
        ('²Aₙ(q²)', 'unitary'), ('²B₂(2²ⁿ⁺¹)', 'Suzuki'), ('²Dₙ(q²)', 'orthogonal'), ('³D₄(q³)', 'triality'), ('²E₆(q²)', 'twisted'), ('²F₄(2²ⁿ⁺¹)', 'Ree (+ Tits)'), ('²G₂(3²ⁿ⁺¹)', 'Ree')]
for i, (s, d) in enumerate(fams):
    x, y = 0.3 + (i % 6) * 2.05, 9.9 - (i // 6) * 2.3
    col = '#f2e6d9' if i < 2 else ('#dbe7f3' if i < 11 else '#e4dcef')
    ax.add_patch(FancyBboxPatch((x, y), 1.9, 2.0, boxstyle='round,pad=0.02', fc=col, ec='#999'))
    ax.text(x + .95, y + 1.25, s, ha='center', fontsize=12.5, weight='bold'); ax.text(x + .95, y + .45, d, ha='center', fontsize=7.5, color='#444')
ax.text(6.3, 12.15, '18 infinite families', ha='center', fontsize=12, weight='bold')
ax.text(6.3, 2.35, 'cyclic and alternating (tan) · Chevalley groups of Lie type (blue) · twisted groups (purple)\nEvery finite simple group is in one of these families, or is one of the 26 on the right.', ha='center', fontsize=8.5, color='#444')
order = ['M11', 'M12', 'M22', 'M23', 'M24', 'J2', 'HS', 'McL', 'Suz', 'Co3', 'Co2', 'Co1', 'He', 'HN', 'Th', 'Fi22', 'Fi23', 'F3+', 'B', 'M', 'J1', 'J3', 'Ru', 'ON', 'Ly', 'J4']
for i, s in enumerate(order):
    x, y = 13.2 + (i % 5) * 2.12, 10.1 - (i // 5) * 1.95
    o = int(next(z['order'] for z in spor if z['name'] == s)); g = GEN[s]
    ax.add_patch(FancyBboxPatch((x, y), 1.95, 1.7, boxstyle='round,pad=0.02', fc=GCOL[g], ec='white', alpha=.88 if s != 'M' else 1))
    ax.text(x + .97, y + 1.0, nm(s), ha='center', fontsize=12, weight='bold', color='white'); ax.text(x + .97, y + .35, f'~10^{math.floor(math.log10(o))}', ha='center', fontsize=7.5, color='white')
ax.text(18.5, 12.15, '26 sporadic groups', ha='center', fontsize=12, weight='bold')
for k, g in enumerate([1, 2, 3, 0]): ax.add_patch(Rectangle((1.2 + (k % 2) * 5.6, 1.2 - (k // 2) * .55), .35, .3, fc=GCOL[g])); ax.text(1.7 + (k % 2) * 5.6, 1.35 - (k // 2) * .55, GNAME[g], fontsize=8.5, va='center')
fig.tight_layout(); fig.savefig(P1 + 'fig_periodic.png'); plt.close(fig)
# ---------- timeline ----------
WHO = {'M11': 'Mathieu', 'M12': 'Mathieu', 'M22': 'Mathieu', 'M23': 'Mathieu', 'M24': 'Mathieu', 'J1': 'Janko', 'J2': 'Hall, Janko', 'J3': 'Janko', 'J4': 'Janko',
       'HS': 'Higman, Sims', 'McL': 'McLaughlin', 'Suz': 'Suzuki', 'Co3': 'Conway', 'Co2': 'Conway', 'Co1': 'Conway', 'He': 'Held', 'Fi22': 'Fischer', 'Fi23': 'Fischer',
       'F3+': 'Fischer', 'Ly': 'Lyons', 'Ru': 'Rudvalis', 'ON': "O'Nan", 'HN': 'Harada, Norton', 'Th': 'Thompson', 'B': 'Fischer', 'M': 'Fischer, Griess'}
rows = sorted(YEAR, key=lambda s: (YEAR[s], int(next(z['order'] for z in spor if z['name'] == s))))
fig, ax = plt.subplots(figsize=(10, 7.6))
for i, s in enumerate(rows):
    o = int(next(z['order'] for z in spor if z['name'] == s)); L = math.log10(o)
    ax.barh(i, L, color=GCOL[GEN[s]], height=.72)
    ax.text(L + .5, i, f"{nm(s)}  ·  {YEAR[s]}  ·  {WHO[s]}", va='center', fontsize=8.5)
ax.set_yticks([]); ax.invert_yaxis(); ax.set_xlim(0, 68); ax.set_xlabel('log₁₀ (order of the group): the number of digits, roughly')
ax.axhline(4.5, color=GR, ls='--', lw=.8); ax.text(40, 4.2, 'a gap of 92 years: 1873 → 1965', fontsize=8.5, color='#666', ha='left', va='bottom')
ax.legend(handles=[Patch(color=GCOL[g], label=GNAME[g]) for g in [1, 2, 3, 0]], fontsize=8.5, loc='lower right'); ax.spines['left'].set_visible(False)
ax.set_title('The 26 sporadic groups in order of discovery (for B and M, of prediction)', fontsize=10)
fig.tight_layout(); fig.savefig(P1 + 'fig_timeline.png'); plt.close(fig)
# ---------- happy family ----------
pos = {'M': (5, 6), 'B': (3.4, 5), 'F3+': (5, 5), 'Th': (1.8, 5), 'HN': (1.8, 4), 'Fi23': (3.8, 4), 'He': (5.6, 4), 'Co1': (7.6, 5), 'Fi22': (3.8, 3),
       'Co2': (6.4, 3.5), 'Co3': (8.8, 3.6), 'Suz': (9.6, 4.4), 'HS': (6.9, 2), 'McL': (8.4, 2), 'J2': (9.8, 3.2), 'M24': (4.4, 2.2), 'M23': (5.2, 1.1), 'M12': (3.6, 1.1), 'M22': (6.6, 0.2), 'M11': (4.4, 0.2),
       'J1': (0.6, 1.2), 'J3': (0.6, 0.4), 'Ru': (1.6, 1.2), 'ON': (1.6, 0.4), 'Ly': (2.6, 1.2), 'J4': (2.6, 0.4)}
edges = [('M11', 'M12'), ('M11', 'M23'), ('M22', 'M23'), ('M23', 'M24'), ('M12', 'M24'), ('M22', 'HS'), ('M22', 'McL'), ('M23', 'Co3'), ('M23', 'Co2'), ('M24', 'Co1'),
         ('HS', 'Co3'), ('HS', 'Co2'), ('McL', 'Co3'), ('McL', 'Co2'), ('J2', 'Suz'), ('Suz', 'Co1'), ('Co2', 'Co1'), ('Co3', 'Co1'), ('Co1', 'M'), ('He', 'F3+'),
         ('Fi22', 'Fi23'), ('Fi23', 'F3+'), ('Fi23', 'B'), ('F3+', 'M'), ('B', 'M'), ('Th', 'M'), ('HN', 'B'), ('Th', 'B')]
fig, ax = plt.subplots(figsize=(11, 6.2)); ax.axis('off'); ax.set_xlim(-.2, 10.6); ax.set_ylim(-.4, 6.6)
for a, b in edges: (x1, y1), (x2, y2) = pos[a], pos[b]; ax.plot([x1, x2], [y1, y2], color='#bbb', lw=1.1, zorder=1)
for s, (x, y) in pos.items():
    g = GEN[s]; ax.scatter(x, y, s=1150 if s != 'M' else 1900, color=GCOL[g], zorder=2, edgecolor='white', lw=1.5); ax.text(x, y, nm(s), ha='center', va='center', color='white', fontsize=9 if len(nm(s)) < 4 else 8, weight='bold', zorder=3)
ax.add_patch(FancyBboxPatch((0.05, -0.15), 3.1, 1.75, boxstyle='round,pad=0.05', fc='none', ec=PU, ls='--')); ax.text(1.6, 1.75, 'the six pariahs: not inside the Monster', ha='center', fontsize=8.5, color=PU)
for g in [1, 2, 3, 0]: ax.scatter([], [], color=GCOL[g], s=60, label=GNAME[g])
ax.legend(loc='upper left', fontsize=8.5)
ax.set_title('The Happy Family (simplified): a line joins a group to a larger one that contains it (as a subgroup, or a quotient of one); only some links are drawn', fontsize=9.5)
fig.tight_layout(); fig.savefig(P1 + 'fig_happy.png'); plt.close(fig)
# ---------- order factorisation ----------
fac = {int(k): v for k, v in D['factor'].items()}
fig, ax = plt.subplots(figsize=(10, 3.6)); ps = list(fac); ax.bar(range(len(ps)), [fac[p] for p in ps], color=[C2 if fac[p] > 1 else C1 for p in ps])
for i, p in enumerate(ps): ax.text(i, fac[p] + .6, f'{p}^{fac[p]}' if fac[p] > 1 else str(p), ha='center', fontsize=8.5)
ax.set_xticks(range(len(ps))); ax.set_xticklabels(ps); ax.set_xlabel('prime p'); ax.set_ylabel('exponent of p'); ax.set_ylim(0, 51)
ax.set_title('|M| = 808,017,424,794,512,875,886,459,904,961,710,757,005,754,368,000,000,000 ≈ 8 × 10⁵³: exactly fifteen primes divide it', fontsize=9)
fig.tight_layout(); fig.savefig(P2 + 'fig_factor.png'); plt.close(fig)
# ---------- Leech theta and kissing numbers ----------
th = [int(x) for x in D['theta']]
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
ax = axs[0]; dims_ = [1, 2, 3, 4, 8, 24]; kiss = [2, 6, 12, 24, 240, 196560]; lab = ['line', 'hexagonal', 'FCC', 'D₄', 'E₈', 'Leech']
ax.semilogy(dims_, kiss, 'o-', color=C1); [ax.annotate(f'{l}: {k:,}', (d, k), xytext=(8, -4) if d < 20 else (-60, 8), textcoords='offset points', fontsize=8) for d, k, l in zip(dims_, kiss, lab)]
ax.set_xlabel('dimension'); ax.set_ylabel('kissing number'); ax.set_title('Dimensions where the kissing number is proven exactly', fontsize=9.5); ax.set_xlim(0, 27)
ax = axs[1]; ns = list(range(0, 6)); ax.bar([2 * n for n in ns], [max(th[n], .8) for n in ns], width=1.4, color=[C2 if n == 1 else C1 for n in ns]); ax.set_yscale('log')
for n in ns: ax.text(2 * n, max(th[n], .8) * 1.6, f'{th[n]:,}', ha='center', fontsize=8, rotation=0 if n < 3 else 0)
ax.set_xticks([2 * n for n in ns]); ax.set_xlabel('squared length (norm) of lattice vector'); ax.set_ylabel('number of Leech lattice vectors'); ax.set_ylim(.5, 1e11)
ax.text(2, 3, 'none!', ha='center', color=C2, fontsize=9); ax.set_title('Leech lattice shells: no vectors of norm 2, then 196,560', fontsize=9.5)
fig.tight_layout(); fig.savefig(P2 + 'fig_leech.png'); plt.close(fig)
# ---------- j coefficients ----------
jn = {int(k): int(v) for k, v in D['j'].items()}; asy = {int(k): v for k, v in D['asym'].items()}
fig, axs = plt.subplots(1, 2, figsize=(11, 4)); n = sorted(jn)
ax = axs[0]; ax.semilogy(n, [jn[k] for k in n], 'o', color=C1, ms=4, label='coefficient c(n) of j'); ax.semilogy(n, [asy[k] for k in n], '-', color=C2, lw=1.3, label=r'$e^{4\pi\sqrt{n}}\,/\,(\sqrt{2}\,n^{3/4})$')
ax.set_xlabel('n'); ax.set_ylabel('c(n)'); ax.legend(fontsize=8.5); ax.set_title('j(τ) = q⁻¹ + 744 + 196884q + 21493760q² + …', fontsize=9.5)
ax = axs[1]; ax.plot(n, [jn[k] / asy[k] for k in n], 'o-', color=C3, ms=4); ax.axhline(1, color=GR, ls='--'); ax.set_xlabel('n'); ax.set_ylabel('c(n) ÷ asymptotic formula'); ax.set_title('Rademacher–Petersson asymptotic: the ratio tends to 1', fontsize=9.5)
fig.tight_layout(); fig.savefig(P3 + 'fig_j.png'); plt.close(fig)
# ---------- decomposition ----------
dims = D['dims']; dec = {int(k): v for k, v in D['decomp'].items()}; cols = [GR, C1, C3, C2, PU, RD, '#c9a227']
fig, ax = plt.subplots(figsize=(10, 3.8))
for i, k in enumerate(sorted(dec)):
    tot = jn[k]; left = 0
    for r, m in enumerate(dec[k]):
        if m:
            w = m * dims[r] / tot; ax.barh(i, w, left=left, color=cols[r], edgecolor='white')
            if w > .06: ax.text(left + w / 2, i, f'{m}×χ{r + 1}' if m > 1 else f'χ{r + 1}', ha='center', va='center', color='white', fontsize=8.5)
            left += w
ax.set_yticks(range(len(dec))); ax.set_yticklabels([f'c({k}) = {jn[k]:,}' for k in sorted(dec)], fontsize=8.5); ax.invert_yaxis(); ax.set_xlim(0, 1)
ax.set_xlabel('share of the dimension carried by each irreducible representation'); ax.grid(False)
ax.legend(handles=[Patch(color=cols[r], label=f'χ{r + 1}: {dims[r]:,}') for r in range(7)], fontsize=7.5, loc='center left', bbox_to_anchor=(1.01, .5)); ax.set_title('Each coefficient of j splits into dimensions of Monster representations (the trivial χ1 and χ2 are too thin to see)', fontsize=9)
fig.tight_layout(); fig.savefig(P3 + 'fig_decomp.png'); plt.close(fig)
# ---------- Ogg ----------
primes = [p for p in range(2, 110) if all(p % d for d in range(2, int(p ** .5) + 1))]
fig, ax = plt.subplots(figsize=(11, 2.0)); ax.axis('off')
for i, p in enumerate(primes):
    ins = p in fac; ax.add_patch(FancyBboxPatch((i * 1.05, 0), .9, .9, boxstyle='round,pad=0.02', fc=C2 if ins else '#eee', ec='none'))
    ax.text(i * 1.05 + .45, .45, str(p), ha='center', va='center', color='white' if ins else '#888', fontsize=9, weight='bold' if ins else None)
ax.set_xlim(-.2, len(primes) * 1.05); ax.set_ylim(-.3, 1.3)
ax.set_title("Ogg's observation: the primes p for which X₀(p)⁺ has genus zero (the supersingular primes, orange) are exactly the primes dividing the order of the Monster", fontsize=9)
fig.tight_layout(); fig.savefig(P4 + 'fig_ogg.png'); plt.close(fig)
print('ok')
# ---------- Golay code ----------
import itertools
QR = {(x * x) % 23 for x in range(1, 23)}; g = [1 if (i == 0 or i in QR) else 0 for i in range(23)]
rows = [[g[(i - s) % 23] for i in range(23)] for s in range(23)] + [[1] * 23]; basis = []
for r in rows:
    r = r[:]
    for b in basis:
        p = next(i for i, x in enumerate(b) if x)
        if r[p]: r = [x ^ y for x, y in zip(r, b)]
    if any(r):
        p = next(i for i, x in enumerate(r) if x); basis = [([x ^ y for x, y in zip(b, r)] if b[p] else b) for b in basis]; basis.append(r)
words = []
for cf in itertools.product([0, 1], repeat=12):
    w = [0] * 23
    for c_, b in zip(cf, basis):
        if c_: w = [x ^ y for x, y in zip(w, b)]
    words.append(w + [sum(w) % 2])
octs = sorted(tuple(i for i, x in enumerate(w) if x) for w in words if sum(w) == 8)
fig = plt.figure(figsize=(11, 4)); gs = fig.add_gridspec(1, 3, width_ratios=[1.1, 1, 1])
ax = fig.add_subplot(gs[0]); wts = {0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}
ax.bar(range(len(wts)), list(wts.values()), color=C1); ax.set_xticks(range(len(wts))); ax.set_xticklabels(list(wts.keys())); ax.set_yscale('log')
for i, v in enumerate(wts.values()): ax.text(i, v * 1.3, f'{v:,}', ha='center', fontsize=8.5)
ax.set_xlabel('number of 1s in the codeword (weight)'); ax.set_ylabel('number of codewords'); ax.set_ylim(.5, 1e4); ax.set_title('The 4,096 codewords of the Golay code', fontsize=9.5)
target = [0, 1, 2, 3, 4]; o1 = next(o for o in octs if all(t in o for t in target)); o2 = next(o for o in octs if all(t in o for t in [0, 1, 2, 3, 5]))
for k, (o, title) in enumerate([(o1, 'the unique octad through the five\nred points {0, 1, 2, 3, 4}'), (o2, 'move one red point (4 → 5):\na different octad, sharing 4 points')]):
    ax = fig.add_subplot(gs[k + 1]); ax.set_aspect('equal'); ax.axis('off')
    th = np.pi / 2 - 2 * np.pi * np.arange(24) / 24; X, Y = np.cos(th), np.sin(th)
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, ec='#ddd'))
    pts = target if k == 0 else [0, 1, 2, 3, 5]
    for i in range(24):
        col = RD if i in pts else (C2 if i in o else '#ddd'); ax.scatter(X[i], Y[i], s=170, color=col, zorder=3)
        ax.text(X[i] * 1.18, Y[i] * 1.18, str(i), ha='center', va='center', fontsize=7, color='#666')
    ax.set_title(title, fontsize=9); ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.35, 1.35)
fig.suptitle('The 759 octads (codewords of weight 8) form a Steiner system S(5,8,24): any 5 of the 24 points lie in exactly one octad (red: chosen, orange: completed)', fontsize=9)
fig.tight_layout(); fig.savefig(P2 + 'fig_golay.png'); plt.close(fig)
print('golay ok', o1, o2)
# ---------- black-hole entropy (Witten 2007) ----------
fig, ax = plt.subplots(figsize=(8.6, 3.8)); n = np.array(sorted(jn)); S = np.array([math.log(jn[k]) for k in n])
ax.plot(n, S, 'o', color=C1, ms=4, label='log c(n): log of the number of states at level n')
ax.plot(n, 4 * np.pi * np.sqrt(n), '-', color=C2, label='4π√n: Bekenstein–Hawking entropy of the BTZ black hole')
ax.plot(n, 4 * np.pi * np.sqrt(n) - .75 * np.log(n) - .5 * np.log(2), '--', color=C3, label='with the first correction, − ¾ log n − ½ log 2')
ax.set_xlabel('energy level n'); ax.set_ylabel('entropy (nats)'); ax.legend(fontsize=8.5)
ax.set_title("Witten's 3D gravity: the Monster module's state counts as black-hole entropy", fontsize=9.5)
fig.tight_layout(); fig.savefig(P4 + 'fig_entropy.png'); plt.close(fig)
print('entropy', [(int(k), round(math.log(jn[k]), 3), round(4 * math.pi * math.sqrt(k), 3)) for k in (1, 2, 10, 38)])
