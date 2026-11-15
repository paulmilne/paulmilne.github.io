"""Enigma: the machine, Rejewski's characteristics, and a bombe. Part 5 of the Intelligence series."""
import json, math, time, itertools, numpy as np
from collections import Counter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
A26 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ROTORS = {'I': 'EKMFLGDQVZNTOWYHXUSPAIBRCJ', 'II': 'AJDKSIRUXBLHWTMCQGZNPYFVOE', 'III': 'BDFHJLCPRTXVZNYEIWGAKMUSQO'}
NOTCH = {'I': 'Q', 'II': 'E', 'III': 'V'}
REFL = {'A': 'EJMZALYXVBWFCRQUONTSPIKHGD', 'B': 'YRUHQSLDPXNGOKMIEBFZCWVJAT'}
W = {k: np.array([ord(c) - 65 for c in v]) for k, v in ROTORS.items()}
WI = {k: np.argsort(v) for k, v in W.items()}
R = {k: np.array([ord(c) - 65 for c in v]) for k, v in REFL.items()}

def scrambler(order, pos, refl='B'):
    """Permutation(s) of 26 letters for rotors `order` (left..right) at positions pos (..., 3) array of ints. No plugboard.
    Vectorised: pos shape (n,3) -> (n,26)."""
    pos = np.atleast_2d(pos); n = len(pos); x = np.tile(np.arange(26), (n, 1))
    for j in (2, 1, 0):
        p = pos[:, j:j+1]; x = (W[order[j]][(x + p) % 26] - p) % 26
    x = R[refl][x]
    for j in (0, 1, 2):
        p = pos[:, j:j+1]; x = (WI[order[j]][(x + p) % 26] - p) % 26
    return x

def step(order, pos):
    l, m, r = pos; turn_m = (A26[m] == NOTCH[order[1]]); turn_r = (A26[r] == NOTCH[order[2]])
    if turn_m: l = (l + 1) % 26; m = (m + 1) % 26
    elif turn_r: m = (m + 1) % 26
    return (l, m, (r + 1) % 26)

def plug_perm(pairs):
    s = np.arange(26)
    for a, b in pairs: s[a], s[b] = b, a
    return s

def encipher(text, order, pos, pairs=(), refl='B', full_stepping=True):
    S = plug_perm(pairs); out = []; pos = tuple(pos)
    for ch in text:
        pos = step(order, pos) if full_stepping else (pos[0], pos[1], (pos[2] + 1) % 26)
        E = scrambler(order, pos, refl)[0]; out.append(A26[S[E[S[ord(ch) - 65]]]])
    return ''.join(out), pos

def cycle_type(p):
    seen = np.zeros(26, bool); L = []
    for i in range(26):
        if not seen[i]:
            k = 0; j = i
            while not seen[j]: seen[j] = True; j = p[j]; k += 1
            L.append(k)
    return tuple(sorted(L, reverse=True))

if __name__ == '__main__':
    rng = np.random.default_rng(5); out = {}
    # sanity: encipher/decipher, no self-encipherment
    c, _ = encipher('WETTERVORHERSAGEBISKAYA', ('I', 'II', 'III'), (0, 0, 0), [(0, 1), (2, 3)])
    d, _ = encipher(c, ('I', 'II', 'III'), (0, 0, 0), [(0, 1), (2, 3)]); assert d == 'WETTERVORHERSAGEBISKAYA'
    print('AAA...:', encipher('A' * 26, ('I', 'II', 'III'), (0, 0, 0))[0])
    # known test vector: rotors I II III, reflector B, rings A, start AAA: AAAAA -> BDZGO
    assert encipher('AAAAA', ('I', 'II', 'III'), (0, 0, 0))[0] == 'BDZGO'
    # keyspace
    plugs10 = math.factorial(26) // (math.factorial(6) * math.factorial(10) * 2**10)
    plugs6 = math.factorial(26) // (math.factorial(14) * math.factorial(6) * 2**6)
    out['keyspace'] = dict(orders=60, positions=26**3, rings=26**2, plugs10=plugs10, plugs6=plugs6,
                           total_bits=math.log2(60 * 26**3 * 26**2 * plugs10))
    print('plugboard 10 pairs', plugs10, '6 pairs', plugs6, 'bits', out['keyspace']['total_bits'])

    # ---- Rejewski's catalogue: reflector A, rotors I-III in 6 orders, right rotor only steps ----
    t0 = time.time(); allpos = np.array(list(itertools.product(range(26), repeat=3)))
    cat = {}; chars = []
    for order in itertools.permutations(['I', 'II', 'III']):
        Ak = [scrambler(order, np.c_[allpos[:, :2], (allpos[:, 2] + k) % 26], 'A') for k in range(1, 7)]
        for i in range(len(allpos)):
            ch = tuple(cycle_type(Ak[j + 3][i][Ak[j][i]]) for j in range(3))
            cat.setdefault(ch, []).append((order, tuple(allpos[i]))); chars.append(ch)
    print(f'catalogue built in {time.time() - t0:.0f}s; settings {len(chars)}, distinct characteristics {len(cat)}')
    sizes = np.array([len(v) for v in cat.values()])
    per_setting = np.array([len(cat[c]) for c in chars])
    out['catalogue'] = dict(settings=len(chars), distinct=len(cat), unique_settings=int((per_setting == 1).sum()),
                            median_candidates=float(np.median(per_setting)), mean_candidates=float(per_setting.mean()),
                            p_le10=float((per_setting <= 10).mean()), max_class=int(sizes.max()))
    # distribution of single-product cycle types
    single = Counter(c[0] for c in chars); out['single_types'] = len(single)
    out['top_single'] = [[list(k), v] for k, v in single.most_common(8)]
    out['per_setting_hist'] = np.bincount(np.minimum(per_setting, 200)).tolist()
    # theorem check: every product has cycles in equal pairs
    assert all(all(Counter(t)[k] % 2 == 0 for k in t) for c in list(cat)[:5000] for t in c)
    print(out['catalogue'], 'single-product types', len(single))

    # ---- a day's traffic: how many messages until the three products are known ----
    def messages_needed(trials=4000):
        res = []
        for _ in range(trials):
            seen = [set(), set(), set()]; n = 0
            while min(len(s) for s in seen) < 25:
                k = rng.integers(0, 26, 3)    # random message key; doubled; first-letter of each position is A_j(k_j)
                for j in range(3): seen[j].add(int(k[j]))   # A_j is a bijection, so distinct k <-> distinct cipher letters
                n += 1
            res.append(n)
        return np.array(res)
    need = messages_needed(); out['messages_needed'] = dict(mean=float(need.mean()), p90=float(np.percentile(need, 90)), hist=np.bincount(need).tolist())
    print('messages for all three permutations (25 of 26 letters each): mean', need.mean(), 'p90', np.percentile(need, 90))

    # full worked example: recover a day key from 80 messages
    order = ('II', 'I', 'III'); day = (rng.integers(26), rng.integers(26), rng.integers(26)); pairs6 = [(0, 12), (5, 8), (13, 21), (15, 18), (19, 20), (22, 25)]
    S = plug_perm(pairs6); maps = [dict(), dict(), dict()]
    Ak = [scrambler(order, (day[0], day[1], (day[2] + k) % 26), 'A')[0] for k in range(1, 7)]
    for _ in range(120):
        k = rng.integers(0, 26, 3); ind = [S[Ak[j][S[k[j % 3]]]] for j in range(6)]
        for j in range(3): maps[j][ind[j]] = ind[j + 3]
    full = all(len(m) == 26 for m in maps)
    ch = tuple(cycle_type(np.array([maps[j][i] for i in range(26)])) for j in range(3)) if full else None
    cands = cat.get(ch, []) if full else []
    out['example'] = dict(order=order, pos=[int(v) for v in day], complete=full, characteristic=[list(c) for c in ch] if ch else None,
                          candidates=len(cands), found=any(c == (order, tuple(int(v) for v in day)) for c in cands))
    print('worked example:', out['example'])

    # ---- the bombe: menus from a crib ----
    crib = 'WETTERVORHERSAGEBISKAYA'
    def bombe_run(crib, cipher, order, refl='B', test=None, diagonal=True):
        L = len(crib); a = np.array([ord(c) - 65 for c in crib]); b = np.array([ord(c) - 65 for c in cipher])
        letters = sorted(set(a) | set(b)); deg = Counter(list(a) + list(b)); t = test if test is not None else max(letters, key=lambda x: deg[x])
        node = lambda p, q: p * 26 + q
        diag_r = [node(p, q) for p in range(26) for q in range(26) if p < q]; diag_c = [node(q, p) for p in range(26) for q in range(26) if p < q]
        stops = []; ncomp_true = None
        base = np.array(list(itertools.product(range(26), repeat=3)))
        for (l, m, r) in base:
            # scrambler at each crib position (right rotor only steps; position i uses r+i+1)
            Es = scrambler(order, np.c_[np.full(L, l), np.full(L, m), (r + 1 + np.arange(L)) % 26], refl)
            rows = (a[:, None] * 26 + np.arange(26)[None, :]).ravel(); cols = (b[:, None] * 26 + Es).ravel()
            dr, dc = (diag_r, diag_c) if diagonal else ([], [])
            G = coo_matrix((np.ones(len(rows) + len(dr)), (np.r_[rows, dr].astype(int), np.r_[cols, dc].astype(int))), shape=(676, 676))
            _, lab = connected_components(G, directed=False)
            tl = lab[t * 26: t * 26 + 26]; cnt = Counter(tl)
            single = [x for x in range(26) if cnt[tl[x]] == 1]
            if single: stops.append(((l, m, r), single))
        return t, stops
    def loops(crib, cipher):
        V = set(crib) | set(cipher); E = set(tuple(sorted(e)) + (i,) for i, e in enumerate(zip(crib, cipher)))
        # components of the menu graph
        par = {v: v for v in V}
        def f(v):
            while par[v] != v: v = par[v]
            return v
        for x, y in zip(crib, cipher): par[f(x)] = f(y)
        comps = len({f(v) for v in V}); return len(crib) - len(V) + comps, len(V)
    order = ('I', 'II', 'III'); pairs10 = [(0, 9), (2, 18), (4, 11), (6, 22), (7, 15), (10, 24), (12, 19), (13, 20), (16, 23), (17, 25)]
    # a typical key: the full 23-letter menu has 3 loops (the commonest numbers are 3 and 4)
    for key in map(tuple, rng.integers(0, 26, (500, 3))):
        cipher_full, _ = encipher(crib, order, key, pairs10, full_stepping=False)
        if loops(crib, cipher_full)[0] == 3: break
    fd = Counter(crib + cipher_full); test = ord(max(fd, key=fd.get)) - 65
    print('crib', crib, '\ncipher', cipher_full)
    res = []
    for L in range(8, 24):
        c, ci = crib[:L], cipher_full[:L]; lp, nv = loops(c, ci)
        for dg in (True, False):
            t, stops = bombe_run(c, ci, order, test=test, diagonal=dg)
            true = any(s[0] == key for s in stops); res.append(dict(L=L, loops=lp, letters=nv, diagonal=dg, stops=len(stops), true_found=true))
            print(f'L={L} loops={lp} diag={dg} stops={len(stops)} true found {true}')
    out['bombe'] = dict(crib=crib, cipher=cipher_full, key=[int(k) for k in key], test=chr(65 + test), runs=res)
    # crib placement: where can the crib sit in a longer message without any letter enciphering to itself?
    msg_plain = 'XXKOMMANDANTXXWETTERVORHERSAGEBISKAYAXXNORDWESTWINDSTAERKEFUENF'
    msg_cipher, _ = encipher(msg_plain, order, (3, 11, 0), pairs10)
    ok = [o for o in range(len(msg_cipher) - len(crib) + 1) if all(msg_cipher[o + i] != crib[i] for i in range(len(crib)))]
    out['placement'] = dict(cipher=msg_cipher, crib=crib, ok=ok, true=msg_plain.index(crib), n=len(msg_cipher) - len(crib) + 1)
    print('crib placements allowed', ok, 'true', msg_plain.index(crib), 'P(survive) random =', (25 / 26) ** len(crib))
    json.dump(out, open('enigma_results.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else int(o))
