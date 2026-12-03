"""Figures for Information, Part 1: Surprise."""
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import binom
from common import save, BLUE, ORANGE, PURPLE, GREY, GREEN

rng = np.random.default_rng(7)
S, SL = "information", "part-1-surprise"


def h2(p):
    return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


# ---- Figure 1: the asymptotic equipartition property ----------------------------------------------
p = 0.2; H = h2(p)
fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.3))
n = 2000
for k in range(6):
    x = rng.random(n) < p
    s = np.where(x, -np.log2(p), -np.log2(1 - p))
    ax[0].plot(np.arange(1, n + 1), np.cumsum(s) / np.arange(1, n + 1), lw=.9, alpha=.8)
ax[0].axhline(H, color="k", lw=1.2, ls="--", label=f"H = {H:.3f} bits")
ax[0].set_xscale("log"); ax[0].set_ylim(0, 2.4)
ax[0].set_xlabel("sequence length n"); ax[0].set_ylabel("surprise per symbol (bits)")
ax[0].set_title("Average surprise settles at H (P(1) = 0.2)"); ax[0].legend()

bins = np.linspace(0, 2.4, 121)
for nn, c in zip([20, 100, 1000], [ORANGE, PURPLE, BLUE]):
    k = np.arange(nn + 1)
    rate = -(k * np.log2(p) + (nn - k) * np.log2(1 - p)) / nn
    hist, _ = np.histogram(rate, bins=bins, weights=binom.pmf(k, nn, p))
    ax[1].stairs(hist, bins, color=c, fill=True, alpha=.35); ax[1].stairs(hist, bins, color=c, lw=1.2, label=f"n = {nn}")
ax[1].axvline(H, color="k", ls="--", lw=1)
ax[1].set_xlim(0.2, 1.6); ax[1].set_ylabel("probability (bins of 0.02 bits)")
ax[1].set_xlabel(r"$-\frac{1}{n}\log_2 p(x_1\ldots x_n)$"); ax[1].set_title("Per-symbol surprise concentrates on H")
ax[1].legend()

ns = np.arange(10, 3001, 10); eps = 0.05
mass = []
for nn in ns:
    k = np.arange(nn + 1)
    rate = -(k * np.log2(p) + (nn - k) * np.log2(1 - p)) / nn
    mass.append(binom.pmf(k, nn, p)[np.abs(rate - H) <= eps].sum())
ax[2].plot(ns, mass, color=BLUE, label="probability of the typical set")
ax2 = ax[2].twinx(); ax2.grid(False)
ax2.plot(ns, ns * (H + eps) - ns, color=ORANGE, label=r"$\log_2$(typical / all) = $n(H+\epsilon-1)$")
ax2.set_ylabel(r"$\log_2$ of fraction of all sequences", color=ORANGE)
ax[2].set_xlabel("n"); ax[2].set_ylabel("probability", color=BLUE); ax[2].set_ylim(0, 1.02)
ax[2].set_title("Typical set (ε = 0.05): nearly all the probability,\nin a vanishing fraction of the sequences")
save(fig, S, SL, "fig_typical_set.png")

# ---- Figure 2: Shannon surprise vs Bayesian surprise -----------------------------------------------
# A sensor reports y_t = mu_t + noise, with the noise level sigma_t known (the sensor reports its own accuracy).
# The observer tracks mu with a random-walk prior (a scalar Kalman filter, process variance q).
T = 1600
mu = np.r_[np.zeros(400), np.full(400, 3.0), np.full(400, 3.0), np.zeros(400)]
sig = np.r_[np.ones(400), np.ones(400), np.full(400, 4.0), np.ones(400)]
y = mu + sig * rng.standard_normal(T)
q = 0.01; m, P = 0.0, 1.0
shannon, bayes, mest = [], [], []
for t in range(T):
    Pp = P + q; S2 = Pp + sig[t] ** 2
    shannon.append(0.5 * np.log2(2 * np.pi * S2) + (y[t] - m) ** 2 / (2 * S2 * np.log(2)))
    K = Pp / S2; m1 = m + K * (y[t] - m); P1 = (1 - K) * Pp
    bayes.append(0.5 * (np.log(Pp / P1) + (P1 + (m1 - m) ** 2) / Pp - 1) / np.log(2))
    m, P = m1, P1; mest.append(m)
shannon, bayes = np.array(shannon), np.array(bayes)
roll = lambda v, w=25: np.convolve(v, np.ones(w) / w, mode="same")

fig, ax = plt.subplots(3, 1, figsize=(9, 6.4), sharex=True)
ax[0].plot(y, ".", ms=1.5, color=GREY, alpha=.6, label="observations")
ax[0].plot(mu, color="k", lw=1.2, label="true level"); ax[0].plot(mest, color=BLUE, lw=1.2, label="observer's estimate")
ax[0].set_ylabel("y"); ax[0].legend(loc="upper left", ncol=3, fontsize=7.5); ax[0].set_ylim(-6, 14)
ax[0].set_title("The level jumps at t = 400 and t = 1200; the sensor gets four times noisier for t = 800–1200")
ax[1].plot(shannon, color=ORANGE, lw=.4, alpha=.4); ax[1].plot(roll(shannon), color=ORANGE, lw=1.5, label="Shannon surprise (25-sample mean)")
ax[1].set_ylabel("bits"); ax[1].legend(loc="upper left")
ax[2].plot(bayes, color=PURPLE, lw=.8, label="Bayesian surprise KL(posterior ‖ prior)")
ax[2].set_ylabel("bits"); ax[2].set_yscale("log"); ax[2].legend(loc="lower left"); ax[2].set_xlabel("time t")
for a_ in ax: [a_.axvline(v, color=GREY, ls=":", lw=1) for v in (400, 800, 1200)]
save(fig, S, SL, "fig_bayesian_surprise.png")

seg = lambda v, a, b: v[a:b].mean()
print("Shannon: quiet %.2f, after jump %.2f, noisy %.2f bits" % (seg(shannon, 100, 400), seg(shannon, 400, 440), seg(shannon, 850, 1200)))
print("Bayes:   quiet %.4f, after jump %.4f, noisy %.4f bits" % (seg(bayes, 100, 400), seg(bayes, 400, 440), seg(bayes, 850, 1200)))

# ---- Figure 3: surprise is energy over temperature -------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(8.5, 3.1))
E = np.array([0, .5, 1, 1.5, 2, 3, 4.0])
for Tk, c in zip([0.5, 1, 2], [BLUE, PURPLE, ORANGE]):
    w = np.exp(-E / Tk); Z = w.sum(); pr = w / Z
    ax[0].plot(E, -np.log(pr), "o-", color=c, label=f"kT = {Tk}: slope 1/kT, intercept ln Z = {np.log(Z):.2f}")
    ax[1].bar(E + {0.5: -.1, 1: 0, 2: .1}[Tk], pr, width=.1, color=c, label=f"kT = {Tk}")
ax[0].set_xlabel("energy E"); ax[0].set_ylabel("surprise −ln p (nats)"); ax[0].legend(fontsize=7.5)
ax[0].set_title("Gibbs distribution: surprise = E/kT + ln Z")
ax[1].set_xlabel("energy E"); ax[1].set_ylabel("probability"); ax[1].legend(); ax[1].set_title("Hotter = flatter = more entropy")
save(fig, S, SL, "fig_gibbs_surprise.png")
