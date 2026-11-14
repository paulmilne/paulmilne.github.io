"""Export the ring networks and layouts used in the figures for the interactive (rollup.js)."""
import json, numpy as np, networkx as nx
import figs_rings as F
from rings import TOPS, two_groups
out = {}
for k, (name, G) in TOPS.items():
    pos = F.LAY[k]; xs = np.array([pos[v] for v in G]); lo, hi = xs.min(0), xs.max(0)
    nodes = sorted(G.nodes); idx = {v: i for i, v in enumerate(nodes)}
    P = [[round(float((pos[v][0] - lo[0])/(hi[0] - lo[0])), 4), round(float((pos[v][1] - lo[1])/(hi[1] - lo[1])), 4)] for v in nodes]
    out[k] = dict(name=name, pos=P, edges=[[idx[a], idx[b]] for a, b in G.edges], controller=idx[0])
G = two_groups(); pos = {}
for v in G:
    base = 0 if v < 21 else 21; side = -1 if v < 21 else 1
    if v == base: pos[v] = (side*0.45, 0)
    else:
        i = v - base - 1; c, j = divmod(i, 5); a = 2*np.pi*c/4 + np.pi/4; cx, cy = side*0.45 + 0.3*np.cos(a), 0.3*np.sin(a)
        b = 2*np.pi*j/5; pos[v] = (cx + 0.09*np.cos(b), cy + 0.09*np.sin(b))
xs = np.array(list(pos.values())); lo, hi = xs.min(0), xs.max(0); nodes = sorted(G.nodes); idx = {v: i for i, v in enumerate(nodes)}
out["two"] = dict(name="Two rings joined by one link", pos=[[round(float((pos[v][0] - lo[0])/(hi[0] - lo[0])), 4), round(float((pos[v][1] - lo[1])/(hi[1] - lo[1]))*0.6 + 0.2, 4)] for v in nodes],
                  edges=[[idx[a], idx[b]] for a, b in G.edges], controller=idx[0])
json.dump(out, open('rings_graphs.json', 'w'))
print({k: (len(v['pos']), len(v['edges'])) for k, v in out.items()})
