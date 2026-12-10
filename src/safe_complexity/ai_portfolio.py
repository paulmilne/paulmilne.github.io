"""Part 6: ranking uncertain AI epics. A portfolio of candidate AI use cases is explored and built under capacity limits,
over a three-year value window, by four strategies. Information arrives in stages (nested Pandora boxes):
analysis (data readiness, a feasibility spike, a sharper value estimate), then an MVP (feasibility and value known),
then a full build. Money is in £k; time in Planning Intervals (PIs, a quarter each)."""
import json, numpy as np
from math import erf, sqrt, log, exp

Phi = np.vectorize(lambda x: 0.5 * (1 + erf(x / sqrt(2))))
def call(m, s, K):
    """E[(A - K)^+] for A lognormal with median m and log-sd s (Black-Scholes with zero rate)"""
    m, s, K = [np.array(x, dtype=float) for x in np.broadcast_arrays(np.atleast_1d(m), np.atleast_1d(s), np.atleast_1d(K))]
    out = np.maximum(m - K, 0.0)
    pos = (s > 1e-9) & (K > 0)
    if pos.any():
        mm, ss, KK = m[pos], s[pos], K[pos]
        d1 = (np.log(mm / KK) + ss ** 2) / ss; d2 = d1 - ss
        out[pos] = mm * np.exp(ss ** 2 / 2) * Phi(d1) - KK * Phi(d2)
    neg = (s > 1e-9) & (K <= 0)
    out[neg] = m[neg] * np.exp(s[neg] ** 2 / 2) - K[neg]
    return out
def weitzman_index(p, m, s, T, cost, c):
    """reservation value sigma solving E[(X - sigma)^+] = c, where X = T*A - cost with prob p (else the box is empty).
    E[(X - sigma)^+] = p * T * E[(A - (cost + sigma)/T)^+]. Solved by bisection (decreasing in sigma)."""
    shape = np.broadcast(np.asarray(p), np.asarray(m), np.asarray(s), np.asarray(T), np.asarray(cost), np.asarray(c)).shape
    p, m, s, T, cost, c = [np.array(x, dtype=float) for x in np.broadcast_arrays(*map(np.atleast_1d, (p, m, s, T, cost, c)))]
    lo = np.full(p.shape, -5000.0); hi = np.full(p.shape, 20000.0)
    for _ in range(60):
        mid = (lo + hi) / 2; f = p * T * call(m, s, np.maximum((cost + mid) / np.maximum(T, 1e-9), 1e-9)) - c
        lo = np.where(f > 0, mid, lo); hi = np.where(f > 0, hi, mid)
    return np.where(T > 0, (lo + hi) / 2, -1e9).reshape(shape)

P = dict(n=40, H=12, decide=8, slots=3, an_slots=4, domains=6, ready=0.5, enabler=250.0,
         c_a=30.0, c_m=120.0, A_med=150.0, A_s=1.0, B_med=350.0, B_s=0.5, s0=0.9, s1=0.45, s2=0.15, spike_acc=0.85)

def portfolio(rng, P):
    n = P['n']
    p = rng.uniform(.3, .9, n); F = rng.random(n) < p
    A = np.exp(rng.normal(np.log(P['A_med']), P['A_s'], n)); B = np.exp(rng.normal(np.log(P['B_med']), P['B_s'], n))
    dom = rng.integers(P['domains'], size=n); ready = rng.random(P['domains']) < P['ready']
    e0, e1, e2, eb = rng.standard_normal((4, n)); sig = rng.random(n)
    return dict(p=p, F=F, A=A, B=B, dom=dom, ready=ready, e0=e0, e1=e1, e2=e2, eb=eb, sig=sig)

def run(W, strategy, P, log_=False):
    n, H = P['n'], P['H']
    st = np.zeros(n, int)          # 0 unexplored, 1 analysed, 2 MVP done, 3 building, 4 live, -1 stopped
    est_m = W['A'] * np.exp(P['s0'] * W['e0']); est_s = np.full(n, P['s0']); est_p = W['p'].copy()
    Bh = W['B'] * np.exp(0.3 * W['eb']); ready = W['ready'].copy(); dom_known = np.zeros(P['domains'], bool)
    spend = 0.0; value = 0.0; live_from = np.full(n, 99); failed_builds = 0; wasted = 0.0; busy = []   # (end_pi, kind, i)
    enab_busy = set(); first_value = None
    if strategy == 'data platform first':
        for d in range(P['domains']):
            dom_known[d] = True
    for t in range(H):
        # finish work ending now
        still = []
        for (end, kind, i) in busy:
            if end > t: still.append((end, kind, i)); continue
            if kind == 'enabler': ready[i] = True; dom_known[i] = True; enab_busy.discard(i)
            elif kind == 'analysis':
                st[i] = 1; dom_known[W['dom'][i]] = True
                est_m[i] = W['A'][i] * np.exp(P['s1'] * W['e1'][i]); est_s[i] = P['s1']
                acc = P['spike_acc']; pos = W['F'][i] if W['sig'][i] < acc else not W['F'][i]; p0 = est_p[i]
                est_p[i] = p0 * acc / (p0 * acc + (1 - p0) * (1 - acc)) if pos else p0 * (1 - acc) / (p0 * (1 - acc) + (1 - p0) * acc)
            elif kind == 'mvp':
                if not W['F'][i]: st[i] = -1
                else: st[i] = 2; est_m[i] = W['A'][i] * np.exp(P['s2'] * W['e2'][i]); est_s[i] = P['s2']; est_p[i] = 1.0
            elif kind in ('build', 'direct'):
                if not W['F'][i]: st[i] = -1; failed_builds += 1; wasted += W['B'][i] * (0.8 if kind == 'build' else 1)
                else: st[i] = 4; live_from[i] = t
        busy = still
        if t >= P['decide']: continue
        if strategy == 'data platform first': strategy_ = 'stage gate'
        else: strategy_ = strategy
        Trem = lambda lag: np.maximum(H - (t + lag), 0) / 4.0
        free = P['slots'] - sum(1 for b in busy if b[1] != 'analysis')
        an_free = P['an_slots'] - sum(1 for b in busy if b[1] == 'analysis')
        if strategy == 'data platform first':
            for d in np.flatnonzero(~ready):
                if free > 0 and d not in enab_busy: busy.append((t + 1, 'enabler', d)); spend += P['enabler']; enab_busy.add(d); free -= 1
        def needs_enabler(i): return not ready[W['dom'][i]]
        def start_enabler(i):
            nonlocal spend
            d = W['dom'][i]
            if d in enab_busy: return False
            busy.append((t + 1, 'enabler', d)); spend += P['enabler']; enab_busy.add(d); return True
        if strategy == 'big bets':
            # rank by prior WSJF: expected annual value per unit of build cost; build directly
            cand = [i for i in range(n) if st[i] == 0]
            cand.sort(key=lambda i: -(est_p[i] * est_m[i] * np.exp(est_s[i] ** 2 / 2) / Bh[i]))
            for i in cand:
                if free <= 0: break
                if est_p[i] * est_m[i] * np.exp(est_s[i] ** 2 / 2) * Trem(2)[()] - Bh[i] <= 0: continue
                if needs_enabler(i):
                    if start_enabler(i): free -= 1
                    continue
                busy.append((t + 2, 'direct', i)); st[i] = 3; spend += W['B'][i]; free -= 1
            continue
        # staged strategies: analysis first
        unexplored = [i for i in range(n) if st[i] == 0]
        if strategy == 'Pandora index':
            # index of an unexplored epic: bundle of analysis + MVP costs; of an analysed epic: MVP cost; of a tested epic: its NPV
            def enab_share(i):
                d = W['dom'][i]; k = max(1, int(np.sum((W['dom'] == d) & (st >= 0))))
                if dom_known[d]: return 0.0 if ready[d] else P['enabler'] / k
                return (1 - P['ready']) * P['enabler'] / k
            idxA = weitzman_index(est_p[unexplored], est_m[unexplored], est_s[unexplored], Trem(3), 0.8 * Bh[unexplored] + np.array([enab_share(i) for i in unexplored]), P['c_a'] + P['c_m']) if unexplored else []
            order = [unexplored[k] for k in np.argsort(-np.asarray(idxA))] if unexplored else []
            order = [i for i, v in zip(order, sorted(idxA, reverse=True)) if v > 0]
        else:   # conventional stage gate: analyse in order of expected-value WSJF
            order = sorted(unexplored, key=lambda i: -(est_p[i] * est_m[i] * np.exp(est_s[i] ** 2 / 2) / Bh[i]))
            order = [i for i in order if est_p[i] * est_m[i] * np.exp(est_s[i] ** 2 / 2) * Trem(3)[()] - 0.8 * Bh[i] > 0]
        for i in order[:max(an_free, 0)]:
            busy.append((t + 1, 'analysis', i)); spend += P['c_a']; st[i] = 5          # 5 = being analysed
        # delivery slots: MVPs of analysed epics, builds of tested epics, enablers
        analysed = [i for i in range(n) if st[i] == 1]; tested = [i for i in range(n) if st[i] == 2]
        opts = []
        if strategy_ == 'Pandora index':
            if analysed:
                ib = weitzman_index(est_p[analysed], est_m[analysed], est_s[analysed], Trem(2), 0.8 * Bh[analysed], P['c_m'])
                opts += [(v, 'mvp', i) for v, i in zip(ib, analysed) if v > 0]
            opts += [(est_m[i] * Trem(1)[()] - 0.8 * Bh[i], 'build', i) for i in tested if est_m[i] * Trem(1)[()] - 0.8 * Bh[i] > 0]
        else:
            opts += [(est_p[i] * est_m[i] * np.exp(est_s[i] ** 2 / 2) / Bh[i], 'mvp', i) for i in analysed
                     if est_p[i] > .5 and est_p[i] * est_m[i] * np.exp(est_s[i] ** 2 / 2) * Trem(2)[()] - 0.8 * Bh[i] - P['c_m'] > 0]
            opts += [(est_m[i] / Bh[i] * 10, 'build', i) for i in tested if est_m[i] * Trem(1)[()] - 0.8 * Bh[i] > 0]
        opts.sort(key=lambda x: -x[0])
        for v, kind, i in opts:
            if free <= 0: break
            if needs_enabler(i):
                if start_enabler(i): free -= 1
                continue
            if kind == 'mvp': busy.append((t + 1, 'mvp', i)); st[i] = 6; spend += P['c_m']
            else: busy.append((t + 1, 'build', i)); st[i] = 3; spend += 0.8 * W['B'][i]
            free -= 1
        # tested epics not worth building are stopped
        for i in tested:
            if st[i] == 2 and est_m[i] * Trem(1)[()] - 0.8 * Bh[i] <= 0: st[i] = -1
    # value: each live epic earns A/4 per PI from go-live to the end of the window
    for i in range(n):
        if live_from[i] < H: value += W['A'][i] * (H - live_from[i]) / 4
    fv = live_from[live_from < H]
    return dict(net=value - spend, value=value, spend=spend, live=int((live_from < H).sum()), failed_builds=failed_builds, wasted=wasted,
                first_value=float(fv.min()) if len(fv) else np.nan)

def oracle(W, P):
    """perfect information: build directly, in order of true NPV per unit of build cost, only epics that are feasible and pay"""
    n, H = P['n'], P['H']; ready = W['ready'].copy(); spend = value = 0.0; busy = []; done = set(); enab = set()
    for t in range(P['decide']):
        busy = [b for b in busy if b[0] > t]
        for b in [] : pass
        free = P['slots'] - len(busy)
        for d in list(enab):
            pass
        cand = [i for i in range(n) if i not in done and W['F'][i] and W['A'][i] * (H - t - 2) / 4 - W['B'][i] > 0]
        cand.sort(key=lambda i: -(W['A'][i] * (H - t - 2) / 4 - W['B'][i]) / W['B'][i])
        for i in cand:
            if free <= 0: break
            d = W['dom'][i]
            if not ready[d]:
                if d not in enab: busy.append((t + 1, 'enabler', d)); enab.add(d); spend += P['enabler']; free -= 1
                continue
            busy.append((t + 2, 'build', i)); done.add(i); spend += W['B'][i]; value += W['A'][i] * (H - t - 2) / 4; free -= 1
        for b in busy:
            if b[1] == 'enabler' and b[0] == t + 1: ready[b[2]] = True   # ready next PI
    return dict(net=value - spend, value=value, spend=spend, live=len(done))
