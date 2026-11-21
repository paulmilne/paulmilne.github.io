"""Re-estimating does little for the order of work, but a lot for the forecast. At the moment a third of the packages
are finished, compare the original plan's end date with a forecast that re-estimates each workstream's bias from the
packages finished so far and re-plans the remainder."""
import numpy as np, json
from replan import programme, tails, simulate
def dispatch_from(state_fin, state_start, now, dur_est, pred, m, n):
    fin = state_fin.copy(); start = state_start.copy(); free = []
    for j in range(n):
        if start[j] >= 0 and fin[j] > now:  # in progress: expected remaining
            fin[j] = now + max(dur_est[j] - (now - start[j]), 0.5); free.append(fin[j])
    free += [now] * (m - len(free)); t = now; pr = tails(dur_est, pred)
    while (start < 0).any():
        for k in range(m):
            if free[k] <= t + 1e-9:
                rd = [j for j in range(n) if start[j] < 0 and all(fin[p] <= t + 1e-9 for p in pred[j])]
                if rd: j = max(rd, key=lambda j: pr[j]); start[j] = t; fin[j] = t + dur_est[j]; free[k] = fin[j]
        fut = [x for x in free if x > t + 1e-9]
        if not fut: break
        t = min(fut)
    return fin.max()
rng = np.random.default_rng(2); E0, E1, A = [], [], []
for _ in range(1500):
    ws, est, pred = programme(rng); n = len(est); m = 4; b = np.exp(rng.normal(0, .35, 3)); true = est * b[ws] * np.exp(rng.normal(0, .25, n))
    plan = simulate(ws, est, est, pred, m, 'dispatch')
    # run the real programme (dispatch with true durations, priorities on estimates) and stop when 10 packages are finished
    fin = np.full(n, np.inf); start = np.full(n, -1.0); free = [0.0] * m; t = 0.0; pr = tails(est, pred); snap = None
    while (start < 0).any():
        if snap is None and (fin <= t + 1e-9).sum() >= n // 3: snap = (fin.copy(), start.copy(), t)
        for k in range(m):
            if free[k] <= t + 1e-9:
                rd = [j for j in range(n) if start[j] < 0 and all(fin[p] <= t + 1e-9 for p in pred[j])]
                if rd: j = max(rd, key=lambda j: pr[j]); start[j] = t; fin[j] = t + true[j]; free[k] = fin[j]
        fut = [x for x in free if x > t + 1e-9]
        if not fut: break
        t = min(fut)
    actual = fin.max(); f0, s0, now = snap
    known = np.where(f0 <= now + 1e-9, f0, np.inf); bh = np.ones(3)
    for s in range(3):
        d = [j for j in range(n) if ws[j] == s and f0[j] <= now + 1e-9]
        if d: bh[s] = np.exp(np.log(true[d] / est[d]).sum() / (len(d) + 2))
    de = est * bh[ws]; fc = dispatch_from(known, np.where(s0 >= 0, s0, -1.0), now, de, pred, m, n)
    E0.append(plan / actual - 1); E1.append(fc / actual - 1); A.append(actual)
E0, E1 = np.array(E0), np.array(E1)
print('original plan: median abs error', np.median(abs(E0)).round(3), 'p90', np.percentile(abs(E0), 90).round(3))
print('re-forecast at 1/3 done:', np.median(abs(E1)).round(3), 'p90', np.percentile(abs(E1), 90).round(3))
json.dump(dict(plan=E0.tolist(), refc=E1.tolist()), open('forecast.json', 'w'))
