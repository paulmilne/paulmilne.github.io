"""Part 7: search theory, from Koopman to Bayes. Experiments for the post.
1. Koopman's random-search law checked by simulation.
2. Optimal allocation of a fixed amount of effort (Koopman/Stone): z_i = max(0, ln(p_i / lambda)).
3. Sequential Bayesian search on a scenario-mixture prior (built like the AF447 prior), against simpler strategies,
   and what happens when the searchers overrate their own sensor.
4. Search games: where should a hider hide when hiding places differ in how hard they are to search?"""
import json, numpy as np
rng = np.random.default_rng(1968)
out = {}

# ---------- 1. random search: P = 1 - exp(-WL/A) ----------
def random_track_detect(c, W=0.02, trials=1000, seglen=0.15):
    """unit torus, random legs; target detected if it comes within W/2 of the track. c = W L / A coverage factor"""
    L = c / W; hits = 0
    for _ in range(trials):
        tgt = rng.random(2); pos = rng.random(2); left = L; found = False
        while left > 0 and not found:
            l = min(left, rng.exponential(seglen)); th = rng.random() * 2 * np.pi; d = np.array([np.cos(th), np.sin(th)])
            # closest approach to any periodic image of the target along this leg
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = tgt + np.array([dx, dy]) - pos; s = np.clip(q @ d, 0, l)
                    if np.linalg.norm(q - s * d) <= W / 2: found = True
            pos = (pos + l * d) % 1; left -= l
        hits += found
    return hits / trials
cs = [0.25, 0.5, 1.0, 1.5, 2.0, 3.0]
out['random'] = dict(c=cs, sim=[random_track_detect(c) for c in cs], theory=[1 - np.exp(-c) for c in cs])
print('random search', [(c, round(s, 3), round(t, 3)) for c, s, t in zip(cs, out['random']['sim'], out['random']['theory'])])

# ---------- prior on a grid: three scenarios, as in the AF447 analysis ----------
N = 40; ys, xs = np.mgrid[0:N, 0:N] + 0.5; c0 = np.array([20.0, 20.0]); R = 18.0
r2 = (xs - c0[0])**2 + (ys - c0[1])**2
D1 = (r2 <= R**2).astype(float)                                   # anywhere within the circle
D2 = np.exp(-r2 / (2 * 4.0**2)) * (r2 <= R**2)                    # close to the last known position
D3 = np.exp(-((xs - 29)**2 + (ys - 13)**2) / (2 * 3.0**2)) * (r2 <= R**2)   # reverse drift of debris
prior = sum(w * D / D.sum() for w, D in ((0.35, D1), (0.35, D2), (0.30, D3)))
prior /= prior.sum(); p = prior.ravel()
out['prior'] = prior.round(6).tolist()

# ---------- 2. optimal allocation of effort Z (in "cell-sweeps") ----------
def alloc_opt(p, Z):
    lo, hi = 1e-12, p.max()
    for _ in range(200):
        lam = np.sqrt(lo * hi); z = np.maximum(0, np.log(np.maximum(p, 1e-300) / lam)); (lo, hi) = (lam, hi) if z.sum() > Z else (lo, lam)
    return np.maximum(0, np.log(np.maximum(p, 1e-300) / hi))
Zs = [50, 100, 200, 400, 800, 1600]
res = {'optimal': [], 'proportional to prior': [], 'uniform over the circle': []}
for Z in Zs:
    z = alloc_opt(p, Z); res['optimal'].append(float(p @ (1 - np.exp(-z))))
    zp = Z * p; res['proportional to prior'].append(float(p @ (1 - np.exp(-zp))))
    inside = D1.ravel() > 0; zu = np.where(inside, Z / inside.sum(), 0); res['uniform over the circle'].append(float(p @ (1 - np.exp(-zu))))
out['alloc'] = dict(Z=Zs, **res); out['alloc_map_200'] = alloc_opt(p, 200).reshape(N, N).round(4).tolist()
print('allocation', {k: [round(x, 3) for x in v] for k, v in res.items()})

# ---------- 3. sequential search, one cell per look, detection probability q if the target is there ----------
def run(strategy, q_true=0.7, q_assumed=None, trials=3000, cap=20000):
    q_assumed = q_true if q_assumed is None else q_assumed
    looks = []; order = np.argsort(-p, kind='stable'); inside = np.flatnonzero(D1.ravel() > 0)
    for _ in range(trials):
        tgt = rng.choice(len(p), p=p); post = p.copy(); k = 0
        while k < cap:
            if strategy == 'bayes': i = int(np.argmax(post))
            elif strategy == 'prior order': i = int(order[k % len(inside)])
            else: i = int(inside[k % len(inside)])                      # raster sweep over the circle
            k += 1
            if i == tgt and rng.random() < q_true: break
            post[i] *= (1 - q_assumed); post /= post.sum()
        looks.append(k)
    return np.array(looks)
seq = {}
for name, kw in (('Bayes: search the most probable cell', dict(strategy='bayes')),
                 ('prior order, repeated, no updating', dict(strategy='prior order')),
                 ('raster sweep of the circle', dict(strategy='raster')),
                 ('Bayes, sensor overrated (assumes 0.99)', dict(strategy='bayes', q_assumed=0.99)),
                 ('Bayes, sensor underrated (assumes 0.35)', dict(strategy='bayes', q_assumed=0.35))):
    L = run(**kw); seq[name] = dict(mean=float(L.mean()), median=float(np.median(L)), p90=float(np.percentile(L, 90)), L=L.tolist())
    print(f'{name:42s} mean {L.mean():7.1f} median {np.median(L):6.0f} p90 {np.percentile(L, 90):7.0f}')
out['sequential'] = seq; out['n_cells_circle'] = int((D1 > 0).sum())


# ---------- 3b. the AF447 lesson: an earlier search with a sensor that had in fact failed ----------
# phase 1 listened for beacons within 6 cells of the last known position and heard nothing. The beacons had failed, so
# that search had no chance of detection. How the searchers score phase 1 decides where phase 2 (sonar, q = 0.7) looks first.
near = (r2 <= 6.0**2).ravel()
def run_after_phase1(factor, trials=3000, q=0.7, cap=20000):
    start = p.copy(); start[near] *= factor; start /= start.sum(); looks = []
    for _ in range(trials):
        tgt = rng.choice(len(p), p=p); post = start.copy(); k = 0
        while k < cap:
            i = int(np.argmax(post)); k += 1
            if i == tgt and rng.random() < q: break
            post[i] *= (1 - q); post /= post.sum()
        looks.append(k)
    return np.array(looks)
af = {}
for name, f in (('phase 1 taken at face value (detection 0.9)', 0.1), ('beacons given a 50% chance of having failed', 1 - 0.9 * 0.5), ('phase 1 ignored (beacons assumed dead)', 1.0)):
    L = run_after_phase1(f); af[name] = dict(mean=float(L.mean()), median=float(np.median(L)), p90=float(np.percentile(L, 90)), factor=f)
    print(f'{name:46s} mean {L.mean():7.1f} median {np.median(L):6.0f} p90 {np.percentile(L, 90):7.0f}')
out['af447'] = af; out['prior_mass_near'] = float(p[near].sum())
print('prior mass within 6 cells', p[near].sum())

# one illustrative run for the figure: posterior after 0, 150, 400 looks, Bayes, target placed in the drift scenario
tgt = int(np.ravel_multi_index((13, 29), (N, N))); post = p.copy(); snaps = {0: post.copy()}; q = 0.7; k = 0; found_at = None
rs = np.random.default_rng(5)
while k < 2000:
    i = int(np.argmax(post)); k += 1
    if i == tgt and rs.random() < q: found_at = k; break
    post[i] *= (1 - q); post /= post.sum()
    if k in (150, 400): snaps[k] = post.copy()
out['snaps'] = {str(k): v.reshape(N, N).round(6).tolist() for k, v in snaps.items()}; out['snap_found'] = found_at; out['snap_target'] = [29, 13]
print('illustrative run found after', found_at)

# ---------- 4. moving target: probability a fixed search area contains it, by delay ----------
# target leaves the datum in a random direction at a random speed up to v; uniform over the furthest-on disc
v = 1.0; r_search = 5.0; ts = np.linspace(0.5, 30, 60)
out['moving'] = dict(t=ts.tolist(), P=[float(min(1, (r_search / (v * t))**2)) for t in ts], r=r_search)

# ---------- 5. hide-and-seek: hider chooses a place, searcher examines one; detection q_i if same place ----------
qh = np.array([0.9, 0.5, 0.2]); ph = (1 / qh) / (1 / qh).sum(); val = 1 / (1 / qh).sum()
out['game'] = dict(q=qh.tolist(), hider=ph.round(4).tolist(), value=round(float(val), 4))
print('search game: hider mix', ph.round(3), 'value', round(val, 4))
json.dump(out, open('search_results.json', 'w'))
