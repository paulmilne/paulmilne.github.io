"""Figures for the transfer functions and stability explainer."""
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3'
OUT='../../explainers/transfer-functions-and-stability/'

# 1. pole positions and impulse responses
fig = plt.figure(figsize=(11.5, 4.6)); ax = fig.add_axes([0.06, 0.12, 0.36, 0.78])
poles = [(-1.5, 0, C1), (-0.3, 0, C3), (0.25, 0, C2), (-0.3, 2.5, C1), (0, 2.5, PU), (0.15, 2.5, C2)]
ax.axvline(0, color='k', lw=0.8); ax.axhline(0, color='k', lw=0.8); ax.axvspan(0, 1, color=C2, alpha=0.06); ax.axvspan(-2, 0, color=C3, alpha=0.05)
for k, (a, b, c) in enumerate(poles):
    ax.plot(a, b, 'x', color=c, ms=10, mew=2.5)
    if b: ax.plot(a, -b, 'x', color=c, ms=10, mew=2.5)
    ax.text(a + 0.06, b + 0.25, str(k + 1), fontsize=9, color=c, fontweight='bold')
ax.set_xlim(-2, 0.6); ax.set_ylim(-3.2, 3.6); ax.set_xlabel('Re s (decay or growth rate)'); ax.set_ylabel('Im s (frequency)')
ax.text(-1.95, 3.25, 'stable: left half-plane', color=C3, fontsize=9); ax.text(0.03, 3.25, 'unstable', color=C2, fontsize=9)
ax.set_title('Poles in the complex s-plane', fontsize=10)
t = np.linspace(0, 12, 600)
for k, (a, b, c) in enumerate(poles):
    axi = fig.add_axes([0.5 + (k % 3) * 0.17, 0.55 - (k // 3) * 0.43, 0.14, 0.33])
    y = np.exp(a * t) * (np.cos(b * t) if b else 1); axi.plot(t, y, color=c); axi.set_ylim(-3, 3); axi.set_xticks([]); axi.set_yticks([])
    axi.set_title(f'{k + 1}: s = {a}' + (f' ± {b}j' if b else ''), fontsize=8.5); axi.axhline(0, color=GR, lw=0.6)
fig.savefig(OUT + 'fig_poles.png'); plt.close(fig)

# 2. feedback with delay: step responses and Nyquist plots
def sim(K, tau, Ki=0.0, T=30, dt=0.002):
    # plant 1/((s+1)(0.5 s+1)) as x1' = -x1 + u, x2' = 2(x1 - x2); y = x2; controller u = K e(t - tau) + Ki * int e
    n = int(T / dt); d = int(round(tau / dt)); x1 = x2 = z = 0.0; ys = np.zeros(n); es = np.zeros(n + d + 1)
    for i in range(n):
        e = 1.0 - x2; es[i + d] = e; z += e * dt
        u = K * es[i] + Ki * z
        x1 += dt * (-x1 + u); x2 += dt * 2 * (x1 - x2); ys[i] = x2
    return np.arange(n) * dt, ys
L = lambda w, K, tau, Ki=0: (K + Ki / (1j * w)) * np.exp(-1j * w * tau) / ((1j * w + 1) * (0.5j * w + 1))
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4))
w = np.logspace(-2, 2, 3000)
for K, col in [(1, C3), (3, C1), (6, C2)]:
    t, y = sim(K, 0.3); ax[0].plot(t, y, color=col, label=f'K = {K}')
    Lw = L(w, K, 0.3); ax[1].plot(Lw.real, Lw.imag, color=col, label=f'K = {K}'); ax[1].plot(Lw.real, -Lw.imag, color=col, ls=':', lw=0.8)
ax[0].axhline(1, color='k', ls='--', lw=0.8); ax[0].set_xlabel('time'); ax[0].set_ylabel('output y'); ax[0].set_ylim(-0.5, 2.2); ax[0].legend(fontsize=8.5, loc='lower right', framealpha=1, frameon=True)
ax[0].set_title('Step response, proportional control, delay 0.3', fontsize=10)
ax[1].plot(-1, 0, 'o', color='k'); ax[1].annotate('−1', (-1, 0), xytext=(-12, 8), textcoords='offset points')
ax[1].set_xlim(-3, 6.5); ax[1].set_ylim(-4, 2.5); ax[1].set_aspect('equal'); ax[1].set_xlabel('Re L(jω)'); ax[1].set_ylabel('Im L(jω)'); ax[1].legend(fontsize=8.5, loc='lower right')
ax[1].set_title('Nyquist plots: K = 6 encircles −1, so the loop is unstable', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_feedback.png'); plt.close(fig)

# 3. steady-state error: P vs PI (final value theorem)
fig, ax = plt.subplots(figsize=(8, 3.4))
for K, Ki, col, lab in [(2, 0, C2, 'P only, K = 2: error 1/(1+2) = 0.33 remains'), (2, 1.0, C1, 'PI, K = 2, Kᵢ = 1: error → 0')]:
    t, y = sim(K, 0.0, Ki, T=20); ax.plot(t, y, color=col, label=lab)
ax.axhline(1, color='k', ls='--', lw=0.8); ax.set_xlabel('time'); ax.set_ylabel('output'); ax.legend(fontsize=8.5, loc='lower right')
ax.set_title('An integrator in the loop removes steady-state error to a step', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_integral.png'); plt.close(fig)

# critical gain with delay 0.3 from the Nyquist plot (phase crossover)
from scipy.optimize import brentq
ph = lambda w, tau: np.angle(L(w, 1, tau)) if False else (-w * tau - np.arctan(w) - np.arctan(0.5 * w))
for tau in (0.0, 0.3, 1.0):
    if tau == 0: print('tau 0: never crosses -180 (second-order plant), any K stable'); continue
    wc = brentq(lambda w: ph(w, tau) + np.pi, 0.01, 50); print(f'tau {tau}: phase crossover w={wc:.3f}, critical K={1/abs(L(wc,1,tau)):.3f}')
