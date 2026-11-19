import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'figure.dpi':150})
C1,C2,C3,GR='#1f5fa8','#d9622b','#2a9d6f','#888888'
ctrl = [(1788, 'Watt\'s centrifugal governor'), (1868, 'Maxwell, "On Governors"'), (1877, 'Routh stability criterion'), (1927, 'Black: negative-feedback amplifier'),
        (1932, 'Nyquist stability criterion'), (1945, 'Bode, loop shaping'), (1956, 'Pontryagin maximum principle'), (1960, 'Kalman: state space, filter, LQR'),
        (1975, 'Francis & Wonham: internal model principle'), (1981, 'Zames: robust (H∞) control')]
cyb = [(1943, 'Rosenblueth, Wiener & Bigelow; McCulloch & Pitts'), (1946, 'First Macy conference'), (1948, 'Wiener, "Cybernetics"; Ashby\'s homeostat'),
       (1949, 'Ratio Club, London'), (1952, 'Ashby, "Design for a Brain"'), (1953, 'Last Macy conference'), (1956, 'Ashby, "Introduction to Cybernetics"'),
       (1959, 'Beer, "Cybernetics and Management"'), (1970, 'Conant & Ashby, good regulator'), (1971, 'Cybersyn, Chile (to 1973)'), (1972, 'Beer, "Brain of the Firm"'),
       (1974, 'von Foerster: second-order cybernetics')]
other = [(1948, 'Shannon: information theory'), (1956, 'Dartmouth: "artificial intelligence"')]
ev = [(y, t, 0) for y, t in ctrl] + [(y, t, 1) for y, t in cyb] + [(y, t, 2) for y, t in other]
ev.sort(key=lambda e: (e[0], e[2])); n = len(ev)
fig, ax = plt.subplots(figsize=(11.5, 7.2)); ax.set_xlim(0, 10); ax.set_ylim(n + 0.5, -1.6); ax.axis('off')
X = {0: 1.6, 1: 6.4, 2: 4.0}; cols = {0: C1, 1: C2, 2: C3}
ax.text(X[0], -1, 'Control engineering', color=C1, fontsize=11, fontweight='bold', ha='center')
ax.text(X[1], -1, 'Cybernetics', color=C2, fontsize=11, fontweight='bold', ha='center')
ax.text(X[2], -1, 'Shared roots', color=C3, fontsize=11, fontweight='bold', ha='center')
for k, (yr, txt, lane) in enumerate(ev):
    ax.text(0.05, k, str(yr), fontsize=9, color='#555', va='center')
    ax.plot([0.55, 9.95], [k, k], color='#eee', lw=0.8, zorder=0)
    ax.plot(X[lane] - 1.15, k, 'o', color=cols[lane], ms=5)
    ax.text(X[lane] - 1.0, k, txt, fontsize=8.8, va='center', color='#222')
macy = [k for k, e in enumerate(ev) if 1946 <= e[0] <= 1953]
ax.axhspan(min(macy) - 0.5, max(macy) + 0.5, color=C2, alpha=0.06); ax.text(9.95, (min(macy) + max(macy)) / 2, 'Macy\nconferences', color=C2, fontsize=8, ha='right', va='center')
fig.tight_layout(); fig.savefig('../../complexity/cybernetics-1-two-sciences/fig_timeline.png'); plt.close(fig)
