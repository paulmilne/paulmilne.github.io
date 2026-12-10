"""Pictures of the sweeps behind Koopman's law, for 'Escape and Evasion on Foot'.
A 1 km square, searchers who see anything within 25 m either side (sweep width W = 50 m), a definite-range detector."""
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
plt.rcParams.update({'font.size':10,'figure.dpi':150})
C1,C2,C3,GR='#1f5fa8','#d9622b','#2a9d6f','#888888'
OUT='../../intelligence/escape-on-foot/'
W, G, NS = 0.05, 400, 5                     # sweep width (km), raster cells per side, searchers
ax_ = (np.arange(G) + .5) / G; XX, YY = np.meshgrid(ax_, ax_)
rng = np.random.default_rng(3)

def stamp(path):
    m = np.zeros((G, G), bool); r = W / 2; k = int(np.ceil(r * G)) + 1
    for x, y in path:
        i, j = int(y * G), int(x * G)
        i0, i1, j0, j1 = max(0, i - k), min(G, i + k + 1), max(0, j - k), min(G, j + k + 1)
        m[i0:i1, j0:j1] |= (XX[i0:i1, j0:j1] - x)**2 + (YY[i0:i1, j0:j1] - y)**2 <= r * r
    return m
def densify(P, h=W / 6):
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.hypot(*(b - a)) / h)); out += [a + (b - a) * t for t in np.linspace(0, 1, n + 1)[1:]]
    return np.array(out)

def parallel(c, drift=0.0):
    """Line abreast: lanes W apart, searchers sweep across and back. drift: s.d. (km) of wander off the lane."""
    lanes = int(round(c / W)); paths = [[] for _ in range(NS)]
    for l in range(lanes):
        s = l % NS; y0 = ((l % int(1 / W)) + .5) * W; xs = np.linspace(0, 1, 120)
        if (l // NS) % 2: xs = xs[::-1]
        dev = np.zeros(len(xs))
        if drift:
            for t in range(1, len(xs)): dev[t] = .93 * dev[t - 1] + drift * .37 * rng.standard_normal()
        paths[s].append(np.c_[xs, np.clip(y0 + dev, 0, 1)])
    return [densify(np.vstack(p)) for p in paths if p]
def random_tracks(c):
    L = c / W / NS; paths = []
    for _ in range(NS):
        p = rng.random(2); th = rng.uniform(0, 2 * np.pi); pts = [p.copy()]; step = W / 4
        for _ in range(int(L / step)):
            th += .35 * rng.standard_normal(); p = p + step * np.array([np.cos(th), np.sin(th)])
            for d in range(2):
                if p[d] < 0 or p[d] > 1: p[d] = np.clip(p[d], 0, 1); th = np.pi - th if d == 0 else -th
            pts.append(p.copy())
        paths.append(np.array(pts))
    return paths

cmap = ListedColormap(['#ffffff', '#cfe0f3', '#8fb6e0', '#4a84c4', '#1f4f8a'])
targets = rng.random((60, 2))
def panel(ax, paths, title, show_tracks=True):
    cnt = sum(stamp(p).astype(int) for p in paths)
    ax.imshow(np.minimum(cnt, 4), origin='lower', extent=[0, 1, 0, 1], cmap=cmap, vmin=0, vmax=4, interpolation='nearest')
    if show_tracks:
        for i, p in enumerate(paths): ax.plot(p[:, 0], p[:, 1], color='#333', lw=.45, alpha=.7)
    ix = np.clip((targets * G).astype(int), 0, G - 1); hit = cnt[ix[:, 1], ix[:, 0]] > 0
    ax.plot(*targets[hit].T, 'o', ms=4, color=C3, mec='w', mew=.6); ax.plot(*targets[~hit].T, 'X', ms=6, color=C2, mec='w', mew=.6)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect('equal')
    for s in ax.spines.values(): s.set_color(GR)
    cov = (cnt > 0).mean(); ax.set_title(f"{title}\n{cov:.0%} of the ground seen; {hit.sum()} of {len(hit)} hiders found", fontsize=9)
    return cov

# Figure 1: the same effort (coverage 1) laid down three ways
fig, ax = plt.subplots(1, 3, figsize=(11.5, 4.3))
panel(ax[0], parallel(1.0), 'Perfect parallel sweeps')
panel(ax[1], parallel(1.0, drift=.035), 'Parallel sweeps that wander off line')
panel(ax[2], random_tracks(1.0), 'Random tracks (Koopman)')
fig.legend(handles=[plt.Line2D([], [], marker='o', ls='', color=C3, label='hider seen'), plt.Line2D([], [], marker='X', ls='', color=C2, label='hider missed'),
                    plt.Rectangle((0, 0), 1, 1, color='#cfe0f3', label='seen once'), plt.Rectangle((0, 0), 1, 1, color='#4a84c4', label='seen three or more times'),
                    plt.Rectangle((0, 0), 1, 1, fc='w', ec=GR, label='never seen')], loc='lower center', ncol=5, fontsize=8.5, frameon=False)
fig.tight_layout(rect=[0, .06, 1, 1]); fig.savefig(OUT + 'fig_sweeps.png'); plt.close(fig)

# Figure 2: random tracks as the effort grows
fig, ax = plt.subplots(1, 3, figsize=(11.5, 4.3))
for a, c in zip(ax, (1, 2, 3)):
    cov = panel(a, random_tracks(c), f'Coverage c = {c}: Koopman predicts {1 - np.exp(-c):.0%}', show_tracks=False)
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=cmap(k / 4), ec=GR if k == 0 else None, label=l) for k, l in
                    enumerate(['never seen', 'seen once', 'twice', 'three times', 'four or more'])], loc='lower center', ncol=5, fontsize=8.5, frameon=False)
fig.tight_layout(rect=[0, .06, 1, 1]); fig.savefig(OUT + 'fig_sweeps_more.png'); plt.close(fig)
