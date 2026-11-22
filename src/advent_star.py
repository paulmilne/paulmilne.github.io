# Geocentric positions of Jupiter and Saturn in 7 BC and 2020 from Meeus's truncated VSOP87 (pymeeus),
# for the day-24 advent toy. Writes advent/day-24-star-of-bethlehem/star_data.js.
import json, math
from pymeeus.Epoch import Epoch
from pymeeus.Jupiter import Jupiter
from pymeeus.Saturn import Saturn
from pymeeus.Earth import Earth
from pymeeus.Angle import Angle
def geo(planet, e):
    L0, B0, R0 = Earth.geometric_heliocentric_position(e); L, B, R = planet.geometric_heliocentric_position(e)
    L0, B0, L, B = [math.radians(float(x)) for x in (L0, B0, L, B)]; R0, R = float(R0), float(R)
    x = R * math.cos(B) * math.cos(L) - R0 * math.cos(B0) * math.cos(L0); y = R * math.cos(B) * math.sin(L) - R0 * math.cos(B0) * math.sin(L0); z = R * math.sin(B) - R0 * math.sin(B0)
    lam = math.degrees(math.atan2(y, x)) % 360; beta = math.degrees(math.atan2(z, math.hypot(x, y))); return lam, beta
def sunlon(e):
    L0, B0, R0 = Earth.geometric_heliocentric_position(e); return (float(L0) + 180) % 360
def series(y0, m0, d0, days):
    e0 = Epoch(Epoch(y0, m0, d0).jde() + 0.5); out = []  # samples at noon UT
    for k in range(days):
        e = Epoch(e0.jde() + k); lj, bj = geo(Jupiter, e); ls, bs = geo(Saturn, e); out.append([round(e.jde(), 1), round(lj, 3), round(bj, 3), round(ls, 3), round(bs, 3), round(sunlon(e), 2)])
    return out
A = series(-7, 6, 1, 900)   # 1 June 8 BC to late 6 BC
B = series(2020, 6, 1, 360)
def conj(S):
    res = []
    for a, b in zip(S, S[1:]):
        d1 = ((a[1] - a[3] + 180) % 360) - 180; d2 = ((b[1] - b[3] + 180) % 360) - 180
        if d1 * d2 < 0 and abs(d1) < 10: c = a if abs(d1) < abs(d2) else b; res.append((c[0], c[1], round(math.hypot(((c[1] - c[3] + 180) % 360) - 180, c[2] - c[4]), 3)))
    return res
def cal(jd):
    e = Epoch(jd); y, m, d = e.get_date(); return f"{int(y)}-{int(m):02d}-{int(d):02d}"
for name, S in (("7BC", A), ("2020", B)):
    for jd, lon, sep in conj(S): print(name, cal(jd), "lon", round(lon, 2), "sep deg", sep, "elong from Sun", round(((lon - [r for r in S if r[0] == jd][0][5] + 180) % 360) - 180, 1))
    mn = min(S, key=lambda r: math.hypot(((r[1] - r[3] + 180) % 360) - 180, r[2] - r[4])); print(name, "closest", cal(mn[0]), round(math.hypot(((mn[1] - mn[3] + 180) % 360) - 180, mn[2] - mn[4]), 3))
data = {"bc": {"jd0": A[0][0], "rows": [r[1:] for r in A]}, "ad": {"jd0": B[0][0], "rows": [r[1:] for r in B]}}
open("../advent/day-24-star-of-bethlehem/star_data.js", "w").write("export const STAR = " + json.dumps(data, separators=(",", ":")) + ";\n")
