"""How good is 'good enough'? Random instances of three NP-hard delivery problems, solved exactly and by the simple
heuristics practitioners actually use. Ratios of heuristic to optimum."""
import numpy as np, json, itertools
from scipy.optimize import milp, LinearConstraint, Bounds
rng = np.random.default_rng(3); R = {}

# 1. scope within budget: 0/1 knapsack, 40 candidate features. Greedy by value/cost (plus best single item) vs DP optimum.
r = []
for _ in range(300):
    n = 40; c = rng.integers(5, 60, n); v = np.round(c * rng.lognormal(0, .5, n)).astype(int) + 1; B = int(c.sum() * .3)
    dp = np.zeros(B + 1, int)
    for i in range(n): dp[c[i]:] = np.maximum(dp[c[i]:], dp[:B + 1 - c[i]] + v[i])
    opt = dp[B]; g = 0; w = 0
    for i in np.argsort(-v / c):
        if w + c[i] <= B: w += c[i]; g += v[i]
    g = max(g, max(v[i] for i in range(n) if c[i] <= B)); r.append(g / opt)
R['knapsack'] = r

# 2. minimal test set: set cover, 60 interfaces, 40 candidate test scenarios. Greedy vs ILP optimum (ratio >= 1).
r = []
for _ in range(300):
    U, S = 60, 40; A = (rng.random((U, S)) < rng.uniform(.04, .12, S)).astype(float)
    for u in range(U):
        if A[u].sum() == 0: A[u, rng.integers(S)] = 1
    res = milp(np.ones(S), constraints=LinearConstraint(A, lb=1), integrality=np.ones(S), bounds=Bounds(0, 1)); opt = round(res.fun)
    cov = np.zeros(U, bool); k = 0
    while not cov.all():
        j = np.argmax(A[~cov].sum(0)); cov |= A[:, j] > 0; k += 1
    r.append(k / opt)
R['setcover'] = r

# 3. allocating 24 independent work packages to 4 teams (P||Cmax): longest-first (LPT) vs ILP optimum.
r = []
for _ in range(200):
    n, m = 24, 4; p = rng.integers(1, 20, n)
    # variables x_ij (n*m) and C; minimise C
    nv = n * m + 1; cobj = np.zeros(nv); cobj[-1] = 1
    A1 = np.zeros((n, nv)); 
    for i in range(n): A1[i, i * m:(i + 1) * m] = 1
    A2 = np.zeros((m, nv))
    for j in range(m):
        for i in range(n): A2[j, i * m + j] = p[i]
        A2[j, -1] = -1
    res = milp(cobj, constraints=[LinearConstraint(A1, 1, 1), LinearConstraint(A2, -np.inf, 0)], integrality=np.r_[np.ones(n * m), 0], bounds=Bounds(0, np.r_[np.ones(n * m), np.inf]), options=dict(time_limit=20))
    opt = res.fun; load = np.zeros(m)
    for i in np.argsort(-p): load[np.argmin(load)] += p[i]
    r.append(load.max() / opt)
R['lpt'] = r
for k, v in R.items(): print(k, 'mean', round(np.mean(v), 4), 'worst', round(min(v) if k == 'knapsack' else max(v), 4), 'optimal fraction', np.mean(np.isclose(v, 1)))
json.dump({k: list(map(float, v)) for k, v in R.items()}, open('approx.json', 'w'))
