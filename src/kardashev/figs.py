import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
P1, P2, P3 = '../../sci-fi/kardashev-1-scale/', '../../sci-fi/kardashev-2-dyson-sphere/', '../../sci-fi/kardashev-3-fermi-paradox/'
a = json.load(open('part1.json')); b = json.load(open('part2.json')); c = json.load(open('part3.json'))
# ---- part 1: the ladder of power ----
fig, ax = plt.subplots(figsize=(10, 4.4)); ax.set_xscale('log'); ax.set_xlim(1e10, 1e40); ax.set_ylim(0, 1); ax.set_yticks([]); ax.grid(axis='y', visible=False)
marks = [(1.9e13, 'humanity today\n19 TW', RD, .80), (1e16, 'Sagan Type I\n10¹⁶ W', C1, .55), (1.74e17, 'all sunlight\nreaching Earth', C2, .30), (4e12, "Kardashev's Type I\n(1964: Earth's use then)", GR, .02),
         (3.83e26, 'the Sun\nType II', C2, .80), (1e26, 'Sagan\nType II', C1, .30), (4e37, 'Milky Way\nType III', C2, .80), (1e36, 'Sagan\nType III', C1, .30), (1.7e11, 'Earth\'s geothermal\nheat flow (47 TW? no)', GR, .0)]
marks = [m for m in marks if 'geothermal' not in m[1]]
for x, t, col, y in marks: ax.axvline(x, color=col, lw=1.2, alpha=.7); ax.text(x * 1.4, y + .08, t, fontsize=8.5, color=col, bbox=dict(fc='white', ec='none', alpha=.85, pad=1))
ax.set_xlabel('power (watts), log scale; Sagan: K = (log₁₀ P − 6)/10, so K = 1, 2, 3 at 10¹⁶, 10²⁶, 10³⁶ W')
ax.set_title('The Kardashev ladder: each type is about ten billion times the last', fontsize=10)
fig.tight_layout(); fig.savefig(P1 + 'fig_ladder.png'); plt.close(fig)
# history of K
h = np.array(a['hist']); fig, ax = plt.subplots(figsize=(8.6, 3.9)); ax.plot(h[:, 0], h[:, 2], 'o-', color=C1, lw=2, ms=4)
for y, P, K in h[[0, 2, 4, 7, -1]]: ax.annotate(f'{P/1e12:.1f} TW\nK = {K:.3f}', (y, K), xytext=(-10, 8), textcoords='offset points', fontsize=8)
ax.set_xlabel('year'); ax.set_ylabel('Kardashev number K'); ax.set_title('Humanity on the Kardashev scale: thirty-fold growth in power since 1800 moved K by only 0.15', fontsize=9.5)
fig.tight_layout(); fig.savefig(P1 + 'fig_history.png'); plt.close(fig)
# growth & waste heat
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2)); yrs = np.arange(0, 1600); P0 = a['P0']
ax = axs[0]
for g, col in ((0.01, C3), (0.023, C1), (0.03, C2)): ax.semilogy(2025 + yrs, P0 * (1 + g) ** yrs, color=col, lw=2, label=f'{g*100:.1f}% a year')
for y_, t in ((1e16, 'Type I (Sagan)'), (1.74e17, 'all sunlight on Earth'), (3.83e26, "the Sun's entire output")): ax.axhline(y_, color=GR, ls='--', lw=.9); ax.text(2040, y_ * 1.6, t, fontsize=8, color='#555')
ax.set_ylim(1e13, 1e28); ax.set_xlabel('year'); ax.set_ylabel('power (W)'); ax.legend(fontsize=8.5, loc='lower right'); ax.set_title("Steady growth reaches the Sun's output in one to three thousand years", fontsize=9.5)
ax = axs[1]; P = np.logspace(13, 18, 300); T = 288 * (1 + P / a['Pabs']) ** .25 - 273.15
ax.semilogx(P, T, color=RD, lw=2); ax.axhline(100, color=GR, ls='--'); ax.text(2e13, 103, 'water boils', fontsize=8.5, color='#555')
for x, t in ((P0, 'today'), (1e16, 'Type I')): ax.axvline(x, color=GR, lw=.8, ls=':'); ax.text(x * 1.2, 20, t, fontsize=8.5, rotation=90)
ax.set_xlabel('power used on Earth (W)'); ax.set_ylabel('mean surface temperature (°C)'); ax.set_title('Waste heat alone: every watt ends as heat', fontsize=9.5)
fig.tight_layout(); fig.savefig(P1 + 'fig_growth.png'); plt.close(fig)
# ---- part 2 ----
lam = np.array(b['lam_um']); fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.4))
for ax, key, Ts, fs, title in ((axs[0], 'sed_sun', 'Sun-like star', ('0', '0.1', '0.5', '0.9', '0.99'), 'A Sun-like star with a 300 K swarm'), (axs[1], 'sed_m', 'M dwarf', ('0', '0.05', '0.2'), 'An M dwarf (3,200 K) with a 300 K swarm, as in Project Hephaistos')):
    cols = plt.cm.viridis(np.linspace(0, .85, len(fs)))
    for f, col in zip(fs, cols): v = np.array(b[key][f]); ax.loglog(lam, v / max(np.array(b[key]['0'])), color=col, lw=1.8, label=f'{float(f)*100:.0f}% of starlight captured')
    for w, nm in ((3.4, 'W1'), (4.6, 'W2'), (12, 'W3'), (22, 'W4')): ax.axvline(w, color=GR, ls=':', lw=1); ax.text(w * 1.05, 2e-4, nm, fontsize=8, color='#555')
    ax.set_ylim(1e-4, 2); ax.set_xlim(0.2, 150); ax.set_xlabel('wavelength (μm)'); ax.set_title(title, fontsize=9.5); ax.legend(fontsize=7.5, loc='lower left')
axs[0].set_ylabel('λF_λ (relative)')
fig.tight_layout(); fig.savefig(P2 + 'fig_sed.png'); plt.close(fig)
fig, ax = plt.subplots(figsize=(8.6, 3.9)); R = np.logspace(-1, 1.5, 200); T = (3.828e26 / (4 * np.pi * (R * 1.496e11) ** 2 * 5.670374e-8)) ** .25
ax.semilogx(R, T, color=C2, lw=2, label='shell temperature (K)'); ax2 = ax.twinx(); ax2.semilogx(R, 4 * np.pi * (R * 1.496e11) ** 2 * 1.0 / 3.30e23, color=C1, lw=2, label='mass at 1 kg/m² (Mercury masses)'); ax2.set_yscale('log')
ax.set_xlabel('shell radius (AU)'); ax.set_ylabel('equilibrium temperature (K)', color=C2); ax2.set_ylabel('mass needed (Mercury masses)', color=C1); ax2.spines['right'].set_visible(True); ax2.grid(False)
ax.axvline(1, color=GR, ls=':'); ax.set_title('The trade-off: a larger shell runs colder (more efficient) but needs more material', fontsize=9.5)
fig.tight_layout(); fig.savefig(P2 + 'fig_tradeoff.png'); plt.close(fig)
# ---- part 3 ----
e = np.array(c['drake_edges']); hh = np.array(c['drake_hist']) / sum(c['drake_hist']); fig, ax = plt.subplots(figsize=(8.6, 3.9))
cen = (e[:-1] + e[1:]) / 2; ax.bar(cen, hh, width=.9, color=[C2 if x < 0 else C1 for x in cen])
ax.axvline(np.log10(c['Npt']), color='k', ls='--'); ax.text(np.log10(c['Npt']) - 9.5, max(hh) * 1.02, f"point estimate N ≈ {c['Npt']:,.0f} →", fontsize=8.5)
ax.text(-38, max(hh) * .85, f"{c['p_alone']*100:.0f}% of the probability:\nN < 1, alone in the galaxy", color=C2, fontsize=9)
ax.set_xlabel('log₁₀ N, communicating civilisations in the Milky Way'); ax.set_ylabel('probability'); ax.set_xlim(-40, 11)
ax.set_title('The Drake equation with its uncertainty kept: same ranges, a very different conclusion', fontsize=9.5)
fig.tight_layout(); fig.savefig(P3 + 'fig_drake.png'); plt.close(fig)
fig, axs = plt.subplots(1, 3, figsize=(11, 3.9))
for ax, (p, W) in zip(axs, c['landis'].items()):
    W = np.array(W, float); W[W < 0] = np.nan; im = ax.imshow(W, cmap='viridis'); ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    ax.set_title(f'p = {p}: {np.mean(~np.isnan(W))*100:.1f}% of sites settled', fontsize=9.5)
fig.suptitle("Landis's percolation model: each colony founds new ones with probability p. Below a threshold, expansion fizzles; above it, it fills the galaxy (colour = time of settlement)", fontsize=9)
fig.tight_layout(); fig.savefig(P3 + 'fig_percolation.png'); plt.close(fig)
print('ok')
