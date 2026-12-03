"""Figures for Information, Part 3: The Geometry of Information."""
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import gammaln, logsumexp
from common import save, BLUE, ORANGE, PURPLE, GREY, GREEN

rng = np.random.default_rng(11)
S, SL = "information", "part-3-geometry"

# ---- Figure 1: the Bernoulli family is a quarter circle ---------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.4))
dl = np.linspace(-0.08, 0.08, 201)
for p0, c in [(0.5, BLUE), (0.1, ORANGE)]:
    q = p0 + dl; ok = (q > 0) & (q < 1)
    kl = p0 * np.log(p0 / q[ok]) + (1 - p0) * np.log((1 - p0) / (1 - q[ok]))
    ax[0].plot(dl[ok], kl, color=c, lw=2, label=f"KL(p ‖ p+δ), p = {p0}")
    ax[0].plot(dl, dl ** 2 / (2 * p0 * (1 - p0)), ":", color="k", lw=1)
ax[0].text(0.005, 0.03, r"dotted: $\frac{\delta^2}{2p(1-p)} = \frac{1}{2}\mathcal{I}(p)\,\delta^2$", fontsize=8.5)
ax[0].set_xlabel("δ"); ax[0].set_ylabel("nats"); ax[0].set_title("Locally, KL is a quadratic form"); ax[0].legend(loc="upper left", fontsize=8)
ax[0].set_ylim(0, 0.05)

th = np.linspace(0, np.pi / 2, 200)
ax[1].plot(np.sin(th), np.cos(th), color=GREY, lw=1)
phis = np.linspace(0, np.pi / 2, 13)       # equal Fisher–Rao spacing
for ph in phis:
    pp = np.sin(ph) ** 2
    ax[1].plot(np.sin(ph), np.cos(ph), "o", color=PURPLE, ms=5)
    ax[1].text(np.sin(ph) * 1.07, np.cos(ph) * 1.07, f"{pp:.3f}", fontsize=6.5, ha="center", va="center")
ax[1].set_aspect("equal"); ax[1].set_xlim(-0.05, 1.25); ax[1].set_ylim(-0.05, 1.25)
ax[1].set_xlabel(r"$\sqrt{p}$"); ax[1].set_ylabel(r"$\sqrt{1-p}$")
ax[1].set_title("Points equally distinguishable apart:\np crowds towards 0 and 1")

ps = np.linspace(0.02, 0.98, 25); n = 200
var = [np.var(rng.binomial(n, p, 20000) / n) * n for p in ps]
ax[2].plot(ps, ps * (1 - ps), color=ORANGE, lw=2, label=r"Cramér–Rao bound $1/\mathcal{I}(p) = p(1-p)$")
ax[2].plot(ps, var, "o", ms=4, color=BLUE, label=r"$n\,\mathrm{Var}(\hat p)$ by simulation, n = 200")
ax[2].set_xlabel("p"); ax[2].set_ylabel("variance × n"); ax[2].set_title("Fisher information sets the best precision")
ax[2].legend(fontsize=8)
save(fig, S, SL, "fig_bernoulli_geometry.png")

# ---- Figure 2: Gaussians form a hyperbolic plane; natural gradient --------------------------------
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.0))
a = ax[0]
for (mu0, s0) in [(-2, 0.4), (0, 1.0), (2.2, 2.0), (-1.5, 2.2), (1.2, 0.35)]:
    for rF in (0.5, 1.0):
        rH = rF / np.sqrt(2); x0 = mu0 / np.sqrt(2)
        cx, cy, R = x0, s0 * np.cosh(rH), s0 * np.sinh(rH)
        t = np.linspace(0, 2 * np.pi, 200)
        a.plot(np.sqrt(2) * (cx + R * np.cos(t)), cy + R * np.sin(t), color=BLUE, lw=1.2 if rF == 0.5 else .7, alpha=.9)
    a.plot(mu0, s0, ".", color=BLUE)
# a geodesic: semicircle in (mu/sqrt2, sigma) centred on the axis
P1, P2 = (-3.0, 0.6), (3.0, 0.6)
x1, x2 = P1[0] / np.sqrt(2), P2[0] / np.sqrt(2)
c0 = ((x2 ** 2 + P2[1] ** 2) - (x1 ** 2 + P1[1] ** 2)) / (2 * (x2 - x1)); R0 = np.hypot(x1 - c0, P1[1])
xx = np.linspace(x1, x2, 300); yy = np.sqrt(R0 ** 2 - (xx - c0) ** 2)
a.plot(np.sqrt(2) * xx, yy, color=ORANGE, lw=2, label="Fisher–Rao geodesic")
a.plot([P1[0], P2[0]], [P1[1], P2[1]], color=ORANGE, ls=":", lw=1.5, label="straight line: the Wasserstein geodesic")
a.plot(*P1, "o", color=ORANGE); a.plot(*P2, "o", color=ORANGE)
a.set_xlim(-4.2, 4.2); a.set_ylim(0, 4.2); a.set_xlabel("mean μ"); a.set_ylabel("standard deviation σ")
a.set_title("N(μ, σ²): circles of Fisher–Rao radius 0.5 and 1"); a.legend(loc="upper right", fontsize=8)

# natural gradient vs plain gradient on the negative log-likelihood of N(mu, sigma) fitted to data
data = rng.normal(2.0, 0.5, 400); m1, m2 = data.mean(), (data ** 2).mean()


def grad(mu, s):
    # d/dmu and d/dsigma of the average negative log-likelihood
    return -(m1 - mu) / s ** 2, 1 / s - (m2 - 2 * mu * m1 + mu ** 2) / s ** 3


b = ax[1]
for name, nat, lr, c, steps in [("plain gradient, step 0.05", False, 0.05, GREY, 400), ("natural gradient, step 0.05", True, 0.05, PURPLE, 400)]:
    mu, s = -2.0, 3.0; path = [(mu, s)]
    for _ in range(steps):
        gm, gs = grad(mu, s)
        if nat: gm, gs = gm * s ** 2, gs * s ** 2 / 2          # multiply by the inverse Fisher metric diag(s^2, s^2/2)
        mu, s = mu - lr * gm, max(s - lr * gs, 1e-3); path.append((mu, s))
    path = np.array(path)
    nsteps = int(np.argmax(np.hypot(path[:, 0] - m1, path[:, 1] - np.sqrt(m2 - m1 ** 2)) < 0.05))
    b.plot(path[:, 0], path[:, 1], ".-", ms=2.5, lw=.8, color=c, label=f"{name}: {nsteps} steps to converge")
    print(name, "final", path[-1].round(3), "steps to within 0.05:", nsteps)
b.plot(m1, np.sqrt(m2 - m1 ** 2), "*", ms=12, color=ORANGE, label="maximum likelihood")
b.set_xlabel("mean μ"); b.set_ylabel("standard deviation σ"); b.set_title("Fitting a Gaussian from μ = −2, σ = 3")
b.legend(fontsize=8)
save(fig, S, SL, "fig_gaussian_geometry.png")

# ---- Figure 3: Fisher information at a critical point, and sloppiness -------------------------------
fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.4))


def curie_weiss(N, beta):
    k = np.arange(N + 1); M = 2 * k - N
    logw = gammaln(N + 1) - gammaln(k + 1) - gammaln(N - k + 1) + beta * M ** 2 / (2 * N)
    w = np.exp(logw - logsumexp(logw))
    E = -M ** 2 / (2 * N)
    varM = (w * M ** 2).sum() - (w * np.abs(M)).sum() ** 2     # use |M|: the h = 0 ensemble is symmetric
    varE = (w * E ** 2).sum() - (w * E).sum() ** 2
    return varM, varE


Ts = np.linspace(0.6, 1.6, 400)
for N, c in [(100, ORANGE), (1000, PURPLE), (10000, BLUE)]:
    vm, ve = np.array([curie_weiss(N, 1 / T) for T in Ts]).T
    ax[0].plot(Ts, (1 / Ts) ** 2 * vm / N, color=c, label=f"N = {N}")
    ax[1].plot(Ts, ve / N, color=c, label=f"N = {N}")
ax[0].set_yscale("log"); ax[0].axvline(1, color=GREY, ls=":")
ax[0].set_xlabel("temperature T (Tc = 1)"); ax[0].set_ylabel(r"$g_{hh}/N = \beta^2\,\mathrm{Var}(|M|)/N$")
ax[0].set_title("Fisher metric along the field: diverges at Tc"); ax[0].legend(fontsize=8)
ax[1].axvline(1, color=GREY, ls=":"); ax[1].set_xlabel("temperature T (Tc = 1)"); ax[1].set_ylabel(r"$g_{\beta\beta}/N = \mathrm{Var}(E)/N$")
ax[1].set_title("…and along β: the heat capacity / β²"); ax[1].legend(fontsize=8)

# sloppy model: sum of exponentials y(t) = sum_i A_i exp(-k_i t), parameters log k_i and A_i
t = np.linspace(0, 5, 60)
logk = np.log([0.3, 0.8, 1.7, 3.5]); A = np.array([1.0, 0.8, 0.6, 0.4])


def model(par):
    lk, AA = par[:4], par[4:]
    return (AA[None, :] * np.exp(-np.exp(lk)[None, :] * t[:, None])).sum(1)


par0 = np.r_[logk, A]; eps = 1e-6
Jm = np.array([(model(par0 + eps * np.eye(8)[i]) - model(par0 - eps * np.eye(8)[i])) / (2 * eps) for i in range(8)]).T
FIM = Jm.T @ Jm / 0.05 ** 2
ev = np.sort(np.linalg.eigvalsh(FIM))[::-1]
print("sloppy FIM eigenvalues:", ev)
ax[2].scatter(np.zeros_like(ev), ev, marker="_", s=900, color=BLUE)
ax[2].set_yscale("log"); ax[2].set_xticks([]); ax[2].set_xlim(-1, 1)
ax[2].set_ylabel("eigenvalue of the Fisher information")
ax[2].set_title(f"Sum of 4 exponentials, 8 parameters:\neigenvalues span {np.log10(ev[0] / ev[-1]):.0f} decades")
save(fig, S, SL, "fig_critical_fisher.png")
