"""Search and rescue (Part 12 of the Intelligence series).

1. Walking without the sun: a heading random walk, after Souman et al. (2009).
2. Lost-person behaviour on a synthetic 8 km x 8 km landscape. Agents mix the reorientation strategies of
   Hashimoto, Heintzman, Koester and Abaid (2022): random walking, route travelling, direction travelling,
   staying put and view enhancing. The hiker mix is their best fit to ISRID; the dementia and child mixes
   are illustrative assumptions.
3. Planning: POA from the simulated particles, POD from Koopman's exponential detection law,
   effort allocated to maximise POS = sum POA x POD. Compared with distance-ring and uniform-disc priors.
4. The subject's part: moving versus staying put, answering searchers versus hiding, and a stationary
   planner versus a particle filter that models motion (the land analogue of SAROPS).
"""
import json, numpy as np

# ---------------------------------------------------------------- 1. walking in circles
def heading_walk(n, steps, sigma, kappa=0.0, seed=0):
    """Unit steps; heading noise sigma per step; kappa pulls the heading back to 0 (a visible sun)."""
    rng = np.random.default_rng(seed); th = np.zeros(n); x = np.zeros((steps + 1, n)); y = np.zeros((steps + 1, n))
    for t in range(steps):
        th += -kappa * np.angle(np.exp(1j * th)) + sigma * rng.standard_normal(n)
        x[t + 1] = x[t] + np.cos(th); y[t + 1] = y[t] + np.sin(th)
    return x, y

def circles():
    out = {}
    conds = {'sun visible': (0.08, 0.05), 'overcast': (0.08, 0.0), 'blindfolded': (0.35, 0.0)}
    for k, (s, kap) in conds.items():
        x, y = heading_walk(2000, 6000, s, kap, seed=1)
        d = np.hypot(x, y)
        out[k] = {'sigma': s, 'kappa': kap, 'L_corr_m': 2 / s**2,
                  'walked': [1, 10, 30, 100, 300, 1000, 3000, 6000],
                  'median_disp': [float(np.median(d[w])) for w in [1, 10, 30, 100, 300, 1000, 3000, 6000]],
                  'tracks': [[x[::10, i].round(1).tolist(), y[::10, i].round(1).tolist()] for i in range(4)]}
    return out

# ---------------------------------------------------------------- 2. the landscape
N, CELL, SEG = 160, 0.05, 10           # 160 x 160 cells of 50 m; search segments 10 x 10 cells (500 m)
NS = N // SEG
LKP = (80, 80)
yy, xx = np.mgrid[0:N, 0:N]
def g(cx, cy, s): return np.exp(-((xx - cx)**2 + (yy - cy)**2) / (2 * s * s))
ELEV = 150 + 1.0 * yy + 230 * g(125, 130, 26) + 170 * g(30, 135, 20) + 60 * g(70, 52, 14) + 50 * g(132, 75, 16)
def mask_line(pts, w=0):
    m = np.zeros((N, N), bool)
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        for t in np.linspace(0, 1, int(2 * max(abs(x1 - x0), abs(y1 - y0))) + 2):
            x = int(round(x0 + (x1 - x0) * t)); y = int(round(y0 + (y1 - y0) * t))
            m[max(0, y - w):y + w + 1, max(0, x - w):x + w + 1] = True
    return m
riv = [(x, 30 + 10 * np.sin(x / 18)) for x in range(0, N, 2)]
WATER = mask_line(riv, 1) | (g(125, 45, 1) > np.exp(-12**2 / 2))
ELEV = np.where(WATER, ELEV.min(), ELEV)
TRAIL = (mask_line([(80, 80), (80, 122), (122, 129)]) | mask_line([(80, 80), (36, 86), (28, 145)]) |
         mask_line([(80, 80), (61, 56), (55, 32), (55, 4)]) | mask_line([(80, 104), (110, 96), (112, 76), (80, 80)]))
ROAD = mask_line([(150, 0), (150, 159)]) | mask_line([(0, 8), (150, 8)])
def dilate(m):
    o = m.copy(); o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]; return o
BLOCK = WATER & ~(TRAIL | ROAD)
BANK = dilate(WATER) & ~WATER
LIN = (TRAIL | ROAD | BANK) & ~BLOCK
BRUSH = ((g(45, 102, 1) > np.exp(-12**2 / 2)) | (g(108, 108, 1) > np.exp(-10**2 / 2)) | (g(88, 42, 1) > np.exp(-9**2 / 2))) & ~LIN & ~WATER
OPEN = (ELEV > np.quantile(ELEV, 0.86)) & ~WATER & ~BRUSH
# sweep width (km) by ground type, for a team walking at 1.5 km/h
W = np.where(OPEN, 0.06, np.where(BRUSH, 0.01, 0.025)); W = np.where(LIN, 0.08, W)
V = 1.5
SEGID = (yy // SEG) * NS + (xx // SEG)
# search units: each 500 m block is split into its linear features (trails, roads, banks: searched quickly by
# "hasty" teams) and the rest (area search). Unit id = 2 * block + is_linear.
UNIT = 2 * SEGID + LIN.astype(int); NU = 2 * NS * NS
U_AREA = np.bincount(UNIT[~BLOCK], minlength=NU) * CELL**2
U_W = np.bincount(UNIT[~BLOCK], W[~BLOCK], NU) / np.maximum(np.bincount(UNIT[~BLOCK], minlength=NU), 1)
A_RATE = np.where(U_AREA > 0, U_W * V / np.maximum(U_AREA, 1e-9), 0.0)   # coverage per team-hour
A_RATE = np.minimum(A_RATE, 20.0)

# ---------------------------------------------------------------- lost-person agents
DIRS = np.array([(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)])
ANG = np.arctan2(DIRS[:, 1], DIRS[:, 0])
STRATS = ['random walking', 'route travelling', 'direction travelling', 'staying put', 'view enhancing']
PROFILES = {   # strategy mix; mobile time (median h, log sd); fraction of minutes spent moving; stops when stuck
    'hiker':    dict(mix=[.055, .377, .559, .003, .006], tmob=(3.5, .6), pmove=.5, stuck=False),
    'dementia': dict(mix=[.10, .05, .85, 0, 0],          tmob=(1.2, 1.0), pmove=.45, stuck=True),
    'child':    dict(mix=[.40, .15, .20, .25, 0],         tmob=(2.5, .6), pmove=.3, stuck=False)}

def simulate(cat, n, hours, seed, sigma=0.25, ntrack=0):
    rng = np.random.default_rng(seed); P = PROFILES[cat]; mix = np.array(P['mix']) / sum(P['mix'])
    x = np.full(n, float(LKP[0])); y = np.full(n, float(LKP[1])); th = rng.uniform(-np.pi, np.pi, n)
    tmob = np.exp(np.log(P['tmob'][0] * 60) + P['tmob'][1] * rng.standard_normal(n)); stuck = np.zeros(n, bool)
    snaps = [np.stack([np.rint(x), np.rint(y)]).astype(np.int16)]; tracks = [[] for _ in range(ntrack)]
    for t in range(hours * 60):
        if t % 30 == 0: strat = rng.choice(5, n, p=mix)
        active = (t < tmob) & ~stuck & (rng.random(n) < P['pmove'])
        cx = np.rint(x).astype(int); cy = np.rint(y).astype(int)
        for s in (0, 1, 2, 4):
            idx = np.where(active & (strat == s))[0]
            if not len(idx): continue
            X, Y = cx[idx], cy[idx]
            nx = X[:, None] + DIRS[:, 0]; ny = Y[:, None] + DIRS[:, 1]
            ok = (nx >= 0) & (nx < N) & (ny >= 0) & (ny < N); nxc = nx.clip(0, N - 1); nyc = ny.clip(0, N - 1)
            ok &= ~BLOCK[nyc, nxc]
            if s == 2:                                       # direction travelling, heading noise accumulates
                th[idx] += sigma * rng.standard_normal(len(idx))
                tx = x[idx] + np.cos(th[idx]); ty = y[idx] + np.sin(th[idx])
                tcx = np.rint(tx).astype(int); tcy = np.rint(ty).astype(int)
                bad = (tcx < 0) | (tcx >= N) | (tcy < 0) | (tcy >= N)
                bad |= BLOCK[tcy.clip(0, N - 1), tcx.clip(0, N - 1)]
                if P['stuck']:
                    stuck[idx[bad]] = True
                    br = ~bad & BRUSH[tcy.clip(0, N - 1), tcx.clip(0, N - 1)] & (rng.random(len(idx)) < .15)
                    stuck[idx[br]] = True
                else:
                    th[idx[bad]] = rng.uniform(-np.pi, np.pi, bad.sum())
                x[idx[~bad]] = tx[~bad]; y[idx[~bad]] = ty[~bad]
                continue
            if s == 4:                                       # view enhancing: climb
                sc = np.where(ok, ELEV[nyc, nxc], -1e9); ch = sc.argmax(1)
                go = sc[np.arange(len(idx)), ch] > ELEV[Y, X]
            else:
                rw = np.where(ok, rng.random((len(idx), 8)), -1.0); ch = rw.argmax(1)
                go = rng.random(len(idx)) > 1 / 9
                if s == 1:                                   # route travelling: follow a linear feature onward
                    ln = LIN[nyc, nxc] & ok; has = ln.any(1) | LIN[Y, X]
                    sc = np.where(ok, 10 * ln + np.cos(ANG[None, :] - th[idx, None]) + .3 * rng.random((len(idx), 8)), -1e9)
                    ch = np.where(has, sc.argmax(1), ch); go = np.where(has, True, go)
            go &= ok[np.arange(len(idx)), ch]
            k = idx[go]; d = DIRS[ch[go]]
            x[k] = X[go] + d[:, 0]; y[k] = Y[go] + d[:, 1]; th[k] = ANG[ch[go]]
        for i in range(ntrack): tracks[i].append((float(x[i]), float(y[i])))
        if (t + 1) % 60 == 0: snaps.append(np.stack([np.rint(x), np.rint(y)]).astype(np.int16))
    return np.array(snaps), tracks, stuck   # snaps: (hours+1, 2, n)

def seg_of(xy): return UNIT[xy[1], xy[0]]
def hist(xy, w=None): return np.bincount(seg_of(xy), weights=w, minlength=NU)
def dist_km(xy): return np.hypot(xy[0] - LKP[0], xy[1] - LKP[1]) * CELL

# ---------------------------------------------------------------- 3. planning
def allocate(p, a, E):
    p = np.maximum(p, 1e-15); ok = a > 0; aa = np.where(ok, a, 1.0); lo, hi = 1e-18, (p * a).max()
    for _ in range(200):
        lam = np.sqrt(lo * hi); z = np.where(ok, np.maximum(0, np.log(np.maximum(p * a, 1e-300) / lam) / aa), 0)
        lo, hi = (lam, hi) if z.sum() > E else (lo, lam)
    return z * E / max(z.sum(), 1e-12)
def pos(q, z, a=A_RATE): return float((q * (1 - np.exp(-a * z))).sum())

R2 = np.hypot(xx - LKP[0], yy - LKP[1]) * CELL
def ring_prior(d):          # isotropic: Koester-style distance statistics with no terrain
    edges = np.linspace(0, R2.max() + .01, 60); f, _ = np.histogram(d, edges)
    k = np.digitize(R2, edges) - 1; cnt = np.bincount(k[~BLOCK], minlength=len(edges))[:len(f)]
    w = np.where(~BLOCK, f[k.clip(0, len(f) - 1)] / np.maximum(cnt[k.clip(0, len(f) - 1)], 1), 0)
    return np.bincount(UNIT.ravel(), w.ravel(), NU) / w.sum()
def disc_prior(r):          # uniform over a furthest-on style disc
    w = ((R2 <= r) & ~BLOCK).astype(float); return np.bincount(UNIT.ravel(), w.ravel(), NU) / w.sum()

def main():
    res = {'circles': circles()}
    nP, nT, H = 6000, 6000, 16
    sims = {}
    for i, c in enumerate(PROFILES):
        sims[c] = {'plan': simulate(c, nP, H, 100 + i, ntrack=6), 'true': simulate(c, nT, H, 200 + i)}
        print(c, 'simulated', flush=True)
    # distances and features at the end
    res['distances'] = {}
    for c in PROFILES:
        fin = sims[c]['true'][0][-1]; d = dist_km(fin)
        res['distances'][c] = {q: float(np.quantile(d, q / 100)) for q in (25, 50, 75, 95)}
        res['distances'][c]['on_linear'] = float(LIN[fin[1], fin[0]].mean())
        res['distances'][c]['linear_area_share'] = float((LIN & ~BLOCK).sum() / (~BLOCK).sum())
        res['distances'][c]['stuck'] = float(sims[c]['true'][2].mean())
    # A. value of the prior (stationary subjects at their final positions)
    res['priors'] = {}
    for c in PROFILES:
        q = hist(sims[c]['true'][0][-1]) / nT; dP = dist_km(sims[c]['plan'][0][-1])
        pri = {'behaviour model (right profile)': hist(sims[c]['plan'][0][-1]) / nP,
               'distance rings only': ring_prior(dP),
               'uniform disc (95% radius)': disc_prior(np.quantile(dP, .95))}
        for o in PROFILES:
            if o != c: pri[f'behaviour model (as if {o})'] = hist(sims[o]['plan'][0][-1]) / nP
        res['priors'][c] = {k: {E: pos(q, allocate(p, A_RATE, E)) for E in (20, 50, 100, 200)} for k, p in pri.items()}
        res['priors'][c]['perfect knowledge'] = {E: pos(q, allocate(q, A_RATE, E)) for E in (20, 50, 100, 200)}
    # B. Bayesian update for the hiker after a first day of 50 team-hours
    p0 = hist(sims['hiker']['plan'][0][-1]) / nP; z = allocate(p0, A_RATE, 50)
    p1 = p0 * np.exp(-A_RATE * z); res['bayes'] = {'prior': p0.tolist(), 'effort': z.tolist(), 'posterior': (p1 / p1.sum()).tolist(),
        'pos_day1': float(1 - p1.sum()),
        'top5_before': float(np.sort(p0)[-5:].sum()), 'top5_after': float(np.sort(p1 / p1.sum())[-5:].sum())}
    # C. the subject's part: search begins T0 hours after the last known point; 8 team-hours an hour
    T0, HRS, EH = 2, 12, 8
    res['subject'] = {}
    for c in ('child', 'hiker'):
        Ps, Ts = sims[c]['plan'][0], sims[c]['true'][0]
        segP = np.array([seg_of(Ps[min(t, H)]) for t in range(T0, T0 + HRS)])
        segT = np.array([seg_of(Ts[min(t, H)]) for t in range(T0, T0 + HRS)])
        def plan(aware):
            w = np.ones(nP); Z = []
            for h in range(HRS):
                s = segP[h] if aware else segP[0]
                p = np.bincount(s, w, NU); p /= p.sum(); z = allocate(p, A_RATE, EH); Z.append(z)
                w *= np.exp(-A_RATE[s] * z[s])
            return np.array(Z)
        plans = {'stationary planner': plan(False), 'motion-aware planner': plan(True)}
        out = {}
        for pname, Z in plans.items():
            for move in ('keeps moving', 'stays put'):
                for resp, k in (('normal', 1.0), ('answers calls', 3.0), ('hides from searchers', 0.4)):
                    surv = np.ones(nT); curve = []
                    for h in range(HRS):
                        s = segT[h] if move == 'keeps moving' else segT[0]
                        surv *= np.exp(-k * A_RATE[s] * Z[h][s]); curve.append(float(1 - surv.mean()))
                    out[f'{pname} | {move} | {resp}'] = curve
        res['subject'][c] = out
    res['params'] = dict(T0=T0, HRS=HRS, EH=EH, nP=nP, nT=nT, H=H, cell_m=50, seg_m=500,
                         sweep_km={'open': .06, 'forest': .025, 'brush': .01, 'trail/road/bank': .08}, speed=V,
                         profiles=PROFILES, strategies=STRATS)
    json.dump(res, open('sar_results.json', 'w'))
    # map and particles for the figures and the interactive
    np.savez_compressed('sar_map.npz', ELEV=ELEV, UNIT=UNIT, LIN=LIN, WATER=WATER, TRAIL=TRAIL, ROAD=ROAD, BRUSH=BRUSH, OPEN=OPEN, BLOCK=BLOCK,
                        A_RATE=A_RATE, **{f'{c}_{k}': sims[c][k][0] for c in PROFILES for k in ('plan', 'true')},
                        **{f'{c}_tracks': np.array(sims[c]['plan'][1]) for c in PROFILES})
    for c in PROFILES: print(c, res['distances'][c])
    for c in PROFILES:
        for k, v in res['priors'][c].items(): print(c, k, {E: round(x, 3) for E, x in v.items()})
    print('bayes', {k: v for k, v in res['bayes'].items() if not isinstance(v, list)})
    for c in res['subject']:
        for k, v in res['subject'][c].items(): print(c, k, round(v[-1], 3))
if __name__ == '__main__': main()
