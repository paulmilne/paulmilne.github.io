"""Figures for 'Using Ultra without blowing it', and the Banburismus simulation."""
import json, math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from ultra import LLR, H, R0, campaign, drift
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
OUT = '../../intelligence/ultra-secret/'; rng = np.random.default_rng(21); R = json.load(open('ultra_results.json')); N = 300

# ---- 1. the German CUSUM detector on three policies ----
fig, ax = plt.subplots(figsize=(10, 4.3))
for (xc, xu, c, lab) in [(0.2, 0.0, GR, 'reconnaissance only (no Ultra): 20% covered'), (0.375, 0.0, C1, 'Ultra with cover stories: 37.5% covered'), (0.2, 0.05, C2, 'reconnaissance + 5% unexplained Ultra attacks')]:
    for k in range(3):
        o = rng.choice(3, size=N, p=[xc, xu, 1 - xc - xu]); S = [0.0]
        for v in o:
            S.append(max(0.0, S[-1] + LLR[v]))
            if S[-1] > H: break
        ax.plot(S, color=c, lw=1.6 if k == 0 else 0.9, alpha=1 if k == 0 else .5, label=lab if k == 0 else None)
        if S[-1] > H: ax.plot(len(S) - 1, S[-1], 'x', color=c, ms=9, mew=2)
ax.axhline(H, color='k', ls='--', lw=1); ax.text(N - 2, H + 0.12, 'German alarm: cipher compromised (19:1 odds)', ha='right', fontsize=8.5)
ax.set_xlabel('convoys'); ax.set_ylabel('CUSUM of log-likelihood ratio'); ax.legend(fontsize=8, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=3); ax.set_ylim(0, 4.4)
ax.set_title('What the German statisticians would see: evidence accumulates, and an alarm (×) ends Ultra', fontsize=10)
fig.tight_layout(); fig.savefig(OUT+'fig_cusum.png'); plt.close(fig)

# ---- 2. the trade-off frontier ----
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4))
xs = np.arange(0.2, 0.56, 0.025); cov = [campaign(x, 0.0, runs=2500, rng=rng) for x in xs]
xus = np.arange(0.0, 0.081, 0.01); unc = [campaign(0.2, x, runs=2500, rng=rng) for x in xus]
ax[0].plot([c[1] for c in cov], [c[0] for c in cov], 'o-', color=C1, label='more covered attacks (spotting flight first)')
ax[0].plot([c[1] for c in unc], [c[0] for c in unc], 's-', color=C2, label='more unexplained attacks')
for x, c in zip(xs, cov):
    if round(x, 3) in (0.25, 0.3, 0.35, 0.4, 0.45, 0.5): ax[0].annotate(f'{x:.2f}', (c[1], c[0]), xytext=(5, -11), textcoords='offset points', fontsize=7.5, color=C1)
ax[0].axvline(0.05, color=GR, ls=':'); ax[0].text(0.06, 64, '5% risk', fontsize=8, color='#555')
ax[0].set_xlabel('probability that the Germans detect the break during the campaign'); ax[0].set_ylabel('convoys attacked (of 300)'); ax[0].legend(fontsize=8)
ax[0].set_title('Attacks against the risk of losing Ultra', fontsize=10)
safe = [(x, c) for x, c in zip(xs, cov) if c[1] <= 0.05]; xbest, cbest = max(safe, key=lambda z: z[1][0])
print('best with P(lost) <= 5%:', xbest, cbest)
Rg = np.array(R['grid']); xcs = np.unique(Rg[:, 0]); xuu = np.unique(Rg[:, 1]); Z = np.full((len(xuu), len(xcs)), np.nan)
for xc, xu, a, pl in Rg: Z[np.searchsorted(xuu, xu), np.searchsorted(xcs, xc)] = a
im = ax[1].pcolormesh(xcs, xuu, Z, cmap='viridis', shading='nearest'); fig.colorbar(im, ax=ax[1], label='convoys attacked (of 300)')
ax[1].plot(R['best'][0], R['best'][1], '*', color='w', ms=14, mec='k'); ax[1].set_xlabel('fraction of convoys attacked with cover'); ax[1].set_ylabel('fraction attacked without cover')
ax[1].set_title('Expected attacks, including the fall-back to reconnaissance\nafter the Germans change the cipher (★ best)', fontsize=9.5); ax[1].grid(False)
fig.tight_layout(); fig.savefig(OUT+'fig_frontier.png'); plt.close(fig)
json.dump(dict(safe_best=[float(xbest), float(cbest[0]), float(cbest[1])]), open('ultra_extra.json', 'w'))

# ---- 3. Banburismus: decibans for two messages at a trial alignment ----
freq = dict(e=17.40, n=9.78, i=7.55, s=7.27, r=7.00, a=6.51, t=6.15, d=5.08, h=4.76, u=4.35, l=3.44, c=3.06, g=3.01, m=2.53, o=2.51,
            b=1.89, w=1.89, f=1.66, k=1.21, z=1.13, p=0.79, v=0.67, j=0.27, y=0.04, x=0.03, q=0.02)
p = np.array(list(freq.values())); p = p/p.sum(); kappa = (p*p).sum()
up, down = 10*math.log10(kappa*26), 10*math.log10((1 - kappa)*26/25)
print(f"German plaintext coincidence rate kappa = {kappa:.4f} (1 in {1/kappa:.1f}); repeat +{up:.2f} db, non-repeat {down:.3f} db")
L = 60; trials = 20000
# aligned: same machine positions -> ciphertext letters agree exactly when plaintext letters agree
same = rng.random((trials, L)) < kappa; diff = rng.random((trials, L)) < 1/26
score_same = same.sum(1)*up + (L - same.sum(1))*down; score_diff = diff.sum(1)*up + (L - diff.sum(1))*down
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.8))
from scipy.stats import binom
ks = np.arange(0, 21); vals = ks*up + (L - ks)*down
ax[0].bar(vals - 0.35, binom.pmf(ks, L, 1/26), width=0.7, color=GR, alpha=.8, label='wrong alignment (random agreement, 1 in 26)')
ax[0].bar(vals + 0.35, binom.pmf(ks, L, kappa), width=0.7, color=C1, alpha=.85, label=f'right alignment (plaintext agreement, 1 in {1/kappa:.0f})')
ax[0].axvline(0, color='k', lw=.8); ax[0].set_xlim(-12, 30); ax[0].set_ylabel('probability')
ax[0].set_xlabel('total weight of evidence over 60 overlapping letters (decibans)'); ax[0].legend(fontsize=7.5, loc='upper right')
ax[0].set_title(f'Each repeated letter: +{up:.1f} db; each non-repeat: {down:.2f} db', fontsize=9.5)
for src_p, c in [(kappa, C1), (1/26, GR)]:
    for j in range(6):
        w = [0.0]
        while -20 < w[-1] < 20 and len(w) < 900: w.append(w[-1] + (up if rng.random() < src_p else down))
        ax[1].plot(w, color=c, lw=1, alpha=.85)
ax[1].axhline(20, color=C3, ls='--'); ax[1].axhline(-20, color=C2, ls='--'); ax[1].text(5, 21.5, 'accept: 100:1 for this alignment', fontsize=8, color=C3); ax[1].text(5, -24.5, 'reject: 100:1 against', fontsize=8, color=C2)
ax[1].set_ylim(-27, 27)
ax[1].set_xlabel('letters compared'); ax[1].set_ylabel('running total (decibans)'); ax[1].set_title('Sequential testing: stop when the evidence is decisive', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT+'fig_banburismus.png'); plt.close(fig)
acc = np.mean(score_same > 0); rej = np.mean(score_diff < 0)
print(f"60 letters: right alignment scores > 0 in {acc:.3f}, wrong alignment < 0 in {rej:.3f}; mean scores {score_same.mean():.1f} / {score_diff.mean():.1f} db")
# SPRT: letters needed to reach +/-20 db
def sprt(src_p, A=20, B=-20, maxn=5000):
    n = []
    for _ in range(4000):
        s = 0; k = 0
        while B < s < A and k < maxn: s += up if rng.random() < src_p else down; k += 1
        n.append((k, s >= A))
    n = np.array(n); return n[:, 0].mean(), n[:, 1].mean()
print("SPRT to 100:1, right alignment: mean letters, P(accept)", sprt(kappa)); print("SPRT, wrong alignment: mean letters, P(accept)", sprt(1/26))
