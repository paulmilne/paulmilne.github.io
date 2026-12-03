"""Figures for the explainer 'Logarithms: The Arithmetic of Information'."""
import numpy as np
import matplotlib.pyplot as plt
from common import save, BLUE, ORANGE, PURPLE, GREY

rng = np.random.default_rng(1)

# ---- Figure 1: questions, digits and orders of magnitude -------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(11, 3.2))
N = np.arange(1, 1025)
ax[0].step(N, np.ceil(np.log2(N)), where="post", color=BLUE, label=r"questions needed $\lceil\log_2 N\rceil$")
ax[0].plot(N, np.log2(N), color=ORANGE, lw=1.2, label=r"$\log_2 N$")
ax[0].set_xscale("log", base=2); ax[0].set_xlabel("number of equally likely possibilities N")
ax[0].set_ylabel("yes/no questions"); ax[0].set_title("Twenty questions"); ax[0].legend(loc="upper left")

n = np.logspace(0, 12, 400)
ax[1].plot(n, np.floor(np.log10(n)) + 1, color=BLUE, label="decimal digits in N")
ax[1].plot(n, np.floor(np.log2(n)) + 1, color=ORANGE, label="binary digits in N")
ax[1].set_xscale("log"); ax[1].set_xlabel("N"); ax[1].set_ylabel("digits")
ax[1].set_title("A logarithm counts digits"); ax[1].legend(loc="upper left")

# multiplicative growth gives Benford's law
x = np.prod(rng.lognormal(0, 1, size=(200000, 6)), axis=1)
lead = (x / 10 ** np.floor(np.log10(x))).astype(int)
freq = np.bincount(lead, minlength=10)[1:10] / len(lead)
d = np.arange(1, 10)
ax[2].bar(d, freq, color=BLUE, alpha=.75, label="products of random factors")
ax[2].plot(d, np.log10(1 + 1 / d), "o-", color=ORANGE, label=r"Benford $\log_{10}(1+1/d)$")
ax[2].set_xticks(d); ax[2].set_xlabel("leading digit"); ax[2].set_ylabel("frequency")
ax[2].set_title("Multiplication leaves a log signature"); ax[2].legend()
save(fig, "explainers", "logarithms", "fig_logs_counting.png")

# ---- Figure 2: power laws and log-periodicity (dissertation link) ----------------------------------
fig, ax = plt.subplots(1, 3, figsize=(11, 3.2))
tc, beta = 1.0, 0.33
T = np.linspace(0.0, 0.999, 600)
M = (tc - T) ** beta
ax[0].plot(T, M, color=BLUE); ax[0].set_xlabel("temperature T (Tc = 1)"); ax[0].set_ylabel("order parameter M")
ax[0].set_title(r"$M \propto (T_c - T)^{\beta}$, linear axes")
eps = tc - T
ax[1].loglog(eps, M, color=BLUE); ax[1].set_xlabel(r"$T_c - T$"); ax[1].set_ylabel("M")
ax[1].set_title(r"log–log: a straight line of slope $\beta$")
ax[1].annotate(r"slope $\beta = 0.33$", xy=(1e-2, 1e-2 ** beta), xytext=(2e-3, 0.6), color=ORANGE,
               arrowprops=dict(arrowstyle="->", color=ORANGE))

# log-periodic power law (Johansen–Ledoit–Sornette)
t = np.linspace(0, 0.995, 3000); tcb, m, w, phi = 1.0, 0.5, 8.0, 0.0
dt = tcb - t
p = 2.0 - 1.0 * dt ** m + 0.12 * dt ** m * np.cos(w * np.log(dt) - phi)
ax2 = ax[2]; ax2.plot(np.log(dt), p, color=PURPLE)
ax2.invert_xaxis(); ax2.set_xlabel(r"$\ln(t_c - t)$  (time runs left to right)")
ax2.set_ylabel("log price"); ax2.set_title("Log-periodic bubble: evenly spaced in ln(tc − t)")
ins = ax2.inset_axes([0.56, 0.1, 0.4, 0.36]); ins.plot(t, p, color=PURPLE, lw=.8)
ins.set_title("same curve against t", fontsize=7); ins.tick_params(labelsize=6); ins.grid(False)
save(fig, "explainers", "logarithms", "fig_logs_scaling.png")

# ---- Figure 3: log-sum-exp and why we add log-probabilities ----------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(8.5, 3.2))
nn = np.arange(1, 2001)
probs = rng.uniform(0.05, 0.6, size=2000)
prod = np.cumprod(probs.astype(np.float64))
ax[0].semilogy(nn, np.where(prod > 0, prod, np.nan), color=ORANGE, label="product of probabilities (float64)")
ax[0].axhline(np.finfo(float).tiny, color=GREY, ls=":", lw=1); ax[0].text(1050, 1e-300, "underflow to 0", color=GREY, fontsize=8)
ax[0].set_xlabel("number of events"); ax[0].set_ylabel("joint probability"); ax[0].set_title("Products underflow…")
ax[0].legend(loc="lower left")
ax[1].plot(nn, -np.cumsum(np.log2(probs)), color=BLUE)
ax[1].set_xlabel("number of events"); ax[1].set_ylabel("total surprise (bits)")
ax[1].set_title("…sums of logs do not")
save(fig, "explainers", "logarithms", "fig_logs_underflow.png")
