"""Plans as policies. A programme of 30 work packages in 3 workstreams, shared by 4 teams. True durations are
estimate x workstream bias x noise; the bias (one workstream may be running 50% slow) is unknown at the start.
  fixed   : a baseline plan made up front; each team works through its planned list in order
  dispatch: whenever a team is free it takes the ready package with the longest estimated path to the end
  rolling : the same, but after each completion the workstream's bias is re-estimated and priorities recomputed
  oracle  : dispatch with the true durations known (a reference, not achievable)"""
import numpy as np, json
def programme(rng, S=3, per=10):
    n = S * per; ws = np.repeat(np.arange(S), per); est = rng.integers(2, 9, n).astype(float); pred = [[] for _ in range(n)]
    for i in range(n):
        s = ws[i]; idx = i - s * per
        if idx > 0:
            pred[i] += list(rng.choice(np.arange(s * per, i), size=min(idx, rng.integers(1, 3)), replace=False))
        if rng.random() < .15 and s > 0: pred[i].append(int(rng.integers(0, s * per + 0)))
    return ws, est, [sorted(set(map(int, p))) for p in pred]
def tails(dur, pred):
    n = len(dur); succ = [[] for _ in range(n)]
    for j in range(n):
        for p in pred[j]: succ[p].append(j)
    t = np.zeros(n)
    for i in reversed(range(n)): t[i] = dur[i] + max([t[s] for s in succ[i]], default=0)
    return t
def simulate(ws, est, true, pred, m, mode):
    n = len(est); fin = np.full(n, np.inf); start = np.full(n, -1.0); t = 0.0; busy = [(0.0, -1)] * m
    if mode == 'fixed':
        # baseline: list schedule on estimates -> per-team ordered queues
        pr = tails(est, pred); f = np.full(n, np.inf); st = np.full(n, -1.0); free = [0.0] * m; queue = [[] for _ in range(m)]; tt = 0.0
        while (st < 0).any():
            for k in range(m):
                if free[k] <= tt + 1e-9:
                    rd = [j for j in range(n) if st[j] < 0 and all(f[p] <= tt + 1e-9 for p in pred[j])]
                    if rd: j = max(rd, key=lambda j: pr[j]); st[j] = tt; f[j] = tt + est[j]; free[k] = f[j]; queue[k].append(j)
            fut = [x for x in free if x > tt + 1e-9]; tt = min(fut) if fut else tt
        free = [0.0] * m; pos = [0] * m
        while (fin == np.inf).any():
            progressed = False
            for k in range(m):
                if pos[k] < len(queue[k]):
                    j = queue[k][pos[k]]
                    if all(fin[p] < np.inf for p in pred[j]):
                        s = max(free[k], max([fin[p] for p in pred[j]], default=0)); fin[j] = s + true[j]; free[k] = fin[j]; pos[k] += 1; progressed = True
            if not progressed: break
        return fin.max()
    bias = np.ones(3); free = [0.0] * m
    def prio():
        if mode == 'oracle': return tails(true, pred)
        if mode == 'rolling':
            b = np.ones(3)
            for s in range(3):
                done = [j for j in range(n) if ws[j] == s and fin[j] <= t + 1e-9]
                if done: lr = np.log(true[done] / est[done]); b[s] = np.exp(lr.sum() / (len(done) + 2))   # shrink towards 1
            return tails(est * b[ws], pred)
        return tails(est, pred)
    pr = prio()
    while (start < 0).any():
        for k in range(m):
            if free[k] <= t + 1e-9:
                rd = [j for j in range(n) if start[j] < 0 and all(fin[p] <= t + 1e-9 for p in pred[j])]
                if rd: j = max(rd, key=lambda j: pr[j]); start[j] = t; fin[j] = t + true[j]; free[k] = fin[j]
        fut = [x for x in free if x > t + 1e-9]
        if not fut: break
        t = min(fut)
        if mode == 'rolling': pr = prio()
    return fin.max()
if __name__ == '__main__':
    rng = np.random.default_rng(1); res = {k: [] for k in ('fixed', 'dispatch', 'rolling', 'oracle')}
    for _ in range(1500):
        ws, est, pred = programme(rng); b = np.exp(rng.normal(0, .35, 3)); true = est * b[ws] * np.exp(rng.normal(0, .25, len(est)))
        for k in res: res[k].append(simulate(ws, est, true, pred, 4, k))
    o = np.array(res['oracle'])
    for k in res: r = np.array(res[k]) / o; print(k, 'mean/oracle', r.mean().round(4), 'p90', np.percentile(r, 90).round(4))
    json.dump({k: list(map(float, v)) for k, v in res.items()}, open('replan.json', 'w'))
