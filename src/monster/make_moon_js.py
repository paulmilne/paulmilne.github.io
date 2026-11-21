import json
D = json.load(open('monster.json')); cls = json.load(open('monster_classes.json')); idx = {n: i for i, n in enumerate(cls['names'])}
C = ['1a', '2a', '2b', '3a', '3b']
chi = [[str(cls['chi'][k][idx[c]]) for c in C] for k in range(7)]
T = {c.upper(): {n: str(D['T'][c.upper()][str(n)]) for n in range(1, 6)} for c in C}
out = {'classes': [c.upper() for c in C], 'chi': chi, 'T': T, 'j': D['j'], 'decomp': D['decomp'],
       'centralisers': [cls['centralisers'][idx[c]] for c in C]}
open('../../maths/monster-3-moonshine/moon_data.js', 'w').write('export const MOON = ' + json.dumps(out) + ';\n')
print(chi)
