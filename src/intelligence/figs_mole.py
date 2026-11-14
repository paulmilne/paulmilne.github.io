"""Figures for 'The Mole Hunt'."""
import json, math, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mole import update, entropy, choose, hunt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
OUT = '../../intelligence/mole-hunt/'
R = json.load(open('mole_results.json'))

# ---- 1. base rates ----
N = np.logspace(0.7, 3.5, 200); s = 0.9
fig, ax = plt.subplots(figsize=(7, 4))
for fp, c in [(0.1, C2), (0.01, BR), (0.001, C1)]:
    ax.semilogx(N, s/N/(s/N + fp*(1 - 1/N)), color=c, lw=2, label=f'false-positive rate {fp:g}')
ax.axvline(500, color=GR, ls=':'); ax.plot(500, R['base_500_0.1'][0], 'o', color=C2)
ax.annotate(f"500 officers, 10% false positives:\n~{R['base_500_0.1'][1]:.0f} flagged, each {R['base_500_0.1'][0]:.1%} likely to be the mole",
            (500, R['base_500_0.1'][0]), xytext=(7, 0.22), fontsize=8.5, arrowprops=dict(arrowstyle='->', color=GR))
ax.set_xlabel('number of officers under suspicion (one mole)'); ax.set_ylabel('P(mole | flagged by the test)'); ax.set_ylim(0, 1)
ax.legend(fontsize=8.5, loc='upper right'); ax.set_title('A test that catches the mole 90% of the time, applied to everyone', fontsize=10)
fig.tight_layout(); fig.savefig(OUT+'fig_baserate.png'); plt.close(fig)

# ---- 2. one Bayesian hunt, step by step ----
# seed chosen for a typical run (12 secrets; the mean is 11)
rng = np.random.default_rng(8); n = 16; q, f = 0.7, 0.05; mole = 11; post = np.ones(n)/n
P = [post.copy()]; Hs = [entropy(post)]; groups = []; leaks = []
while post.max() < 0.95 and len(P) < 40:
    S = choose(post, "smiley", q, f, rng); leaked = rng.random() < (q if S[mole] else f)
    post = update(post, S, leaked, q, f); P.append(post.copy()); Hs.append(entropy(post)); groups.append(S); leaks.append(leaked)
P = np.array(P)
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw=dict(width_ratios=[1.5, 1]))
im = ax[0].imshow(P.T, aspect='auto', cmap='Oranges', vmin=0, vmax=1, origin='lower')
for t, (S, L) in enumerate(zip(groups, leaks)):
    ys = np.where(S)[0]; ax[0].plot([t + 0.5]*len(ys), ys, '.', color=C1, ms=3)
    ax[0].text(t + 1, n - 0.45, '✓' if L else '✗', ha='center', fontsize=8, color=C2 if L else GR)
ax[0].axhline(mole, color=C3, lw=0.8, ls='--'); ax[0].text(0.2, mole + 0.3, 'the mole', color=C3, fontsize=8)
ax[0].set_xlabel('planted secrets so far'); ax[0].set_ylabel('suspect'); ax[0].grid(False); ax[0].set_ylim(-0.5, n + 0.1)
ax[0].set_title('suspicion of 16 officers after each planted secret\n(blue dots: who was given it; top row: ✓ it leaked, ✗ it did not)', fontsize=9.5)
fig.colorbar(im, ax=ax[0], fraction=0.03, pad=0.02, label='P(mole)')
ax[1].plot(Hs, 'o-', color=C1, label='uncertainty left (bits)'); ax[1].plot(range(len(Hs)), np.maximum(4 - R['capacity']*np.arange(len(Hs)), 0), color=GR, ls='--', label=f'fastest possible on average: {R["capacity"]:.2f} bits per secret')
ax[1].set_xlabel('planted secrets'); ax[1].set_ylabel('entropy of the posterior (bits)'); ax[1].legend(fontsize=8)
ax[1].set_title('each secret leaks only 70% of the time when fed\nto the mole, and 5% of the time anyway', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT+'fig_hunt.png'); plt.close(fig)
print('example hunt: tests', len(groups), 'found', int(np.argmax(P[-1])), 'true', mole)

# ---- 3. strategies compared ----
S = R['strategies']; labels = {'one': 'one suspect at a time', 'random_half': 'random half', 'smiley': 'most informative group'}
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
for a, n in zip(ax, (16, 64)):
    x = np.arange(2); w = 0.26
    for i, (k, c) in enumerate([('one', GR), ('random_half', BR), ('smiley', C1)]):
        vals = [S[f'{n}_1.0_0.0_{k}'][0], S[f'{n}_0.7_0.05_{k}'][0]]
        b = a.bar(x + (i - 1)*w, vals, w, color=c, label=labels[k])
        for xx, v in zip(x + (i - 1)*w, vals): a.text(xx, v + 0.5, f'{v:.1f}', ha='center', fontsize=7.5)
    a.plot([-0.4, 0.4], [math.log2(n)]*2, color='k', lw=1.4); a.plot([0.6, 1.4], [math.log2(n)/R['capacity']]*2, color='k', lw=1.4, ls='--')
    a.set_xticks(x); a.set_xticklabels(['leaks reliable', 'leaks noisy\n(q = 0.7, f = 0.05)']); a.set_title(f'{n} suspects: mean number of planted secrets', fontsize=9.5)
ax[0].legend(fontsize=8, loc='upper left'); ax[1].text(1.42, math.log2(64)/R['capacity'] + 1, 'information\nlimit', fontsize=7.5, va='bottom')
fig.tight_layout(); fig.savefig(OUT+'fig_strategies.png'); plt.close(fig)

# ---- 4. canary trap codes ----
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
a = ax[0]; a.axis('off'); m = 3; names = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
tweaks = ['sentence 4: "early" / "in good time"', 'figure: 1,300 / 1,350', 'Dresden / Leipzig']
for i, nm in enumerate(names):
    bits = [(i >> (m - 1 - j)) & 1 for j in range(m)]
    a.text(0.02, 0.88 - i*0.11, f'copy {nm}', fontsize=9, transform=a.transAxes)
    for j, bb in enumerate(bits):
        a.add_patch(plt.Rectangle((0.2 + j*0.12, 0.84 - i*0.11), 0.1, 0.08, transform=a.transAxes, color=C2 if bb else C1, alpha=.8))
for j, t in enumerate(tweaks): a.text(0.2 + j*0.12 + 0.05, 0.98, f'tweak {j + 1}', ha='center', fontsize=8, transform=a.transAxes)
a.text(0.58, 0.55, 'Three independent two-way\nchanges give 2³ = 8 versions.\nWhichever version surfaces\nnames its recipient.\n\nIn general, log₂ n changes\nmark n copies.', fontsize=9, transform=a.transAxes, va='center')
a.set_title('A canary trap as a binary code', fontsize=10)
a = ax[1]; cs = [2, 3, 4, 5]; ns = [10, 100, 1000, 10000]
for c, col in zip(cs, [C1, C3, BR, C2]):
    a.semilogx(ns, [100*c*c*math.ceil(math.log(nn/1e-3)) for nn in ns], color=col, lw=1.5, ls='--')
    a.semilogx(ns, [math.ceil(math.log2(nn)) for nn in ns], color='k', lw=1.5) if c == 2 else None
a.set_yscale('log'); a.set_xlabel('number of copies n'); a.set_ylabel('number of variations needed')
a.text(150, 3.2, 'no collusion: log₂ n', fontsize=8.5); 
for c, col in zip(cs, [C1, C3, BR, C2]): a.text(10.5, 100*c*c*math.ceil(math.log(10/1e-3))*1.1, f'{c} colluding', fontsize=8, color=col)
a.set_title("Copies that survive comparison need far longer codes\n(Tardos's construction, 1 in 1,000 chance of accusing an innocent)", fontsize=9.5); a.set_ylim(2, 6e4)
fig.tight_layout(); fig.savefig(OUT+'fig_canary.png'); plt.close(fig)
