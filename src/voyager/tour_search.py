"""Flandro's search, redone. For each launch date, beam-search the flight times Earth->Jupiter->Saturn->Uranus->Neptune
(patched conics, Lambert arcs) and find the least total 'powered flyby' delta-v needed to stitch the arcs together:
at each flyby the speed in and out must match and the turn must be achievable above the cloud tops. A free Grand
Tour needs ~0. Launch energy C3 <= 110 km2/s2 (Titan IIIE-Centaur class) and total time <= 14 years."""
import numpy as np, json, sys
from orbits import *
SEQ = ['earth', 'jupiter', 'saturn', 'uranus', 'neptune']
TOF = {1: np.arange(450, 1300, 60), 2: np.arange(450, 2000, 70), 3: np.arange(900, 3200, 100), 4: np.arange(900, 3600, 120)}
def flyby_cost(vin, vout, p):
    a, b = np.linalg.norm(vin), np.linalg.norm(vout); d = np.arccos(np.clip(np.dot(vin, vout) / (a * b), -1, 1)); v = 0.5 * (a + b)
    rp = MU[p] / v ** 2 * (1 / np.sin(max(d, 1e-6) / 2) - 1); rmin = 1.1 * RAD[p]
    extra = 0.0
    if rp < rmin:   # cannot turn that far: the max turn at rmin, the rest must be done by the engine
        dmax = 2 * np.arcsin(1 / (1 + rmin * v * v / MU[p])); extra = 2 * v * np.sin((d - dmax) / 2)
    return abs(a - b) + extra
def search(J0, beam=6):
    r0, v0 = state('earth', J0); states = []
    for t in TOF[1]:
        r1, v1p = state('jupiter', J0 + t); s = lambert(r0, r1, t * DAY)
        if s is None: continue
        c3 = np.linalg.norm(s[0] - v0) ** 2
        if c3 > 110: continue
        states.append((0.0, J0 + t, s[1], 1, c3))
    for leg in (2, 3, 4):
        states = sorted(states, key=lambda x: x[0])[:beam]; new = []
        for cost, Jc, vin_h, _, c3 in states:
            rp_, vp_ = state(SEQ[leg - 1], Jc)
            for t in TOF[leg]:
                if Jc + t - J0 > 14 * 365.25: break
                r2, _ = state(SEQ[leg], Jc + t); s = lambert(rp_, r2, t * DAY)
                if s is None: continue
                c = cost + flyby_cost(vin_h - vp_, s[0] - vp_, SEQ[leg - 1])
                new.append((c, Jc + t, s[1], leg, c3))
        states = new
        if not states: return np.inf, None
    best = min(states, key=lambda x: x[0]); return best[0], best
if __name__ == '__main__':
    y0, y1, step = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    res = []
    for J0 in np.arange(jd(y0, 1, 1), jd(y1, 1, 1), step):
        c, b = search(J0); yr = 2000 + (J0 - 2451545.0) / 365.25
        res.append([float(yr), float(c) if np.isfinite(c) else None, float(b[4]) if b else None]); print(f'{yr:8.2f} {c:7.2f}', flush=True)
    json.dump(res, open(f'tour_{y0}_{y1}.json', 'w'))
