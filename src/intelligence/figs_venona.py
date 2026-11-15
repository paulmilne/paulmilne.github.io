import json, math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.stats import binom
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3'
OUT='../../intelligence/perfect-secrecy/'; R=json.load(open('venona_results.json'))

# 1. unicity distance: key equivocation against ciphertext length (Shannon's random-cipher approximation)
U = R['unicity']; D = U['D']; n = np.linspace(0, 35, 400)
fig, ax = plt.subplots(figsize=(10, 3.9))
for HK, col, lab in [(math.log2(26), GR, 'Caesar shift (4.7 bits)'), (U['H_sub'], C2, 'simple substitution (88 bits)'), (76.5, C1, 'Enigma (76.5 bits)')]:
    ax.plot(n, np.maximum(HK - D * n, 0), color=col, lw=2, label=lab); ax.plot(HK / D, 0, 'o', color=col)
    nl = HK / D; off = {'C': (8, 10), 's': (14, 12), 'E': (-14, 12)}[lab[0]]
    ax.annotate(f'{nl:.0f} letter' + ('s' if round(nl) != 1 else ''), (nl, 0), xytext=off, textcoords='offset points', ha='center', fontsize=8.5, color=col)
ax.plot(n, 4.70 * n, color=C3, lw=2, ls='--', label='one-time pad: the uncertainty grows with the message')
ax.set_ylim(0, 100); ax.set_xlabel('letters of ciphertext intercepted'); ax.set_ylabel('remaining uncertainty about the key (bits)')
ax.legend(fontsize=8.5, loc='upper right'); ax.set_title('Unicity distance: each letter of German gives away about 3.3 bits of redundancy', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_unicity.png'); plt.close(fig)

# 2. finding depth
T = R['depth_test']; kappa = R['kappa']; V = 10_000
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4))
hd, hr = np.array(T['hist_depth'][:6], float), np.array(T['hist_random'][:6], float); k = np.arange(6)
ax[0].bar(k - 0.2, np.where(hr > 0, hr, np.nan), 0.4, color=GR, label=f'pairs on different pages ({T["pairs"] - T["depth"]:,})')
ax[0].bar(k + 0.2, np.where(hd > 0, hd, np.nan), 0.4, color=C2, label=f'pairs sharing a page ({T["depth"]})')
ax[0].set_yscale('log'); ax[0].set_ylim(0.5, 2e6); ax[0].set_xlabel('identical ciphertext groups at the same position (of 50)'); ax[0].set_ylabel('number of message pairs')
for kk in range(1, 5): ax[0].text(kk, 1.3e6, f'{kk * T["up_db"] + (T["L"] - kk) * T["down_db"]:+.0f} db', ha='center', fontsize=8, color='#444')
ax[0].legend(fontsize=8, loc='center right'); ax[0].set_title(f'{T["N"]:,} messages: every pair tested. Prior odds of depth: {T["prior_db"]:.0f} db', fontsize=9.5)
Ls = np.arange(20, 401, 10); pairs = T['pairs']
axr = ax[1].twinx(); axr.spines['right'].set_visible(True); axr.grid(False)
for need, col in [(2, C1), (3, PU)]:
    det = 1 - binom.cdf(need - 1, Ls, kappa); fa = pairs * (1 - binom.cdf(need - 1, Ls, 1 / V))
    ax[1].plot(Ls, det, color=col, lw=2, label=f'P(true depth found), rule: ≥{need} identical groups')
    axr.semilogy(Ls, fa, color=col, lw=1.2, ls=':', label=f'false alarms among {pairs:,} pairs (≥{need})')
ax[1].set_ylim(0, 1.05); ax[1].set_xlabel('length of the overlap (code groups)'); ax[1].set_ylabel('probability of finding a true depth')
axr.set_ylabel('expected false alarms (dotted)'); axr.set_ylim(1e-3, 1e4)
h1, l1 = ax[1].get_legend_handles_labels(); h2, l2 = axr.get_legend_handles_labels(); ax[1].legend(h1 + h2, l1 + l2, fontsize=7.2, loc='center right')
ax[1].set_title('Longer overlaps: more depths found; a stricter rule cuts false alarms', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_depth.png'); plt.close(fig)

# 3. reading a depth
rd = R['read_depth']; ks = [int(x) for x in rd]; vals = [rd[str(x)] if str(x) in rd else rd[x] for x in ks]
fig, ax = plt.subplots(figsize=(7.5, 3.4))
ax.bar(ks, vals, color=[GR] + [C1] * 5); ax.text(1, 0.2, 'one message:\njust the\ncommonest\ngroup', ha='center', fontsize=7.5, color='#555'); ax.set_xlabel('number of messages enciphered with the same pad page (the depth)'); ax.set_ylabel('groups recovered')
for x, v in zip(ks, vals): ax.text(x, v + 0.02, f'{v:.0%}', ha='center', fontsize=9)
ax.set_ylim(0, 1.1); ax.set_title('Guessing the key group from code-group frequencies alone, one position at a time', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_reading.png'); plt.close(fig)
print('done')
