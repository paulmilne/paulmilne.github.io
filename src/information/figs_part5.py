"""Figures for Information, Part 5: The Free Energy Principle."""
import numpy as np
import matplotlib.pyplot as plt
from common import save, BLUE, ORANGE, PURPLE, GREY, GREEN

S, SL = "information", "part-5-free-energy"
rng = np.random.default_rng(2)

# ---- Figure 1: free energy bounds surprise -----------------------------------------------------------
# Hidden cause s ~ N(0, sp^2); observation o = s + N(0, so^2). Observed o = 2.
sp, so, o = 1.0, 0.7, 2.0
post_v = 1 / (1 / sp ** 2 + 1 / so ** 2); post_m = post_v * o / so ** 2
surprise = 0.5 * np.log(2 * np.pi * (sp ** 2 + so ** 2)) + o ** 2 / (2 * (sp ** 2 + so ** 2))


def F(m, v):
    # E_q[-ln p(o|s) - ln p(s)] - H[q], q = N(m, v)
    e_lik = 0.5 * np.log(2 * np.pi * so ** 2) + ((o - m) ** 2 + v) / (2 * so ** 2)
    e_pri = 0.5 * np.log(2 * np.pi * sp ** 2) + (m ** 2 + v) / (2 * sp ** 2)
    Hq = 0.5 * np.log(2 * np.pi * np.e * v)
    return e_lik + e_pri - Hq


fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
ms = np.linspace(-1, 3, 300)
for v, c in [(post_v, BLUE), (post_v * 3, PURPLE), (post_v / 3, ORANGE)]:
    ax[0].plot(ms, F(ms, v), color=c, label=f"F(m, v), v = {v / post_v:.2g} × posterior variance")
ax[0].axhline(surprise, color="k", ls="--", lw=1, label=f"surprise −ln p(o) = {surprise:.2f} nats")
ax[0].axvline(post_m, color=GREY, ls=":", lw=1)
ax[0].set_xlabel("mean m of the belief q(s)"); ax[0].set_ylabel("nats"); ax[0].set_ylim(surprise - .2, surprise + 4)
ax[0].set_title("Free energy ≥ surprise, touching at the true posterior"); ax[0].legend(fontsize=7, loc="upper center")

M, LV = np.meshgrid(np.linspace(-0.5, 2.5, 200), np.linspace(-3.5, 1, 200))
Z = F(M, np.exp(LV)) - surprise
cs = ax[1].contourf(M, LV, Z, levels=np.r_[0, 0.05, 0.1, 0.25, 0.5, 1, 2, 4, 8], cmap="Blues_r")
ax[1].plot(post_m, np.log(post_v), "*", color=ORANGE, ms=12, label="exact posterior: F − surprise = KL = 0")
ax[1].set_xlabel("mean m"); ax[1].set_ylabel("ln variance of q"); ax[1].legend(fontsize=8, loc="upper left")
ax[1].set_title("F − surprise = KL(q ‖ posterior)"); fig.colorbar(cs, ax=ax[1], label="nats")
save(fig, S, SL, "fig_free_energy_bound.png")

# ---- Figure 2: active inference as homeostasis --------------------------------------------------------
# World: body temperature T relaxes to the environment and is raised by action a (heating/cooling effort).
# Agent: generative model p(o|s) = N(s, so^2), prior over s = N(T*, ss^2) encodes the preferred temperature.
# Perception: dm/dt = -dF/dm. Action: da/dt = -dF/da = -(do/da) dF/do with do/da > 0.
dt, steps = 0.05, 2400
Tstar, ss, so2 = 37.0, 0.5, 0.3
lam, ka, km = 0.5, 2.0, 4.0
T, m, a = 37.0, 37.0, lam * (37.0 - 20.0)       # start at equilibrium with environment at 20
env = np.where(np.arange(steps) * dt < 40, 20.0, 5.0)        # a cold snap at t = 40
env[np.arange(steps) * dt >= 80] = 20.0
rec = []
for k in range(steps):
    ob = T + so2 * rng.standard_normal()
    dFdm = (m - ob) / so2 ** 2 + (m - Tstar) / ss ** 2
    dFdo = (ob - m) / so2 ** 2
    m -= km * dt * dFdm * so2 ** 2                 # scaled gradient steps
    a -= ka * dt * dFdo * so2 ** 2
    T += dt * (-lam * (T - env[k]) + a)
    Fk = 0.5 * (ob - m) ** 2 / so2 ** 2 + 0.5 * (m - Tstar) ** 2 / ss ** 2
    rec.append((k * dt, T, m, a, Fk, env[k]))
rec = np.array(rec)

# the same world with a purely proportional controller of the same initial gain, for comparison
Tp = 37.0; recp = []
for k in range(steps):
    ap = lam * (37.0 - 20.0) + 2.0 * (Tstar - Tp)
    Tp += dt * (-lam * (Tp - env[k]) + ap); recp.append(Tp)

fig, ax = plt.subplots(3, 1, figsize=(9, 6.2), sharex=True)
ax[0].plot(rec[:, 0], rec[:, 1], color=BLUE, label="body temperature T (active inference)")
ax[0].plot(rec[:, 0], recp, color=GREY, lw=1, ls="--", label="proportional control, for comparison")
ax[0].plot(rec[:, 0], rec[:, 2], color=PURPLE, lw=.8, alpha=.8, label="agent's belief m")
ax[0].axhline(Tstar, color="k", ls=":", lw=1); ax[0].set_ylabel("°C"); ax[0].legend(fontsize=7.5, loc="lower right")
ax[0].set_title("A cold snap from t = 40 to t = 80: the environment falls from 20 °C to 5 °C")
ax[1].plot(rec[:, 0], rec[:, 3], color=ORANGE); ax[1].set_ylabel("action a (heating)")
ax[2].plot(rec[:, 0], rec[:, 4], color=GREEN, lw=.6); ax[2].set_yscale("log"); ax[2].set_ylabel("free energy (nats + const)")
ax[2].set_xlabel("time")
for a_ in ax: [a_.axvline(v, color=GREY, ls=":", lw=1) for v in (40, 80)]
save(fig, S, SL, "fig_active_inference.png")
cold = (rec[:, 0] > 60) & (rec[:, 0] < 80)
print("mean T during late cold snap: active inference %.2f, proportional %.2f" % (rec[cold, 1].mean(), np.array(recp)[cold].mean()))
