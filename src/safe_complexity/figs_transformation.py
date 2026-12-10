"""Figures for Scaled Agile, Formally 4 (python3 figs_transformation.py)."""
import json, sys, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from transformation import *
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
OUT = sys.argv[2] if len(sys.argv) > 2 else '../../complexity/safe-4-transformation/'
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'transformation_results.json'))
def save(fig, p): fig.tight_layout(); fig.savefig(OUT + p); plt.close(fig)
def m(rs, k='value'): return float(np.mean([x[k] for x in rs]))
def se(rs, k='value'): v = np.array([x[k] for x in rs]); return float(v.std(ddof=1) / np.sqrt(len(v)))

# 1. the enterprise under three team structures
cmap = plt.get_cmap('tab20')
fig, ax = plt.subplots(1, 3, figsize=(12.5, 2.9))
for a, (name, title) in zip(ax, (('by technical layer', 'Before: teams by technical layer'), ('by value stream', 'Teams by value stream'), ('local search', 'Teams found by local search'))):
    team, art = ORGS[name]
    for c in range(NCAP):
        x = CS[c] * 2 + (c % 2); y = NL - 1 - CL[c]
        a.add_patch(plt.Rectangle((x, y), .92, .92, color=cmap(team[c] % 20), ec='k' if art[team[c]] else 'none', lw=1.6 if art[team[c]] else 0))
        a.text(x + .46, y + .46, str(team[c] + 1), ha='center', va='center', fontsize=7)
    a.set_xlim(-.1, 12); a.set_ylim(-.1, 4); a.set_aspect('equal'); a.grid(False)
    a.set_xticks(np.arange(NS) * 2 + 1); a.set_xticklabels(STREAMS, fontsize=7.5, rotation=30)
    a.set_yticks(np.arange(NL) + .46); a.set_yticklabels(LAYERS[::-1], fontsize=7.5)
    for sp in a.spines.values(): sp.set_visible(False)
    a.set_title(f"{title}\n{int(cut(team))} of {int(A.sum() // 2)} dependencies cross teams", fontsize=9.5)
save(fig, 'fig_orgs.png')

# 2. the transformation, step by step
cum = R['cumulative']; names = list(cum); vals = [m(cum[n]) for n in names]; errs = [1.96 * se(cum[n]) for n in names]
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={'width_ratios': [1.35, 1]})
x = np.arange(len(names)); base = vals[0]
for i in range(len(names)):
    if i == 0: ax[0].bar(i, vals[0], color=GR)
    else:
        d = vals[i] - vals[i - 1]; ax[0].bar(i, d, bottom=vals[i - 1], color=C3 if d >= 0 else C2)
    ax[0].errorbar(i, vals[i], yerr=errs[i], color='k', capsize=3, lw=1)
    ax[0].text(i, vals[i] + errs[i] + .25, f"{vals[i]:.1f}", ha='center', fontsize=8.5)
ax[0].axhline(m(R['oracle']), color=PU, ls='--', lw=1); ax[0].text(-.4, m(R['oracle']) + .2, 'all steps with perfect estimates', color=PU, fontsize=8, ha='left')
ax[0].set_xticks(x); ax[0].set_xticklabels(['baseline'] + ['+ ' + n for n in names[1:]], rotation=25, ha='right', fontsize=8.5)
ax[0].set_ylabel('value delivered in the year (£m)'); ax[0].set_ylim(base * .7, max(vals + [m(R['oracle'])]) * 1.08); ax[0].grid(axis='x', visible=False)
ax[0].set_title('Value delivered in a year as each step is added (mean of 200 years, 95% intervals)', fontsize=9.5)
pr = np.array([np.mean([x['pred_by_pi'] for x in cum[n]], 0) for n in names])
for i, n in enumerate(names): ax[1].plot(np.arange(1, NPI + 1), 100 * pr[i], 'o-', ms=4, label=n, color=plt.get_cmap('viridis')(i / (len(names) - 1)))
ax[1].axhspan(80, 100, color=C3, alpha=.08); ax[1].text(1.05, 98, "SAFe's target band, 80–100%", fontsize=8, color=C3)
ax[1].set_xticks(range(1, NPI + 1)); ax[1].set_xlabel('Planning Interval'); ax[1].set_ylabel('planned value achieved (%)'); ax[1].legend(fontsize=7.5, loc='center right', bbox_to_anchor=(1, .38)); ax[1].set_ylim(65, 100)
ax[1].set_title('PI predictability: committed value delivered within the PI', fontsize=9.5)
save(fig, 'fig_waterfall.png')

# 3. interactions: each step alone, as part of the sequence, and as the last step removed
steps = names[1:]; b0 = m(cum['baseline']); full = m(cum[names[-1]])
alone = [m(R['alone'][n]) - b0 for n in steps]; seq = [vals[i + 1] - vals[i] for i in range(len(steps))]; last = [full - m(R['all_but'][n]) for n in steps]
fig, ax = plt.subplots(figsize=(8.8, 4.2)); y = np.arange(len(steps)); h = .26
ax.barh(y - h, alone, h, color=BR, label='added alone to the baseline'); ax.barh(y, seq, h, color=C3, label='added in sequence (left to right above)')
ax.barh(y + h, last, h, color=C1, label='removed from the full set')
ax.set_yticks(y); ax.set_yticklabels(steps); ax.invert_yaxis(); ax.axvline(0, color='k', lw=.8); ax.set_xlabel('change in value delivered in the year (£m)')
ax.legend(fontsize=8, loc='lower right'); ax.grid(axis='y', visible=False)
ax.set_title('What each step is worth depends on what else has been done', fontsize=10)
save(fig, 'fig_interactions.png')

# 4. hand-off delay and the value of reorganising
L = R['latency']; lats = [0, 1, 2, 4]
fig, ax = plt.subplots(1, 2, figsize=(11, 3.9))
for o, c in (('by technical layer', C2), ('local search', C3)):
    ax[0].errorbar(lats, [m(L[f'{o}|{l}']) for l in lats], yerr=[1.96 * se(L[f'{o}|{l}']) for l in lats], fmt='o-', color=c, capsize=3, label=f'teams {o}' if o != 'local search' else 'teams organised around value (local search)')
    ax[1].plot(lats, [100 * m(L[f'{o}|{l}'], 'predictability') for l in lats], 'o-', color=c)
ax[0].set_xlabel('hand-off delay (multiple of 0.5 week in an ART, 1.5 weeks across ARTs)'); ax[0].set_ylabel('value delivered in the year (£m)'); ax[0].legend(fontsize=8.5)
ax[1].set_xlabel('hand-off delay (same multiple)'); ax[1].set_ylabel('PI predictability (%)')
ax[0].set_title('The value of reorganising grows with the cost of a hand-off', fontsize=9.5); ax[1].set_title('Predictability under each structure', fontsize=9.5)
for a in ax: a.set_xticks(lats)
save(fig, 'fig_latency.png')

# 5. one PI on the teams' boards, before and after
def gantt(a, org, cfg, title):
    tr, sl, pa = year(backlog(1003), org=org, trace=True, **cfg)
    team = ORGS[org][0]; cols = plt.get_cmap('tab20')
    fs = sorted({sl[s]['f'] for k, t, d, s in tr if t < PIW})
    for k, t, d, s in tr:
        if t >= PIW: continue
        f = sl[s]['f']; a.broken_barh([(t, min(d, PIW + 4 - t))], (k - .4, .8), color=cols(fs.index(f) % 20), ec='w', lw=.4)
    a.axvline(PIW, color='k', lw=1, ls='--'); a.text(PIW + .1, -1.1, 'end of PI', fontsize=7.5)
    a.set_yticks(range(NT)); a.set_yticklabels([f'team {i + 1}' for i in range(NT)], fontsize=7); a.set_xlim(0, PIW + 4); a.set_ylim(NT - .4, -1.4)
    a.set_xlabel('weeks'); a.set_title(title, fontsize=9.5); a.grid(axis='y', visible=False)
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), sharex=True)
gantt(ax[0], 'by technical layer', dict(split=True, rule='WSJF', method='greedy WSJF', sig=.6), 'First PI, teams by technical layer (split features, WSJF)')
gantt(ax[1], 'local search', dict(split=True, rule='chain WSJF', method='greedy WSJF', sig=.6), 'First PI, teams organised around value (chain WSJF)')
save(fig, 'fig_gantt.png')
print('done')
