"""Figures for economics/cyber-attacks. All numbers are typed in from the published sources listed beside them.
    python3 cyber_figs.py   (writes PNGs into ../../economics/cyber-attacks/)"""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({'font.family': 'Inter', 'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.dpi': 150, 'axes.grid': True, 'grid.alpha': .25, 'legend.frameon': False})
C1, C2, C3, GR, PU, RD, GO = '#1f5fa8', '#d9622b', '#2a9d6f', '#888888', '#7b4fa8', '#b03a2e', '#c9a227'
OUT = '../../economics/cyber-attacks/'

# 1. UK: NCSC annual reviews (years to 31 August)
yrs = ['2022', '2023', '2024', '2025', '2026']
handled = [355, 371, 430, 429, 337]        # incidents handled by the NCSC incident management team
natsig = [63, 62, 89, 204, 80]             # of which "nationally significant"
fig, ax = plt.subplots(figsize=(8, 4.2))
x = np.arange(len(yrs))
ax.bar(x, handled, color='#d6e2ef', width=.62, label='incidents the NCSC supported')
ax.bar(x, natsig, color=C1, width=.62, label='of which nationally significant')
for i in range(len(yrs)):
    ax.text(i, natsig[i] + 6, str(natsig[i]), ha='center', color=C1, fontweight='bold')
    ax.text(i, handled[i] + 6, str(handled[i]), ha='center', color=GR, fontsize=9)
ax.annotate('definition not given in the\n2026 review; may not compare', (4.3, 60), xytext=(4.42, 150), fontsize=8.5, color=GR,
            arrowprops=dict(arrowstyle='->', color=GR, lw=.8))
ax.set_xticks(x, [f'year to Aug\n{y}' for y in yrs]); ax.set_ylim(0, 480); ax.set_xlim(-.5, 6.0); ax.grid(axis='x', visible=False)
ax.set_ylabel('incidents'); ax.legend(loc='upper right', fontsize=8.5)
ax.set_title('UK incidents handled by the National Cyber Security Centre', loc='left', fontsize=11)
fig.tight_layout(); fig.savefig(OUT + 'fig_uk.png', bbox_inches='tight'); plt.close(fig)

# 2. Ransomware: Chainalysis on-chain payments (latest revised figure for each year), $bn
ry = ['2021', '2022', '2023', '2024', '2025']
pay = [0.983, 0.567, 1.25, 0.892, 0.820]
fig, ax = plt.subplots(figsize=(8, 3.8))
b = ax.bar(ry, pay, color=[RD] * 4 + ['#e3a49c'], width=.6)
for i, v in enumerate(pay): ax.text(i, v + .03, f'${v:.2f}bn', ha='center', fontsize=9)
ax.text(4, .5, 'early figure;\nlikely to rise\ntowards $0.9bn', ha='center', fontsize=8, color='#5a1f18')
ax.set_ylim(0, 1.55); ax.set_ylabel('US$ billion'); ax.grid(axis='x', visible=False)
ax.set_title('Ransom payments traced on blockchains (Chainalysis)', loc='left', fontsize=11)
ax.text(-.3, 1.47, 'Claimed victims on leak sites rose 50% in 2025 to about 8,000', fontsize=8.5, color=GR)
fig.tight_layout(); fig.savefig(OUT + 'fig_ransom.png', bbox_inches='tight'); plt.close(fig)

# 3. Verizon DBIR: 2025 edition (incidents Nov 2023 to Oct 2024) against 2026 edition (Nov 2024 to Oct 2025)
rows = [('Breaches involving a third party, %', 30, 48), ('Ransomware present in breach, %', 44, 48),
        ('Exploited vulnerability as the way in, %', 20, 31), ('Median days to fully patch', 32, 43)]
fig, ax = plt.subplots(figsize=(8, 3.4))
for i, (lab, a, b2) in enumerate(rows[::-1]):
    ax.plot([a, b2], [i, i], color=GR, lw=2, zorder=1)
    ax.scatter([a], [i], color='#9bb7d8', s=60, zorder=2); ax.scatter([b2], [i], color=C1, s=60, zorder=2)
    ax.text(a - 1.2, i, str(a), ha='right', va='center', fontsize=9, color=GR); ax.text(b2 + 1.2, i, str(b2), va='center', fontsize=9, color=C1, fontweight='bold')
ax.set_yticks(range(len(rows)), [r[0] for r in rows[::-1]]); ax.set_xlim(10, 55); ax.grid(axis='y', visible=False)
ax.scatter([], [], color='#9bb7d8', label='2025 report'); ax.scatter([], [], color=C1, label='2026 report'); ax.legend(loc='lower left', bbox_to_anchor=(0.0, 0.0))
ax.set_title('Verizon Data Breach Investigations Report: one year of change', loc='left', fontsize=11)
fig.tight_layout(); fig.savefig(OUT + 'fig_dbir.png', bbox_inches='tight'); plt.close(fig)

# 4. Cost estimates on a log scale, US$ billion a year (or per event)
items = [('"Cybercrime will cost $10.5 trillion" (Cybersecurity Ventures, 2025 forecast)', 10500, None, RD),
         ('Global cybercrime damages, composite estimate (Lukošiūtė et al. 2026)', 500, (100, 1000), C1),
         ('UK: Jaguar Land Rover attack, 2025 (Cyber Monitoring Centre)', 2.55, None, C2),
         ('IMF "extreme" single-firm loss, size since 2017', 2.5, None, PU),
         ('Global ransom payments, 2025 (Chainalysis)', 0.82, None, RD),
         ('UK: M&S and Co-op attacks, 2025 (Cyber Monitoring Centre)', 0.475, (0.36, 0.59), C2)]
fig, ax = plt.subplots(figsize=(9, 3.9))
for i, (lab, v, rng, c) in enumerate(items[::-1]):
    ax.scatter(v, i, color=c, s=55, zorder=3)
    if rng: ax.plot(rng, [i, i], color=c, lw=3, alpha=.45, zorder=2)
    ax.text(v * 1.35 if not rng else rng[1] * 1.3, i, (f'${v/1000:.1f} trillion' if v >= 1000 else f'${v:,.0f}bn' if v >= 10 else f'${v:.2f}bn'), va='center', fontsize=9, color=c)
ax.set_xscale('log'); ax.set_xlim(0.2, 60000); ax.set_yticks(range(len(items)), [it[0] for it in items[::-1]], fontsize=8.5)
ax.axvline(1000, color=GR, ls=':', lw=1); ax.text(1100, -0.45, '≈1% of world GDP', fontsize=8, color=GR); ax.set_ylim(-0.7, 5.5)
ax.set_xlabel('US$ billion, log scale'); ax.set_xticks([1, 10, 100, 1000, 10000], ['1', '10', '100', '1,000', '10,000']); ax.grid(axis='y', visible=False)
ax.set_title('How much does cyber attack cost? Estimates span four orders of magnitude', loc='left', fontsize=11)
fig.tight_layout(); fig.savefig(OUT + 'fig_cost.png', bbox_inches='tight'); plt.close(fig)
print('ok')
