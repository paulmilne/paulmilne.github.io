import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
TB, PC = '../../explainers/two-body-problem/', '../../explainers/patched-conics/'
d = json.load(open('twobody.json'))
# conic family: start at r = 1 on x axis, velocity perpendicular, speeds from 0.6 to 1.6 (circular 1, escape 1.414)
fig, ax = plt.subplots(figsize=(8, 6))
for v, c, lab in ((0.6, C1, 'ellipse, e = 0.64'), (0.85, C1, 'ellipse, e = 0.28'), (1.0, C3, 'circle, e = 0'), (1.2, C1, 'ellipse, e = 0.44'), (np.sqrt(2), PU, 'parabola, e = 1 (escape speed)'), (1.6, C2, 'hyperbola, e = 1.56')):
    h = v; e = h * h - 1; p = h * h; nu = np.linspace(-np.pi, np.pi, 2000)
    if e >= 1: lim = np.arccos(-1 / e) - 1e-3 if e > 1 else np.pi - 0.05; nu = np.linspace(-lim, lim, 2000)
    r = p / (1 + e * np.cos(nu)); ok = r < 9; x, y = (r * np.cos(nu))[ok], (r * np.sin(nu))[ok]
    if e < 0: x, y = -x, -y   # periapsis on the other side
    e_lab = abs(e)
    ax.plot(x if e >= 0 else -x, y if e >= 0 else -y, color=c, lw=1.6 if c != C1 else 1.1, label=f'v = {v:.2f}: {lab}')
ax.plot(0, 0, 'o', color='#f4b400', ms=12, mec='k', mew=.5); ax.plot(1, 0, 'ko', ms=4); ax.annotate('start here, moving straight up', (1, 0), xytext=(1.2, -0.5), fontsize=8.5)
ax.set_aspect('equal'); ax.set_xlim(-5.5, 3); ax.set_ylim(-3.6, 3.6); ax.legend(fontsize=8, loc='upper left'); ax.set_title('Same starting point, different speeds: every orbit is a conic with the central body at a focus', fontsize=9.5)
fig.tight_layout(); fig.savefig(TB + 'fig_conics.png'); plt.close(fig)
# equal areas
fig, ax = plt.subplots(figsize=(7.5, 4.6)); e = 0.6; a = 1; b = a * np.sqrt(1 - e * e); n = 1
E = np.linspace(0, 2 * np.pi, 400); ax.plot(a * (np.cos(E) - e), b * np.sin(E), color='k', lw=1.2)
def pos(M):
    Ek = M
    for _ in range(50): Ek = Ek - (Ek - e * np.sin(Ek) - M) / (1 - e * np.cos(Ek))
    return a * (np.cos(Ek) - e), b * np.sin(Ek)
for M0, c in ((-0.35, C1), (np.pi - 0.35, C2)):
    Ms = np.linspace(M0, M0 + 0.7, 60); pts = [(0, 0)] + [pos(M) for M in Ms]
    ax.add_patch(Polygon(pts, fc=c, alpha=.35, ec=c))
ax.plot(0, 0, 'o', color='#f4b400', ms=11, mec='k', mew=.5); ax.set_aspect('equal'); ax.axis('off')
ax.text(-0.95, 0.95, 'equal times, equal areas:\nfast near the focus, slow far away', fontsize=9)
fig.tight_layout(); fig.savefig(TB + 'fig_areas.png'); plt.close(fig)
# energy drift
fig, ax = plt.subplots(figsize=(8, 3.8)); orb = np.arange(len(d['rk4']))
ax.plot(orb, np.array(d['rk4']) * 100, color=C2, lw=1.6, label='Runge–Kutta 4: energy drifts steadily')
ax.plot(orb, np.array(d['leapfrog']) * 100, color=C1, lw=1.6, label='leapfrog (symplectic): error stays bounded')
ax.axhline(0, color='k', lw=.6); ax.set_xlabel('orbits'); ax.set_ylabel('energy error (%)'); ax.legend(fontsize=8.5)
ax.set_title(f"An eccentric orbit (e = 0.6), {d['steps_per_orbit']} fixed steps per orbit, 1,500 orbits", fontsize=9.5)
fig.tight_layout(); fig.savefig(TB + 'fig_integrators.png'); plt.close(fig)
# Pythagorean three-body
t = np.array(d['pyth_t']); A, B = np.array(d['pyth'][0]), np.array(d['pyth'][1])
fig, axs = plt.subplots(1, 3, figsize=(11, 3.9))
cols = [C1, C2, C3]
for k, (ax, Y, title) in enumerate(((axs[0], A, 'masses 3, 4, 5 released from rest'), (axs[1], B, 'mass 3 moved by one part in a million'))):
    for i in range(3): ax.plot(Y[:, 2 * i], Y[:, 2 * i + 1], color=cols[i], lw=.6)
    ax.set_aspect('equal'); ax.set_xlim(-6, 6); ax.set_ylim(-8, 8); ax.set_title(title, fontsize=9.5); ax.set_xticks([]); ax.set_yticks([])
sep = np.linalg.norm(A - B, axis=1); axs[2].semilogy(t, sep + 1e-12, color='k', lw=1.2); axs[2].set_xlabel('time'); axs[2].set_ylabel('difference between the two runs')
axs[2].set_title('a tiny change grows exponentially', fontsize=9.5)
fig.tight_layout(); fig.savefig(TB + 'fig_threebody.png'); plt.close(fig)

# ---------------- patched conics ----------------
muS, muE, D = 1.32712440018e11, 3.986004418e5, 1.496e8
r = np.logspace(4, 7.3, 300)
R1 = (2 * muS * r / D ** 3) / (muE / r ** 2); R2 = (muE / r ** 2) / (muS / (D - r) ** 2)
rsoi = D * (muE / muS) ** 0.4
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.loglog(r, R1, color=C1, lw=2, label="Earth-centred: Sun's tidal pull ÷ Earth's pull")
ax.loglog(r, R2, color=C2, lw=2, label="Sun-centred: Earth's pull ÷ Sun's pull")
ax.axvline(rsoi, color='k', ls='--', lw=1); ax.text(rsoi * 1.1, 2e2, f'Laplace sphere of influence\n{rsoi/1e3:,.0f} thousand km', fontsize=8.5)
ax.axvline(384400, color=GR, ls=':', lw=1); ax.text(384400 * 0.55, 1e-5, "Moon's orbit", fontsize=8, color=GR, rotation=90)
ax.set_xlabel('distance from Earth (km)'); ax.set_ylabel('perturbation ÷ main attraction'); ax.set_ylim(1e-7, 1e4); ax.legend(fontsize=8.5, loc='lower right')
ax.set_title('Inside the sphere, treat the Sun as a small perturbation on Earth; outside, the reverse', fontsize=9.5)
fig.tight_layout(); fig.savefig(PC + 'fig_soi.png'); plt.close(fig)
pk = json.load(open('porkchop.json')); L = np.array(pk['L']); Aa = np.array(pk['A']); C3m = np.array(pk['C3']); C3m[C3m < 0] = np.nan
import datetime
def todate(j): return datetime.datetime(2000, 1, 1, 12) + datetime.timedelta(days=float(j - 2451545.0))
fig, ax = plt.subplots(figsize=(8.5, 5.6)); X = [todate(x) for x in L]; Yd = [todate(y) for y in Aa]
cs = ax.contour(X, Yd, C3m, levels=[9.5, 10, 11, 12.5, 15, 20, 25, 30, 40], cmap='viridis'); ax.clabel(cs, fontsize=7, fmt='%g')
k = np.nanargmin(C3m); i, j = np.unravel_index(k, C3m.shape); ax.plot(X[j], Yd[i], 'r*', ms=12); ax.annotate(f'C3 = {C3m[i, j]:.1f} km²/s²\nlaunch {X[j]:%d %b %Y}\narrive {Yd[i]:%d %b %Y}', (X[j], Yd[i]), xytext=(10, 10), textcoords='offset points', fontsize=8.5)
for tof in (150, 200, 250, 300, 350, 400):
    ax.plot(X, [todate(x + tof) for x in L], color=GR, lw=.5, ls=':'); 
ax.set_xlabel('launch date'); ax.set_ylabel('arrival date'); ax.set_title('Earth to Mars, the 2026 window: launch energy C3 (km²/s²), dotted lines every 50 days of flight', fontsize=9.5)
ax.set_ylim(Yd[0], Yd[-1]); fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(PC + 'fig_porkchop.png'); plt.close(fig)
# three phases schematic
fig, ax = plt.subplots(figsize=(9.5, 5.6)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.9, 1.9); ax.set_ylim(-1.7, 1.62)
th = np.linspace(0, 2 * np.pi, 300); ax.plot(np.cos(th), np.sin(th), color=GR, lw=.6); ax.plot(1.52 * np.cos(th), 1.52 * np.sin(th), color=GR, lw=.6)
a = (1 + 1.52) / 2; e = (1.52 - 1) / (1.52 + 1); nu = np.linspace(0, np.pi, 200); rr = a * (1 - e * e) / (1 + e * np.cos(nu))
ax.plot(-rr * np.cos(nu) * -1, rr * np.sin(nu) * -1 * -1, color=C1, lw=2)
ax.plot(0, 0, 'o', color='#f4b400', ms=12, mec='k', mew=.5); ax.add_patch(Circle((1, 0), .16, fill=False, ls='--', ec=C2)); ax.add_patch(Circle((-1.52, 0), .16, fill=False, ls='--', ec=C2))
ax.plot(1, 0, 'o', color='#3a86ff', ms=7); ax.plot(-1.52, 0, 'o', color='#c1440e', ms=6)
ax.text(1.18, -0.25, '1. departure hyperbola\ninside Earth\'s sphere\nof influence', fontsize=8.5, color=C2)
ax.text(-0.45, 0.55, '2. heliocentric ellipse\n(the Sun only)', fontsize=8.5, color=C1)
ax.text(-1.88, -0.4, '3. arrival hyperbola\ninside Mars\'s sphere', fontsize=8.5, color=C2)
ax.text(-1.85, -1.65, 'spheres of influence enlarged for clarity; at their true size they would be dots', fontsize=8, color='#777')
fig.tight_layout(); fig.savefig(PC + 'fig_phases.png'); plt.close(fig)
print('ok')
