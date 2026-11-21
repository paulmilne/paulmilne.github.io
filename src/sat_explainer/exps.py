import numpy as np, json, time, sys
from pysat.solvers import Glucose4
from dpll import random_3sat, dpll
sys.setrecursionlimit(100000)
rng = np.random.default_rng(42); out = {}
# ---- 2-SAT via implication graph + SCC (iterative Tarjan) ----
def two_sat(n, clauses):
    N = 2 * n; adj = [[] for _ in range(N)]; idx = lambda l: 2 * (abs(l) - 1) + (l < 0)
    for a, b in clauses: adj[idx(-a)].append(idx(b)); adj[idx(-b)].append(idx(a))
    index = [-1] * N; low = [0] * N; on = [False] * N; st = []; comp = [-1] * N; c = 0; i = 0
    for s in range(N):
        if index[s] != -1: continue
        stack = [(s, 0)]; index[s] = low[s] = i; i += 1; st.append(s); on[s] = True
        while stack:
            v, k = stack[-1]
            if k < len(adj[v]):
                stack[-1] = (v, k + 1); w = adj[v][k]
                if index[w] == -1: index[w] = low[w] = i; i += 1; st.append(w); on[w] = True; stack.append((w, 0))
                elif on[w]: low[v] = min(low[v], index[w])
            else:
                stack.pop()
                if stack: low[stack[-1][0]] = min(low[stack[-1][0]], low[v])
                if low[v] == index[v]:
                    while True:
                        w = st.pop(); on[w] = False; comp[w] = c
                        if w == v: break
                    c += 1
    return all(comp[2 * k] != comp[2 * k + 1] for k in range(n))
def rand2(n, m):
    out_ = []
    for _ in range(m):
        a, b = rng.choice(n, 2, replace=False) + 1; out_.append((int(a) * (1 if rng.random() < .5 else -1), int(b) * (1 if rng.random() < .5 else -1)))
    return out_
# sanity check 2-SAT against Glucose
for _ in range(200):
    n = 20; cl = rand2(n, int(rng.integers(10, 40))); g = Glucose4(bootstrap_with=[list(c) for c in cl]); assert g.solve() == two_sat(n, cl); g.delete()
al2 = np.round(np.arange(0.5, 1.51, 0.05), 2); out['twosat'] = {'alphas': al2.tolist()}
for n in (100, 1000, 10000):
    t0 = time.time(); out['twosat'][n] = [float(np.mean([two_sat(n, rand2(n, int(a * n))) for _ in range(60 if n < 10000 else 25)])) for a in al2]; print('2sat', n, round(time.time() - t0, 1), flush=True)
# 2-SAT runtime linear
ts = []
for n in (10000, 30000, 100000, 300000):
    cl = rand2(n, n); t0 = time.time(); two_sat(n, cl); ts.append([n, time.time() - t0])
out['twosat_time'] = ts; print('2sat time', ts)
# ---- WalkSAT ----
def walksat(n, clauses, p=0.5, maxflips=2_000_000, seed=0):
    r = np.random.default_rng(seed); m = len(clauses); C = np.array(clauses)
    occ = [[] for _ in range(2 * n + 2)]
    for j, c in enumerate(clauses):
        for l in c: occ[l + n].append(j)
    A = r.random(n + 1) < .5
    tl = lambda l: A[abs(l)] if l > 0 else not A[abs(l)]
    ntrue = [sum(tl(l) for l in c) for c in clauses]; unsat = set(j for j in range(m) if ntrue[j] == 0)
    for f in range(maxflips):
        if not unsat: return f
        j = list(unsat)[r.integers(len(unsat))] if len(unsat) < 50 else r.choice(list(unsat))
        c = clauses[j]
        def brk(v):   # number of clauses that become unsatisfied if v is flipped
            l = v if A[v] else -v   # literal currently true
            return sum(1 for k in occ[l + n] if ntrue[k] == 1)
        bs = [brk(abs(l)) for l in c]
        if min(bs) == 0: v = abs(c[bs.index(0)])
        elif r.random() < p: v = abs(c[r.integers(3)])
        else: v = abs(c[int(np.argmin(bs))])
        lt = v if A[v] else -v; A[v] = not A[v]
        for k in occ[lt + n]:
            ntrue[k] -= 1
            if ntrue[k] == 0: unsat.add(k)
        for k in occ[-lt + n]:
            ntrue[k] += 1
            if ntrue[k] == 1: unsat.discard(k)
    return None
def glucose(cl):
    g = Glucose4(bootstrap_with=[list(c) for c in cl]); t0 = time.time(); s = g.solve(); dt = time.time() - t0; st = g.accum_stats(); g.delete(); return s, st['conflicts'], dt
# scaling at alpha = 4.26
sc = {'dpll': {}, 'cdcl': {}, 'walksat': {}}
for n in (50, 75, 100, 125, 150, 200, 250, 300, 350):
    t0 = time.time(); inst = [random_3sat(n, round(4.26 * n), rng) for _ in range(20 if n <= 250 else 10)]
    cd = [glucose(c) for c in inst]; sc['cdcl'][n] = dict(conf=[x[1] for x in cd], t=[x[2] for x in cd], sat=[x[0] for x in cd])
    if n <= 150: sc['dpll'][n] = [dpll(c, n)[1] for c in inst]
    if n <= 250:
        fl = []
        for c, x in zip(inst, cd):
            if x[0]: fl.append(walksat(n, c, 0.5, 300000 if n <= 150 else 600000))
        sc['walksat'][n] = fl
    out['scaling'] = sc; json.dump(out, open('exps.json', 'w'))
    print(n, 'cdcl med conf', np.median(sc['cdcl'][n]['conf']), 'dpll', np.median(sc['dpll'].get(n, [0])), 'walksat', sc['walksat'].get(n), round(time.time() - t0, 1), flush=True)
out['scaling'] = sc
# WalkSAT noise sweep, n = 100, alpha = 4.0, satisfiable instances
inst = []
while len(inst) < 20:
    c = random_3sat(100, 400, rng)
    if glucose(c)[0]: inst.append(c)
ps = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0]; out['noise'] = {'p': ps, 'flips': [[walksat(100, c, p, 100000, k) for k, c in enumerate(inst)] for p in ps]}
print('noise', [np.median([x if x is not None else 1e5 for x in fl]) for fl in out['noise']['flips']])
json.dump(out, open('exps.json', 'w'))
