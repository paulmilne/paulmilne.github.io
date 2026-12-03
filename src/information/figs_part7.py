"""Figures for Information, Part 7: Kolmogorov Complexity."""
import bz2, lzma, zlib
from math import isqrt
import numpy as np
import matplotlib.pyplot as plt
from common import save, BLUE, ORANGE, PURPLE, GREY, GREEN

S, SL = "information", "part-7-kolmogorov"
rng = np.random.default_rng(8)


def h2(p):
    p = np.clip(p, 1e-12, 1 - 1e-12); return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


def cbits(bits, comp):
    """Compressed size in bits per input bit."""
    data = np.packbits(bits.astype(np.uint8)).tobytes()
    out = {"zlib": lambda d: zlib.compress(d, 9), "bz2": lambda d: bz2.compress(d, 9),
           "lzma": lambda d: lzma.compress(d, preset=9 | lzma.PRESET_EXTREME)}[comp](data)
    return 8 * len(out) / len(bits)


# ---- Figure 1: compressors approach entropy, and are fooled by simple-but-random-looking strings ------
n = 1 << 18
ps = np.linspace(0.01, 0.5, 18)
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.5))
pp = np.linspace(0.001, 0.5, 200); ax[0].plot(pp, h2(pp), color="k", lw=1.5, label="entropy h(p)")
for comp, c in [("zlib", ORANGE), ("bz2", PURPLE), ("lzma", BLUE)]:
    ax[0].plot(ps, [cbits(rng.random(n) < p, comp) for p in ps], "o-", ms=3, color=c, label=comp)
ax[0].set_xlabel("P(1) of an i.i.d. bit source"); ax[0].set_ylabel("compressed bits per bit")
ax[0].set_title(f"Compressing {n:,} random bits"); ax[0].legend(fontsize=8)

# simple programs whose output looks random
sqrt2 = bin(isqrt(2 << (2 * n)))[2:][:n]
b_sqrt2 = np.frombuffer(sqrt2.encode(), dtype=np.uint8) - ord("0")
state = 12345; lcg = np.empty(n // 8, dtype=np.uint8)
for i in range(n // 8):                         # a 31-bit linear congruential generator; keep bits 16..23
    state = (1103515245 * state + 12345) & 0x7FFFFFFF; lcg[i] = (state >> 16) & 0xFF
b_lcg = np.unpackbits(lcg)
b_rand = rng.random(n) < .5
b_period = np.tile(rng.random(1000) < .5, n // 1000 + 1)[:n]
rows = [("fair coin", b_rand, "≈ n bits"), ("binary digits of √2", b_sqrt2, "a few hundred bits"),
        ("LCG output", b_lcg, "a few hundred bits"), ("1,000 random bits, repeated", b_period, "≈ 1,000 bits")]
vals = np.array([[cbits(b, c) for c in ("zlib", "bz2", "lzma")] for _, b, _ in rows])
y = np.arange(len(rows))[::-1]
for j, (comp, c) in enumerate([("zlib", ORANGE), ("bz2", PURPLE), ("lzma", BLUE)]):
    ax[1].barh(y + (j - 1) * 0.25, vals[:, j], height=0.25, color=c, label=comp)
ax[1].set_yticks(y); ax[1].set_yticklabels([r[0] for r in rows])
for yi, (_, _, k) in zip(y, rows):
    ax[1].text(1.06, yi, f"K: {k}", va="center", fontsize=7.5, color=GREY)
ax[1].set_xlim(0, 1.45); ax[1].set_xlabel("compressed bits per bit"); ax[1].legend(fontsize=7.5, loc="lower center")
ax[1].set_title("Compressors see statistics, not programs")
save(fig, S, SL, "fig_compression.png")
print("compression table:\n", np.round(vals, 3))

# ---- Figure 2: the logistic map, Lyapunov exponent and symbolic entropy rate --------------------------
rs = np.linspace(3.5, 4.0, 251)
N_sym, burn = 1 << 17, 2000
lyap, crate, blockH = [], [], []


def block_entropy_rate(s, k=10):
    # H_k - H_{k-1} from overlapping blocks
    def Hk(k):
        if k == 0: return 0.0
        w = np.zeros(len(s) - k + 1, dtype=np.int64)
        for i in range(k): w = (w << 1) | s[i:len(s) - k + 1 + i]
        c = np.bincount(w); p = c[c > 0] / c.sum(); return -(p * np.log2(p)).sum()
    return Hk(k) - Hk(k - 1)


for r in rs:
    x = 0.4123
    for _ in range(burn): x = r * x * (1 - x)
    xs = np.empty(N_sym)
    for i in range(N_sym): x = r * x * (1 - x); xs[i] = x
    lyap.append(np.mean(np.log(np.abs(r * (1 - 2 * xs)) + 1e-300)) / np.log(2))
    s = (xs > 0.5).astype(np.int64)
    crate.append(cbits(s, "lzma")); blockH.append(block_entropy_rate(s))
lyap = np.array(lyap)
fig, ax = plt.subplots(2, 1, figsize=(9.5, 5.6), sharex=True)
# bifurcation diagram
for r in rs[::1]:
    x = 0.4123
    for _ in range(1000): x = r * x * (1 - x)
    pts = []
    for _ in range(200): x = r * x * (1 - x); pts.append(x)
    ax[0].plot([r] * len(pts), pts, ",", color="k", alpha=.4)
ax[0].set_ylabel("x"); ax[0].set_title("Logistic map x → r x (1 − x): attractor (top) and its entropy rate (bottom)")
ax[1].plot(rs, np.maximum(lyap, 0), color="k", lw=1.2, label="Lyapunov exponent λ⁺ (bits per step)")
ax[1].plot(rs, blockH, color=BLUE, lw=1, label="symbolic entropy rate, block estimate H₁₀ − H₉")
ax[1].plot(rs, crate, color=ORANGE, lw=1, alpha=.8, label="lzma compressed bits per symbol")
ax[1].axvline(3.5699456, color=GREY, ls=":", lw=1); ax[1].text(3.567, 0.45, "Feigenbaum point\nr∞ = 3.5699…", fontsize=7.5, color=GREY, ha="right")
ax[1].set_xlabel("r"); ax[1].set_ylabel("bits per iteration"); ax[1].legend(fontsize=7.5, loc="upper left"); ax[1].set_ylim(-0.05, 1.1)
save(fig, S, SL, "fig_logistic_entropy.png")
i4 = -1; print("r = 4: lyap %.3f, block %.3f, lzma %.3f" % (lyap[i4], blockH[i4], crate[i4]))
