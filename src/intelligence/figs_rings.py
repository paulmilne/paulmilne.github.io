"""Figures for 'Spy rings as networks'."""
import json, numpy as np, networkx as nx, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.optimize import brentq
from rings import TOPS, star, hierarchy, cells, amateur, two_groups, rollup, expected_loss
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
COL = {"star": C1, "hierarchy": C3, "cells": BR, "cells_x": PU, "amateur": C2}
OUT = '../../intelligence/spy-rings-percolation/'
rng = np.random.default_rng(11)

def layout(k, G):
    if k == "star": return nx.shell_layout(G, [[0], list(range(1, 41))])
    if k == "hierarchy":
        pos = {0: (0, 0)}; cuts = list(G.neighbors(0))
        for i, c in enumerate(cuts):
            a = 2*np.pi*i/len(cuts); pos[c] = (0.45*np.cos(a), 0.45*np.sin(a))
            ag = [v for v in G.neighbors(c) if v != 0]
            for j, v in enumerate(ag): b = a + (j - (len(ag) - 1)/2)*0.16; pos[v] = (np.cos(b), np.sin(b))
        return pos
    if k in ("cells", "cells_x"):
        pos = {0: (0, 0)}; leaders = list(G.neighbors(0))
        for i, L in enumerate(sorted(leaders)):
            a = 2*np.pi*i/len(leaders); cx, cy = 0.75*np.cos(a), 0.75*np.sin(a)
            mem = list(range(L, L + 5))
            for j, v in enumerate(mem): b = a + np.pi + 2*np.pi*j/5; pos[v] = (cx + 0.2*np.cos(b), cy + 0.2*np.sin(b))
        return pos
    return nx.spring_layout(G, seed=4, k=0.35)
LAY = {k: layout(k, G) for k, (_, G) in TOPS.items()}

# ---- 1. the five topologies ----
fig, ax = plt.subplots(1, 5, figsize=(14, 3.4))
for a, (k, (name, G)) in zip(ax, TOPS.items()):
    pos = LAY[k]; nx.draw_networkx_edges(G, pos, ax=a, edge_color='#bbb', width=0.8)
    nx.draw_networkx_nodes(G, pos, ax=a, node_size=[90 if v == 0 else 26 for v in G], node_color=['k' if v == 0 else COL[k] for v in G])
    a.set_title(name.replace(': ', ':\n'), fontsize=9); a.axis('off'); a.set_aspect('equal')
fig.text(0.5, 0.02, 'Each ring has 41 members; the controller is black.', ha='center', fontsize=8.5)
fig.tight_layout(rect=(0, 0.05, 1, 0.93)); fig.savefig(OUT+'fig_topologies.png'); plt.close(fig)

# ---- 2. expected loss against betrayal probability ----
ps = np.linspace(0, 1, 21)
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
curves = {}
for k, (name, G) in TOPS.items():
    L = [expected_loss(G, p, 2500, rng=rng) for p in ps]; curves[k] = L
    ax[0].plot(ps, L, color=COL[k], lw=2, label=name)
    hub = max(G.degree, key=lambda d: d[1])[0]
    ax[1].plot(ps, [expected_loss(G, p, 1500, target=hub, rng=rng) for p in ps], color=COL[k], lw=2)
for a in ax: a.set_xlabel('probability p that an arrested member betrays each contact'); a.set_ylim(0, 1.02)
ax[0].set_ylabel('expected fraction of the ring lost'); ax[0].legend(fontsize=7.5, loc='upper left')
ax[0].set_title('a random member is arrested', fontsize=10); ax[1].set_title('the best-connected member is arrested', fontsize=10)
fig.tight_layout(); fig.savefig(OUT+'fig_rollup.png'); plt.close(fig)
json.dump({k: [float(x) for x in v] for k, v in curves.items()}, open('rollup_curves.json', 'w'))

# ---- 3. percolation threshold in a large network ----
c = 4; N = 20000; GE = nx.fast_gnp_random_graph(N, c/(N - 1), seed=7)
pp = np.linspace(0, 1, 41); Sth = [0 if c*p <= 1 else brentq(lambda s: s - 1 + np.exp(-c*p*s), 1e-12, 1) for p in pp]
psim = np.linspace(0.05, 0.95, 19); big = []
for p in psim:
    sizes = [len(rollup(GE, int(rng.integers(N)), p, rng)) for _ in range(200)]; big.append(np.mean([s > 500 for s in sizes]))
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.plot(pp, Sth, color=C2, lw=2, label='percolation theory: S = 1 − e^(−⟨k⟩pS)')
ax.plot(psim, big, 'o', color=C1, label='simulated: chance a roll-up becomes large')
ax.axvline(1/c, color=GR, ls=':'); ax.text(1/c + 0.01, 0.85, 'threshold\np = 1/⟨k⟩ = 0.25', fontsize=8.5)
ax.set_xlabel('betrayal probability p'); ax.set_ylabel('probability of a large roll-up'); ax.legend(fontsize=8, loc='lower right')
ax.set_title('A network of 20,000 in which each knows ~4 others', fontsize=10)
fig.tight_layout(); fig.savefig(OUT+'fig_threshold.png'); plt.close(fig)

# ---- 4. the trade-off: speed of communication against security ----
fig, ax = plt.subplots(figsize=(7, 4.4)); pts = []
def hops(G): d0 = nx.single_source_shortest_path_length(G, 0); return np.mean([d0[v] for v in G if v != 0])
fam = []
for m in (2, 4, 5, 8, 10, 20): fam.append(("hierarchy", f"{m} cut-outs" + (" (= cells of 2)" if m == 20 else ""), hierarchy(m, 40//m - 1)))
for s in (4, 5, 8, 10): fam.append(("cells", f"cells of {s}", cells(40//s, s)))
fam.append(("star", "star", star()))
for kind, lab, G in fam:
    L = expected_loss(G, 0.5, 2500, rng=rng); h = hops(G); pts.append((kind, lab, h, L, G.number_of_nodes()))
    ax.plot(h, L, 'o', color=COL[kind], ms=7)
    off = {'4 cut-outs': (6, -10), '5 cut-outs': (-12, 8), '8 cut-outs': (-20, -13), '10 cut-outs': (-28, 8)}.get(lab, (5, 3))
    ax.annotate(lab, (h, L), xytext=off, textcoords='offset points', fontsize=7.5)
ax.set_xlabel('mean number of hops from an agent to the controller (slower, more cut-outs →)'); ax.set_ylabel('expected fraction lost, p = 0.5')
ax.set_title('Security against speed: cut-outs buy safety with delay', fontsize=10); ax.set_ylim(0.12, None)
fig.tight_layout(); fig.savefig(OUT+'fig_tradeoff.png'); plt.close(fig)
print('tradeoff', [(l, round(h, 2), round(L, 3), n) for _, l, h, L, n in pts])

# ---- 5. two rings and one link ----
G2 = two_groups(); A = [v for v in G2 if v < 21]; B = [v for v in G2 if v >= 21]
G2nb = G2.copy(); G2nb.remove_edge(0, 21)
res = {}
for lab, G in [("with the link", G2), ("without it", G2nb)]:
    lostB = []
    for _ in range(4000):
        s = A[rng.integers(len(A))]; lost = rollup(G, s, 0.7, rng); lostB.append(np.mean([v in lost for v in B]))
    res[lab] = (np.mean(lostB), np.mean([x > 0 for x in lostB]))
print('two rings, p=0.7, starting in ring A: fraction of ring B lost / chance B is touched', res)
json.dump({'tradeoff': [(l, h, L) for _, l, h, L, _ in pts], 'two_rings': res}, open('rings_extra.json', 'w'), indent=1)
