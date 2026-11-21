"""Random 3-SAT: the satisfiability threshold and the easy-hard-easy pattern, with a DPLL solver that counts its work."""
import json, sys, time, numpy as np
sys.setrecursionlimit(10000)
def random_3sat(n, m, rng):
    cl = []
    for _ in range(m):
        v = rng.choice(n, 3, replace=False) + 1; s = rng.choice([-1, 1], 3); cl.append(tuple(int(x) for x in v * s))
    return cl
def dpll(clauses, n):
    """DPLL with unit propagation; branches on the most frequent variable in the shortest clauses. Returns (sat, nodes)."""
    nodes = [0]
    def simplify(cls, lit):
        out = []
        for c in cls:
            if lit in c: continue
            if -lit in c:
                c2 = tuple(x for x in c if x != -lit)
                if not c2: return None
                out.append(c2)
            else: out.append(c)
        return out
    def solve(cls):
        nodes[0] += 1
        while True:                                   # unit propagation
            unit = next((c[0] for c in cls if len(c) == 1), None)
            if unit is None: break
            cls = simplify(cls, unit)
            if cls is None: return False
        if not cls: return True
        k = min(len(c) for c in cls); cnt = {}
        for c in cls:
            if len(c) == k:
                for x in c: cnt[x] = cnt.get(x, 0) + 1
        lit = max(cnt, key=cnt.get)
        for l in (lit, -lit):
            c2 = simplify(cls, l)
            if c2 is not None and solve(c2): return True
        return False
    return solve(list(clauses)), nodes[0]
if __name__ == '__main__':
    rng = np.random.default_rng(1971); alphas = np.round(np.r_[2.0, 2.5, np.arange(3.0, 6.01, 0.2), 6.5, 7.0], 2); R = {'alphas': alphas.tolist(), 'runs': {}}
    for n in (25, 50, 75, 100):
        t0 = time.time(); ps, med, q90 = [], [], []
        for a in alphas:
            m = int(round(a * n)); res = [dpll(random_3sat(n, m, rng), n) for _ in range(200)]
            ps.append(float(np.mean([r[0] for r in res]))); nd = [r[1] for r in res]; med.append(float(np.median(nd))); q90.append(float(np.percentile(nd, 90)))
        R['runs'][n] = dict(p_sat=ps, median_nodes=med, p90_nodes=q90)
        k = int(np.argmax(med)); print(f'n={n}: {time.time()-t0:.0f}s, P(sat) at 4.2 = {ps[list(alphas).index(4.2)]:.2f}, hardest alpha {alphas[k]} median nodes {med[k]:.0f}', flush=True)
    json.dump(R, open('sat_results.json', 'w'), indent=1)
