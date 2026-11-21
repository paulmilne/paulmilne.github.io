"""Reconstruct Voyager 2's Grand Tour as patched conics through the actual encounter dates."""
import numpy as np, json
from orbits import *
legs = [('earth', (1977, 8, 20, 14.5)), ('jupiter', (1979, 7, 9, 22.5)), ('saturn', (1981, 8, 26, 3.4)), ('uranus', (1986, 1, 24, 18.0)), ('neptune', (1989, 8, 25, 3.9))]
J = [jd(*d) for _, d in legs]; P = [state(p, j) for (p, _), j in zip(legs, J)]
arcs = []
for i in range(4):
    v1, v2 = lambert(P[i][0], P[i + 1][0], (J[i + 1] - J[i]) * DAY); arcs.append((v1, v2))
out = {'flybys': [], 'path': []}
c3 = np.linalg.norm(arcs[0][0] - P[0][1]) ** 2; print(f'launch C3 = {c3:.1f} km2/s2 (Voyager 2 actual about 102)')
actual = {'jupiter': 570000 + 71492, 'saturn': 101000 + 60268, 'uranus': 81500 + 25559, 'neptune': 4950 + 24764}   # closest approach (cloud tops + radius), km
for i in range(1, 4):
    p = legs[i][0]; vin = arcs[i - 1][1] - P[i][1]; vout = arcs[i][0] - P[i][1]; a, b, d, rp = flyby(vin, vout, p)
    print(f'{p:8s} v_inf in {a:5.2f} out {b:5.2f} km/s  turn {d:5.1f} deg  needed periapsis {rp/RAD[p]:5.2f} R  (actual {actual[p]/RAD[p]:.2f} R)  helio speed {np.linalg.norm(arcs[i-1][1]):.2f} -> {np.linalg.norm(arcs[i][0]):.2f}')
    out['flybys'].append(dict(planet=p, vin=a, vout=b, turn=d, rp_R=rp / RAD[p], actual_R=actual[p] / RAD[p], hin=float(np.linalg.norm(arcs[i - 1][1])), hout=float(np.linalg.norm(arcs[i][0]))))
# Neptune arrival
vin = arcs[3][1] - P[4][1]; print('neptune v_inf in', np.linalg.norm(vin))
# sample path for speed vs distance (propagate each conic with Lambert sub-arcs)
from orbits import lambert as L
for i in range(4):
    r0, v0 = P[i][0], arcs[i][0]
    # propagate with simple RK4 two-body
    def acc(r): return -MU_SUN * r / np.linalg.norm(r) ** 3
    T = (J[i + 1] - J[i]) * DAY; n = 2000; h = T / n; r, v = r0.copy(), v0.copy()
    for k in range(n):
        if k % 10 == 0: out['path'].append([float(J[i] + k * h / DAY), float(np.linalg.norm(r) / AU), float(np.linalg.norm(v)), float(r[0] / AU), float(r[1] / AU)])
        k1v = acc(r); k1r = v; k2v = acc(r + h / 2 * k1r); k2r = v + h / 2 * k1v; k3v = acc(r + h / 2 * k2r); k3r = v + h / 2 * k2v; k4v = acc(r + h * k3r); k4r = v + h * k3v
        r = r + h / 6 * (k1r + 2 * k2r + 2 * k3r + k4r); v = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
    print(f'arc {i}: propagation end error {np.linalg.norm(r - P[i+1][0]):.0f} km')
# after Neptune: outgoing asymptote speed (approx: use v_inf out = |vin| rotated; heliocentric speed from Voyager data ~ 16-17 km/s)
out['planets'] = {p: [state(p, j)[0].tolist() for j in np.linspace(J[0], J[-1] + 3650, 400)] for p in ['earth', 'jupiter', 'saturn', 'uranus', 'neptune']}
out['enc'] = [[p, J[i], (P[i][0] / AU).tolist()] for i, (p, _) in enumerate(legs)]
json.dump(out, open('voyager2.json', 'w'))
