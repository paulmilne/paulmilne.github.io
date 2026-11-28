"""Part 3 of the Kittiwake 14 series: speed polar and an estimated Portsmouth Number.

Uses the velocity prediction program from the J/109 posts (../vpp.py) with the boat data below. The same model is run for
five boats that do have RYA Portsmouth Numbers; one scale factor converts modelled course time into a Portsmouth Number,
fitted to those five, and is then applied to the Kittiwake.

    python3 kw_vpp.py out.json        (about 3 minutes on two cores)

Published figures are marked [pub] in the comments; everything else is an estimate, made the same way for every boat:
- waterline beam 0.8 x beam (0.87 for the Kittiwake's fuller, heavier hull), canoe-body draft as listed;
- wetted surface 1.7 L T + V/T (Mumford's formula) for the canoe body;
- metacentric height from the waterplane (inertia coefficient 0.045, i.e. L B^3 x 0.045), centre of buoyancy 0.4 T below
  the waterline, boat's centre of gravity 0.10 m above it and the crew's 0.45 m above it (the crew's righting lever is
  then added separately through crew_arm, as in the ORC VPP);
- crew: 150 kg for two adults (110 kg in the Mirror);
- mainsail and headsail heights chosen to put each sail's centre of effort where its drawing does.
No spinnakers are set, for any boat.
"""
import json, sys, multiprocessing as mp
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import vpp as V

V.best_trim.__defaults__ = (20.0,)      # small open boats are sailed flatter than a keelboat: at most 20 degrees of heel

def gm_estimate(lwl, bwl, tc, boat_kg, crew_kg):
    mass = boat_kg + crew_kg
    vol = mass / V.RHO_W
    bm = 0.045 * lwl * bwl**3 / vol
    zb = -0.4 * tc
    zg = (boat_kg * 0.10 + crew_kg * 0.45) / mass
    return bm - (zg - zb)

def make(name, lwl, beam, tc, boat_kg, crew_kg, main, jib, P, I, hbi, bad, crew_arm, board, rudder, tmax, freeboard, loa,
         mast_d=0.08, bwl_k=0.8):
    bwl = bwl_k * beam
    mass = boat_kg + crew_kg
    vol = mass / V.RHO_W
    wss = 1.7 * lwl * tc + vol / tc
    return V.Boat(name=name, lwl=lwl, bwl=bwl, tc=tc, beam=beam, tmax=tmax, mass=mass, wss=wss, crew=crew_kg,
                  crew_arm=crew_arm, gm=gm_estimate(lwl, bwl, tc, boat_kg, crew_kg), keel=V.Foil(*board), rudder=V.Foil(*rudder),
                  I=I, J=1.0, P=P, E=2.0, hbi=hbi, bad=bad, main_area=main, jib_area=jib, kite_area=0.0,
                  freeboard=freeboard, loa=loa, mast_d=mast_d)

FT2 = 0.09290304
BOATS = {
    # Kittiwake 14 [pub: LWL 14 ft, beam 4'10"-5', weight 320 kg, draft 9 in / 3 ft, sail 135 sq ft]. Main + mizzen counted as
    # mainsail (81 + 15 sq ft), staysail + jib as headsail (20 + 19), as estimated in Part 1. Crew sits on the side benches.
    "Kittiwake 14": make("Kittiwake 14", 4.27, 1.50, 0.20, 320, 150, 96 * FT2, 39 * FT2, P=3.95, I=2.95, hbi=0.55, bad=0.40,
                         crew_arm=0.60, board=(0.55, 0.45, 0.71, 0.03), rudder=(0.28, 0.22, 0.62, 0.08), tmax=0.91,
                         freeboard=0.50, loa=4.34, bwl_k=0.87),
    # Wayfarer [pub: LOA 4.82, LWL 4.52, beam 1.85, hull 169 kg, main 8.83, jib 2.78 m2, mast 6.78 m, PN 1107]
    "Wayfarer": make("Wayfarer", 4.52, 1.85, 0.17, 169, 150, 8.83, 2.78, P=5.3, I=4.9, hbi=0.45, bad=0.50, crew_arm=0.95,
                     board=(0.45, 0.35, 1.0, 0.06), rudder=(0.26, 0.20, 0.75, 0.08), tmax=1.17, freeboard=0.45, loa=4.82),
    # GP14 [pub: LOA 4.27, beam 1.54, hull 133 kg, main and genoa 12.85 m2, genoa 48 sq ft, main luff 18 ft, PN 1145]
    "GP14": make("GP14", 4.00, 1.54, 0.15, 133, 150, 12.85 - 48 * FT2, 48 * FT2, P=5.49, I=4.1, hbi=0.40, bad=0.45,
                 crew_arm=0.90, board=(0.40, 0.32, 0.95, 0.06), rudder=(0.25, 0.20, 0.70, 0.08), tmax=1.2, freeboard=0.40, loa=4.27),
    # Wanderer [pub: LOA 4.3, beam 1.8, hull 132 kg, upwind sail 10.7 m2, PN 1201]
    "Wanderer": make("Wanderer", 4.00, 1.80, 0.16, 132, 150, 7.3, 3.4, P=4.8, I=4.2, hbi=0.45, bad=0.45, crew_arm=0.90,
                     board=(0.40, 0.32, 0.85, 0.06), rudder=(0.25, 0.20, 0.65, 0.08), tmax=1.09, freeboard=0.45, loa=4.30),
    # Mirror [pub: LOA 3.3, beam 1.39, complete 61 kg, main 4.6, jib 1.9 m2, PN 1376 without spinnaker]
    "Mirror": make("Mirror", 3.00, 1.39, 0.12, 61, 110, 4.6, 1.9, P=4.0, I=3.2, hbi=0.35, bad=0.40, crew_arm=0.65,
                   board=(0.35, 0.30, 0.65, 0.05), rudder=(0.22, 0.18, 0.50, 0.08), tmax=0.8, freeboard=0.35, loa=3.30),
    # Drascombe Longboat [pub: LOA 6.63, LWL 5.33, beam 2.00, complete 500 kg, main 8.73, mizzen 2.04, jib 5.20 m2, PN 1210]
    "Drascombe Longboat": make("Drascombe Longboat", 5.33, 2.00, 0.24, 500, 150, 8.73 + 2.04, 5.20, P=4.4, I=4.3, hbi=0.60,
                               bad=0.45, crew_arm=0.75, board=(0.65, 0.55, 0.97, 0.03), rudder=(0.30, 0.25, 0.70, 0.06),
                               tmax=1.27, freeboard=0.60, loa=6.63, mast_d=0.09, bwl_k=0.8),
}
PN = {"Wayfarer": 1107, "GP14": 1145, "Wanderer": 1201, "Mirror": 1376, "Drascombe Longboat": 1210}

TWS = [4, 6, 8, 10, 12, 14, 16, 18, 20]
TWA = list(range(30, 181, 5))
RACE_TWS = [6, 8, 10, 12, 14]          # club racing winds, equally weighted

def _pt(args):
    name, tws, twa = args
    try:
        r = V.solve_point(BOATS[name], tws, twa)
    except Exception as e:                # a point the solver cannot balance counts as zero speed
        return dict(name=name, tws=tws, twa=twa, v=0.0, heel=0.0, reef=1.0, flat=1.0, rr=0, rv=0, rapp=0, ri=0, leeway=0, fn=0,
                    rm_hull=0, rm_crew=0, hm=0, drive=0)
    r["name"] = name
    return {k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()}

def course_time(pol, tws):
    """Hours per nautical mile of course: a third to windward, a third to leeward, a third reaching (60 and 120 deg TWA)."""
    pts = [p for p in pol if p["tws"] == tws and p["v"] > 0]
    up = max(p["v"] * np.cos(np.radians(p["twa"])) for p in pts)
    dn = max(-p["v"] * np.cos(np.radians(p["twa"])) for p in pts)
    r60 = next(p["v"] for p in pts if p["twa"] == 60)
    r120 = next(p["v"] for p in pts if p["twa"] == 120)
    return (1 / up + 1 / dn + 0.5 / r60 + 0.5 / r120) / 3, up, dn

def resistance_curve(boat, speeds):
    out = []
    for vk in speeds:
        h = V.hydro(boat, vk * V.KN, 0.0, 0.0)
        out.append([vk, round(h["rr"], 1), round(h["rv"] + h["app"], 1), round(h["fn"], 3)])
    return out

def main(path):
    jobs = [(n, s, a) for n in BOATS for s in TWS for a in TWA]
    with mp.Pool(3) as pool:
        res = pool.map(_pt, jobs, chunksize=8)
    pol = {n: [r for r in res if r["name"] == n] for n in BOATS}
    T = {n: np.mean([course_time(pol[n], s)[0] for s in RACE_TWS]) for n in BOATS}
    refs = list(PN)
    logk = np.mean([np.log(PN[n] / T[n]) for n in refs])
    pred = {n: float(np.exp(logk) * T[n]) for n in BOATS}
    err = [100 * (pred[n] / PN[n] - 1) for n in refs]
    rms = float(np.sqrt(np.mean(np.square(err))))
    # leave-one-out: refit without each reference in turn and predict the Kittiwake and the boat left out
    loo = {}
    for n in refs:
        lk = np.mean([np.log(PN[m] / T[m]) for m in refs if m != n])
        loo[n] = dict(left_out_pred=float(np.exp(lk) * T[n]), kittiwake=float(np.exp(lk) * T["Kittiwake 14"]))
    kw = BOATS["Kittiwake 14"]
    keys = ["twa", "v", "heel", "leeway", "reef", "flat", "awa", "aws", "rr", "rv", "rapp", "ri", "rtot", "drive", "side",
            "rm_hull", "rm_crew", "hm", "fn"]
    out = dict(
        tws=TWS, twa=TWA, race_tws=RACE_TWS,
        polar={n: {str(s): [[p.get(k, 0) for k in keys] for p in pol[n] if p["tws"] == s] for s in TWS} for n in BOATS},
        keys=keys,
        vmg={n: [[s] + [round(float(x), 3) for x in course_time(pol[n], s)[1:]] for s in TWS] for n in BOATS},
        course_time={n: round(float(T[n]), 4) for n in BOATS},
        pn=PN, pn_pred={n: round(pred[n]) for n in BOATS}, rms_pct=round(rms, 1), loo=loo,
        resistance={n: resistance_curve(BOATS[n], [round(0.25 * i, 2) for i in range(1, 29)]) for n in ["Kittiwake 14", "Wayfarer", "Drascombe Longboat"]},
        boats={n: dict(lwl=b.lwl, beam=b.beam, bwl=round(b.bwl, 3), tc=b.tc, mass=b.mass, crew=b.crew, wss=round(b.wss, 2),
                       gm=round(b.gm, 3), crew_arm=b.crew_arm, main=round(b.main_area, 2), jib=round(b.jib_area, 2),
                       lvr=round(b.lvr, 2), btr=round(b.btr, 2), hull_speed_kn=round(1.34 * np.sqrt(b.lwl / 0.3048), 2))
               for n, b in BOATS.items()},
    )
    json.dump(out, open(path, "w"))
    for n in BOATS:
        print(f"{n:20s} T {T[n]:.4f} h/nm  PN pred {pred[n]:6.0f}  actual {PN.get(n, '-')}  GM {BOATS[n].gm:.2f}  LVR {BOATS[n].lvr:.2f} BTR {BOATS[n].btr:.2f}")
    print("rms %", rms, "loo", {k: round(v['kittiwake']) for k, v in loo.items()})

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "kittiwake3.json")
