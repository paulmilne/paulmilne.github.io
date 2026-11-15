"""Perfect secrecy and Venona: a one-time pad used twice. Part 6 of the Intelligence series."""
import json, math, numpy as np
rng = np.random.default_rng(1943); out = {}
# ---- unicity distances (Shannon's random-cipher model): n_u = H(K)/D ----
D_german = math.log2(26) - 1.4      # redundancy per letter: 4.70 bits max minus about 1.4 bits of real information
out['unicity'] = dict(D=D_german, enigma=76.5 / D_german, substitution=math.log2(math.factorial(26)) / D_german,
                      caesar=math.log2(26) / D_german, H_sub=math.log2(math.factorial(26)))
print('unicity', out['unicity'])

# ---- the Soviet system, modelled: a codebook of 10,000 four-digit groups, used with Zipf frequencies ----
V = 10_000; ranks = rng.permutation(V); f = 1.0 / np.arange(1, V + 1) ** 1.0; f /= f.sum()
p = np.empty(V); p[ranks] = f                          # p[g] = probability of code group g
kappa = float((p ** 2).sum()); out['kappa'] = kappa
print(f'chance two code groups are equal: {kappa:.4f} (1 in {1/kappa:.0f}); for random groups 1 in {V}')
def add(a, b):     # digitwise addition without carrying (mod 10 in each digit)
    r = 0
    for k in (1, 10, 100, 1000): r = r + (((a // k) % 10 + (b // k) % 10) % 10) * k
    return r
def sub(a, b):
    r = 0
    for k in (1, 10, 100, 1000): r = r + (((a // k) % 10 - (b // k) % 10) % 10) * k
    return r
# messages: N messages of L groups; pad pages of L groups; a few pages issued twice
N, L, ndup = 1200, 50, 40
pages = rng.integers(0, V, (N - ndup, L))
use = np.r_[np.arange(N - ndup), rng.choice(N - ndup, ndup, replace=False)]; rng.shuffle(use)
plain = rng.choice(V, size=(N, L), p=p); cipher = add(plain, pages[use])
depth_pairs = {tuple(sorted(np.flatnonzero(use == u))) for u in np.unique(use) if (use == u).sum() == 2}
print('messages', N, 'pairs', N * (N - 1) // 2, 'pairs in depth', len(depth_pairs))
# test every pair: count equal ciphertext groups at the same position (a zero group in the difference)
eq = np.zeros((N, N), int)
for i in range(N): eq[i] = (cipher == cipher[i]).sum(1)
iu = np.triu_indices(N, 1); counts = eq[iu]; isdepth = np.array([(a, b) in depth_pairs for a, b in zip(*iu)])
up, down = 10 * math.log10(kappa / (1 / V)), 10 * math.log10((1 - kappa) / (1 - 1 / V))
score = counts * up + (L - counts) * down
out['depth_test'] = dict(N=N, L=L, pairs=int(len(counts)), depth=int(isdepth.sum()), up_db=up, down_db=down,
                         hist_depth=np.bincount(counts[isdepth], minlength=8).tolist(), hist_random=np.bincount(counts[~isdepth], minlength=8).tolist(),
                         prior_db=10 * math.log10(isdepth.sum() / (~isdepth).sum()))
for k in range(5): print(f'{k} equal groups: depth pairs {(counts[isdepth] == k).sum()}, other pairs {(counts[~isdepth] == k).sum()}, score {k*up + (L-k)*down:+.1f} db')
print('prior odds of depth for a random pair: %.1f db' % out['depth_test']['prior_db'])

# ---- reading a depth: for each position, which key group makes all k plaintexts most probable? ----
logp = np.log(p); allK = np.arange(V)
def read_depth(k, trials=60):
    right = []
    for _ in range(trials):
        K = rng.integers(V); P = rng.choice(V, size=k, p=p); C = add(P, K)
        cand = np.array([sub(c, allK) for c in C])          # (k, V): plaintexts implied by each key guess
        s = logp[cand].sum(0); right.append(int(np.argmax(s)) == K)
    return float(np.mean(right))
out['read_depth'] = {k: read_depth(k, trials=300) for k in (1, 2, 3, 4, 5, 6)}
print('fraction of groups recovered by the most probable key, by depth:', out['read_depth'])

# ---- two-time pad on letters (the interactive's alphabet: A-Z and space, mod 27) ----
m1 = 'MEET THE COURIER AT THE CAFE ON FRIDAY AND BRING THE FILM FROM THE STATION'
m2 = 'THE SOURCE SAYS THE VISITOR WILL TRAVEL TO VIENNA NEXT WEEK BY THE NIGHT TRAIN'
n = min(len(m1), len(m2)); out['letters'] = dict(m1=m1[:n], m2=m2[:n])
json.dump(out, open('venona_results.json', 'w'), indent=1)
