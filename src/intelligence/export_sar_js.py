"""Write intelligence/search-and-rescue/sar.js: the interactive with the landscape and the priors embedded."""
import json, numpy as np, sar
M = np.load('sar_map.npz'); N = sar.N
ch = np.full((N, N), 'f'); ch[M['OPEN']] = 'o'; ch[M['BRUSH']] = 'b'; ch[sar.BANK] = 'k'; ch[M['WATER']] = 'w'; ch[M['TRAIL']] = 't'; ch[M['ROAD']] = 'r'
E = M['ELEV']; gy, gx = np.gradient(E); sh = np.clip(np.rint(4 + .25 * (gx - gy) + 3 * (E - E.mean()) / E.std()), 0, 9).astype(int)
rng = np.random.default_rng(5)
data = {'N': N, 'SEG': sar.SEG, 'lkp': list(sar.LKP), 'map': ''.join(ch.ravel()), 'elev': ''.join(str(v) for v in sh.ravel()),
        'a': [round(float(v), 4) for v in sar.A_RATE],
        'hist': {c: np.bincount(sar.UNIT[M[f'{c}_plan'][-1][1], M[f'{c}_plan'][-1][0]], minlength=sar.NU).tolist() for c in sar.PROFILES},
        'rings': {c: [round(float(v), 6) for v in sar.ring_prior(sar.dist_km(M[f'{c}_plan'][-1]))] for c in sar.PROFILES},
        'sample': {c: M[f'{c}_true'][-1][:, rng.choice(M[f'{c}_true'].shape[2], 800, replace=False)].T.tolist() for c in sar.PROFILES}}
t = open('sar_template.js').read().replace('/*DATA*/null', json.dumps(data, separators=(',', ':')))
open('../../intelligence/search-and-rescue/sar.js', 'w').write(t); print(len(t))
