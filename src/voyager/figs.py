import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, Polygon, Wedge
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1, C2, C3, GR, PU, RD = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e'
B = '../../'
P1, P2, P3, P4, EX = B + 'space/voyager-1-grand-tour/', B + 'space/voyager-2-slingshot/', B + 'space/voyager-3-power-and-instruments/', B + 'space/voyager-4-communications/', B + 'explainers/error-correcting-codes/'
from orbits import state, jd, AU
v2 = json.load(open('voyager2.json'))

# ---------------- Part 1: timeline and distance ----------------
fig, ax = plt.subplots(figsize=(9.5, 4.6))
p = np.array(v2['path']); yr = 2000 + (p[:, 0] - 2451545.0) / 365.25
y2 = np.r_[yr, np.arange(1989.66, 2027, 0.1)]; d2 = np.r_[p[:, 1], 30.1 + 3.04 * (np.arange(1989.66, 2027, 0.1) - 1989.65)]
y1 = np.r_[[1977.68, 1979.17, 1980.87], np.arange(1980.9, 2027, 0.1)]; d1 = np.r_[[1.0, 5.3, 9.5], 9.5 + 3.53 * (np.arange(1980.9, 2027, 0.1) - 1980.87)]
ax.plot(y1, d1, color=C2, lw=2, label='Voyager 1'); ax.plot(y2, d2, color=C1, lw=2, label='Voyager 2')
ev = [(1979.17, 5.3, 'V1 Jupiter', C2), (1980.87, 9.5, 'V1 Saturn, Titan', C2), (1979.52, 5.4, 'V2 Jupiter', C1), (1981.65, 9.6, 'V2 Saturn', C1), (1986.07, 19.6, 'V2 Uranus', C1), (1989.65, 30.1, 'V2 Neptune', C1),
      (1990.12, float(np.interp(1990.12, y1, d1)), 'Pale Blue Dot', C2), (2004.96, 94.0, 'V1 termination shock', C2), (2007.67, 84.0, 'V2 termination shock', C1), (2012.65, 121.6, 'V1 heliopause', C2), (2018.85, 119.0, 'V2 heliopause', C1), (2026.88, 172.4, 'V1 one light-day', C2)]
late = [q for q in ev if q[0] > 1990.2]; early = [q for q in ev if q[0] <= 1990.2]
for x, y, t, c in late:
    ax.plot(x, y, 'o', color=c, ms=5); ax.annotate(t, (x, y), xytext=(6, -12 if t.startswith('V2') else 4), textcoords='offset points', fontsize=7.5, color=c)
ins = ax.inset_axes([0.05, 0.42, 0.36, 0.52]); ins.plot(y1, d1, color=C2, lw=2); ins.plot(y2, d2, color=C1, lw=2); ins.set_xlim(1977.5, 1991); ins.set_ylim(0, 45)
offs = {'V1 Jupiter': (-8, 12), 'V1 Saturn, Titan': (-14, 12), 'V2 Jupiter': (6, -10), 'V2 Saturn': (6, -10), 'V2 Uranus': (6, -8), 'V2 Neptune': (6, -8), 'Pale Blue Dot': (-62, 6)}
for x, y, t, c in early:
    ins.plot(x, y, 'o', color=c, ms=4); ins.annotate(t, (x, y), xytext=offs.get(t, (4, 4)), textcoords='offset points', fontsize=7, color=c)
ins.tick_params(labelsize=7); ins.set_title('the planetary years', fontsize=8)
ax.set_xlabel('year'); ax.set_ylabel('distance from the Sun (AU)'); ax.set_xlim(1977, 2030); ax.set_ylim(0, 185); ax.legend(loc='lower right')
ax.set_title('Two spacecraft, 49 years (distances after the last planet approximated as straight lines)', fontsize=9.5)
fig.tight_layout(); fig.savefig(P1 + 'fig_timeline.png'); plt.close(fig)

# ---------------- Part 2: trajectory, speed vs distance, launch windows ----------------
fig, axs = plt.subplots(1, 2, figsize=(11, 5), gridspec_kw=dict(width_ratios=[1, 1.15]))
ax = axs[0]; cols = {'earth': '#3a86ff', 'jupiter': '#c97b3c', 'saturn': '#c9a43c', 'uranus': '#5bc0be', 'neptune': '#3a5ba0'}
for pl, pts in v2['planets'].items():
    a = np.array(pts) / AU; ax.plot(a[:, 0], a[:, 1], color=cols[pl], lw=.8, alpha=.6)
ax.plot(p[:, 3], p[:, 4], color='k', lw=1.6, label='Voyager 2')
for pl, J, r in v2['enc']:
    ax.plot(r[0], r[1], 'o', color=cols[pl], ms=7, mec='k', mew=.5); yrr = 2000 + (J - 2451545) / 365.25
    ax.annotate(f"{pl.capitalize()}\n{int(yrr)}", (r[0], r[1]), xytext=(6, 4), textcoords='offset points', fontsize=8)
ax.plot(0, 0, '*', color='#f4b400', ms=12); ax.set_aspect('equal'); ax.set_xlabel('x (AU)'); ax.set_ylabel('y (AU)'); ax.set_title('Voyager 2, rebuilt as patched conics', fontsize=10)
ax = axs[1]; ax.plot(p[:, 1], p[:, 2], color='k', lw=1.8, label='Voyager 2 heliocentric speed')
rr = np.linspace(0.9, 32, 300); vesc = np.sqrt(2 * 1.32712440018e11 / (rr * 1.495978707e8)); ax.plot(rr, vesc, '--', color=RD, lw=1.4, label='speed needed to escape the Sun')
for f in json.load(open('voyager2.json'))['flybys']:
    pass
for name, x in (('Jupiter', 5.4), ('Saturn', 10.05), ('Uranus', 19.7)):
    ax.annotate(name, (x, 21.5), ha='center', fontsize=8.5, color='#555')
ax.annotate('Neptune', (30.1, 21.5), ha='center', fontsize=8.5, color='#555')
ax.set_xlabel('distance from the Sun (AU)'); ax.set_ylabel('speed (km/s)'); ax.set_ylim(0, 45); ax.set_xlim(0, 32); ax.legend(fontsize=8.5, loc='upper right')
ax.set_title('Each flyby adds speed; Jupiter alone lifts it above escape', fontsize=10)
fig.tight_layout(); fig.savefig(P2 + 'fig_trajectory.png'); plt.close(fig)

d = sum([json.load(open(f'tour_{a}_{b}.json')) for a, b in [(1950, 1975), (1975, 2000), (2000, 2025), (2025, 2050)]], [])
fig, ax = plt.subplots(figsize=(9.5, 3.8))
x = np.array([q[0] for q in d]); c = np.array([q[1] if (q[1] is not None and q[1] < 50) else np.nan for q in d])
ax.semilogy(x, np.where(np.isnan(c), np.nan, c + 0.05), 'o', color=C1, ms=4)
ax.axhline(1, color=C3, lw=1, ls='--'); ax.text(1951, 1.25, 'about 1 km/s: within reach of a small engine', fontsize=8, color=C3)
ax.set_ylim(0.2, 50); ax.set_xlim(1950, 2050); ax.set_xlabel('launch date'); ax.set_ylabel('engine Δv to stitch the tour (km/s)')
ax.text(2012, 8, 'every other launch date from 1950 to 2050:\nno Earth–Jupiter–Saturn–Uranus–Neptune tour\nwithin 14 years from a Titan-Centaur launch', fontsize=8.5, ha='center', color='#555')
ax.set_title('Searching a century of launch dates for a four-planet tour', fontsize=10)
fig.tight_layout(); fig.savefig(P2 + 'fig_windows.png'); plt.close(fig)

# gravity-assist principle figure: frame change
fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.8))
for ax in axs: ax.set_aspect('equal'); ax.axis('off')
ax = axs[0]; ax.add_patch(Circle((0, 0), 1, fc='#e9eef5', ec='#9ab')); th = np.linspace(-2.2, 2.2, 200); e = 1.6; l = 2.6
r = l / (1 + e * np.cos(th)); ok = r < 8; ax.plot((r * np.cos(th))[ok], (r * np.sin(th))[ok], color=C1, lw=2)
ax.annotate('', xy=(1.0, -3.9), xytext=(2.7, -6.8), arrowprops=dict(arrowstyle='->', color=C1, lw=2)); ax.annotate('', xy=(2.7, 6.8), xytext=(1.0, 3.9), arrowprops=dict(arrowstyle='->', color=C2, lw=2))
ax.text(3, -6.5, 'v∞ in', color=C1); ax.text(3, 6.3, 'v∞ out, same length', color=C2); ax.set_xlim(-3, 8); ax.set_ylim(-7.5, 7.5); ax.set_title("In the planet's frame: only the direction changes", fontsize=9.5)
ax = axs[1]; Vp = np.array([5, 0]); vin = np.array([-2.2, -3.0]); ang = np.radians(100); R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]); vout = R @ vin
def ar(a, b, c, ls='-', lw=2): ax.annotate('', xy=b, xytext=a, arrowprops=dict(arrowstyle='->', color=c, lw=lw, ls=ls))
ar((0, 0), Vp, '#777'); ar(Vp, Vp + vin, C1); ar(Vp, Vp + vout, C2); ar((0, 0), Vp + vin, C1, '--'); ar((0, 0), Vp + vout, C2, '--')
ax.add_patch(Circle(Vp, np.linalg.norm(vin), fill=False, ls=':', ec='#bbb'))
ax.text(2.0, -0.6, 'planet velocity', fontsize=8.5, color='#555'); ax.text(1.2, -2.6, f'before: {np.linalg.norm(Vp+vin):.1f}', color=C1, fontsize=9); ax.text(4.8, 3.5, f'after: {np.linalg.norm(Vp+vout):.1f}', color=C2, fontsize=9)
ax.set_xlim(-0.5, 9); ax.set_ylim(-4.5, 5); ax.set_title("In the Sun's frame: add the planet's velocity", fontsize=9.5)
fig.tight_layout(); fig.savefig(P2 + 'fig_frames.png'); plt.close(fig)

# ---------------- Part 3: power, spacecraft ----------------
pw = json.load(open('power.json')); yy = np.array(pw['years'])
fig, ax = plt.subplots(figsize=(9.5, 4.6))
ax.plot(yy, pw['decay_only'], color=GR, ls='--', lw=1.4, label='plutonium decay alone (half-life 87.7 years)')
ax.plot(yy, pw['P'], color=C2, lw=2.2, label='decay × thermocouple ageing (fitted)')
ax.plot([1977.67, 2008.0], [470, 285], 'ko', ms=5, label='published values: 470 W at launch, ~285 W in 2008')
off = [(1980.1, 'PPS fails'), (1990.1, 'cameras off'), (1998.4, 'IRIS off'), (2007.1, 'PLS off'), (2008.0, 'PRA off'), (2016.3, 'UVS off'), (2025.15, 'CRS off'), (2026.3, 'LECP off')]
for x0, t in off:
    yv = np.interp(x0, yy, pw['P']); ax.plot(x0, yv, 'v', color=C1, ms=6); ax.annotate(t, (x0, yv), xytext=(0, 9), textcoords='offset points', rotation=60, fontsize=7.5, color=C1)
ax.annotate('Voyager 1 switch-offs', (1982, 150), fontsize=8.5, color=C1)
ax.set_xlabel('year'); ax.set_ylabel('electrical power (W)'); ax.set_xlim(1976, 2040); ax.set_ylim(100, 560); ax.legend(fontsize=8, loc='upper right')
fig.tight_layout(); fig.savefig(P3 + 'fig_power.png'); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 6)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-9, 9.5); ax.set_ylim(-6.5, 5.5)
ax.add_patch(Polygon([[np.cos(a) * 1.3, np.sin(a) * 1.3 - 0.8] for a in np.linspace(0, 2 * np.pi, 11)[:-1]], fc='#ddd', ec='#555'))
ax.add_patch(Wedge((0, 3.3), 2.2, 200, 340, width=0.25, fc='#bbb', ec='#555')); ax.plot([0, 0], [0.5, 1.15], color='#555', lw=1.5); ax.plot([0, 0], [1.15, 2.6], color='#555', lw=0.8, ls=':'); ax.text(-8.8, -6.3, 'schematic, not to scale', fontsize=8, color='#777')
ax.plot([1.2, 8.5], [-1.0, -2.8], color='#555', lw=1.2); ax.add_patch(Circle((8.5, -2.8), .15, color='#555'))
ax.plot([-1.2, -5.2], [-1.2, -3.6], color='#555', lw=2)
for i in range(3): ax.add_patch(Rectangle((-5.0 - 1.0 * i, -4.0 - 0.6 * i), 0.8, 0.9, angle=-31, fc='#a33', ec='#611'))
ax.plot([-1.0, -4.5], [-0.3, 1.8], color='#555', lw=2); ax.add_patch(Rectangle((-5.6, 1.6), 1.4, 1.0, fc='#9cf', ec='#357'))
ax.plot([0.4, 0.4], [-2.1, -5.6], color='#555', lw=0.8); ax.plot([0.9, 0.9], [-2.1, -5.3], color='#555', lw=0.8)
lab = [((0, 3.75), 'high-gain antenna, 3.7 m (X and S band)'), ((3.9, 0.2), 'ten-sided bus: computers,\nradio, tape recorder'), ((8.4, -2.4), 'magnetometers on\na 13 m boom'),
       ((-6.0, -6.2), 'three plutonium RTGs'), ((-5.0, 3.0), 'scan platform: cameras,\nIR, UV, photopolarimeter'), ((3.6, -5.0), 'planetary radio and\nplasma wave antennas (10 m)')]
for (x, y), t in lab: ax.text(x, y, t, ha='center', fontsize=8.5)
ax.text(-8.8, 4.9, 'cosmic ray, low-energy particle and plasma\ninstruments sit on the science boom with the scan platform', fontsize=8, color='#555')
fig.tight_layout(); fig.savefig(P3 + 'fig_spacecraft.png'); plt.close(fig)

# ---------------- Part 4: link budget vs distance, BER ----------------
c0 = 299792458.0; k = 1.380649e-23; lam = c0 / 8.4205e9
def rate(dAU, Gr_dB, T=22, req=2.5, margin=3.0, Pt=18.0, Gt_dB=48.2, L=3.0):
    Pr = Pt * 10 ** ((Gt_dB + Gr_dB - L) / 10) * (lam / (4 * np.pi * dAU * 1.495978707e11)) ** 2
    return Pr / (k * T) / 10 ** ((req + margin) / 10)
dd = np.logspace(0, 2.4, 200)
fig, ax = plt.subplots(figsize=(9, 4.8))
for G, lab_, col, T in ((72.7, '64 m dish (1979–1987)', GR, 25), (73.6, '70 m dish (from 1988)', C1, 22), (73.6 + 5.6, '70 m + 34 m pair + VLA (Neptune)', C3, 22)):
    ax.loglog(dd, rate(dd, G, T), color=col, lw=1.8, label=lab_)
act = [(4.53, 115200, 'Jupiter 1979\n115.2 kbit/s'), (10.39, 44800, 'Saturn 1981\n44.8 kbit/s'), (19.82, 29900, 'Uranus 1986\n29.9 kbit/s'), (29.58, 21600, 'Neptune 1989\n21.6 kbit/s'), (173.1, 160, 'one light-day 2026\n160 bit/s')]
for x0, r0, t in act: ax.plot(x0, r0, 'o', color=C2, ms=7, mec='k', mew=.5); ax.annotate(t, (x0, r0), xytext=(6, 4), textcoords='offset points', fontsize=7.5)
ax.set_xlabel('distance from Earth (AU)'); ax.set_ylabel('data rate (bit/s)'); ax.set_ylim(30, 1e6); ax.legend(fontsize=8, loc='lower left')
ax.set_title('An 18 W transmitter, a 3.7 m dish and the Deep Space Network: the inverse-square law in action', fontsize=9.5)
fig.tight_layout(); fig.savefig(P4 + 'fig_rates.png'); plt.close(fig)

e = json.load(open('ecc.json')); EB = np.array(e['EbN0'])
def clean(v): return np.array([np.nan if (x is None or x <= 0) else x for x in v])
for path in (P4, EX):
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    ax.semilogy(EB, e['uncoded'], color='k', lw=2, label='uncoded')
    ax.semilogy(EB, clean(e['hamming']), 'o-', color=GR, ms=3.5, label='Hamming (7,4), hard decisions')
    ax.semilogy(EB, clean(e['golay']), 's-', color=PU, ms=3.5, label='Golay (24,12), hard decisions')
    ax.semilogy(EB, clean(e['conv']), 'o-', color=C1, ms=3.5, lw=2, label='convolutional k = 7, rate ½, soft Viterbi')
    rs = clean(e['rs_conv']); rs[rs < 1e-12] = np.nan
    ax.semilogy(EB + 10 * np.log10(255 / 223), rs, 'o-', color=C2, ms=3.5, lw=2, label='Reed–Solomon (255,223) + convolutional')
    ax.axvline(0.19, color=RD, ls='--', lw=1.2); ax.text(0.3, 2e-8, 'Shannon limit for\nrate ½ (0.19 dB)', color=RD, fontsize=8)
    ax.set_ylim(1e-8, 0.5); ax.set_xlim(-0.2, 11); ax.set_xlabel('Eb/N0, energy per information bit ÷ noise density (dB)'); ax.set_ylabel('bit error rate after decoding'); ax.legend(fontsize=8, loc='upper right')
    fig.tight_layout(); fig.savefig(path + 'fig_ber.png'); plt.close(fig)
print('ok')
