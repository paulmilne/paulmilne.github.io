"""Part 2: designing Agile Release Trains and teams is balanced graph partitioning.
48 capabilities with planted value-stream structure (4 streams of 12, dense inside, sparse between) and an independent
technical layer (UI, services, data, integration). Compare partitions into 4 teams of 12 by the number of dependencies
they cut, then estimate how often features land on time when each extra team involved adds a chance of slipping."""
import json, math, numpy as np
rng = np.random.default_rng(11)
n, K = 48, 4; size = n // K
stream = np.repeat(np.arange(K), size)                    # true value stream of each capability
layer = rng.permutation(np.tile(np.arange(K), size))      # technical layer, independent of the stream
P_IN, P_OUT = 0.30, 0.04
A = np.zeros((n, n), int)
for i in range(n):
    for j in range(i + 1, n):
        if rng.random() < (P_IN if stream[i] == stream[j] else P_OUT): A[i, j] = A[j, i] = 1
E = A.sum() // 2

def cut(part): return int(sum(A[i, j] for i in range(n) for j in range(i + 1, n) if A[i, j] and part[i] != part[j]))

def local_search(part, iters=4000):
    """pairwise-swap hill climbing that keeps team sizes balanced (a simple Kernighan-Lin style improvement)"""
    part = part.copy(); c = cut(part)
    # gain of moving i to team t = edges from i into t minus edges from i into its own team
    for _ in range(iters):
        improved = False
        for i in rng.permutation(n):
            conn = np.bincount(part[A[i] == 1], minlength=K)
            for j in rng.permutation(n):
                if part[j] == part[i]: continue
                connj = np.bincount(part[A[j] == 1], minlength=K)
                gain = (conn[part[j]] - conn[part[i]]) + (connj[part[i]] - connj[part[j]]) - 2 * A[i, j]
                if gain > 0:
                    part[i], part[j] = part[j], part[i]; c -= gain; improved = True; break
            if improved: break
        if not improved: break
    return part, c

best = None
for r in range(30):
    p, c = local_search(rng.permutation(np.repeat(np.arange(K), size)))
    if best is None or c < best[1]: best = (p, c)
rand = [cut(rng.permutation(np.repeat(np.arange(K), size))) for _ in range(2000)]

parts = {'by technical layer': layer, 'random': rng.permutation(np.repeat(np.arange(K), size)), 'local search (best of 30 starts)': best[0], 'planted value streams': stream}

# features: each touches a connected set of 3 capabilities, grown from a random start along dependencies
def feature():
    s = [rng.integers(n)]
    while len(s) < 3:
        nb = [j for i in s for j in np.flatnonzero(A[i]) if j not in s]
        s.append(rng.choice(nb) if nb else rng.integers(n))
    return s
F = [feature() for _ in range(2000)]
P_SLIP = 0.2   # chance that a hand-off to another team slips past the end of the Planning Interval
res = {}
for name, p in parts.items():
    teams = np.array([len(set(p[f])) for f in F])
    res[name] = dict(cut=cut(p), mean_teams=float(teams.mean()), multi_team=float((teams > 1).mean()), on_time=float(np.mean((1 - P_SLIP) ** (teams - 1))))
    print(f"{name:34s} cut {res[name]['cut']:4d}  teams/feature {res[name]['mean_teams']:.2f}  multi-team {res[name]['multi_team']:.0%}  on time {res[name]['on_time']:.0%}")
n_parts = math.factorial(n) // (math.factorial(size) ** K * math.factorial(K))
print('edges', E, 'random cut mean', np.mean(rand), 'min', min(rand), 'number of balanced partitions', f'{n_parts:.3e}')
json.dump(dict(A=A.tolist(), stream=stream.tolist(), layer=layer.tolist(), parts={k: np.asarray(v).tolist() for k, v in parts.items()}, res=res, E=int(E),
               rand_mean=float(np.mean(rand)), rand_min=int(min(rand)), n_parts=f'{n_parts:.2e}', p_slip=P_SLIP), open('partition.json', 'w'))
