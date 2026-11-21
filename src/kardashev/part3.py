import numpy as np, json
rng = np.random.default_rng(1)
# Drake equation, point estimates vs uncertainty (after Sandberg, Drexler & Ord 2018, simplified): log-uniform ranges
def lu(lo, hi, n): return 10 ** rng.uniform(np.log10(lo), np.log10(hi), n)
N = 1_000_000
Rs = lu(1, 100, N); fp = lu(0.1, 1, N); ne = lu(0.1, 1, N); fi = lu(1e-3, 1, N); fc = lu(1e-2, 1, N); Lt = lu(1e2, 1e10, N)
# abiogenesis: f_l = 1 - exp(-lambda * V * t); log10(lambda V t) normal with mean 0, sd 50 (their 'life is hard or easy' prior is very wide)
x = rng.normal(0, 50, N); fl = -np.expm1(-10 ** np.clip(x, -300, 300))
Nd = Rs * fp * ne * fl * fi * fc * Lt
print('P(N < 1) in galaxy:', np.mean(Nd < 1), 'median N', np.median(Nd), 'mean N', np.mean(Nd))
# point estimate with geometric-mid values (the classic way)
mid = lambda lo, hi: np.sqrt(lo * hi); Npt = mid(1, 100) * mid(.1, 1) * mid(.1, 1) * 1.0 * mid(1e-3, 1) * mid(1e-2, 1) * mid(1e2, 1e10); print('point estimate', Npt)
hist, edges = np.histogram(np.log10(np.maximum(Nd, 1e-300)), bins=np.arange(-40, 12, 1)); 
# colonisation wave: discrete model on the galactic disc (2D), probes travel at v between stars with spacing d and pause tau
v_fr = np.array([0.001, 0.01, 0.1]); d_ly = 5.0; tau = np.array([0, 1e3, 1e4, 1e5]); D = 1e5
col = {f'{v}': {f'{t:g}': float(D / d_ly * (d_ly / v + t)) for t in tau} for v in v_fr}
for v in col: print(v, {k: f'{x:.1e}' for k, x in col[v].items()})
# percolation-style colonisation on a grid (Landis 1998): each colony settles neighbours with probability p, then may stop
def landis(p, n=201, steps=400, seed=0):
    r = np.random.default_rng(seed); g = np.zeros((n, n), np.int8); g[n // 2, n // 2] = 1; frontier = [(n // 2, n // 2)]; t = 0; when = np.full((n, n), -1); when[n // 2, n // 2] = 0
    while frontier and t < steps:
        t += 1; new = []
        for (i, j) in frontier:
            if r.random() > p: continue   # this colony does not colonise further
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = i + di, j + dj
                if 0 <= a < n and 0 <= b < n and g[a, b] == 0: g[a, b] = 1; when[a, b] = t; new.append((a, b))
        frontier = new
    return when
L = {str(p): landis(p, seed=3).tolist() for p in (0.5, 0.6, 0.8)}
for p in L: w = np.array(L[p]); print(p, 'settled fraction', np.mean(w >= 0))
json.dump(dict(drake_hist=hist.tolist(), drake_edges=edges.tolist(), p_alone=float(np.mean(Nd < 1)), Npt=float(Npt), median=float(np.median(Nd)), col=col, landis=L), open('part3.json', 'w'))
