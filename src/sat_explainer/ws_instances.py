"""Satisfiable random 3-SAT formulas at alpha = 4.26 for the WalkSAT experiment (filtered with Glucose)."""
import numpy as np, json
from pysat.solvers import Glucose4
from dpll import random_3sat
rng = np.random.default_rng(2026); out = {}
for n in (50, 75, 100, 125, 150, 175, 200):
    sat, tried = [], 0
    while len(sat) < 100:
        c = random_3sat(n, round(4.26 * n), rng); tried += 1
        g = Glucose4(bootstrap_with=[list(x) for x in c]); ok = g.solve(); g.delete()
        if ok: sat.append([list(x) for x in c])
    out[n] = sat; print(n, 'tried', tried, 'sat fraction', round(100 / tried, 2), flush=True)
json.dump(out, open('ws_instances.json', 'w'))
