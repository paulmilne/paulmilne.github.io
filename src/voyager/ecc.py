"""Bit error rate against Eb/N0 for the codes Voyager used, on an additive white Gaussian noise channel with BPSK.
Hamming(7,4) and Golay(24,12) hard-decision; the k=7 r=1/2 convolutional code (171,133 octal) with soft-decision
Viterbi decoding; and the concatenated Reed-Solomon(255,223) + convolutional system, with ideal interleaving."""
import numpy as np, json, itertools
from math import comb
from scipy.special import erfc
rng = np.random.default_rng(0)
Q = lambda x: 0.5 * erfc(x / np.sqrt(2))
EB = np.arange(0, 11.01, 0.5)
out = {'EbN0': EB.tolist(), 'uncoded': [float(Q(np.sqrt(2 * 10 ** (e / 10)))) for e in EB]}
# Hamming(7,4)
Gh = np.array([[1,0,0,0,1,1,0],[0,1,0,0,1,0,1],[0,0,1,0,0,1,1],[0,0,0,1,1,1,1]]); Hh = np.array([[1,1,0,1,1,0,0],[1,0,1,1,0,1,0],[0,1,1,1,0,0,1]])
synd_h = {tuple(Hh[:, i]): i for i in range(7)}
def sim_block(G, H, decode, k, n, ebn0, nbits=400000):
    nb = nbits // k; m = rng.integers(0, 2, (nb, k)); c = m @ G % 2; R = k / n
    s = 1 - 2 * c + rng.normal(0, np.sqrt(1 / (2 * R * 10 ** (ebn0 / 10))), c.shape); r = (s < 0).astype(int)
    return np.mean(decode(r)[:, :k] != m)
def dec_h(r):
    S = r @ Hh.T % 2; r = r.copy()
    for i, s in enumerate(S):
        if s.any(): r[i, synd_h[tuple(s)]] ^= 1
    return r
# Golay(24,12): extended binary Golay, systematic generator [I | B]
B = np.array([[1,1,0,1,1,1,0,0,0,1,0,1],[1,0,1,1,1,0,0,0,1,0,1,1],[0,1,1,1,0,0,0,1,0,1,1,1],[1,1,1,0,0,0,1,0,1,1,0,1],[1,1,0,0,0,1,0,1,1,0,1,1],[1,0,0,0,1,0,1,1,0,1,1,1],
              [0,0,0,1,0,1,1,0,1,1,1,1],[0,0,1,0,1,1,0,1,1,1,0,1],[0,1,0,1,1,0,1,1,1,0,0,1],[1,0,1,1,0,1,1,1,0,0,0,1],[0,1,1,0,1,1,1,0,0,0,1,1],[1,1,1,1,1,1,1,1,1,1,1,0]])
Gg = np.hstack([np.eye(12, dtype=int), B]); Hg = np.hstack([B.T, np.eye(12, dtype=int)])
assert (Gg @ Hg.T % 2 == 0).all()
table = {}
for w in range(0, 4):
    for pos in itertools.combinations(range(24), w):
        e = np.zeros(24, int); e[list(pos)] = 1; s = tuple(Hg @ e % 2)
        if s not in table: table[s] = e
print('golay coset leaders of weight <= 3:', len(table), '(should be 2325)')
def dec_g(r):
    S = r @ Hg.T % 2; out = r.copy()
    for i, s in enumerate(S):
        e = table.get(tuple(s))
        if e is not None: out[i] ^= e
    return out
out['hamming'] = [float(sim_block(Gh, Hh, dec_h, 4, 7, e)) for e in EB]
out['golay'] = [float(sim_block(Gg, Hg, dec_g, 12, 24, e, 240000)) for e in EB]
# convolutional k=7 r=1/2, generators 171, 133 (octal), soft Viterbi
g = [0o171, 0o133]; K = 7; NS = 64
def parity(x): return bin(x).count('1') & 1
nxt = np.zeros((NS, 2), int); outb = np.zeros((NS, 2, 2), int)
for s in range(NS):
    for b in (0, 1):
        reg = (b << 6) | s; nxt[s, b] = reg >> 1; outb[s, b] = [parity(reg & g[0]), parity(reg & g[1])]
def conv_enc(bits):
    s = 0; o = []
    for b in bits: reg = (b << 6) | s; o += [parity(reg & g[0]), parity(reg & g[1])]; s = reg >> 1
    return np.array(o)
# predecessor structure for vectorised Viterbi
prev = [[] for _ in range(NS)]
for s in range(NS):
    for b in (0, 1): prev[nxt[s, b]].append((s, b))
P0 = np.array([p[0][0] for p in prev]); B0 = np.array([p[0][1] for p in prev]); P1 = np.array([p[1][0] for p in prev]); B1 = np.array([p[1][1] for p in prev])
S0 = 1 - 2 * outb[P0, B0]; S1 = 1 - 2 * outb[P1, B1]          # expected BPSK symbols on each branch (NS, 2)
def viterbi(y):
    n = len(y) // 2; y = y.reshape(n, 2); pm = np.full(NS, -1e9); pm[0] = 0; dec = np.zeros((n, NS), bool); bit = B0  # bit of the newest input is (state >> 5) & 1
    for t in range(n):
        m0 = pm[P0] + S0 @ y[t] if False else pm[P0] + (S0 * y[t]).sum(1); m1 = pm[P1] + (S1 * y[t]).sum(1)
        ch = m1 > m0; pm = np.where(ch, m1, m0); dec[t] = ch
    s = int(np.argmax(pm)); bits = np.zeros(n, int)
    for t in range(n - 1, -1, -1):
        bits[t] = (s >> 5) & 1; s = P1[s] if dec[t, s] else P0[s]
    return bits
def sim_conv(ebn0, nbits):
    m = rng.integers(0, 2, nbits); m[-6:] = 0; c = conv_enc(m); s = 1 - 2 * c + rng.normal(0, np.sqrt(1 / (2 * 0.5 * 10 ** (ebn0 / 10))), len(c))
    return m, viterbi(s)
conv, rs = [], []
for e in EB:
    if e > 4.5: conv.append(None); rs.append(None); continue
    nb = 60000 if e < 2 else 400000 if e < 3 else 1500000; m, d = sim_conv(e, nb); ber = np.mean(m != d); conv.append(float(ber) if ber > 0 else None)
    # RS(255,223) over bytes, t = 16, ideal interleaving: symbol error prob from simulated decoded bytes
    by = (m[: len(m) // 8 * 8].reshape(-1, 8) != d[: len(m) // 8 * 8].reshape(-1, 8)).any(1); ps = by.mean()
    pf = sum(comb(255, j) * ps ** j * (1 - ps) ** (255 - j) for j in range(17, 256))     # block decoding failure
    berRS = sum(j * comb(255, j) * ps ** j * (1 - ps) ** (255 - j) for j in range(17, 256)) / 255 * (ber / max(ps, 1e-12))
    rs.append(float(berRS) if berRS > 1e-14 else 1e-14); print(f'{e:4.1f} dB  conv BER {ber:.2e}  byte err {ps:.2e}  RS+conv BER {berRS:.1e}', flush=True)
out['conv'] = conv; out['rs_conv'] = rs
json.dump(out, open('ecc.json', 'w'))
for i, e in enumerate(EB): print(e, out['uncoded'][i], out['hamming'][i], out['golay'][i])
