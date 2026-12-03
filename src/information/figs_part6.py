"""Figures for Information, Part 6: Maxwell's Demon and the Cost of a Bit."""
import numpy as np
import matplotlib.pyplot as plt
from common import save, BLUE, ORANGE, PURPLE, GREY, GREEN

S, SL = "information", "part-6-maxwells-demon"
rng = np.random.default_rng(4)


def h(e):
    e = np.clip(e, 1e-12, 1 - 1e-12); return -(e * np.log(e) + (1 - e) * np.log(1 - e))


# ---- Figure 1: the Szilard engine with an imperfect demon -----------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
eps = np.linspace(0, 0.5, 101)
ax[0].plot(eps, (np.log(2) - h(eps)) / np.log(2), color=BLUE, lw=2, label=r"optimal protocol: $kT\,I = kT[\ln 2 - h(\epsilon)]$")
ax[0].plot(eps, np.maximum((1 - eps) * np.log(2) + eps * np.log(2 * 0.01), -2) / np.log(2), color=ORANGE, ls="--",
           label="expand to 99% regardless of error")
# Monte Carlo of the optimal protocol
mc = []
for e in [0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5]:
    n = 200000; left = rng.random(n) < .5; correct = rng.random(n) > e
    said_left = np.where(correct, left, ~left)
    v = 1 - e if e < .5 else .5                     # volume fraction given to the side the demon reports
    with np.errstate(divide="ignore"):
        W = np.where(said_left == left, np.log(2 * v), np.log(2 * (1 - v)))
    mc.append((e, W.mean() / np.log(2)))
mc = np.array(mc)
ax[0].plot(mc[:, 0], mc[:, 1], "o", color=PURPLE, label="simulated cycles (200,000 each)")
ax[0].axhline(0, color=GREY, lw=.8)
ax[0].set_xlabel("probability ε the demon misreads the side"); ax[0].set_ylabel("work per cycle (units of kT ln 2)")
ax[0].set_ylim(-1, 1.1); ax[0].set_title("Szilard engine: work is bounded by information"); ax[0].legend(fontsize=7.5, loc="lower left")

T = np.linspace(1, 400, 200); k = 1.380649e-23
ax[1].plot(T, k * T * np.log(2) * 1e21, color=BLUE)
ax[1].axvline(300, color=GREY, ls=":"); ax[1].text(305, 0.6, f"300 K: {k*300*np.log(2):.2e} J\n= {k*300*np.log(2)/1.602e-19*1000:.1f} meV per bit", fontsize=8)
ax[1].axvline(4.2, color=GREY, ls=":"); ax[1].text(10, 3.4, "liquid helium, 4.2 K", fontsize=8, color=GREY)
ax[1].set_xlabel("temperature (K)"); ax[1].set_ylabel(r"$kT\ln 2$  (×10⁻²¹ J)"); ax[1].set_title("Landauer's bound: the minimum heat to erase one bit")
save(fig, S, SL, "fig_szilard.png")


# ---- Figure 2: erasing a bit in a double well, Langevin simulation ----------------------------------
def protocol(t, tau, b_hi=10.0, b_lo=0.4, F=3.0):
    """Barrier height b(t) and tilt f(t) for U = b (x^2 - 1)^2 - f x. Four equal phases."""
    s = t / tau
    if s < .25:  b, f = b_hi + (b_lo - b_hi) * (s / .25), 0.0
    elif s < .5: b, f = b_lo, F * (s - .25) / .25
    elif s < .75: b, f = b_lo + (b_hi - b_lo) * (s - .5) / .25, F
    else:        b, f = b_hi, F * (1 - (s - .75) / .25)
    return b, f


def erase(tau, n=4000, dt=2e-3):
    x = np.where(rng.random(n) < .5, -1.0, 1.0) + 0.2 * rng.standard_normal(n)
    # equilibrate in the initial double well
    for _ in range(2000):
        x += -(4 * 10.0 * x * (x ** 2 - 1)) * dt + np.sqrt(2 * dt) * rng.standard_normal(n)
    W = np.zeros(n); steps = int(tau / dt)
    b0, f0 = protocol(0, tau)
    for i in range(steps):
        t = i * dt
        b1, f1 = protocol(t + dt, tau)
        W += (b1 - b0) * (x ** 2 - 1) ** 2 - (f1 - f0) * x          # work = change in U at fixed x
        b0, f0 = b1, f1
        x += -(4 * b0 * x * (x ** 2 - 1) - f0) * dt + np.sqrt(2 * dt) * rng.standard_normal(n)
    return W, (x > 0).mean()


taus = [2, 5, 10, 25, 50, 100, 200]
res = []
for tau in taus:
    W, succ = erase(tau)
    pf = 1 - succ
    bound = np.log(2) - h(pf)
    res.append((tau, W.mean(), W.std() / np.sqrt(len(W)), succ, bound))
    print(f"tau = {tau:4}: <W> = {W.mean():.3f} kT, success = {succ:.3f}, Landauer bound for this outcome = {bound:.3f} kT")
res = np.array(res)
fig, ax = plt.subplots(1, 3, figsize=(12, 3.5), gridspec_kw={"width_ratios": [1, 0.8, 1.2]})
tt = np.linspace(0, 1, 400); bb, ff = np.array([protocol(t, 1) for t in tt]).T
ax[0].plot(tt, bb, color=BLUE, label="barrier height b(t)"); ax[0].plot(tt, ff, color=ORANGE, label="tilt f(t)")
ax[0].set_xlabel("t / τ"); ax[0].set_ylabel("kT units"); ax[0].set_title("Erasure: lower, tilt, raise, untilt"); ax[0].legend(fontsize=8, loc="upper right")
xs = np.linspace(-1.7, 1.7, 200)
for (b, f), c, lab in zip([(10, 0), (0.4, 0), (0.4, 3), (10, 3)], [GREY, BLUE, ORANGE, PURPLE],
                          ["start: bit is 0 or 1", "barrier lowered", "tilted", "barrier raised: bit is 1"]):
    ax[1].plot(xs, b * (xs ** 2 - 1) ** 2 - f * xs, color=c, lw=1.4, label=lab)
ax[1].set_ylim(-7, 13); ax[1].set_xlabel("position x"); ax[1].set_ylabel("U(x) / kT"); ax[1].set_title("The double well")
ax[1].legend(fontsize=7, loc="upper center")
ax = [ax[0], ax[2]]
ax[1].errorbar(res[:, 0], res[:, 1], yerr=2 * res[:, 2], fmt="o-", color=BLUE, label="mean work, 4,000 Langevin runs")
ax[1].plot(res[:, 0], res[:, 4], "s", color=PURPLE, ms=4, label="Landauer bound for the achieved erasure")
ax[1].axhline(np.log(2), color=ORANGE, ls="--", label="kT ln 2")
tf = np.linspace(5, 200, 100); c = np.polyfit(1 / res[2:, 0], res[2:, 1], 1)
ax[1].plot(tf, c[1] + c[0] / tf, ":", color=GREY, label=f"fit {c[1]:.2f} + {c[0]:.1f}/τ")
ax[1].set_xscale("log"); ax[1].set_xlabel("protocol duration τ"); ax[1].set_ylabel("work (kT)")
ax[1].set_title("Faster erasure costs more: the excess falls like 1/τ"); ax[1].legend(fontsize=7.5, loc="center right")
save(fig, S, SL, "fig_landauer_erasure.png")
