"""Figures for 'Scaled Agile, Formally 6: Ranking AI Epics Is Pandora's Box'."""
import sys, json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from ai_portfolio import weitzman_index, call
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 150, 'axes.grid': True, 'grid.alpha': .25, 'legend.frameon': False})
C1, C2, C3, GR, BR, PU = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#b08d3c', '#7b4fa3'
OUT = sys.argv[1] if len(sys.argv) > 1 else '../../complexity/safe-6-ai-portfolio/'
R = json.load(open('ai_portfolio_results.json'))
COL = {'big bets': C2, 'stage gate': C1, 'data platform first': BR, 'Pandora index': C3, 'oracle': GR}
def save(fig, p): fig.tight_layout(); fig.savefig(OUT + p); plt.close(fig)

# 1. the index: same expected value, more uncertainty, higher index
s = np.linspace(0.01, 1.4, 120); p, T, cost, c = .6, 2.0, 250.0, 40.0
m = 150 * np.exp(-s ** 2 / 2)                      # mean annual value held at £150k
idx = weitzman_index(p, m, s, T, cost, c)
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4))
ax[0].plot(s, idx, color=C3, lw=2, label='Weitzman index (reservation value)')
ax[0].axhline(p * T * 150 - cost, color=C2, lw=2, ls='--', label='expected net value if built blind')
ax[0].axhline(0, color='k', lw=.8)
ax[0].set_xlabel('uncertainty in annual value (log standard deviation)'); ax[0].set_ylabel('£k'); ax[0].legend(fontsize=8.5, loc='upper left')
ax[0].set_title('An epic worth −£70k on average is worth testing\nonce its value is uncertain enough', fontsize=9.5)
sg = np.linspace(-200, 600, 200)
for sv, cc in ((0.3, C1), (0.9, C3)):
    mm = 150 * np.exp(-sv ** 2 / 2); ax[1].plot(sg, p * T * call(mm, sv, np.maximum((cost + sg) / T, 1e-9)), color=cc, lw=2, label=f'uncertainty {sv}')
    iv = float(weitzman_index(p, mm, sv, T, cost, c)); ax[1].plot(iv, c, 'o', color=cc)
ax[1].axhline(c, color='k', lw=.8, ls=':'); ax[1].text(420, c + 4, 'cost of finding out', fontsize=8.5)
ax[1].set_xlabel('threshold σ (£k)'); ax[1].set_ylabel('E[(X − σ)⁺]  (£k)'); ax[1].legend(fontsize=8.5)
ax[1].set_title('The index is where the expected gain above σ\nequals the cost of finding out', fontsize=9.5)
save(fig, 'fig_index.png')

# 2. the strategies
M = R['main']; names = ['big bets', 'stage gate', 'data platform first', 'Pandora index', 'oracle']
def mean(k, q): return float(np.nanmean([x[q] for x in M[k]]))
def ci(k, q): v = np.array([x[q] for x in M[k]], float); return 1.96 * np.nanstd(v, ddof=1) / np.sqrt(np.isfinite(v).sum())
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={'width_ratios': [1.1, 1]})
x = np.arange(len(names))
ax[0].bar(x, [mean(k, 'net') / 1000 for k in names], color=[COL[k] for k in names], yerr=[ci(k, 'net') / 1000 for k in names], capsize=3)
for i, k in enumerate(names): ax[0].text(i, mean(k, 'net') / 1000 + .15, f"£{mean(k, 'net') / 1000:.2f}m", ha='center', fontsize=8.5)
ax[0].set_xticks(x); ax[0].set_xticklabels(['big bets\n(WSJF, build\ndirectly)', 'stage gate\n(fixed rules)', 'data platform\nfirst', 'Pandora\nindex', 'perfect\ninformation'], fontsize=8.5)
ax[0].set_ylabel('net value over three years (£m)'); ax[0].grid(axis='x', visible=False)
ax[0].set_title('Net value of the portfolio: value delivered minus all spending (1,000 portfolios)', fontsize=9.5)
names2 = names[:4]; w = .2
for j, (q, lab, c) in enumerate((('value', 'value delivered', C3), ('spend', 'spent', C1), ('wasted', 'spent on builds that failed', C2))):
    ax[1].bar(np.arange(4) + (j - 1) * w, [mean(k, q) / 1000 for k in names2], w, color=c, label=lab)
ax[1].set_xticks(np.arange(4)); ax[1].set_xticklabels(['big bets', 'stage gate', 'platform first', 'Pandora index'], fontsize=8.5)
ax[1].set_ylabel('£m'); ax[1].legend(fontsize=8.5); ax[1].grid(axis='x', visible=False); ax[1].set_title('Where the money goes', fontsize=9.5)
save(fig, 'fig_strategies.png')

# 3. sensitivity
Sn = R['sens']; fig, ax = plt.subplots(1, 3, figsize=(13, 3.9))
for a, (k, lab, fmt) in zip(ax, (('s0', 'uncertainty of the first estimate (log s.d.)', float), ('c_a', 'cost of analysis and spike (£k)', float), ('ready', 'share of data domains already ready', float))):
    vals = list(Sn[k]); xs = [fmt(v) for v in vals]
    for st in ['big bets', 'stage gate', 'data platform first', 'Pandora index']:
        a.plot(xs, [Sn[k][v][st]['net'] / 1000 for v in vals], 'o-', color=COL[st], label=st, ms=4)
    a.set_xlabel(lab); a.set_ylabel('net value (£m)')
ax[0].legend(fontsize=8); ax[0].set_title('Testing pays when estimates are poor', fontsize=9.5)
ax[1].set_title('...and when tests are cheap', fontsize=9.5); ax[2].set_title('Building every data enabler first gains little', fontsize=9.5)
save(fig, 'fig_sensitivity.png')
print('ok')
