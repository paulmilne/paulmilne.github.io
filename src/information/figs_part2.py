"""Figures for Information, Part 2: Extracting Information."""
import itertools
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import binom
from common import save, BLUE, ORANGE, PURPLE, GREY, GREEN
from ising import TC, sample, block, neighbour_mi

rng = np.random.default_rng(3)
S, SL = "information", "part-2-extraction"


def mi_from_joint(J):
    J = J / J.sum(); a, b = J.sum(1, keepdims=True), J.sum(0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.nansum(J * np.log2(J / (a * b)))


# ---- Figure 1: sufficient statistics keep all the information --------------------------------------
thetas = np.linspace(0.025, 0.975, 39); prior = np.ones_like(thetas) / len(thetas)
n = 12
seqs = np.array(list(itertools.product([0, 1], repeat=n)))
k = seqs.sum(1)
lik = thetas[:, None] ** k[None, :] * (1 - thetas[:, None]) ** (n - k[None, :])   # theta x sequence
J_full = prior[:, None] * lik


def stat_mi(f):
    vals = np.array([f(s) for s in seqs]); u, inv = np.unique(vals, axis=0, return_inverse=True)
    J = np.zeros((len(thetas), len(u)))
    np.add.at(J.T, inv.ravel(), J_full.T)
    return mi_from_joint(J)


summaries = [
    ("whole sequence", None),
    ("number of heads T", lambda s: s.sum()),
    ("T and the first flip", lambda s: (s.sum(), s[0])),
    ("first 6 flips only", lambda s: tuple(s[:6])),
    ("T in 3 bins", lambda s: min(s.sum() // 5, 2)),
    ("parity of T", lambda s: s.sum() % 2),
    ("longest run", lambda s: max(len(list(g)) for _, g in itertools.groupby(s))),
]
vals = [mi_from_joint(J_full) if f is None else stat_mi(f) for _, f in summaries]
for (name, _), v in zip(summaries, vals): print(f"I(theta; {name}) = {v:.4f} bits")

fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.4), gridspec_kw={"width_ratios": [1.3, 1]})
cols = [GREY, BLUE, BLUE, ORANGE, ORANGE, ORANGE, ORANGE]
ax[0].barh(range(len(vals))[::-1], vals, color=cols, alpha=.8)
ax[0].set_yticks(range(len(vals))[::-1]); ax[0].set_yticklabels([s for s, _ in summaries])
ax[0].axvline(vals[0], color=GREY, ls=":", lw=1)
ax[0].set_xlabel(r"$I(\theta; \text{summary})$, bits"); ax[0].set_title("What 12 flips tell you about the bias θ")
for i, v in enumerate(vals):
    ax[0].text(v + 0.02, len(vals) - 1 - i, f"{v:.3f}", va="center", fontsize=8)
ax[0].set_xlim(0, max(vals) * 1.18)

ns = np.arange(1, 401); Is = []
for nn in ns:
    kk = np.arange(nn + 1)
    J = prior[:, None] * binom.pmf(kk[None, :], nn, thetas[:, None])
    Is.append(mi_from_joint(J))
ax[1].plot(ns, Is, color=BLUE, label=r"$I(\theta; T_n)$, θ on a grid of 39 values")
ax[1].plot(ns, 0.5 * np.log2(np.e * ns / (2 * np.pi)), color=ORANGE, ls="--",
           label=r"Clarke–Barron: $\frac{1}{2}\log_2\frac{e\,n}{2\pi}$ (continuous uniform θ)")
ax[1].axhline(np.log2(len(thetas)), color=GREY, ls=":", lw=1); ax[1].text(5, np.log2(39) + .08, "ceiling: log₂ 39 = H(θ)", fontsize=8, color=GREY)
ax[1].set_xscale("log"); ax[1].set_xlabel("number of flips n"); ax[1].set_ylabel("bits")
ax[1].set_title("Information about θ grows like ½ log n"); ax[1].legend(fontsize=7.5, loc="lower right")
save(fig, S, SL, "fig_sufficiency.png")


# ---- Figure 2: rate–distortion and the information bottleneck --------------------------------------
def blahut_arimoto(px, d, s, iters=400):
    """Return (R, D) on the rate–distortion curve at slope parameter s (< 0)."""
    nx, nxh = d.shape
    q = np.ones(nxh) / nxh
    for _ in range(iters):
        A = q[None, :] * np.exp(s * d)
        Q = A / A.sum(1, keepdims=True)          # p(xhat | x)
        q = px @ Q
    D = (px[:, None] * Q * d).sum()
    R = mi_from_joint(px[:, None] * Q)
    return R, D


def h2(p):
    p = np.clip(p, 1e-12, 1 - 1e-12); return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.3))
pb = 0.3; px = np.array([1 - pb, pb]); d = 1 - np.eye(2)
pts = np.array([blahut_arimoto(px, d, s) for s in -np.logspace(-1.5, 1.5, 60)])
Dg = np.linspace(0, pb, 100)
ax[0].plot(Dg, h2(pb) - h2(Dg), color=ORANGE, lw=2, label=r"$h(0.3) - h(D)$ exact")
ax[0].plot(pts[:, 1], pts[:, 0], ".", color=BLUE, ms=4, label="Blahut–Arimoto")
ax[0].set_xlabel("distortion D (bit error rate)"); ax[0].set_ylabel("rate R (bits/symbol)")
ax[0].set_title("Bernoulli(0.3), Hamming distortion"); ax[0].legend()

# Gaussian source discretised, squared error
xs = np.linspace(-4, 4, 161); pxg = np.exp(-xs ** 2 / 2); pxg /= pxg.sum()
dg = (xs[:, None] - xs[None, :]) ** 2
ptsg = np.array([blahut_arimoto(pxg, dg, s, iters=300) for s in -np.logspace(-1.2, 1.6, 30)])
Dc = np.linspace(0.02, 1, 100)
ax[1].plot(Dc, 0.5 * np.log2(1 / Dc), color=ORANGE, lw=2, label=r"$\frac{1}{2}\log_2(\sigma^2/D)$")
ax[1].plot(ptsg[:, 1], ptsg[:, 0], ".", color=BLUE, ms=4, label="Blahut–Arimoto (discretised)")
ax[1].set_xlabel("mean squared error D"); ax[1].set_ylabel("rate R (bits/sample)")
ax[1].set_title("Gaussian source, σ = 1: each bit quarters the error"); ax[1].legend(); ax[1].set_ylim(0, 3)


# information bottleneck on a toy joint p(x, y): 8 values of x, 2 of y
def ib(pxy, beta, nt=8, iters=600, seed=0):
    r = np.random.default_rng(seed)
    px = pxy.sum(1); pyx = pxy / px[:, None]
    qt_x = r.dirichlet(np.ones(nt), size=len(px))
    for _ in range(iters):
        qt = px @ qt_x
        qy_t = (qt_x * px[:, None]).T @ pyx / np.maximum(qt[:, None], 1e-300)
        kl = (pyx[:, None, :] * (np.log(np.maximum(pyx[:, None, :], 1e-300)) - np.log(np.maximum(qy_t[None, :, :], 1e-300)))).sum(2)
        logits = np.log(np.maximum(qt, 1e-300))[None, :] - beta * kl
        logits -= logits.max(1, keepdims=True)
        qt_x = np.exp(logits); qt_x /= qt_x.sum(1, keepdims=True)
    qt = px @ qt_x
    Ixt = mi_from_joint(px[:, None] * qt_x)
    Ity = mi_from_joint((qt_x * px[:, None]).T @ pyx)
    return Ixt, Ity


pyx1 = np.array([0.95, 0.9, 0.8, 0.65, 0.35, 0.2, 0.1, 0.05])
pxy = np.c_[pyx1, 1 - pyx1] / 8
Ixy = mi_from_joint(pxy)
curve = []
for beta in np.logspace(-0.3, 2.3, 45):
    best = max((ib(pxy, beta, seed=s) for s in range(4)), key=lambda t: t[1] - t[0] / beta)
    curve.append(best)
curve = np.array(sorted(curve))
ax[2].plot(curve[:, 0], curve[:, 1], "o-", ms=3, color=PURPLE, label="information bottleneck")
ax[2].axhline(Ixy, color=ORANGE, ls="--", label=f"I(X;Y) = {Ixy:.3f}: the ceiling")
ax[2].set_xlabel("I(X;T): bits kept about X"); ax[2].set_ylabel("I(T;Y): bits kept about Y")
ax[2].set_title("Compress X, keep what predicts Y"); ax[2].legend(loc="lower right")
save(fig, S, SL, "fig_rate_distortion.png")


# ---- Figure 3: block-spin renormalisation and information ------------------------------------------
L = 256
temps = [(2.0, "T = 2.0 (ordered)", BLUE), (TC, "T = Tc = 2.269", PURPLE), (2.8, "T = 2.8 (disordered)", ORANGE)]
levels = 6
mi = {T: np.zeros(levels) for T, _, _ in temps}
snaps = {}
for T, _, _ in temps:
    s = sample(L, T, 150, rng)
    for rep in range(12):
        s = sample(L, T, 10, rng, s)
        c = s
        for lev in range(levels):
            mi[T][lev] += neighbour_mi(c) / 12
            if rep == 0 and T == TC and lev < 4: snaps[lev] = c.copy()
            c = block(c, rng)
    print("T = %.3f: neighbour MI by level" % T, np.round(mi[T], 4))

fig = plt.figure(figsize=(11.5, 3.4))
gs = fig.add_gridspec(1, 5, width_ratios=[1, 1, 1, 1, 1.9])
for lev in range(4):
    a = fig.add_subplot(gs[0, lev]); a.imshow(snaps[lev], cmap="gray_r", interpolation="nearest")
    a.set_xticks([]); a.set_yticks([]); a.grid(False)
    a.set_title(f"level {lev}: {snaps[lev].shape[0]}×{snaps[lev].shape[0]}", fontsize=9)
    for sp in a.spines.values(): sp.set_visible(True)
a = fig.add_subplot(gs[0, 4])
for T, lab, c in temps:
    a.plot(range(levels), np.maximum(mi[T], 1.1e-4), "o-", color=c, label=lab)
a.set_xlabel("block-spin level (each halves the lattice)"); a.set_ylabel("bits"); a.set_yscale("log"); a.set_ylim(1e-4, 0.5)
a.set_title("Mutual information between neighbouring block spins"); a.legend(fontsize=8, loc="upper right")
fig.suptitle("Majority-rule block spins at the critical temperature look the same at every level", y=1.1, fontsize=10.5)
save(fig, S, SL, "fig_block_spin.png")
