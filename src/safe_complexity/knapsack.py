"""Part 1: committing work to a Planning Interval is 0/1 knapsack, and WSJF is the greedy density rule for it.
value = cost of delay avoided by delivering a feature this PI, weight = size, capacity = the ART's PI capacity.
Experiments: (a) how close greedy WSJF gets to the optimum as features are split more finely;
(b) how much is lost when cost of delay and size are estimated on SAFe's modified Fibonacci scale."""
import json, numpy as np
rng = np.random.default_rng(7)
FIB = np.array([1, 2, 3, 5, 8, 13, 20, 40, 100])

def opt(v, s, C):
    """exact 0/1 knapsack by dynamic programming over integer capacity"""
    best = np.zeros(C + 1)
    for vi, si in zip(v, s):
        if si <= C: best[si:] = np.maximum(best[si:], best[:C + 1 - si] + vi)
    return best[C]

def greedy(v, s, C, key=None):
    """take features in order of WSJF (value / size) while they fit; skip any that do not"""
    key = v / s if key is None else key
    tot = cap = 0
    for i in np.argsort(-key, kind='stable'):
        if cap + s[i] <= C: cap += s[i]; tot += v[i]
    return tot

def fib(x): return FIB[np.abs(np.log(x[:, None]) - np.log(FIB[None, :])).argmin(1)]

# a backlog: 30 features, sizes lognormal (median 13 points, wide), cost of delay roughly independent of size
def backlog(n=30, spread=0.8):
    s = np.clip(np.round(np.exp(rng.normal(np.log(13), spread, n))), 2, 120).astype(int)
    v = np.exp(rng.normal(np.log(10), 0.7, n))
    return v, s

def split(v, s, k):
    """split every feature into k slices of (nearly) equal size, value in proportion to size"""
    V, S = [], []
    for vi, si in zip(v, s):
        kk = min(k, si); parts = [si // kk + (1 if r < si % kk else 0) for r in range(kk)]
        V += [vi * p / si for p in parts]; S += parts
    return np.array(V), np.array(S)

out = {'pathological': {}}
# the pathological pair: a tiny feature with slightly higher WSJF blocks a big valuable one
v, s, C = np.array([2.0, 19.0]), np.array([1, 10]), 10
out['pathological'] = dict(v=v.tolist(), s=s.tolist(), C=C, greedy=greedy(v, s, C), opt=opt(v, s, C))

# (a) granularity, for a typical backlog (30 features) and a lumpy one (8 features, much wider sizes)
ks = [1, 2, 3, 4, 6, 8]; T = 400; out['split'] = {}; out['modified_greedy_worst'] = {}
for name, n, sp in (('typical', 30, 0.8), ('lumpy', 8, 1.1)):
    ratios = {k: [] for k in ks}; slack = {k: [] for k in ks}; mod = []
    for t in range(T):
        v, s = backlog(n, sp); C = int(0.35 * s.sum())
        for k in ks:
            V, S = split(v, s, k); o = opt(V, S, C); g = greedy(V, S, C)
            ratios[k].append(g / o); slack[k].append((o - g) / V.max())
        o = opt(v, s, C); g = greedy(v, s, C); fit = v[s <= C]; mod.append(max(g, fit.max() if len(fit) else 0) / o)
    out['split'][name] = {str(k): dict(mean=float(np.mean(ratios[k])), p05=float(np.percentile(ratios[k], 5)), worst=float(np.min(ratios[k])),
                             max_gap_over_vmax=float(np.max(slack[k])), r=ratios[k]) for k in ks}
    out['modified_greedy_worst'][name] = float(np.min(mod))

# (b) estimation on the Fibonacci scale, with and without judgement noise
res = {}
for sig in [0.0, 0.25, 0.5, 0.75]:
    ex, fb = [], []
    for t in range(T):
        v, s = backlog(); C = int(0.35 * s.sum()); o = opt(v, s, C)
        ve = v * np.exp(rng.normal(0, sig, len(v))); se = s * np.exp(rng.normal(0, sig, len(s)))
        ex.append(greedy(v, s, C, key=ve / se) / o)                       # noisy but continuous estimates
        fb.append(greedy(v, s, C, key=fib(ve) / fib(se) + 1e-9 * ve / se) / o)  # rounded to modified Fibonacci
    res[str(sig)] = dict(continuous=float(np.mean(ex)), fibonacci=float(np.mean(fb)), cont_p05=float(np.percentile(ex, 5)), fib_p05=float(np.percentile(fb, 5)))
out['estimation'] = res
json.dump(out, open('knapsack.json', 'w'))
print('pathological', out['pathological'])
for name in out['split']:
    for k in ks: d = out['split'][name][str(k)]; print(f"{name} k={k}: mean {d['mean']:.4f} p05 {d['p05']:.4f} worst {d['worst']:.4f} max gap/vmax {d['max_gap_over_vmax']:.3f}")
print('modified greedy worst', out['modified_greedy_worst'])
for sig, d in res.items(): print('sigma', sig, {k: round(x, 4) for k, x in d.items()})
