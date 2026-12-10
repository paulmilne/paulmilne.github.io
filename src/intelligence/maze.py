"""Part 11: the maze. Experiments for the post.
1. Getting out: random walk, wall follower, Tremaux and breadth-first search on perfect and braided mazes.
2. The cop number of an arcade-style maze (braided, no dead ends, one wrap-around tunnel), by exact retrograde analysis.
3. Pursuers with the four arcade targeting rules against four plain chasers, with and without scatter phases.
4. How much the evader's field of view is worth."""
import json, math, itertools, numpy as np
from collections import deque
out = {}
DIRS = [(0, -1), (-1, 0), (0, 1), (1, 0)]          # up, left, down, right (y grows downward), the arcade's tie-break order

def make_maze(w, h, rng, braid=0.0, wrap_row=None):
    """cells (x, y); returns adjacency dict. Randomised depth-first search gives a perfect maze; braid removes dead ends."""
    adj = {(x, y): set() for x in range(w) for y in range(h)}
    stack = [(int(rng.integers(w)), int(rng.integers(h)))]; seen = {stack[0]}
    while stack:
        x, y = stack[-1]; nb = [(x + dx, y + dy) for dx, dy in DIRS if (x + dx, y + dy) in adj and (x + dx, y + dy) not in seen]
        if not nb: stack.pop(); continue
        n = nb[int(rng.integers(len(nb)))]; adj[(x, y)].add(n); adj[n].add((x, y)); seen.add(n); stack.append(n)
    if braid > 0:
        for c in list(adj):
            if len(adj[c]) == 1 and rng.random() < braid:
                x, y = c; cand = [(x + dx, y + dy) for dx, dy in DIRS if (x + dx, y + dy) in adj and (x + dx, y + dy) not in adj[c]]
                if cand:
                    cand.sort(key=lambda n: len(adj[n])); n = cand[0]; adj[c].add(n); adj[n].add(c)
    if wrap_row is not None:
        a, b = (0, wrap_row), (w - 1, wrap_row); adj[a].add(b); adj[b].add(a)
    return adj

# ---------- 1. getting out ----------
def bfs(adj, s):
    D = {s: 0}; q = deque([s])
    while q:
        v = q.popleft()
        for u in adj[v]:
            if u not in D: D[u] = D[v] + 1; q.append(u)
    return D
def random_walk(adj, s, t, rng, cap=200000):
    v = s; k = 0
    while v != t and k < cap:
        nb = list(adj[v]); v = nb[int(rng.integers(len(nb)))]; k += 1
    return k
def wall_follower(adj, s, t, cap=20000):
    """keep the right hand on the wall: at each cell try right, straight, left, back (relative to heading)"""
    v = s; hd = 0; k = 0; seen = set()
    while v != t and k < cap:
        for turn in (3, 0, 1, 2):          # right, straight, left, back with DIRS ordered up,left,down,right (anticlockwise)
            d = (hd + turn) % 4; n = (v[0] + DIRS[d][0], v[1] + DIRS[d][1])
            if n in adj[v]: v = n; hd = d; break
        k += 1; st = (v, hd)
        if st in seen: return None          # back in a state already visited: going round a loop forever
        seen.add(st)
    return k if v == t else None
def tremaux(adj, s, t, rng):
    """Tremaux's rules (Lucas, 1882): mark passages as you use them; never use a passage marked twice; at a junction prefer
    unmarked passages; if you arrive at a junction already visited by an unmarked passage, turn back."""
    marks = {}; v = s; prev = None; k = 0; visited = {s}
    def m(a, b): return marks.get(frozenset((a, b)), 0)
    while v != t:
        nb = list(adj[v])
        if prev is not None and len(nb) > 1 and v in visited and m(prev, v) == 1 and k > 0 and arrived_new is False:
            nxt = prev
        else:
            unmarked = [u for u in nb if m(v, u) == 0 and u != prev]
            if unmarked: nxt = unmarked[int(rng.integers(len(unmarked)))]
            elif prev is not None and m(v, prev) < 2: nxt = prev
            else:
                once = [u for u in nb if m(v, u) == 1]; nxt = once[int(rng.integers(len(once)))]
        marks[frozenset((v, nxt))] = m(v, nxt) + 1
        arrived_new = nxt not in visited; visited.add(nxt); prev, v = v, nxt; k += 1
    return k
rng = np.random.default_rng(1882)
res = {}
for kind, braid in (('perfect', 0.0), ('braided', 0.6)):
    rows = {'shortest path (with a map)': [], "Trémaux's method": [], 'wall follower': [], 'random walk': []}; fails = 0
    for trial in range(300):
        adj = make_maze(15, 15, rng, braid=braid); s = (7, 7); t = (14, int(rng.integers(15)))
        d = bfs(adj, s)[t]
        rows['shortest path (with a map)'].append(d); rows["Trémaux's method"].append(tremaux(adj, s, t, rng))
        wf = wall_follower(adj, s, t)
        if wf is None: fails += 1
        else: rows['wall follower'].append(wf)
        rows['random walk'].append(random_walk(adj, s, t, rng))
    res[kind] = {k: dict(mean=float(np.mean(v)), median=float(np.median(v))) for k, v in rows.items()}; res[kind]['wall_fail'] = fails / 300
    print(kind, {k: (round(v['mean']), round(v['median'])) for k, v in res[kind].items() if k != 'wall_fail'}, 'wall follower stuck', res[kind]['wall_fail'])
out['exit'] = res

# ---------- the arcade-style maze ----------
W, H = 13, 13
rng = np.random.default_rng(80)
G = make_maze(W, H, rng, braid=1.0, wrap_row=6)
# remove any dead ends left by the braid pass
for c in list(G):
    while len(G[c]) < 2:
        x, y = c; cand = [(x + dx, y + dy) for dx, dy in DIRS if (x + dx, y + dy) in G and (x + dx, y + dy) not in G[c]]
        n = cand[0]; G[c].add(n); G[n].add(c)
cells = sorted(G); idx = {c: i for i, c in enumerate(cells)}; adjl = [[idx[u] for u in G[c]] for c in cells]
E = sum(len(a) for a in adjl) // 2
print('arcade-style maze:', len(cells), 'cells,', E, 'passages, dead ends', sum(len(a) == 1 for a in adjl), 'loops (cyclomatic number)', E - len(cells) + 1)
out['maze'] = dict(W=W, H=H, edges=[[cells[a], cells[b]] for a in range(len(cells)) for b in adjl[a] if a < b])

# ---------- 2. cop number, by value iteration (as in pursuit.py) ----------
def cop_win(adj, k):
    n = len(adj); N = [tuple(sorted(set(adj[v]) | {v})) for v in range(n)]
    confs = list(itertools.combinations_with_replacement(range(n), k)); cidx = {c: i for i, c in enumerate(confs)}
    moves = [sorted({cidx[tuple(sorted(m))] for m in itertools.product(*(N[c] for c in C))}) for C in confs]
    occ = np.zeros((len(confs), n), bool)
    for ci, C in enumerate(confs): occ[ci, list(C)] = True
    INF = 10**6; Wc = np.full((len(confs), n), INF); Wr = np.full((len(confs), n), INF)
    while True:
        Wr_new = np.zeros_like(Wr)
        for r in range(n):
            cand = np.stack([np.where(occ[:, s], -1, Wc[:, s]) for s in N[r]]); Wr_new[:, r] = np.maximum(cand.max(0), 0)
        Wc_new = np.empty_like(Wc)
        for ci in range(len(confs)):
            mv = moves[ci]; Wc_new[ci] = np.minimum(np.where(occ[mv], 1, 1 + Wr_new[mv]).min(0), INF)
        if np.array_equal(Wc_new, Wc) and np.array_equal(Wr_new, Wr): break
        Wc, Wr = Wc_new, Wr_new
    sv = np.where(occ, -1, Wc).max(1); best = int(sv.argmin()); v = int(sv[best])
    return (v < INF), [cells[i] for i in confs[best]], (v if v < INF else None)
cn = {}
for k in (1, 2):
    win, start, T = cop_win(adjl, k); cn[k] = dict(win=bool(win), start=start, moves=T); print(f'{k} cop(s): win {win}, start {start}, capture within {T} moves')
    if win: break
out['cops'] = cn

# ---------- 3. the arcade's targeting rules ----------
HOME = {'chaser': (W, -1), 'ambusher': (-1, -1), 'pincer': (W, H), 'shy': (-1, H)}      # scatter corners just outside the maze
def step_dir(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    if abs(dx) > 1: dx = -int(np.sign(dx))      # through the tunnel
    return (dx, dy)
def choose(pos, prev, target):
    opts = [u for u in G[pos] if u != prev] or list(G[pos])
    def dist2(u): return (u[0] - target[0]) ** 2 + (u[1] - target[1]) ** 2
    order = {d: i for i, d in enumerate(DIRS)}
    return min(opts, key=lambda u: (dist2(u), order.get(step_dir(pos, u), 9)))
def bfs_from(s):
    return bfs(G, s)
DIST = {c: bfs_from(c) for c in cells}
def targets(team, P, ev, ehead, mode):
    out_t = []
    for name, p in zip(team, P):
        if mode == 'scatter': out_t.append(HOME[name]); continue
        if name == 'chaser': out_t.append(ev)
        elif name == 'ambusher': out_t.append((ev[0] + 4 * ehead[0], ev[1] + 4 * ehead[1]))
        elif name == 'pincer':
            two = (ev[0] + 2 * ehead[0], ev[1] + 2 * ehead[1]); ch = P[team.index('chaser')] if 'chaser' in team else p
            out_t.append((2 * two[0] - ch[0], 2 * two[1] - ch[1]))
        elif name == 'shy':
            out_t.append(ev if math.dist(p, ev) > 8 * 0.5 else HOME['shy'])     # the arcade's 8 tiles, scaled to this smaller maze
    return out_t
def toward(p, e):
    """a pursuer's next cell on a shortest path to e (the evader's model of the pursuers)"""
    return min(G[p], key=lambda u: DIST[u][e]) if p != e else p
def evader_move(ev, prev, P, vision, rng, depth=3, model='naive', ctx=None):
    """look ahead `depth` moves and keep the largest margin. model 'naive': the pursuers it can see close in along shortest
    paths. model 'rules': it knows the targeting rules, and simulates the pursuers' actual choices."""
    vis_idx = [i for i, p in enumerate(P) if DIST[ev][p] <= vision]
    opts = list(G[ev])
    if not vis_idx:
        fw = [u for u in opts if u != prev] or opts; return fw[int(rng.integers(len(fw)))]
    if model == 'rules':
        team, prevP, mode = ctx
        def advance(e, head, Q, prevQ):
            T = targets(team, Q, e, head, mode); Q2 = []; pQ2 = []
            for i, q in enumerate(Q):
                if i in vis_idx: n2 = choose(q, prevQ[i], T[i])
                else: n2 = q
                Q2.append(n2); pQ2.append(q)
            return Q2, pQ2
        def value(e, head, Q, prevQ, d):
            Qv = [Q[i] for i in vis_idx]; m = min(DIST[e][q] for q in Qv)
            if m == 0 or d == 0: return m
            best = -1
            for u in G[e]:
                Q2, pQ2 = advance(u, step_dir(e, u), Q, prevQ)
                if min(DIST[u][Q2[i]] for i in vis_idx) == 0 or any(Q2[i] == e and Q[i] == u for i in vis_idx): continue
                best = max(best, value(u, step_dir(e, u), Q2, pQ2, d - 1))
            return max(best, 0)
        def score(u):
            Q2, pQ2 = advance(u, step_dir(ev, u), list(P), list(prevP))
            if min(DIST[u][Q2[i]] for i in vis_idx) == 0: return (-1, 0, rng.random())
            return (value(u, step_dir(ev, u), Q2, pQ2, depth - 1), min(DIST[u][P[i]] for i in vis_idx), rng.random())
        return max(opts, key=score)
    seen = [P[i] for i in vis_idx]
    def value(e, Q, d):
        m = min(DIST[e][q] for q in Q)
        if m == 0 or d == 0: return m
        Q2 = [toward(q, e) for q in Q]
        if min(DIST[e][q] for q in Q2) == 0: return 0
        return max(value(u, Q2, d - 1) for u in G[e])
    def score(u):
        Q = [toward(q, u) for q in seen]
        return (value(u, Q, depth - 1), min(DIST[u][p] for p in seen), rng.random())
    return max(opts, key=score)
SCHED = [('scatter', 35), ('chase', 100), ('scatter', 35), ('chase', 100), ('scatter', 25), ('chase', 100), ('scatter', 25), ('chase', 10**9)]
def game(team, rng, scatter=True, vision=99, cap=1500, every=16, model='naive'):
    starts = [(6, 4), (6, 4), (5, 4), (7, 4)]
    P = starts[:len(team)]; prevP = [None] * len(team); far = [c for c in cells if min(DIST[c][p] for p in P) >= 8]
    ev = far[int(rng.integers(len(far)))]; prev_e = None; ehead = (0, -1); t = 0
    spread = []
    sched = SCHED if scatter else [('chase', 10**9)]; si = 0; left = sched[0][1]; mode = sched[0][0]
    while t < cap:
        nxt = evader_move(ev, prev_e, P, vision, rng, model=model, ctx=(team, prevP, mode)); ehead = step_dir(ev, nxt); prev_e, ev = ev, nxt
        if ev in P: return t, np.mean(spread) if spread else 0
        if t % every != every - 1:          # pursuers are slightly slower: they skip one move in every 16
            T = targets(team, P, ev, ehead, mode); newP = []
            for i, p in enumerate(P):
                n2 = choose(p, prevP[i], T[i]); prevP[i] = p; newP.append(n2)
            swapped = any(newP[i] == prev_e and P[i] == ev for i in range(len(P)))
            P = newP
            if ev in P or swapped: return t, np.mean(spread) if spread else 0
        if len(P) > 1: spread.append(np.mean([DIST[a][b] for a, b in itertools.combinations(P, 2)]))
        t += 1; left -= 1
        if left <= 0 and si + 1 < len(sched):
            si += 1; mode = sched[si][0]; left = sched[si][1]; prevP = [None] * len(P)      # a mode change lets pursuers reverse
    return cap, np.mean(spread)
rng = np.random.default_rng(1980)
teams = {'four chasers': (['chaser'] * 4, False), 'four chasers, with scatter phases': (['chaser'] * 4, True),
         'the arcade mix': (['chaser', 'ambusher', 'pincer', 'shy'], False), 'the arcade mix, with scatter phases': (['chaser', 'ambusher', 'pincer', 'shy'], True)}
gm = {}
for name, (team, sc) in teams.items():
    L = []; S = []
    for g in range(600):
        tt, sp = game(team, rng, scatter=sc); L.append(tt); S.append(sp)
    L = np.array(L); gm[name] = dict(median=float(np.median(L)), survive=float(np.mean(L >= 1500)), p25=float(np.percentile(L, 25)), spread=float(np.mean(S)), L=L.tolist())
    print(f"{name:38s} median survival {np.median(L):6.0f}  survived 1500 steps {np.mean(L>=1500):5.1%}  mean spacing between pursuers {np.mean(S):.1f}")
out['games'] = gm

# ---------- 4. what the evader knows: the rules, and how far it can see ----------
mix = ['chaser', 'ambusher', 'pincer', 'shy']; know = {}
for model in ('naive', 'rules'):
    for v in (2, 4, 99):
        L = np.array([game(mix, rng, scatter=True, vision=v, model=model)[0] for g in range(300)])
        know[f'{model}|{v}'] = dict(median=float(np.median(L)), mean=float(L.mean()), survive=float(np.mean(L >= 1500)))
        print(f'evader model {model:6s} vision {v:3d}: median survival {np.median(L):6.0f}, mean {L.mean():6.0f}, survived {np.mean(L>=1500):.1%}')
out['knowledge'] = know
json.dump(out, open('maze_results.json', 'w'))
