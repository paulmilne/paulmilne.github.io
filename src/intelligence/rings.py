"""Spy rings as networks: the roll-up model.

One member is arrested. Each arrested member betrays each of their contacts independently with
probability p (one chance per link), and every betrayed member is arrested in turn. The members lost
are the cluster of the starting member in bond percolation with probability p. This is the
'independent cascade' of network epidemiology."""
import json, numpy as np, networkx as nx
rng = np.random.default_rng(1)

def star(n=41):
    return nx.star_graph(n - 1)                                       # node 0 is the controller
def hierarchy(n_cut=5, per=7):
    G = nx.Graph(); G.add_node(0); k = 1
    for c in range(n_cut):
        cut = k; G.add_edge(0, cut); k += 1
        for _ in range(per): G.add_edge(cut, k); k += 1
    return G                                                          # controller - cut-outs - agents
def cells(n_cells=8, size=5, crosslinks=0):
    G = nx.Graph(); G.add_node(0); leaders = []; k = 1
    for c in range(n_cells):
        mem = list(range(k, k + size)); k += size
        G.add_edges_from((a, b) for i, a in enumerate(mem) for b in mem[i + 1:])   # everyone in a cell knows everyone
        G.add_edge(0, mem[0]); leaders.append(mem[0])
    for i in range(crosslinks): G.add_edge(leaders[i], leaders[(i + 1) % n_cells])  # cells that know each other
    return G
def amateur(n=41, mean_deg=4, seed=3):
    while True:
        G = nx.gnp_random_graph(n, mean_deg/(n - 1), seed=seed)
        if nx.is_connected(G): return G
        seed += 1
def two_groups(seed=5):
    """Two independent rings, joined by a single link (the Rote Kapelle's Brussels-Berlin lapse)."""
    A = cells(4, 5); B = nx.relabel_nodes(cells(4, 5), lambda v: v + 21)
    G = nx.union(A, B); G.add_edge(0, 21); return G

TOPS = {"star": ("Star: one controller, 40 agents", star()),
        "hierarchy": ("Cut-outs: 5 couriers, 7 agents each", hierarchy()),
        "cells": ("Cells: 8 cells of 5, leaders report", cells()),
        "cells_x": ("Cells with cross-links between leaders", cells(crosslinks=8)),
        "amateur": ("Amateur ring: everyone knows ~4 others", amateur())}

def rollup(G, seed, p, rng):
    """Members lost when 'seed' is arrested."""
    lost = {seed}; frontier = [seed]
    while frontier:
        nxt = []
        for u in frontier:
            for v in G.neighbors(u):
                if v not in lost and rng.random() < p: lost.add(v); nxt.append(v)
        frontier = nxt
    return lost

def expected_loss(G, p, trials=3000, target=None, rng=rng):
    nodes = list(G.nodes); n = len(nodes); tot = 0
    for _ in range(trials):
        s = target if target is not None else nodes[rng.integers(n)]
        tot += len(rollup(G, s, p, rng))
    return tot/trials/n

if __name__ == "__main__":
    # check 1: star, exact. Arrest a random member: the controller (prob 1/n) loses 1 + (n-1)p;
    # an agent loses 1 + p(1 + (n-2)p).
    n = 41; G = star(n)
    for p in (0.2, 0.5, 0.8):
        exact = (1/n*(1 + (n - 1)*p) + (n - 1)/n*(1 + p*(1 + (n - 2)*p)))/n
        print(f"star p={p}: Monte Carlo {expected_loss(G, p, 20000):.4f}  exact {exact:.4f}")
    # check 2: large random network vs percolation theory. Cluster of a random node:
    # giant fraction S solves S = 1 - exp(-c p S); threshold p_c = 1/c for mean degree c.
    from scipy.optimize import brentq
    c = 4; N = 20000; GE = nx.fast_gnp_random_graph(N, c/(N - 1), seed=7)
    for p in (0.15, 0.25, 0.35, 0.5, 0.75):
        S = 0 if c*p <= 1 else brentq(lambda s: s - 1 + np.exp(-c*p*s), 1e-9, 1)
        # fraction of members lost, on average, starting from a random member, ~ S^2 + (finite part)/N
        sims = [len(rollup(GE, int(rng.integers(N)), p, rng)) for _ in range(300)]
        big = np.mean([s > 1000 for s in sims])
        print(f"ER c=4 p={p}: chance the roll-up becomes large {big:.3f}  theory S = {S:.3f}")
    # summary table for the post
    res = {}
    for k, (name, G) in TOPS.items():
        hub = max(G.degree, key=lambda d: d[1])[0]
        d0 = nx.single_source_shortest_path_length(G, 0)
        res[k] = dict(name=name, n=G.number_of_nodes(), edges=G.number_of_edges(),
                      hops=float(np.mean([d0[v] for v in G if v != 0])), eff=nx.global_efficiency(G),
                      loss={str(p): expected_loss(G, p, 4000) for p in (0.2, 0.3, 0.5, 0.7)},
                      loss_hub={str(p): expected_loss(G, p, 4000, target=hub) for p in (0.3, 0.5)})
        print(k, {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in res[k].items() if kk != 'loss'}, {kk: round(v, 3) for kk, v in res[k]['loss'].items()})
    json.dump(res, open("rings_results.json", "w"), indent=1)
