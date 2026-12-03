"""Figures for the explainer 'Counting: Factorials, Permutations, Combinations and Stirling'."""
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import gammaln, comb
from scipy.stats import binom, norm, poisson
from common import save, BLUE, ORANGE, PURPLE, GREY, GREEN

S, SL = "explainers", "counting"
rng = np.random.default_rng(6)

# ---- Figure 1: growth of n! and the accuracy of Stirling ------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.5))
n = np.arange(1, 61)
lf = gammaln(n + 1) / np.log(10)
ax[0].plot(n, n * np.log10(2), color=GREY, label=r"$2^n$")
ax[0].plot(n, n * np.log10(np.e), color=GREEN, label=r"$e^n$")
ax[0].plot(n, lf, color=BLUE, lw=2, label=r"$n!$")
ax[0].plot(n, n * np.log10(n), color=ORANGE, label=r"$n^n$")
ax[0].axhline(np.log10(8.0658e67), color=PURPLE, ls=":", lw=1); ax[0].text(2, 70, "52! ≈ 8.07 × 10⁶⁷ (a shuffled deck)", fontsize=8, color=PURPLE)
ax[0].set_xlabel("n"); ax[0].set_ylabel(r"$\log_{10}$"); ax[0].set_title("Factorials outgrow every exponential"); ax[0].legend(loc="center right")
m = np.arange(1, 31)
st = 0.5 * np.log(2 * np.pi * m) + m * np.log(m) - m
ax[1].semilogy(m, gammaln(m + 1) - st, "o", ms=4, color=BLUE, label=r"$\ln n! - \ln(\sqrt{2\pi n}\,(n/e)^n)$")
ax[1].semilogy(m, 1 / (12 * m), color=ORANGE, label=r"$1/(12n)$")
ax[1].semilogy(m, np.abs(gammaln(m + 1) - st - 1 / (12 * m) + 1 / (360 * m ** 3)), "s", ms=3, color=PURPLE,
               label="error after two correction terms")
ax[1].set_xlabel("n"); ax[1].set_ylabel("error in ln n!"); ax[1].set_title("Stirling's formula: relative error ≈ 1/(12n)")
ax[1].legend(fontsize=8)
save(fig, S, SL, "fig_stirling.png")
for k in (1, 5, 10, 52):
    print(k, "relative error %.5f" % (np.exp(gammaln(k + 1) - (0.5 * np.log(2 * np.pi * k) + k * np.log(k) - k)) - 1))

# ---- Figure 2: binomial -> normal, Poisson; random walk returns -----------------------------------
fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.4))
N = 40; k = np.arange(N + 1)
ax[0].bar(k, binom.pmf(k, N, .5), color=BLUE, alpha=.7, label=r"$\binom{40}{k}2^{-40}$")
x = np.linspace(0, 40, 400)
ax[0].plot(x, norm.pdf(x, 20, np.sqrt(10)), color=ORANGE, lw=2, label="de Moivre–Laplace normal")
ax[0].set_xlabel("heads in 40 flips"); ax[0].set_title("Stirling turns the binomial into a bell"); ax[0].legend(fontsize=7.5, loc="upper left")

k2 = np.arange(0, 13)
ax[1].bar(k2 - .2, binom.pmf(k2, 1000, 0.003), width=.4, color=BLUE, alpha=.7, label="binomial n = 1000, p = 0.003")
ax[1].bar(k2 + .2, poisson.pmf(k2, 3), width=.4, color=ORANGE, alpha=.7, label="Poisson λ = 3")
ax[1].set_xlabel("number of rare events"); ax[1].set_title("…and many rare chances into Poisson"); ax[1].legend(fontsize=8)

ns = np.arange(2, 401, 2)
exact = np.exp(gammaln(ns + 1) - 2 * gammaln(ns / 2 + 1) - ns * np.log(2))
ax[2].loglog(ns, exact, "o", ms=2.5, color=BLUE, label=r"$\binom{n}{n/2}2^{-n}$ exact")
ax[2].loglog(ns, np.sqrt(2 / (np.pi * ns)), color=ORANGE, label=r"$\sqrt{2/(\pi n)}$ from Stirling")
walks = np.cumsum(np.where(rng.random((20000, 400)) < .5, 1, -1), axis=1)
ax[2].loglog(ns, (walks[:, ns - 1] == 0).mean(0), ".", ms=3, color=PURPLE, alpha=.6, label="20,000 simulated walks")
ax[2].set_xlabel("steps n"); ax[2].set_ylabel("P(back at the start)"); ax[2].set_title("A random walk returns like n^(−1/2)")
ax[2].legend(fontsize=7.5)
save(fig, S, SL, "fig_limits.png")

# ---- Figure 3: birthdays and derangements --------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
people = np.arange(1, 81)
p_dist = np.exp(gammaln(366) - gammaln(366 - people) - people * np.log(365))
ax[0].plot(people, 1 - p_dist, color=BLUE, lw=2, label="exact: 1 − 365!/((365−n)! 365ⁿ)")
ax[0].plot(people, 1 - np.exp(-people * (people - 1) / (2 * 365)), "--", color=ORANGE, label=r"$1 - e^{-n(n-1)/730}$")
ax[0].axhline(.5, color=GREY, ls=":"); ax[0].axvline(23, color=GREY, ls=":"); ax[0].text(25, .45, "23 people: 50.7%", fontsize=8)
ax[0].set_xlabel("people in the room"); ax[0].set_ylabel("P(two share a birthday)"); ax[0].set_title("The birthday problem"); ax[0].legend(fontsize=8, loc="lower right")

nd = np.arange(1, 16)
D = [1, 0]
for i in range(2, 16): D.append((i - 1) * (D[-1] + D[-2]))
frac = np.array([D[i] / np.exp(gammaln(i + 1)) for i in nd])
sim = [np.mean([np.all(rng.permutation(i) != np.arange(i)) for _ in range(20000)]) for i in nd]
ax[1].plot(nd, frac, "o-", color=BLUE, label="exact D(n)/n!")
ax[1].plot(nd, sim, "x", color=PURPLE, label="20,000 random shuffles each")
ax[1].axhline(1 / np.e, color=ORANGE, ls="--", label="1/e = 0.3679")
ax[1].set_xlabel("n letters"); ax[1].set_ylabel("P(no letter in its own envelope)"); ax[1].set_title("Derangements: the chance converges to 1/e")
ax[1].legend(fontsize=8); ax[1].set_ylim(0, 1.05)
save(fig, S, SL, "fig_birthday_derangement.png")
print("birthday 23:", 1 - p_dist[22], " 52! bits:", gammaln(53) / np.log(2))

# ---- Figure 4: the power set of {a, b, c, d} as a 4-cube, and growth of 2^n and 2^(2^n) --------------
from itertools import combinations
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.9), gridspec_kw={"width_ratios": [1.5, 1]})
items = "abcd"; pos = {}
for r in range(5):
    subs = list(combinations(range(4), r))
    for i, s in enumerate(subs):
        pos[s] = ((i - (len(subs) - 1) / 2) * 1.25, r)
for s, (x, y) in pos.items():
    for j in range(4):
        if j not in s:
            t = tuple(sorted(s + (j,)))
            ax[0].plot([x, pos[t][0]], [y, pos[t][1]], color=GREY, lw=.6, alpha=.6, zorder=1)
for s, (x, y) in pos.items():
    lab = "{" + ",".join(items[i] for i in s) + "}" if s else "∅"
    bits = "".join("1" if i in s else "0" for i in range(4))
    ax[0].scatter(x, y, s=520, color=[BLUE, PURPLE, GREEN, ORANGE, BLUE][len(s)], alpha=.25, zorder=2)
    ax[0].text(x, y + .08, lab, ha="center", va="center", fontsize=7.5, zorder=3)
    ax[0].text(x, y - .2, bits, ha="center", va="center", fontsize=6, color=GREY, zorder=3)
for r in range(5):
    ax[0].text(4.3, r, f"size {r}: C(4,{r}) = {int(comb(4, r))}", va="center", fontsize=8)
ax[0].set_xlim(-4.6, 6.6); ax[0].set_ylim(-.6, 4.6); ax[0].axis("off")
ax[0].set_title("The 16 subsets of {a, b, c, d}: a 4-cube, each subset a 4-bit string")
nn = np.arange(1, 9)
ax[1].semilogy(nn, nn, "o-", color=GREY, label="n elements")
ax[1].semilogy(nn, 2.0 ** nn, "o-", color=BLUE, label=r"$2^n$ subsets (events)")
ax[1].semilogy(nn, 2.0 ** (2.0 ** nn), "o-", color=ORANGE, label=r"$2^{2^n}$ Boolean functions of n bits")
ax[1].set_xlabel("n"); ax[1].set_title("Power sets grow exponentially; power sets\nof power sets, doubly so"); ax[1].legend(fontsize=8)
save(fig, S, SL, "fig_power_set.png")
