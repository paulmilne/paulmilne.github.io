"""Part 3: WSJF is Smith's rule. Optimal for one team without dependencies; on an Agile Release Train (several teams,
dependencies between features) it becomes greedy list scheduling, and Graham's anomalies come back, now measured in
cost of delay (total weighted completion time) as well as in finish time."""
import json, itertools, heapq, numpy as np
rng = np.random.default_rng(3)

def list_schedule(p, w, pred, m, prio):
    """non-delay list scheduling: when a team is free it starts the highest-priority ready feature.
    p durations, w cost of delay per week, pred dict j -> list of predecessors, prio larger = earlier.
    returns (total weighted completion, makespan, schedule)"""
    n = len(p); left = [len(pred.get(j, [])) for j in range(n)]; succ = [[] for _ in range(n)]
    for j, ps in pred.items():
        for q in ps: succ[q].append(j)
    ready = [(-prio[j], j) for j in range(n) if left[j] == 0]; heapq.heapify(ready)
    events = []; free = m; t = 0; C = [0] * n; sched = []; teams = list(range(m))[::-1]; done = 0
    while done < n:
        while free and ready:
            _, j = heapq.heappop(ready); k = teams.pop(); free -= 1
            heapq.heappush(events, (t + p[j], j, k)); sched.append((j, k, t, p[j]))
        t, j, k = heapq.heappop(events); finished = [(j, k)]
        while events and events[0][0] == t: _, j2, k2 = heapq.heappop(events); finished.append((j2, k2))
        for j, k in finished:
            C[j] = t; done += 1; free += 1; teams.append(k)
            for s in succ[j]:
                left[s] -= 1
                if left[s] == 0: heapq.heappush(ready, (-prio[s], s))
    return sum(wi * ci for wi, ci in zip(w, C)), max(C), sched

def tail(p, pred):
    """critical-path length from the start of each feature to the end of the plan"""
    n = len(p); succ = [[] for _ in range(n)]
    for j, ps in pred.items():
        for q in ps: succ[q].append(j)
    L = [0] * n
    for j in reversed(topo(n, pred)): L[j] = p[j] + max((L[s] for s in succ[j]), default=0)
    return L, succ

def topo(n, pred):
    seen, order = set(), []
    def visit(j):
        if j in seen: return
        seen.add(j)
        for q in pred.get(j, []): visit(q)
        order.append(j)
    for j in range(n): visit(j)
    return order

def desc(j, succ, acc=None):
    acc = set() if acc is None else acc
    for s in succ[j]:
        if s not in acc: acc.add(s); desc(s, succ, acc)
    return acc

def rules(p, w, pred):
    n = len(p); L, succ = tail(p, pred)
    wsjf = [w[j] / p[j] for j in range(n)]
    cp = [L[j] + 1e-6 * wsjf[j] for j in range(n)]
    # chain WSJF: value released by a feature and everything waiting on it, per week of that work (after Sidney's ratio)
    chain = []
    for j in range(n):
        D = desc(j, succ); chain.append((w[j] + sum(w[d] for d in D)) / (p[j] + sum(p[d] for d in D)))
    return {'WSJF': wsjf, 'critical path first': cp, 'chain WSJF': chain}

def random_dag(n, dens=0.18):
    pred = {}
    for j in range(n):
        ps = [i for i in range(j) if rng.random() < dens]
        if ps: pred[j] = ps
    return pred

FIBW = np.array([1, 2, 3, 5, 8, 13, 20])
def instance(n):
    p = [int(x) for x in rng.choice([1, 2, 3, 5, 8, 13], n)]
    w = [int(x) for x in rng.choice(FIBW, n)]
    return p, w, random_dag(n)

out = {}
# 1. one team, no dependencies: WSJF (Smith's rule) against every order
worse = 0
for t in range(200):
    p, w, _ = instance(7)
    sm = list_schedule(p, w, {}, 1, [w[j] / p[j] for j in range(7)])[0]
    bf = min(list_schedule(p, w, {}, 1, {j: -r for r, j in enumerate(perm)})[0] for perm in itertools.permutations(range(7)))
    worse += sm > bf + 1e-9
out['smith_counterexamples'] = worse; print('one team: WSJF beaten by brute force in', worse, 'of 200')

# 2. parallel teams, no dependencies: WSJF against the optimum (assign features to teams, Smith order within each team)
def opt_parallel(p, w, m):
    n = len(p); order = sorted(range(n), key=lambda j: -w[j] / p[j]); best = 1e18
    for assign in itertools.product(range(m), repeat=n - 1):
        a = (0,) + assign; T = [0] * m; cost = 0
        for j in order: T[a[j]] += p[j]; cost += w[j] * T[a[j]]
        best = min(best, cost)
    return best
r = []
for t in range(150):
    p, w, _ = instance(9)
    r.append(list_schedule(p, w, {}, 3, [w[j] / p[j] for j in range(9)])[0] / opt_parallel(p, w, 3))
out['parallel_ratio'] = dict(mean=float(np.mean(r)), worst=float(np.max(r)), r=r)
print(f'three teams, no dependencies: WSJF/optimum mean {np.mean(r):.4f} worst {np.max(r):.4f} (Kawaguchi-Kyan bound 1.2071)')

# 3. Graham's instance with WSJF weights that reproduce his priority list T1..T9
D = [3, 2, 2, 2, 4, 4, 4, 4, 9]; Pg = {8: [0], 4: [3], 5: [3], 6: [3], 7: [3]}
Wg = [D[j] * (9 - j) for j in range(9)]          # w/p = 9, 8, ..., 1, so WSJF order is T1..T9
cases = {'base: 3 teams': (D, Pg, 3), 'add a team: 4 teams': (D, Pg, 4), 'every feature 1 week shorter': ([d - 1 for d in D], Pg, 3),
         'drop T4→T5, T4→T6': (D, {8: [0], 6: [3], 7: [3]}, 3)}
g = {}
for name, (d, pr, m) in cases.items():
    wc, ms, sch = list_schedule(d, Wg, pr, m, [Wg[j] / d[j] for j in range(9)])
    L, _ = tail(d, pr); wc2, ms2, sch2 = list_schedule(d, Wg, pr, m, [L[j] + 1e-6 * Wg[j] / d[j] for j in range(9)])
    g[name] = dict(cost=wc, makespan=ms, schedule=sch, cp_cost=wc2, cp_makespan=ms2, m=m)
    print(f'{name:30s} WSJF: cost of delay {wc:5d}, finish week {ms:3d} | critical path first: {wc2:5d}, week {ms2:3d}')
out['graham'] = dict(w=Wg, cases=g)

# 4. how often do "improvements" make a WSJF plan worse? random ARTs of 10 features on 2 teams
def perturb(p, w, pred, m, kind):
    p, pred = list(p), {k: list(v) for k, v in pred.items()}; w = list(w)
    if kind == 'add a team': m += 1
    elif kind == 'shorten every feature': p = [max(1, x - 1) for x in p]
    elif kind == 'remove a dependency':
        edges = [(j, q) for j, qs in pred.items() for q in qs]
        if not edges: return None
        j, q = edges[rng.integers(len(edges))]; pred[j].remove(q)
        if not pred[j]: del pred[j]
    elif kind == 'split a feature':
        j = int(rng.integers(len(p)))
        if p[j] < 2: return None
        a = p[j] // 2; b = p[j] - a; n = len(p)
        p[j] = a; p.append(b); w[j] = w[j] / 2; w.append(w[j])        # second half waits for the first
        for s, qs in pred.items():
            if j in qs: qs[qs.index(j)] = n                          # successors now wait for the second half
        pred[n] = [j]
    return p, w, pred, m
kinds = ['add a team', 'shorten every feature', 'remove a dependency', 'split a feature']
names = ['WSJF', 'critical path first', 'chain WSJF']
freq = {r: {k: dict(cost=0, makespan=0, worst_cost=1.0, n=0) for k in kinds} for r in names}
for t in range(4000):
    p, w, pred = instance(10); m = 2
    base = {r: list_schedule(p, w, pred, m, pr) for r, pr in rules(p, w, pred).items()}
    for k in kinds:
        q = perturb(p, w, pred, m, k)
        if q is None: continue
        p2, w2, pred2, m2 = q
        for r, pr in rules(p2, w2, pred2).items():
            c, ms, _ = list_schedule(p2, w2, pred2, m2, pr); f = freq[r][k]; f['n'] += 1
            f['cost'] += c > base[r][0] + 1e-9; f['makespan'] += ms > base[r][1]; f['worst_cost'] = max(f['worst_cost'], c / base[r][0])
for r in names:
    for k in kinds:
        f = freq[r][k]; f['cost'] /= f['n']; f['makespan'] /= f['n']
        print(f"{r:20s} {k:22s} cost worse {f['cost']:6.2%}  finish later {f['makespan']:6.2%}  worst cost x{f['worst_cost']:.3f}")
out['anomalies'] = freq

# 5. quality: each rule against the best plan any priority list can give (7 features, 2 and 3 teams)
qual = {r: {2: [], 3: []} for r in names}
for t in range(120):
    p, w, pred = instance(7)
    for m in (2, 3):
        best = min(list_schedule(p, w, pred, m, {j: -r for r, j in enumerate(perm)})[0] for perm in itertools.permutations(range(7)))
        for r, pr in rules(p, w, pred).items(): qual[r][m].append(list_schedule(p, w, pred, m, pr)[0] / best)
out['quality'] = {r: {str(m): dict(mean=float(np.mean(v)), p95=float(np.percentile(v, 95)), worst=float(np.max(v)), opt_share=float(np.mean(np.array(v) < 1 + 1e-9))) for m, v in d.items()} for r, d in qual.items()}
for r in names:
    for m in (2, 3): q = out['quality'][r][str(m)]; print(f"{r:20s} m={m}: mean {q['mean']:.4f} p95 {q['p95']:.4f} worst {q['worst']:.4f} best-greedy share {q['opt_share']:.0%}")
json.dump(out, open('schedule.json', 'w'))
