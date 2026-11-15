import json, math, numpy as np, matplotlib, networkx as nx
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from enigma import scrambler, plug_perm, A26
from collections import Counter
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3'
OUT='../../intelligence/breaking-enigma/'; R=json.load(open('enigma_results.json'))

# 1. cycles of the first product for the worked example, with and without the plugboard
ex = R['example']; order = tuple(ex['order']); pos = ex['pos']; pairs6 = [(0, 12), (5, 8), (13, 21), (15, 18), (19, 20), (22, 25)]
S = plug_perm(pairs6); A1 = scrambler(order, (pos[0], pos[1], (pos[2] + 1) % 26), 'A')[0]; A4 = scrambler(order, (pos[0], pos[1], (pos[2] + 4) % 26), 'A')[0]
def cycles(p):
    seen = set(); out = []
    for i in range(26):
        if i in seen: continue
        c = []; j = i
        while j not in seen: seen.add(j); c.append(j); j = p[j]
        out.append(c)
    return sorted(out, key=len, reverse=True)
plain = A4[A1]; steck = S[A4[A1[S]]]
fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.2))
for ax, p, title in [(axes[0], plain, 'Without the plugboard'), (axes[1], steck, 'With six plugboard pairs')]:
    cyc = cycles(p); cols = [C1, C1, C2, C2, C3, C3, PU, PU]; cx = 0
    centres = {}; x0 = 0
    for k, c in enumerate(cyc):
        r = 0.32 + 0.085 * len(c); cx = x0 + r; x0 = cx + r + 0.35
        th = np.pi / 2 - 2 * np.pi * np.arange(len(c)) / len(c)
        xs, ys = cx + r * np.cos(th), r * np.sin(th)
        ax.add_patch(plt.Circle((cx, 0), r, fill=False, color=cols[k % 8], lw=1.4, alpha=.6))
        for x, y, L in zip(xs, ys, c): ax.text(x, y, A26[L], ha='center', va='center', fontsize=9, bbox=dict(boxstyle='circle,pad=0.18', fc='white', ec=cols[k % 8]))
        ax.text(cx, -r - 0.3, f'length {len(c)}', ha='center', fontsize=8.5, color=cols[k % 8])
    ax.set_xlim(-0.2, x0); ax.set_ylim(-1.75, 1.35); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(f'{title}: cycle lengths {", ".join(str(len(c)) for c in cyc)}', fontsize=10)
fig.suptitle('The permutation that takes the 1st letter of each indicator to the 4th, for one day key', fontsize=10.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_cycles.png'); plt.close(fig)

# 2. catalogue: how many settings share a characteristic; messages needed
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.8))
h = np.array(R['per_setting_hist'], float); k = np.arange(len(h)); cum = np.cumsum(h) / h.sum()
ax[0].step(k, cum, where='post', color=C1, lw=1.8); ax[0].set_xscale('log'); ax[0].set_xlim(0.9, 199)
ax[0].set_xlabel('number of settings sharing the day\'s characteristic (candidates to test)'); ax[0].set_ylabel('fraction of the 105,456 settings')
c = R['catalogue']
ax[0].set_title(f'{c["distinct"]:,} distinct characteristics; {c["unique_settings"]/c["settings"]:.0%} of settings are unique', fontsize=9.5)
for x in (1, 10): ax[0].axvline(x, color=GR, ls=':'); ax[0].text(x * 1.05, cum[x] - 0.06, f'{cum[x]:.0%} ≤ {x}', fontsize=8)
m = np.array(R['messages_needed']['hist'], float); ax[1].bar(np.arange(len(m)), m / m.sum(), color=C2, width=1)
ax[1].axvline(R['messages_needed']['mean'], color='k', ls='--'); ax[1].text(R['messages_needed']['mean'] + 2, ax[1].get_ylim()[1] * .85, f'mean {R["messages_needed"]["mean"]:.0f}', fontsize=8.5)
ax[1].set_xlabel('messages in a day\'s traffic needed to fill in all three permutations'); ax[1].set_ylabel('probability'); ax[1].set_xlim(40, 180)
ax[1].set_title('Random message keys (operators\' habits needed fewer)', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_catalogue.png'); plt.close(fig)

# 3. crib placement: no letter enciphers to itself
P = R['placement']; ci, cr = P['cipher'], P['crib']; n = P['n']
fig, ax = plt.subplots(figsize=(11.5, 3.6)); ax.axis('off')
show = [0, 1, 2, P['true'], 3]
ax.text(0, 6.2, 'ciphertext', fontsize=8.5, color='#555', ha='right')
for i, ch in enumerate(ci): ax.text(i + 0.5, 6.2, ch, ha='center', family='monospace', fontsize=9.5, fontweight='bold')
for row, o in enumerate([0, 1, 2, 3, P['true']]):
    y = 5 - row; clash = [i for i in range(len(cr)) if ci[o + i] == cr[i]]
    for i, ch in enumerate(cr):
        col = C2 if i in clash else ('#222' if o == P['true'] else '#999')
        ax.text(o + i + 0.5, y, ch, ha='center', family='monospace', fontsize=9.5, color=col, fontweight='bold' if i in clash else 'normal',
                bbox=dict(boxstyle='square,pad=0.1', fc='#fde3d6', ec='none') if i in clash else None)
    ax.text(-0.3, y, f'offset {o}: ' + ('impossible' if clash else 'possible'), ha='right', fontsize=8.5, color=C2 if clash else C3)
ax.set_xlim(-6, len(ci) + 0.5); ax.set_ylim(0, 7)
ax.set_title(f'Sliding the crib along the message: any letter that would encipher to itself (highlighted) rules the position out. {len(P["ok"])} of {n} positions survive.', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_placement.png'); plt.close(fig)

# 4. the bombe: menu graph and stops
B = R['bombe']; fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw=dict(width_ratios=[1, 1.15]))
G = nx.MultiGraph()
for i, (a, b) in enumerate(zip(B['crib'], B['cipher'])): G.add_edge(a, b, label=str(i + 1))
pos_ = nx.kamada_kawai_layout(nx.Graph(G)); main = max(nx.connected_components(nx.Graph(G)), key=len)
for n_ in set(G) - main: pos_[n_] = pos_[n_] * 0.3 + np.array([0.85, 0.75]) if n_ == 'H' else pos_[n_]
if 'Q' in pos_: pos_['Q'] = pos_['H'] + np.array([0.22, 0.0])
cyc_edges = set()
for cyc in nx.cycle_basis(nx.Graph(G)):
    for u, v in zip(cyc, cyc[1:] + cyc[:1]): cyc_edges.add(frozenset((u, v)))
seen_pairs = Counter()
for u, v, d in G.edges(data=True):
    multi = G.number_of_edges(u, v) > 1; on = frozenset((u, v)) in cyc_edges or multi
    k = seen_pairs[frozenset((u, v))]; seen_pairs[frozenset((u, v))] += 1
    p0, p1 = np.array(pos_[u]), np.array(pos_[v]); nrm = np.array([-(p1 - p0)[1], (p1 - p0)[0]]); bend = (0.25 if k == 0 else -0.25) if multi else 0
    t = np.linspace(0, 1, 30)[:, None]; mid = (p0 + p1) / 2 + bend * nrm; curve = (1 - t)**2 * p0 + 2 * t * (1 - t) * mid + t**2 * p1
    ax[0].plot(curve[:, 0], curve[:, 1], color=C2 if on else GR, lw=2 if on else 1, zorder=1)
    lm = curve[15]; ax[0].text(lm[0], lm[1], d['label'], fontsize=7, color='#444', ha='center', va='center', bbox=dict(fc='white', ec='none', pad=0.5))
for n_, (x, y) in pos_.items(): ax[0].text(x, y, n_, ha='center', va='center', fontsize=10, fontweight='bold', bbox=dict(boxstyle='circle,pad=0.25', fc='#e8f0fa' if n_ != B['test'] else '#ffe6a8', ec=C1))
ax[0].axis('off'); ax[0].set_title(f'The menu: crib and ciphertext letters joined at each position.\nLoops in orange (B–T is joined twice); test letter {B["test"]}', fontsize=9)
runs = B['runs']
for dg, col, lab in [(False, C2, 'loops only (Turing\'s bombe)'), (True, C1, 'with Welchman\'s diagonal board')]:
    rr = [r for r in runs if r['diagonal'] == dg]; ax[1].semilogy([r['L'] for r in rr], [r['stops'] for r in rr], 'o-', color=col, label=lab)
for r in runs:
    if not r['diagonal'] and (r['L'] == 8 or r['loops'] != [q for q in runs if q['L'] == r['L'] - 1 and not q['diagonal']][0]['loops']):
        ax[1].annotate(f"{r['loops']} loop{'s' if r['loops'] != 1 else ''}", (r['L'], r['stops']), xytext=(4, 8), textcoords='offset points', fontsize=8, color=C2)
ax[1].axhline(1, color=C3, ls=':'); ax[1].text(8, 1.25, 'only the true setting', fontsize=8, color=C3)
ax[1].set_xlabel('length of crib used (letters)'); ax[1].set_ylabel('stops among 17,576 rotor positions'); ax[1].legend(fontsize=8.5)
ax[1].set_title('Stops for one rotor order, as the crib grows', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_bombe.png'); plt.close(fig)
print('done')
