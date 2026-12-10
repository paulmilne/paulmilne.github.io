"""Part 8: pursuit and evasion. Experiments for the post.
1. Pure pursuit against interception (a target running in a straight line).
2. Lion and man in a disc: the radius-matching lion, the pure-pursuit lion, the man on the boundary, Besicovitch's man.
3. The homicidal chauffeur: Isaacs's capture condition, and a simulation with simple strategies.
4. Cops and robbers on graphs: exact cop numbers and capture times by retrograde analysis.
5. Containment: the area a fugitive could be in grows like t^2; the cordon needed to enclose it grows like t."""
import json, math, itertools, heapq, numpy as np
rng = np.random.default_rng(1941)
out = {}

# ---------- 1. pure pursuit vs interception ----------
def pure_pursuit(k, a=1.0, ve=1.0, dt=1e-4):
    P = np.array([a, 0.0]); t = 0.0; path = [P.copy()]
    while True:
        E = np.array([0.0, ve * t]); d = E - P; dist = np.linalg.norm(d)
        if dist < k * ve * dt: return t, np.array(path)
        P = P + k * ve * dt * d / dist; t += dt
        if len(path) < 20000 and int(t / dt) % 50 == 0: path.append(P.copy())
ks = [1.2, 1.5, 2.0, 3.0]; pp = {}
for k in ks:
    T, path = pure_pursuit(k)
    pp[str(k)] = dict(T=T, T_formula=k / (k * k - 1), T_intercept=1 / math.sqrt(k * k - 1), path=path[::4].round(4).tolist())
    print(f'k={k}: pure pursuit {T:.4f} (formula {k/(k*k-1):.4f}), interception {1/math.sqrt(k*k-1):.4f}, ratio {T*math.sqrt(k*k-1):.3f}')
out['pursuit'] = pp

# ---------- 2. lion and man in the unit disc, equal speeds ----------
def lion_man(lion, man, T=4.0, dt=2e-5, M0=(0.3, 0.0), c=0.7, eps=1e-4):
    """lion starts at the centre. 'radius': the lion keeps exactly on the man's radius and spends its spare speed moving out
    along it. 'pursuit': the lion runs straight at the man. Man 'boundary': runs to the edge and round it. Man 'besicovitch':
    in leg i he runs straight for time c/i, perpendicular to the lion-man line at the start of the leg, on the inward side."""
    L = np.zeros(2); M = np.array(M0, float); t = 0.0; i = 1; leg_left = c; u = None; dmin = 9; traj = []; d_t = []; step = 0
    rho = 0.0
    while t < T:
        d = M - L; dist = np.linalg.norm(d); dmin = min(dmin, dist)
        if dist < eps: return dict(captured=True, t=t, dmin=dmin, traj=traj, d=d_t, legs=i)
        phi0 = math.atan2(M[1], M[0])
        if man == 'boundary':
            r = np.linalg.norm(M); v = np.array([-M[1], M[0]]) / r if r > 1 - 1e-9 else M / r
            M = M + v * dt; M = M / max(1.0, np.linalg.norm(M))
        else:
            if u is None:
                u = np.array([-d[1], d[0]]) / dist
                if u @ M > 0: u = -u
            M = M + u * dt; leg_left -= dt
            if leg_left <= 0: i += 1; leg_left = c / i; u = None
        if lion == 'radius':
            dphi = (math.atan2(M[1], M[0]) - phi0 + math.pi) % (2 * math.pi) - math.pi
            tang = rho * abs(dphi); rad = math.sqrt(max(0.0, dt * dt - tang * tang))
            rho = min(np.linalg.norm(M), rho + rad); L = rho * M / np.linalg.norm(M)
        else:
            L = L + d / dist * min(dt, dist)
        t += dt; step += 1
        if step % 250 == 0: traj.append([*L.round(4), *M.round(4)]); d_t.append([round(t, 3), round(dist, 5)])
    return dict(captured=False, t=t, dmin=dmin, traj=traj, d=d_t, legs=i)
lm = {}
for lion, man in (('radius', 'boundary'), ('pursuit', 'boundary'), ('radius', 'besicovitch'), ('pursuit', 'besicovitch')):
    r = lion_man(lion, man); lm[f'{lion}|{man}'] = r
    print(f"lion {lion:8s} man {man:12s} captured {r['captured']} at t={r['t']:.3f}, closest {r['dmin']:.5f}, legs {r['legs']}")
out['lionman'] = {k: dict(captured=v['captured'], t=v['t'], dmin=v['dmin'], legs=v['legs'], traj=v['traj'], d=v['d']) for k, v in lm.items()}
print('Besicovitch budget: r0^2 + c^2 pi^2/6 =', 0.3**2 + 0.7**2 * math.pi**2 / 6, '; radius lion vs edge runner, exact capture time', 0.7 + math.pi / 2 - math.asin(0.7))
# distance at the start of each Besicovitch leg against the radius lion (the margin the proof guarantees is positive)
def leg_starts(dt=2e-5, c=0.7):
    L = np.zeros(2); M = np.array([0.3, 0.0]); rho = 0.0; t = 0; i = 1; left = c; u = None; rows = []
    while i <= 6:
        d = M - L; dist = np.linalg.norm(d)
        if u is None:
            u = np.array([-d[1], d[0]]) / dist
            if u @ M > 0: u = -u
            rows.append([i, round(t, 4), float(dist)])
        phi0 = math.atan2(M[1], M[0]); M = M + u * dt; left -= dt
        if left <= 0: i += 1; left = c / i; u = None
        dphi = (math.atan2(M[1], M[0]) - phi0 + math.pi) % (2 * math.pi) - math.pi
        rad = math.sqrt(max(0, dt * dt - (rho * dphi) ** 2)); rho = min(np.linalg.norm(M), rho + rad); L = rho * M / np.linalg.norm(M); t += dt
    return rows
out['besicovitch_legs'] = leg_starts(); print('Besicovitch leg starts (leg, t, distance):', out['besicovitch_legs'])

# ---------- 3. homicidal chauffeur ----------
def isaacs(g): return math.sqrt(1 - g * g) + g * math.asin(g) - 1      # capture iff l/R exceeds this
gs = np.linspace(0.02, 0.98, 49); out['chauffeur_barrier'] = dict(g=gs.tolist(), lR=[isaacs(g) for g in gs])
def chauffeur(gamma, lR, T=60.0, dt=2e-3, R=1.0):
    """car speed 1, turn radius R; pedestrian speed gamma; capture radius lR*R. Car: pure pursuit with turn limit.
    Pedestrian: run straight away; when the car is within 2R, step towards the inside of the car's turning circle."""
    l = lR * R; C = np.array([0.0, 0.0]); th = 0.0; P = np.array([3.0 * R, 0.5 * R]); t = 0.0
    while t < T:
        d = P - C; dist = np.linalg.norm(d)
        if dist <= l: return True, t
        h = np.array([math.cos(th), math.sin(th)])
        cross = h[0] * d[1] - h[1] * d[0]; turn = np.sign(cross) if abs(cross) > 1e-9 or h @ d < 0 else 0.0
        th += turn * dt / R; C = C + np.array([math.cos(th), math.sin(th)]) * dt
        if dist < 2 * R and h @ d > 0:
            side = np.array([-h[1], h[0]]) * (1 if cross >= 0 else -1)      # the side the car is turning towards
            centre = C + side * R; v = centre - P; v /= np.linalg.norm(v)
        else:
            v = d / dist
        P = P + gamma * v * dt; t += dt
    return False, t
grid_g = np.round(np.linspace(0.1, 0.9, 17), 3); grid_l = np.round(np.linspace(0.02, 0.6, 30), 3); cap = []
for g in grid_g:
    cap.append([int(chauffeur(g, lr)[0]) for lr in grid_l])
out['chauffeur_sim'] = dict(g=grid_g.tolist(), lR=grid_l.tolist(), captured=cap)
agree = np.mean([[ (lr > isaacs(g)) == bool(c) for lr, c in zip(grid_l, row)] for g, row in zip(grid_g, cap)])
print('chauffeur: simulation with simple strategies agrees with Isaacs in', f'{agree:.0%}', 'of grid points')

# ---------- 4. cops and robbers ----------
def cop_win(adj, k):
    """exact game value by value iteration. Cops place first, then the robber; then cops move (each may stay or step to a
    neighbour), then the robber. Value = number of cop moves until a cop lands on the robber (inf if never)."""
    n = len(adj); N = [tuple(sorted(set(adj[v]) | {v})) for v in range(n)]
    confs = list(itertools.combinations_with_replacement(range(n), k)); idx = {c: i for i, c in enumerate(confs)}
    moves = [sorted({idx[tuple(sorted(m))] for m in itertools.product(*(N[c] for c in C))}) for C in confs]
    occ = np.zeros((len(confs), n), bool)
    for ci, C in enumerate(confs): occ[ci, list(C)] = True
    INF = 10**6; Wc = np.full((len(confs), n), INF); Wr = np.full((len(confs), n), INF)
    while True:
        # robber to move: he picks the free neighbour (or stays) with the largest Wc; if none is free he is caught (0)
        Wr_new = np.zeros_like(Wr)
        for r in range(n):
            cand = np.stack([np.where(occ[:, s], -1, Wc[:, s]) for s in N[r]])
            Wr_new[:, r] = np.maximum(cand.max(0), 0)
        Wc_new = Wc.copy()
        for ci in range(len(confs)):
            mv = moves[ci]; val = np.where(occ[mv], 1, 1 + Wr_new[mv]).min(0); Wc_new[ci] = np.minimum(val, INF)
        if np.array_equal(Wc_new, Wc) and np.array_equal(Wr_new, Wr): break
        Wc, Wr = Wc_new, Wr_new
    start_val = np.where(occ, -1, Wc).max(1); best = int(start_val.argmin()); v = int(start_val[best])
    return v < INF, confs[best], (v if v < INF else None)

def cycle(n): return [[(i - 1) % n, (i + 1) % n] for i in range(n)]
def path(n): return [[j for j in (i - 1, i + 1) if 0 <= j < n] for i in range(n)]
def grid(a, b): return [[(y * b + x2) for x2, y2 in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if 0 <= x2 < b and 0 <= y2 < a for y in [y2]] for y in range(a) for x in range(b)]
def petersen():
    E = [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    adj = [[] for _ in range(10)]
    for a, b in E: adj[a].append(b); adj[b].append(a)
    return adj
def dodecahedron():
    E = [(0,1),(1,2),(2,3),(3,4),(4,0),(0,5),(1,6),(2,7),(3,8),(4,9),(5,10),(10,6),(6,11),(11,7),(7,12),(12,8),(8,13),(13,9),(9,14),(14,5),
         (10,15),(11,16),(12,17),(13,18),(14,19),(15,16),(16,17),(17,18),(18,19),(19,15)]
    adj = [[] for _ in range(20)]
    for a, b in E: adj[a].append(b); adj[b].append(a)
    return adj
def tree(depth):
    adj = [[]]; frontier = [0]
    for _ in range(depth):
        nf = []
        for v in frontier:
            for _ in range(2): adj.append([v]); adj[v].append(len(adj) - 1); nf.append(len(adj) - 1)
        frontier = nf
    return adj
G = {'path of 12': path(12), 'binary tree, 15 junctions': tree(3), 'ring road of 12': cycle(12), '5 × 5 street grid': grid(5, 5),
     'Petersen graph': petersen(), 'dodecahedron': dodecahedron()}
cr = {}
for name, adj in G.items():
    assert all(a in adj[b] for a in range(len(adj)) for b in adj[a]), name
    for k in (1, 2, 3):
        win, start, T = cop_win(adj, k)
        if win: cr[name] = dict(n=len(adj), e=sum(map(len, adj)) // 2, cops=k, rounds=T); break
    print(f"{name:28s} n={len(adj):3d} cop number {cr[name]['cops']}, captured within {cr[name]['rounds']} cop moves")
out['cops'] = cr

# ---------- 5. containment on a road network ----------
def road_network(n=41, drop=0.15):
    w = {}
    for y in range(n):
        for x in range(n):
            v = y * n + x
            for dx, dy in ((1, 0), (0, 1)):
                x2, y2 = x + dx, y + dy
                if x2 < n and y2 < n and rng.random() > drop: u = y2 * n + x2; c = float(rng.uniform(1, 3)); w[(v, u)] = c; w[(u, v)] = c
    adj = [[] for _ in range(n * n)]
    for (a, b), c in w.items(): adj[a].append((b, c))
    return adj
def dijkstra(adj, s):
    D = [math.inf] * len(adj); D[s] = 0; pq = [(0, s)]
    while pq:
        d, v = heapq.heappop(pq)
        if d > D[v]: continue
        for u, c in adj[v]:
            if d + c < D[u]: D[u] = d + c; heapq.heappush(pq, (d + c, u))
    return D
def min_vertex_cut(adj, S, T):
    """minimum number of vertices (outside S, not in T... any vertex outside S) whose removal separates S from T. Node-split max flow."""
    n = len(adj); INF = 10**9; cap = {}; g = [[] for _ in range(2 * n + 2)]; src, snk = 2 * n, 2 * n + 1
    def add(a, b, c):
        if (a, b) not in cap: g[a].append(b); g[b].append(a); cap[(b, a)] = cap.get((b, a), 0)
        cap[(a, b)] = cap.get((a, b), 0) + c
    for v in range(n): add(2 * v, 2 * v + 1, INF if v in S else 1)
    for v in range(n):
        for u, _ in adj[v]: add(2 * v + 1, 2 * u, INF)
    for v in S: add(src, 2 * v, INF)
    for v in T: add(2 * v + 1, snk, INF)
    flow = 0
    while True:
        par = {src: None}; q = [src]
        for a in q:
            for b in g[a]:
                if b not in par and cap[(a, b)] > 0: par[b] = a; q.append(b)
            if snk in par: break
        if snk not in par:
            cut = [v for v in range(n) if 2 * v in par and 2 * v + 1 not in par]
            return flow, cut
        f = INF; b = snk
        while par[b] is not None: f = min(f, cap[(par[b], b)]); b = par[b]
        b = snk
        while par[b] is not None: cap[(par[b], b)] -= f; cap[(b, par[b])] += f; b = par[b]
        flow += f
n = 41; adj = road_network(n); centre = (n // 2) * n + n // 2; D = dijkstra(adj, centre)
edge = [v for v in range(n * n) if v % n in (0, n - 1) or v // n in (0, n - 1)]
cont = []
for t in (2, 4, 6, 8, 10, 12, 14, 16, 18, 20):
    S = {v for v in range(n * n) if D[v] <= t}
    if S & set(edge): break
    f, cut = min_vertex_cut(adj, S, edge); cont.append(dict(t=t, area=len(S), cordon=f))
    if t == 12: out['containment_map'] = dict(n=n, S=sorted(S), cut=cut, edges=[[a, b] for a in range(n * n) for b, _ in adj[a] if a < b])
    print(f"t={t:2d}: junctions the fugitive could have reached {len(S):4d}, roadblocks needed {cont[-1]['cordon']:3d}")
out['containment'] = cont
json.dump(out, open('pursuit_results.json', 'w'))
