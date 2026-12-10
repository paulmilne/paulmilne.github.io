"""New experiments for the Escape and Evasion series (on foot, at sea, by car, by air). Results go to escape_results.json.
The earlier experiments in search.py and pursuit.py are reused for the figures."""
import json, math, heapq, numpy as np
rng = np.random.default_rng(1944)
out = {}

# ======================= ON FOOT: rolling up an escape line =======================
def rollup(adj, b, trials=4000):
    n = len(adj); sizes = []
    for _ in range(trials):
        s = int(rng.integers(n)); seen = {s}; q = [s]
        for v in q:
            for u in adj[v]:
                if u not in seen and rng.random() < b: seen.add(u); q.append(u)
        sizes.append(len(seen))
    return float(np.mean(sizes))
def diameter(adj):
    n = len(adj); best = 0
    for s in range(n):
        D = [-1] * n; D[s] = 0; q = [s]
        for v in q:
            for u in adj[v]:
                if D[u] < 0: D[u] = D[v] + 1; q.append(u)
        best = max(best, max(D))
    return best
n = 30
complete = [[j for j in range(n) if j != i] for i in range(n)]
sectors = [[j for j in range(n) if j != i and j // 6 == i // 6] for i in range(n)]
for k in range(4): a, c = 6 * k + 5, 6 * k + 6; sectors[a].append(c); sectors[c].append(a)       # one courier link between sectors
chain = [[j for j in (i - 1, i + 1) if 0 <= j < n] for i in range(n)]
bs = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
out['rollup'] = {name: dict(b=bs, arrests=[rollup(adj, b) for b in bs], diameter=diameter(adj)) for name, adj in
                 (('everyone knows everyone', complete), ('five sectors of six, one courier between sectors', sectors), ('a chain of cut-outs', chain))}
for k, v in out['rollup'].items(): print('rollup', k, 'diameter', v['diameter'], [round(x, 1) for x in v['arrests']])

# ======================= AT SEA =======================
# 1. Pye (ONI, 1918): danger zone of a ship against a submerged submarine. Submarine submerges when the ship is 5 miles off,
#    can then make 8 knots for 2 hours, and must get within 1,000 yards (0.5 mile) to attack. Which ship tracks are in danger?
def danger_width(v, u=8.0, D=5.0, a=0.5, T=2.0):
    """width (miles) of the band of ship tracks, measured across the ship's course, from which a submarine at range D can attack"""
    ys = np.linspace(-D, D, 401); ok = []
    for y0 in ys:
        x0 = math.sqrt(max(D * D - y0 * y0, 0))           # submarine ahead of the ship at lateral offset y0 (ship moves along +x)
        good = False
        for th in np.linspace(0, 2 * math.pi, 181):          # submarine heading
            # relative position r(t) = (x0 + u cos th t - v t, y0 + u sin th t), ship at origin
            rx, ry = x0, y0; dx, dy = u * math.cos(th) - v, u * math.sin(th)
            dd = dx * dx + dy * dy; t = 0.0 if dd == 0 else min(max(-(rx * dx + ry * dy) / dd, 0), T)
            if math.hypot(rx + dx * t, ry + dy * t) <= a: good = True; break
        ok.append(good)
    ok = np.array(ok); return float(ok.mean() * 2 * D)
vs = [4, 6, 7, 8, 9, 10, 12, 14, 16, 20]
out['danger'] = dict(v=vs, width=[danger_width(v) for v in vs])
print('danger width', [round(w, 2) for w in out['danger']['width']])

# 2. zigzag against torpedo aim. Ship 12 knots, turns of +-alpha about the base course at irregular intervals of 10-20 min (Pye).
#    The submarine estimates course and speed from the last 2 minutes and fires a 35-knot torpedo at the predicted position.
#    A hit needs the ship to be within half a ship length (65 yards) of the aim point when the torpedo arrives.
KN = 2025.4 / 3600          # yards per second per knot
def zig_hit(alpha_deg, rng_yd, trials=6000, v=12.0, vt=35.0, obs=120.0, half_len=65.0):
    hits = 0; a = math.radians(alpha_deg)
    for _ in range(trials):
        # a long zigzag: random legs, heading alternates between +a and -a with random sign changes
        legs = []; t = 0.0
        while t < 3600 * 2:
            L = rng.uniform(600, 1200); legs.append((t, t + L, a * (1 if rng.random() < 0.5 else -1))); t += L
        def pos(tt):
            x = y = 0.0
            for (s, e, h) in legs:
                if tt <= s: break
                dt = min(tt, e) - s; x += v * KN * dt * math.cos(h); y += v * KN * dt * math.sin(h)
            return np.array([x, y])
        tf = rng.uniform(1800, 5400); p_now = pos(tf); vel = (p_now - pos(tf - obs)) / obs
        run = rng_yd / (vt * KN)
        aim = p_now + vel * run; actual = pos(tf + run)
        hits += np.linalg.norm(actual - aim) <= half_len
    return hits / trials
alphas = [0, 10, 20, 30, 40, 60]
out['zigzag'] = {str(r): [zig_hit(al, r) for al in alphas] for r in (400, 1000, 2000)}; out['zigzag']['alpha'] = alphas
out['zigzag']['advance'] = [math.cos(math.radians(al)) for al in alphas]
print('zigzag', out['zigzag'])

# 3. convoy size (Blackett): the same absolute number of sinkings per attack whatever the size; escorts at constant density round the perimeter
Ns = np.array([10, 20, 30, 40, 60, 80, 100, 140])
out['convoy'] = dict(N=Ns.tolist(), loss_pct=(100 * 2.0 / Ns).tolist(), escorts_perimeter=(np.round(9 * np.sqrt(Ns / 60.0), 1)).tolist(),
                     escorts_rule=(3 + Ns / 10).tolist(),
                     p_sighted=[float(min(1, (2 * 10 + 0.6 * math.sqrt(N)) / 40)) for N in Ns])
print('convoy', out['convoy'])

# 4. evasive routing round patrol lines (the use of Ultra): ocean grid, patrol lines as bands of detection probability
W, H = 80, 40; X, Y = np.meshgrid(np.arange(W), np.arange(H))
def band(cx, cy, ang, length, width):
    ux, uy = math.cos(ang), math.sin(ang); dx, dy = X - cx, Y - cy; along = dx * ux + dy * uy; across = -dx * uy + dy * ux
    return np.exp(-across ** 2 / (2 * width ** 2)) * (np.abs(along) <= length / 2)
# three patrol lines across the whole ocean; the boats are spaced unevenly, so each line has a thinner stretch
def line(cx, ang, strength, gap_y):
    b = band(cx, H / 2, ang, 200, 1.6); thin = 1 - 0.75 * np.exp(-(Y - gap_y) ** 2 / (2 * 3.0 ** 2)); return strength * b * thin
pdet = np.clip(line(26, math.radians(87), 0.2, 8) + line(46, math.radians(93), 0.2, 30) + line(62, math.radians(88), 0.2, 12), 0, 0.95)
haz = -np.log(1 - pdet)
def route(lmb):
    start, goal = (20, 0), (20, W - 1); D = {start: 0.0}; prev = {}; pq = [(0.0, start)]
    while pq:
        d, (r, c) = heapq.heappop(pq)
        if (r, c) == goal: break
        if d > D[(r, c)]: continue
        for dr, dc in ((0, 1), (1, 1), (-1, 1), (1, 0), (-1, 0)):
            r2, c2 = r + dr, c + dc
            if 0 <= r2 < H and 0 <= c2 < W:
                step = math.hypot(dr, dc); nd = d + lmb * haz[r2, c2] + 0.01 * step
                if nd < D.get((r2, c2), 1e18): D[(r2, c2)] = nd; prev[(r2, c2)] = (r, c); heapq.heappush(pq, (nd, (r2, c2)))
    path = [goal]
    while path[-1] != start: path.append(prev[path[-1]])
    path = path[::-1]; length = sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(path, path[1:]))
    pdetect = 1 - math.exp(-sum(haz[r, c] for r, c in path)); return path, length, pdetect
straight = [(20, c) for c in range(W)]; ps = 1 - math.exp(-sum(haz[r, c] for r, c in straight))
pe, le, pde = route(1.0)
trade = []
for lmb in (0.0, 0.05, 0.1, 0.2, 0.5, 1.0, 3.0):
    _, l2, p2 = route(lmb); trade.append([lmb, l2 / (W - 1) - 1, p2])
out['routing'] = dict(p=pdet.round(4).tolist(), straight=dict(length=W - 1, pdetect=ps), evasive=dict(path=pe, length=le, pdetect=pde), trade=trade)
print('routing trade-off (lambda, extra distance, detection):', [[a, round(b, 3), round(c, 3)] for a, b, c in trade])
print(f'routing: straight detection {ps:.3f}, evasive route detection {pde:.3f}, extra distance {100*(le/(W-1)-1):.1f}%')

# ======================= BY CAR: the route-and-roadblock game =======================
P = json.load(open('pursuit_results.json'))
import importlib.util, sys
def network():
    # rebuild the 41 x 41 network used in pursuit.py (same seed and generator order)
    spec = importlib.util.spec_from_file_location('pursuit_mod', 'pursuit.py')
    return None
# reconstruct the network from the saved edges of the containment map and recompute travel times-free reachability from it
cm = P['containment_map']; nn = cm['n']; adjc = [[] for _ in range(nn * nn)]
for a, b in cm['edges']: adjc[a].append(b); adjc[b].append(a)
S = set(cm['S']); edge = [v for v in range(nn * nn) if v % nn in (0, nn - 1) or v // nn in (0, nn - 1)]; edge_set = set(edge)
def fictitious(rounds=3000):
    """police place one roadblock (outside S); evader picks a route from S to the edge. Fictitious play."""
    cnt_block = np.zeros(nn * nn); cnt_use = np.zeros(nn * nn); vals = []
    cnt_block[cm['cut'][0]] = 1
    for k in range(1, rounds + 1):
        pb = cnt_block / cnt_block.sum()
        # evader best response: route minimising the probability of meeting the roadblock (node weights pb), from any node of S
        D = {v: 0.0 for v in S}; pq = [(0.0, v) for v in S]; heapq.heapify(pq); prev = {}; end = None
        while pq:
            d, v = heapq.heappop(pq)
            if d > D[v]: continue
            if v in edge_set: end = v; break
            for u in adjc[v]:
                if u in S: continue
                nd = d + pb[u] + 1e-9
                if nd < D.get(u, 1e18): D[u] = nd; prev[u] = v; heapq.heappush(pq, (nd, u))
        path = [end]
        while path[-1] in prev: path.append(prev[path[-1]])
        for v in path:
            if v not in S: cnt_use[v] += 1
        # police best response: block the node most used so far
        cnt_block[int(np.argmax(cnt_use))] += 1
        if k % 500 == 0: vals.append([k, float(cnt_use.max() / k), float(D[end])])
    return vals
fp = fictitious(20000); out['interdiction'] = dict(cut=len(cm['cut']), trace=fp, value_bounds=fp[-1])
print('interdiction: cordon size', len(cm['cut']), '1/c =', round(1 / len(cm['cut']), 4), 'fictitious play: upper', round(fp[-1][1], 4), 'lower', round(fp[-1][2], 4))

# ======================= BY AIR =======================
# 1. what an empty search of a region tells you: posterior mass left inside it
Pin = np.linspace(0, 1, 101)
out['empty_search'] = {str(q): (Pin * (1 - q) / (1 - Pin * q)).tolist() for q in (0.5, 0.8, 0.95)}; out['empty_search']['Pin'] = Pin.tolist()
# 2. a night fighter chasing a weaving bomber (toy, 2-D, units arbitrary). The fighter is 30% faster, can turn at most 6 degrees per
#    second, and aims ahead of the bomber by the bullets' time of flight. A firing solution needs the aim error below 1.5 degrees
#    within 600 m range. Bomber speed 80 m/s; it weaves with amplitude A (degrees of heading) and period 12 s.
def fighter(Adeg, period=12.0, T=90.0, dt=0.02):
    vb, vf, wmax, vbul = 80.0, 104.0, math.radians(6.0), 800.0
    B = np.array([0.0, 0.0]); hb0 = 0.0; F = np.array([-500.0, -150.0]); hf = 0.0; t = 0.0; ok = 0; steps = 0
    while t < T:
        hb = hb0 + math.radians(Adeg) * math.sin(2 * math.pi * t / period)
        vB = vb * np.array([math.cos(hb), math.sin(hb)]); B = B + vB * dt
        r = B - F; dist = np.linalg.norm(r); tof = dist / vbul; aim = B + vB * tof - F
        want = math.atan2(aim[1], aim[0]); err = (want - hf + math.pi) % (2 * math.pi) - math.pi
        hf += max(-wmax * dt, min(wmax * dt, err)); F = F + vf * np.array([math.cos(hf), math.sin(hf)]) * dt
        if dist > 150: F = F
        else: F = F - vf * np.array([math.cos(hf), math.sin(hf)]) * dt * 0.3     # fighter throttles back rather than overshoot
        steps += 1; ok += (abs(err) < math.radians(1.5) and dist < 600); t += dt
    return ok / steps
As = [0, 5, 10, 20, 30, 45]
out['fighter'] = dict(A=As, frac=[fighter(a) for a in As])
print('fighter firing-solution fraction', [round(x, 3) for x in out['fighter']['frac']])
json.dump(out, open('escape_results.json', 'w'))
