# UK Energy, Part 3: the people who shaped it. Mentions of energy economists, engineers, officials and institutions
# in Parliament (Hansard), the party of the members who cite them, and a lineage diagram from ideas to policy instruments.
# Inputs (see get_data.sh and get_hansard.py): data/hansard_mentions.csv, data/hansard_party.csv. part3_lineage.gv for the diagram.
# Outputs: figures in economics/energy-3-the-people/ and every number quoted in the post in part3_results.json.
import json, os, subprocess, numpy as np, pandas as pd
from style import *
P = '../../economics/energy-3-the-people/'; os.makedirs(P, exist_ok=True)
R = {}
h = pd.read_csv('data/hansard_mentions.csv').set_index('term')
bins = list(h.columns)

# ---------- 1. people in Parliament ----------
people = [('Walter Marshall', ['Walter Marshall']), ('Stephen Littlechild', ['Professor Littlechild']), ('Alex Kemp', ['Professor Kemp']), ('Dieter Helm', ['Dieter Helm']),
          ('Nicholas Stern', ['Nicholas Stern', 'Lord Stern']), ('David MacKay', ['David MacKay']), ('Sir Ian Wood', ['Sir Ian Wood']), ('Chris Stark', ['Chris Stark']), ('Fatih Birol', ['Fatih Birol'])]
pm = pd.DataFrame({n: h.loc[t].sum() for n, t in people}).T[bins]
R['people_totals'] = {n: int(pm.loc[n].sum()) for n in pm.index}
R['people_peak_period'] = {n: pm.loc[n].idxmax() for n in pm.index}
R['people_by_period'] = {n: {b: int(pm.loc[n, b]) for b in bins} for n in pm.index}
fig, ax = plt.subplots(figsize=(11, 4.4))
m = np.log10(pm.values + 1); ax.imshow(m, aspect='auto', cmap='Blues')
for i in range(pm.shape[0]):
    for j in range(pm.shape[1]):
        v = int(pm.values[i, j])
        if v: ax.text(j, i, str(v), ha='center', va='center', fontsize=7.5, color='white' if m[i, j] > 1.6 else 'k')
ax.set_yticks(range(len(pm))); ax.set_yticklabels(pm.index, fontsize=8.5); ax.set_xticks(range(len(bins))); ax.set_xticklabels([b.replace('-', '–\n') for b in bins], fontsize=7.5); ax.grid(False)
ax.set_title('Spoken contributions in Parliament mentioning each person, by five-year period', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_people.png'); plt.close(fig)

# ---------- 2. institutions ----------
inst = [('Climate Change Committee', ['Climate Change Committee', 'Committee on Climate Change'], C3), ('regulator: OGA, then NSTA', ['Oil and Gas Authority', 'North Sea Transition Authority'], C1),
        ('industry body: Oil and Gas UK, then OEUK', ['Oil and Gas UK', 'Offshore Energies UK'], C2), ('Carbon Tracker', ['Carbon Tracker'], PU)]
R['institutions'] = {}
fig, ax = plt.subplots(figsize=(10, 4.4)); x = np.arange(len(bins))
b2 = bins[bins.index('2005-2009'):]; x = np.arange(len(b2))
for n, t, col in inst:
    s = h.loc[t].sum(); R['institutions'][n] = {b: int(s[b]) for b in bins}
    v = s[b2].values.astype(float); v[v == 0] = np.nan
    ax.plot(x, v, marker='o', ms=5, color=col, lw=1.8, label=n)
ax.set_yscale('log'); ax.set_xticks(x); ax.set_xticklabels([b.replace('-', '–') for b in b2], fontsize=8.5); ax.set_ylabel('contributions (log scale)'); ax.legend(fontsize=8, loc='upper center', bbox_to_anchor=(.5, -.1), ncol=2)
ax.set_title('Mentions of institutions in Parliament, by five-year period', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_institutions.png'); plt.close(fig)

# ---------- 3. who cites whom: party of the speaker ----------
pa = pd.read_csv('data/hansard_party.csv').set_index('name')
parties = [('Con', '#0087dc'), ('Lab', '#d50000'), ('LD', '#fdbb30'), ('SNP', '#c9b600'), ('Green', '#6ab023'), ('Crossbench', '#999999'), ('Other', '#cccccc')]
sel = [n for n in pa.index if pa.loc[n, 'coded'] >= 12]
sel = sorted(sel, key=lambda n: pa.loc[n, 'Con'] / pa.loc[n, 'coded'])
R['party'] = {n: {'total': int(pa.loc[n, 'total']), 'coded': int(pa.loc[n, 'coded']), **{p: round(100 * pa.loc[n, p] / pa.loc[n, 'coded'], 1) for p, _ in parties}} for n in sel}
fig, ax = plt.subplots(figsize=(10, 4.2)); left = np.zeros(len(sel))
for p, col in parties:
    v = np.array([100 * pa.loc[n, p] / pa.loc[n, 'coded'] for n in sel]); ax.barh(range(len(sel)), v, left=left, color=col, label=p, edgecolor='white', lw=.5); left += v
ax.set_yticks(range(len(sel))); ax.set_yticklabels([f"{n}  (n = {pa.loc[n, 'coded']})" for n in sel], fontsize=8.5); ax.set_xlim(0, 100); ax.set_xlabel('% of mentions with a recorded party')
ax.legend(fontsize=7.5, ncol=7, loc='upper center', bbox_to_anchor=(.5, -.15)); ax.grid(axis='y', alpha=0)
ax.set_title('Who cites whom: party of the member making each mention', fontsize=10)
fig.tight_layout(); fig.savefig(P + 'fig_party.png'); plt.close(fig)

# ---------- 4. lineage diagram ----------
subprocess.run(['dot', '-Tpng', '-Gdpi=150', 'part3_lineage.gv', '-o', P + 'fig_lineage.png'], check=True)
json.dump(R, open('part3_results.json', 'w'), indent=1); print(json.dumps(R, indent=1))
