"""Sensitivity of the Kittiwake's estimated Portsmouth Number to the guessed inputs (run after kw_vpp.py).
    python3 kw_sens.py kittiwake3.json   -> adds a 'sensitivity' table to the file"""
import json, sys, dataclasses, multiprocessing as mp
import numpy as np
import kw_vpp as K, vpp as V
D = json.load(open(sys.argv[1]))
k = np.exp(np.mean([np.log(D["pn"][n] / D["course_time"][n]) for n in D["pn"]]))
base = K.BOATS["Kittiwake 14"]
VAR = [
    ("Stability (GM) 30% lower", dict(gm=base.gm * 0.7)),
    ("Stability (GM) 30% higher", dict(gm=base.gm * 1.3)),
    ("Wetted surface 15% more", dict(wss=base.wss * 1.15)),
    ("Wetted surface 15% less", dict(wss=base.wss * 0.85)),
    ("Crew 20 cm further out", dict(crew_arm=base.crew_arm + 0.2)),
    ("Rig 10% lower (more induced drag)", dict(P=base.P * 0.9, I=base.I * 0.9)),
    ("Sail coefficients 10% worse (gaff sag)", dict(main_area=base.main_area * 0.9, jib_area=base.jib_area * 0.9)),
    ("Crew of 3 (225 kg)", dict(mass=base.mass + 75, crew=225.0)),
]
def run(args):
    i, s, a = args
    b = base if i < 0 else dataclasses.replace(base, **VAR[i][1])
    try: return i, s, a, V.solve_point(b, s, a)["v"]
    except Exception: return i, s, a, 0.0
def T(rows):
    out = []
    for s in K.RACE_TWS:
        p = {a: v for _, ss, a, v in rows if ss == s}
        up = max(v * np.cos(np.radians(a)) for a, v in p.items()); dn = max(-v * np.cos(np.radians(a)) for a, v in p.items())
        out.append((1 / up + 1 / dn + 0.5 / p[60] + 0.5 / p[120]) / 3)
    return np.mean(out)
jobs = [(i, s, a) for i in range(len(VAR)) for s in K.RACE_TWS for a in K.TWA]
with mp.Pool(3) as pool: res = pool.map(run, jobs, chunksize=8)
tab = []
for i, (name, _) in enumerate(VAR):
    pn = k * T([r for r in res if r[0] == i]); tab.append([name, round(float(pn))]); print(name, round(pn))
D["sensitivity"] = tab
json.dump(D, open(sys.argv[1], "w"))
