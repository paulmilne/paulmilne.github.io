# The Productivity Puzzle, Part 7: artificial intelligence. Figures for economics/productivity-7-ai/.
# Published estimates are entered by hand below, each with its source (full references in the post).
import json, os, numpy as np
from style import *
P = '../../economics/productivity-7-ai/'; os.makedirs(P, exist_ok=True)
L = json.load(open('part1_results.json'))['lzvb_growth']

# Figure 1: forecasts of AI's effect on annual productivity growth (percentage points a year)
F = [  # label, low, high, kind, source
    ('Acemoglu (2025), US, TFP', 0.066, 0.066, 'forecast', 'no more than 0.66% TFP over 10 years'),
    ('OBR (2025), UK, central', 0.2, 0.2, 'forecast', 'Briefing paper 9, via OBR FRS 2026 box'),
    ('Executives, 7 countries: past 3 years', 0.2, 0.2, 'reported', 'Yotzov et al., summer 2026 wave'),
    ('Executives, 7 countries: next 3 years', 0.6, 0.6, 'forecast', 'Yotzov et al., summer 2026 wave'),
    ('OECD (2025), high-exposure G7 (e.g. US, UK)', 0.4, 1.3, 'forecast', 'Filippucci et al., slow to fast adoption'),
    ('Goldman Sachs (2023), US, widespread adoption', 1.5, 1.5, 'forecast', 'Briggs and Kodnani'),
    ('UK government (2025), "fully embracing" AI', 1.5, 1.5, 'claim', 'AI Opportunities Action Plan'),
]
fig, ax = plt.subplots(figsize=(11, 4.6))
for i, (lab, lo, hi, kind, _) in enumerate(F[::-1]):
    c = {'forecast': C1, 'reported': '#6a8f3f', 'claim': GR}[kind]
    if hi > lo: ax.plot([lo, hi], [i, i], color=c, lw=8, solid_capstyle='butt')
    else: ax.plot(lo, i, 'o', color=c, ms=9)
ax.set_yticks(range(len(F))); ax.set_yticklabels([f[0] for f in F[::-1]], fontsize=8.5)
for v, lab, ls in [(L['2007_2019'], f"UK output per hour, 2007–2019: {L['2007_2019']:.2f}% a year", ':'), (L['1997_2007'], f"UK, 1997–2007: {L['1997_2007']:.2f}% a year", '--')]:
    ax.axvline(v, color=RD, lw=1, ls=ls); ax.text(v + 0.03, 2.5, lab, fontsize=7.5, color=RD, va='center', rotation=90)
ax.set_xlim(0, 2.6); ax.set_xlabel('addition to annual productivity growth, percentage points (UK actual growth rates shown for scale)')
ax.set_title('How much could AI add to annual productivity growth?\nblue: forecasts; green: reported so far; grey: government claim', fontsize=9.5)
fig.tight_layout(); fig.savefig(P + 'fig_forecasts.png'); plt.close(fig)

# Figure 2: stylised productivity J-curve (illustration, not data)
t = np.arange(0, 25.01, 0.25)
true = 100 * (1 + 0.10 / (1 + np.exp(-(t - 10) / 2.5)) - 0.10 / (1 + np.exp(10 / 2.5)))   # true TFP level, +10% over the period
inv = 3.0 * np.exp(-((t - 7) / 3.5) ** 2)                                                   # unmeasured intangible investment, % of output
meas = true - inv                                                                            # output (and so TFP) as measured misses that investment
fig, ax = plt.subplots(figsize=(9.5, 4.2))
ax.plot(t, true, color='k', lw=2, label='true productivity (including intangible output)')
ax.plot(t, meas, color=RD, lw=2, ls='--', label='measured productivity')
ax.fill_between(t, meas, true, color=RD, alpha=.1, lw=0)
ax.axhline(100, color=GR, lw=.6); ax.set_ylim(96.5, 111)
ax.text(2.0, 97.1, 'measured productivity dips while firms\ninvest in reorganisation, training and data', fontsize=8, color=RD)
ax.text(13.5, 103.2, 'measured growth then runs ahead\nas the hidden investment pays off', fontsize=8, color=RD)
ax.set_xlabel('years after a general purpose technology arrives'); ax.set_ylabel('productivity level (start = 100)')
ax.set_title('The productivity J-curve: a stylised illustration (not data)', fontsize=10); ax.legend(fontsize=8, loc='upper left')
fig.tight_layout(); fig.savefig(P + 'fig_jcurve.png'); plt.close(fig)
R = {'forecasts_pp_per_year': {f[0]: [f[1], f[2], f[4]] for f in F}, 'lzvb_growth': L,
     'jcurve_min_gap': round(float((meas - true).min()), 2), 'jcurve_min_year': float(t[np.argmin(meas - 100)])}
json.dump(R, open('part7_results.json', 'w'), indent=1); print(R)
