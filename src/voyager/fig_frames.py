"""Clearer change-of-frame figure for Voyager Part 2, using Voyager 2's Jupiter flyby numbers."""
import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Arc
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
mu, RJ, vinf, Vp = 1.26686534e8, 71492.0, 7.88, 12.74
rp = 9.7 * RJ; e = 1 + rp * vinf ** 2 / mu; delta = 2 * np.arcsin(1 / e)
thin = np.radians(-131.0); thout = thin + delta
uin = np.array([np.cos(thin), np.sin(thin)]); uout = np.array([np.cos(thout), np.sin(thout)])
p = (uin - uout) / np.linalg.norm(uin - uout); q = np.array([-p[1], p[0]]); q = q if q @ uin > 0 else -q
a = -mu / vinf ** 2; n = np.sqrt(mu / (-a) ** 3)
def pos(t):   # planet-frame position at time t from periapsis (s), hyperbolic Kepler
    F = np.arcsinh(n * t / e)
    for _ in range(60): F -= (e * np.sinh(F) - F - n * t) / (e * np.cosh(F) - 1)
    nu = 2 * np.arctan(np.sqrt((e + 1) / (e - 1)) * np.tanh(F / 2)); r = a * (1 - e * np.cosh(F))
    return r * (np.cos(nu) * p + np.sin(nu) * q)
T = np.linspace(-6, 6, 1201) * 86400; P = np.array([pos(t) for t in T]) / RJ
hin = np.array([Vp, 0]) + vinf * uin; hout = np.array([Vp, 0]) + vinf * uout

fig, axs = plt.subplots(1, 3, figsize=(15, 5.4), gridspec_kw=dict(width_ratios=[1, 1.15, 1.15]))
def arr(ax, a_, b_, c, lw=2.2, ls='-', ms=14): ax.annotate('', xy=b_, xytext=a_, arrowprops=dict(arrowstyle='-|>', color=c, lw=lw, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=ms))
# ---- panel 1: planet frame ----
ax = axs[0]; ax.set_aspect('equal'); ax.axis('off'); L = 32
ax.add_patch(Circle((0, 0), 1, color='#c97b3c')); ok = np.linalg.norm(P, axis=1) < 1.35 * L; ax.plot(P[ok, 0], P[ok, 1], color='k', lw=1.6)
def at(R0, sgn):
    k = np.argmin(np.abs(np.linalg.norm(P, axis=1) - R0) + ((T > 0) if sgn < 0 else (T < 0)) * 1e9); return P[k]
a0 = at(24, -1); arr(ax, a0, a0 + 9 * uin, C1, 2.6, ms=16); ax.text(a0[0] - 16, a0[1] - 3, f'arrives\n{vinf:.1f} km/s', color=C1, fontsize=10)
b0 = at(20, 1); arr(ax, b0, b0 + 9 * uout, C2, 2.6, ms=16); ax.text(b0[0] + 7, b0[1] - 3, f'leaves\n{vinf:.1f} km/s', color=C2, fontsize=10)
ax.text(-1.0, -3.6, 'Jupiter', fontsize=9, color='#8a4f1f'); ax.text(-30, -26, f'path bent through {np.degrees(delta):.0f}°', fontsize=10)
arr(ax, np.array([-30, -30]), np.array([-18, -30]), GR, 1.8); ax.text(-30, -34, "direction of Jupiter's orbital motion", fontsize=8.5, color='#555')
ax.set_xlim(-L, L); ax.set_ylim(-36, L)
ax.set_title("1. In Jupiter's frame: same speed out as in,\nonly the direction changes", fontsize=10.5)
# ---- panel 2: velocity diagram ----
ax = axs[1]; ax.set_aspect('equal'); ax.grid(alpha=.25)
ax.add_patch(Circle((Vp, 0), vinf, fill=False, ls=':', ec='#999', lw=1.2))
arr(ax, (0, 0), (Vp, 0), GR, 2.6)
arr(ax, (Vp, 0), hin, C1, 2); arr(ax, (Vp, 0), hout, C2, 2)
arr(ax, (0, 0), hin, C1, 2.8, '--'); arr(ax, (0, 0), hout, C2, 2.8, '--')
arr(ax, hin, hout, RD, 1.4, ':', ms=10)
ax.plot(0, 0, 'ko', ms=4); ax.text(-1.4, 0.7, 'Sun', fontsize=9)
from matplotlib.lines import Line2D
hs = [Line2D([], [], color=GR, lw=2.6), Line2D([], [], color=C1, lw=2), Line2D([], [], color=C2, lw=2), Line2D([], [], color=C1, lw=2.8, ls='--'), Line2D([], [], color=C2, lw=2.8, ls='--'), Line2D([], [], color='#999', ls=':')]
ls_ = [f"Jupiter's velocity, {Vp:.1f} km/s", f"approach relative to Jupiter, {vinf:.1f}", f"departure relative to Jupiter, {vinf:.1f}", f"Sun-frame velocity before: {np.linalg.norm(hin):.1f} km/s", f"Sun-frame velocity after: {np.linalg.norm(hout):.1f} km/s", "every possible departure (radius 7.9)"]
ax.legend(hs, ls_, fontsize=8.3, loc='upper left', framealpha=.9, frameon=True)
ax.set_xlim(-2, 23); ax.set_ylim(-9.5, 13); ax.set_xlabel('km/s'); ax.set_ylabel('km/s')
ax.set_title("2. Add Jupiter's own velocity (vectors tip to tail):\nthe same turn becomes a gain of 10 km/s", fontsize=10.5)
# ---- panel 3: Sun frame path over a few weeks ----
ax = axs[2]; ax.set_aspect('equal'); ax.grid(alpha=.25)
T2 = np.linspace(-20, 20, 2001) * 86400; P2 = np.array([pos(t) for t in T2]); J = np.c_[Vp * T2, 0 * T2]; S = (J + P2) / 1e6
ax.plot(J[:, 0] / 1e6, J[:, 1] / 1e6, color='#c97b3c', lw=1.2, ls='--', label="Jupiter's path")
ax.plot(S[:, 0], S[:, 1], color='k', lw=1.8, label="Voyager 2's path")
for td, al in ((-15, .35), (0, 1), (15, .35)):
    k = np.argmin(np.abs(T2 - td * 86400)); ax.add_patch(Circle(J[k] / 1e6, 0.9, color='#c97b3c', alpha=al)); ax.plot(*S[k], 'o', color='k', ms=4, alpha=al)
    ax.text(J[k, 0] / 1e6 - 1.2, -2.6, f'{td:+d} d' if td else 'closest', fontsize=8, color='#8a4f1f')
k0, k1 = 350, 1800
arr(ax, S[k0], S[k0] + (S[k0 + 1] - S[k0]) / np.linalg.norm(S[k0 + 1] - S[k0]) * 3.5, C1, 2); arr(ax, S[k1], S[k1] + (S[k1 + 1] - S[k1]) / np.linalg.norm(S[k1 + 1] - S[k1]) * 3.5, C2, 2)
ax.set_xlabel('million km'); ax.legend(fontsize=8.5, loc='lower left')
ax.set_title("3. Seen from the Sun over 40 days:\nJupiter drags the spacecraft along with it", fontsize=10.5)
fig.tight_layout(); fig.savefig('../../space/voyager-2-slingshot/fig_frames.png', dpi=150); plt.close(fig)
print(np.degrees(delta), np.linalg.norm(hin), np.linalg.norm(hout))
