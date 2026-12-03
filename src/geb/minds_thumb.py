"""GEB Part 9 thumbnail: levels of description with a loop that climbs them and comes back."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(6, 4), dpi=150); ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis('off')
levels = ['neurons firing', 'signals and symbols', 'concepts', 'a self-model: "I"']
cols = ['#dfe7f1', '#c9d8ea', '#b2c8e3', '#1f5fa8']
for i, (t, c) in enumerate(zip(levels, cols)):
    ax.add_patch(FancyBboxPatch((1.2, 0.5 + 1.55 * i), 5.6, 1.1, boxstyle='round,pad=0.05', fc=c, ec='none'))
    ax.text(4.0, 1.05 + 1.55 * i, t, ha='center', va='center', fontsize=12, color='white' if i == 3 else '#223')
for i in range(3):
    ax.add_patch(FancyArrowPatch((5.9, 1.65 + 1.55 * i), (5.9, 2.0 + 1.55 * i), arrowstyle='-|>', mutation_scale=14, color='#555'))
ax.add_patch(FancyArrowPatch((6.9, 5.7), (6.9, 1.0), connectionstyle='arc3,rad=-0.55', arrowstyle='-|>', mutation_scale=18, lw=2.5, color='#d9622b'))
ax.text(9.0, 3.35, 'and back\ndown', ha='center', va='center', fontsize=11, color='#d9622b')
fig.savefig('../../geb/minds-made-of-loops/thumbnail.png', bbox_inches='tight'); print('ok')
