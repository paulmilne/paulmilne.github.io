# The Productivity Puzzle, Part 4: the Mansion House experiment. Progress chart and causal loop diagram.
# Inputs: published figures from the Mansion House Accord First Progress Update (ABI, Pensions UK, City of London Corporation, October 2026),
# entered by hand below.
import json, os, subprocess
from style import *
P = '../../economics/productivity-4-mansion-house/'; os.makedirs(P, exist_ok=True)
A = {'private_markets_gbp_bn': 22.1, 'private_markets_pct': 6.6, 'uk_private_gbp_bn': 11.1, 'uk_private_pct': 3.3, 'uk_committed_undeployed_gbp_bn': 3.0,
     'target_private_pct': 10, 'target_uk_pct': 5, 'target_year': 2030, 'as_at': 'end 2025'}
base = A['private_markets_gbp_bn'] / A['private_markets_pct'] * 100      # implied default-fund growth-phase assets in scope
R = {'accord': A, 'implied_assets_gbp_bn': round(base), 'uk_incl_committed_pct': round(100 * (A['uk_private_gbp_bn'] + A['uk_committed_undeployed_gbp_bn']) / base, 1),
     'uk_target_at_current_assets_gbp_bn': round(base * A['target_uk_pct'] / 100, 1)}
fig, ax = plt.subplots(figsize=(8.5, 3.4))
rows = [('All private markets', A['private_markets_pct'], A['target_private_pct'], None), ('UK private markets', A['uk_private_pct'], A['target_uk_pct'], R['uk_incl_committed_pct'])]
for i, (lab, now, tgt, com) in enumerate(rows):
    ax.barh(i, tgt, color='white', edgecolor='k', lw=1, height=.5)
    if com: ax.barh(i, com, color=C1, alpha=.35, height=.5, label='including £3bn committed but not yet invested')
    ax.barh(i, now, color=C1, height=.5, label='held at end of 2025' if i == 0 else None)
    ax.text(tgt + .15, i, f'2030 target {tgt}%', va='center', fontsize=8.5); ax.text(now / 2, i, f'{now}%', va='center', ha='center', color='white', fontsize=9, fontweight='bold')
ax.set_yticks([0, 1]); ax.set_yticklabels([r[0] for r in rows]); ax.set_xlim(0, 12.5); ax.invert_yaxis()
ax.set_xlabel('% of signatories\' DC default-fund assets'); ax.legend(fontsize=8, loc='lower right'); ax.set_title('Mansion House Accord: progress at the end of 2025', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_accord.png'); plt.close(fig)
subprocess.run(['dot', '-Tpng', 'part4_cld.gv', '-o', P + 'fig_cld.png'], check=True)
json.dump(R, open('part4_results.json', 'w'), indent=1); print(R)
