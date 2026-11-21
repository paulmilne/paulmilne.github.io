import numpy as np, json
from orbits import *
L = np.arange(jd(2026, 8, 1), jd(2027, 2, 1), 3.0); A = np.arange(jd(2027, 3, 1), jd(2028, 3, 1), 4.0)
C3 = np.full((len(A), len(L)), np.nan); VI = np.full_like(C3, np.nan)
for j, l in enumerate(L):
    rE, vE = state('earth', l)
    for i, a in enumerate(A):
        tof = a - l
        if tof < 90: continue
        rM, vM = state('mars', a); s = lambert(rE, rM, tof * DAY)
        if s is None: continue
        C3[i, j] = np.linalg.norm(s[0] - vE) ** 2; VI[i, j] = np.linalg.norm(s[1] - vM)
k = np.nanargmin(C3); i, j = np.unravel_index(k, C3.shape)
print('min C3', C3[i, j], 'launch', 2000 + (L[j] - 2451545) / 365.25, 'arrive', 2000 + (A[i] - 2451545) / 365.25, 'tof', A[i] - L[j], 'vinf arr', VI[i, j])
json.dump(dict(L=L.tolist(), A=A.tolist(), C3=np.where(np.isnan(C3), -1, C3).tolist(), VI=np.where(np.isnan(VI), -1, VI).tolist()), open('porkchop.json', 'w'))
