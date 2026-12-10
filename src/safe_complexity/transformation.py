"""Part 4: a synthetic enterprise transformation, simulated.

A retail-banking change portfolio (an invented organisation): 48 capabilities in six value streams and four technical
layers, owned by 12 teams in two Agile Release Trains. Features arrive in a backlog, are committed at PI planning against
each team's capacity (part 1: a multidimensional knapsack), are built by the teams that own the capabilities they touch,
in layer order with hand-offs between teams (part 2: the partition decides how many hand-offs), and are sequenced on each
team by a priority rule (part 3: list scheduling with precedence). True efforts and costs of delay differ from estimates.

The transformation applies the series' recommendations one at a time and measures the value delivered in a year.
"""
import json, heapq, itertools, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds

NS, NL, PER = 6, 4, 2                     # value streams, technical layers, capabilities per stream and layer
NCAP = NS * NL * PER
STREAMS = ['onboarding', 'payments', 'cards', 'lending', 'savings', 'servicing']
LAYERS = ['channel', 'product service', 'integration', 'data']   # built from data upwards
CS = np.repeat(np.arange(NS), NL * PER); CL = np.tile(np.repeat(np.arange(NL), PER), NS)
NT, NPI, PIW, PLAN = 12, 4, 10.0, 8.0     # teams; PIs in the year; weeks per PI; team-weeks each team plans per PI
H = NPI * PIW
N0, ARRIVE = 60, 25                       # initial backlog; new features at each later PI planning
ENABLERS, GATED = 0.15, 0.4               # share of features that are enablers; chance a business feature needs one
SPLIT_TO = 2.0                            # when splitting, slice until no part is estimated above 2 team-weeks
LAT_IN, LAT_X = 0.5, 1.5                  # mean hand-off delay (weeks) between teams in the same ART / across ARTs

# ------------------------------------------------------------------ the enterprise
def dependency_graph(seed=1):
    rng = np.random.default_rng(seed); A = np.zeros((NCAP, NCAP))
    for i in range(NCAP):
        for j in range(i + 1, NCAP):
            if CS[i] == CS[j]: p = .7 if abs(CL[i] - CL[j]) == 1 else .25 if CL[i] != CL[j] else .5
            else: p = .06 if CL[i] == CL[j] else .015
            if rng.random() < p: A[i, j] = A[j, i] = 1
    return A
A = dependency_graph()

def cut(part, W=A): return float(sum(W[i, j] for i in range(NCAP) for j in range(i + 1, NCAP) if part[i] != part[j]))
def local_search(W, seed, starts=30):
    """balanced swap hill-climbing (Kernighan-Lin style): swap the pair of capabilities whose exchange cuts the most dependencies"""
    rng = np.random.default_rng(seed); best = None
    for _ in range(starts):
        part = rng.permutation(np.repeat(np.arange(NT), NCAP // NT))
        M = np.stack([W[:, part == t].sum(1) for t in range(NT)], 1)
        while True:
            P = M[:, part]; d = M[np.arange(NCAP), part]
            G = P - d[:, None] + P.T - d[None, :] - 2 * W
            G[part[:, None] == part[None, :]] = -1
            i, j = np.unravel_index(G.argmax(), G.shape)
            if G[i, j] <= 1e-9: break
            a, b = part[i], part[j]; M[:, a] += W[:, j] - W[:, i]; M[:, b] += W[:, i] - W[:, j]; part[i], part[j] = b, a
        c = cut(part, W)
        if best is None or c < best[1]: best = (part.copy(), c)
    return best[0]
def art_split(part, W=A):
    """two ARTs of six teams with the fewest dependencies between them"""
    T = np.zeros((NT, NT))
    for i in range(NCAP):
        for j in range(NCAP): T[part[i], part[j]] += W[i, j]
    best = None
    for S in itertools.combinations(range(1, NT), NT // 2 - 1):
        g = np.zeros(NT, int); g[[0, *S]] = 0; mask = np.ones(NT, bool); mask[[0, *S]] = False; g[mask] = 1
        c = T[np.ix_(g == 0, g == 1)].sum()
        if best is None or c < best[1]: best = (g, c)
    return best[0]

ORGS = {}
team = CL * 3 + CS // 2; ORGS['by technical layer'] = (team, np.arange(NT) // 3 // 2)                 # ARTs: channel+service, integration+data
team = CS * 2 + CL // 2; ORGS['by value stream'] = (team, np.arange(NT) // 2 // 3)                     # ARTs: three streams each
ls = local_search(A, 5); ORGS['local search'] = (ls, art_split(ls))

# ------------------------------------------------------------------ a year of work
def backlog(seed):
    """features with true efforts, true cost of delay, and standard-normal estimation errors (scaled later)"""
    rng = np.random.default_rng(seed); F = []
    for k in range(N0 + ARRIVE * (NPI - 1)):
        s = rng.integers(NS); m = rng.choice([1, 2, 3, 4], p=[.2, .35, .3, .15])
        caps = [int(rng.choice(np.flatnonzero(CS == s)))]
        while len(caps) < m:
            nb = np.zeros(NCAP)
            for c in caps: nb += A[c]
            nb[caps] = 0
            caps.append(int(rng.choice(NCAP, p=nb / nb.sum())) if nb.sum() else int(rng.integers(NCAP)))
        enabler = rng.random() < ENABLERS
        if enabler:   # architectural runway: platform work in the lower layers of a stream, little value of its own
            caps = [c for c in caps if CL[c] >= 2] or [int(rng.choice(np.flatnonzero((CS == s) & (CL >= 2))))]; m = len(caps)
        arr = 0.0 if k < N0 else PIW * (1 + (k - N0) // ARRIVE)
        prior = [e for e in range(len(F)) if F[e]['enabler'] and F[e]['stream'] == s and F[e]['arrive'] <= arr]
        needs = [int(rng.choice(prior))] if (not enabler and prior and rng.random() < GATED) else []
        F.append(dict(arrive=arr, caps=caps, stream=int(s), enabler=bool(enabler), needs=needs,
                      p=np.exp(rng.normal(np.log(2.5), .8, m)), w=float(np.exp(rng.normal(np.log(10), .9))) * (0.05 if enabler else 1),
                      ep=rng.standard_normal(m), ew=float(rng.standard_normal()), lat=rng.exponential(1, (8, m))))
    return F

def build(F, split, sig):
    """turn features into slices and parts. returns parts list and slices list"""
    slices, parts = [], []; last = {}
    for fi, f in enumerate(F):
        pe = f['p'] * np.exp(sig * f['ep']); we = f['w'] * np.exp(sig * f['ew'])
        k = int(min(8, max(1, np.ceil(pe.max() / SPLIT_TO)))) if split else 1
        order = sorted(range(len(f['caps'])), key=lambda i: -CL[f['caps'][i]])        # data first
        prev = None
        for s in range(k):
            sid = len(slices); ids = []
            for r, i in enumerate(order):
                c = f['caps'][i]
                pr = [pid for pid in ids if CL[parts[pid]['cap']] > CL[c]]
                if prev is not None: pr.append(prev[r])
                elif not pr:
                    for e in f['needs']: pr += slices[last[e]]['parts']
                ids.append(len(parts))
                parts.append(dict(cap=c, p=f['p'][i] / k, pe=pe[i] / k, slice=sid, pred=pr, lat=f['lat'][s % 8, i]))
            slices.append(dict(f=fi, k=s, w=f['w'] / k, we=we / k, parts=ids, arrive=f['arrive'], prev=sid - 1 if s else None,
                               needs=[] if s else list(f['needs'])))
            prev = ids
        last[fi] = len(slices) - 1
    for sl in slices: sl['needs'] = [last[e] for e in sl['needs']]
    succ = [[] for _ in parts]
    for q, P in enumerate(parts):
        for r in P['pred']: succ[r].append(q)
    return parts, slices, succ

def priorities(parts, slices, succ, rule):
    pr = np.zeros(len(parts))
    if rule == 'WSJF':
        for sl in slices:
            v = sl['we'] / sum(parts[q]['pe'] for q in sl['parts'])
            for q in sl['parts']: pr[q] = v
    else:   # chain WSJF: value of the slices this part gates, per week of the work it gates
        for q in reversed(range(len(parts))):
            seen, stack, D = {q}, [q], []
            while stack:
                x = stack.pop()
                for y in succ[x]:
                    if y not in seen: seen.add(y); stack.append(y); D.append(y)
            sl = {parts[q]['slice']} | {parts[d]['slice'] for d in D}
            pr[q] = sum(slices[s]['we'] for s in sl) / (parts[q]['pe'] + sum(parts[d]['pe'] for d in D))
    return pr

def slice_keys(parts, slices, rule):
    """ranking key for committing slices: WSJF on the slice's own estimates, or chain WSJF over the slices it gates"""
    pe = np.array([sum(parts[q]['pe'] for q in sl['parts']) for sl in slices]); we = np.array([sl['we'] for sl in slices])
    if rule == 'WSJF': return we / pe
    succ = [[] for _ in slices]
    for i, sl in enumerate(slices):
        if sl['prev'] is not None: succ[sl['prev']].append(i)
        for e in sl['needs']: succ[e].append(i)
    key = np.zeros(len(slices))
    for i in range(len(slices)):
        seen, stack = {i}, [i]
        while stack:
            x = stack.pop()
            for y in succ[x]:
                if y not in seen: seen.add(y); stack.append(y)
        D = list(seen); key[i] = we[D].sum() / pe[D].sum()
    return key

def commit(state, T, slices, parts, team, load, method, key):
    """PI planning: choose slices for this PI against each team's remaining capacity (estimated team-weeks)."""
    def need(s):
        v = np.zeros(NT)
        for q in slices[s]['parts']: v[team[parts[q]['cap']]] += parts[q]['pe']
        return v
    open_ = [s for s, sl in enumerate(slices) if state[s] == 0 and sl['arrive'] <= T]
    def eligible(s, st):
        sl = slices[s]; return (sl['prev'] is None or st[sl['prev']] > 0) and all(st[e] > 0 for e in sl['needs'])
    chosen = []
    if method == 'greedy WSJF':
        st = state.copy(); pending = set(open_)
        while True:
            c = [s for s in pending if eligible(s, st)]
            c.sort(key=lambda s: -key[s]); took = False
            for s in c:
                nd = need(s); ts = np.flatnonzero(nd)
                if all(load[t] + nd[t] <= PLAN or (load[t] == 0 and nd[t] > PLAN) for t in ts):
                    load += nd; chosen.append(s); st[s] = 1; pending.discard(s); took = True; break
            if not took: break
        return chosen
    # optimal commitment for the estimates (integer programme): maximise committed cost of delay subject to team
    # capacities, slice order within a feature, and enablers before the features they gate
    V = [s for s in open_ if all(state[e] > 0 or (state[e] == 0 and slices[e]['arrive'] <= T) for e in slices[s]['needs'])]
    idx = {s: i for i, s in enumerate(V)}; n = len(V)
    Mt = np.stack([need(s) for s in V], 1) if n else np.zeros((NT, 0))
    rows, ub = [Mt], [np.maximum(PLAN - load, 0)]; P = []
    for i, s in enumerate(V):
        for e in ([slices[s]['prev']] if slices[s]['prev'] is not None else []) + slices[s]['needs']:
            if state[e] > 0: continue
            r = np.zeros(n); r[i] = 1
            if e in idx: r[idx[e]] = -1
            P.append(r)
    if P: rows.append(np.array(P)); ub.append(np.zeros(len(P)))
    res = milp(-np.array([slices[s]['we'] if key is None else key[s] * need(s).sum() for s in V]), integrality=np.ones(n), bounds=Bounds(0, 1),
               constraints=LinearConstraint(np.vstack(rows), -np.inf, np.concatenate(ub)), options={'time_limit': 10})
    x = np.round(res.x) if res.x is not None else np.zeros(n)
    chosen = [s for i, s in enumerate(V) if x[i] > .5]; load += Mt @ x
    return chosen

def year(F, org, split, rule, method, sig, lat=1.0, trace=False):
    lat_m = lat; team, art = ORGS[org]; parts, slices, succ = build(F, split, sig); pr = priorities(parts, slices, succ, rule); key = slice_keys(parts, slices, rule)
    npart = len(parts); done = np.full(npart, np.inf); started = np.zeros(npart, bool); committed = np.zeros(npart, bool)
    sl_state = np.zeros(len(slices), int)          # 0 backlog, 1 committed, 2 done
    sl_done = np.full(len(slices), np.inf); sl_left = np.array([len(sl['parts']) for sl in slices])
    ready_at = np.full(npart, np.inf); npred = np.array([len(p['pred']) for p in parts]); pred_left = npred.copy()
    for q in range(npart):
        if npred[q] == 0: ready_at[q] = 0.0
    busy_until = np.zeros(NT); running = [None] * NT
    queues = [[] for _ in range(NT)]                # committed, unstarted part ids for each team
    events = []; stats = dict(pred=[], handoffs=0, cross_art=0, idle_wait=0.0, committed_we=[], done_we=[], board_deps=[])
    def plan(T):
        load = np.zeros(NT)
        for q in range(npart):
            if committed[q] and done[q] == np.inf:
                frac = 1.0 if not started[q] else max(0.0, (busy_until[team[parts[q]['cap']]] - T) / parts[q]['p'])
                load[team[parts[q]['cap']]] += parts[q]['pe'] * frac
        ch = commit(sl_state, T, slices, parts, team, load, method, key if rule == 'chain WSJF' or method == 'greedy WSJF' else None)
        deps = 0
        for s in ch:
            sl_state[s] = 1
            for q in slices[s]['parts']:
                committed[q] = True; queues[team[parts[q]['cap']]].append(q)
                deps += sum(team[parts[r]['cap']] != team[parts[q]['cap']] for r in parts[q]['pred'])
        stats['committed_we'].append(sum(slices[s]['we'] for s in ch)); stats['board_deps'].append(deps)
        return ch
    def dispatch(t):
        for k in range(NT):
            if running[k] is not None or not queues[k]: continue
            rd = [q for q in queues[k] if ready_at[q] <= t + 1e-12]
            if not rd: continue
            q = max(rd, key=lambda x: (pr[x], -x)); queues[k].remove(q); started[q] = True
            running[k] = q; busy_until[k] = t + parts[q]['p']; tr.append((k, t, parts[q]['p'], parts[q]['slice'])) if trace else None; heapq.heappush(events, (busy_until[k], 0, k))
    pis = []; T = 0.0; tr = []
    for pi in range(NPI):
        T = pi * PIW; ch = plan(T); dispatch(T); end = T + PIW
        while events and events[0][0] <= end + 1e-12:
            t, kind, k = heapq.heappop(events)
            if kind == 0:   # team k finishes its part
                q = running[k]; running[k] = None; done[q] = t; s = parts[q]['slice']; sl_left[s] -= 1
                if sl_left[s] == 0: sl_state[s] = 2; sl_done[s] = t
                for y in succ[q]:
                    pred_left[y] -= 1
                    cross = team[parts[y]['cap']] != team[parts[q]['cap']]
                    lat = 0.0 if not cross else lat_m * parts[y]['lat'] * (LAT_X if art[team[parts[y]['cap']]] != art[team[parts[q]['cap']]] else LAT_IN)
                    if cross: stats['handoffs'] += 1; stats['cross_art'] += art[team[parts[y]['cap']]] != art[team[parts[q]['cap']]]
                    ready_at[y] = t + lat if ready_at[y] == np.inf else max(ready_at[y], t + lat)
                    if pred_left[y] == 0 and committed[y]: heapq.heappush(events, (ready_at[y], 1, team[parts[y]['cap']]))
            dispatch(t)
        # pending 'ready' events for parts not yet committed are re-created at commitment; push readiness for queued parts
        for k in range(NT):
            for q in queues[k]:
                if pred_left[q] == 0 and ready_at[q] > end: heapq.heappush(events, (ready_at[q], 1, k))
        pis.append(dict(committed=[int(s) for s in ch], done_in_pi=float(sum(slices[s]['we'] for s in ch if sl_done[s] <= end)),
                        planned=float(sum(slices[s]['we'] for s in ch))))
    fin = sl_done <= H
    value = float(sum(sl['w'] * (H - sl_done[s]) for s, sl in enumerate(slices) if fin[s])) / 1000   # £m in the year
    feats_done = len({slices[s]['f'] for s in range(len(slices)) if fin[s] and (s + 1 >= len(slices) or slices[s + 1]['prev'] != s)})
    pred_pi = [p['done_in_pi'] / p['planned'] if p['planned'] else np.nan for p in pis]
    ens = [s for s, sl in enumerate(slices) if F[sl['f']]['enabler']]
    if trace: return tr, slices, parts
    return dict(enablers_done=float(np.mean(sl_done[ens] <= H)) if ens else np.nan, value=value, features=feats_done, predictability=float(np.nanmean(pred_pi)), pred_by_pi=pred_pi,
                handoffs=stats['handoffs'], cross_art=int(stats['cross_art']), board_deps=float(np.mean(stats['board_deps'])))
