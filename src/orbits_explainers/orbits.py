"""Planet positions from JPL's approximate Keplerian elements (Standish, valid 1800-2050) and a universal-variable
Lambert solver. Units: km, s. Heliocentric ecliptic J2000."""
import numpy as np
AU = 1.495978707e8; MU_SUN = 1.32712440018e11; DAY = 86400.0
EL = {  # a e I L varpi Omega, and rates per Julian century
 'earth':   ([1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0], [0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0]),
 'mars':    ([1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891], [0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343]),
 'jupiter': ([5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909], [-0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106]),
 'saturn':  ([9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448], [-0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794]),
 'uranus':  ([19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503], [-0.00196176, -0.00004397, -0.00242939, 428.48202785, 0.40805281, 0.04240589]),
 'neptune': ([30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574], [0.00026291, 0.00005105, 0.00035372, 218.45945325, -0.32241464, -0.00508664])}
MU = {'jupiter': 1.26686534e8, 'saturn': 3.7931187e7, 'uranus': 5.793939e6, 'neptune': 6.836529e6, 'earth': 3.986004418e5}
RAD = {'jupiter': 71492.0, 'saturn': 60268.0, 'uranus': 25559.0, 'neptune': 24764.0, 'earth': 6378.0}
def jd(y, m, d, h=0.0):
    if m <= 2: y -= 1; m += 12
    A = y // 100; B = 2 - A + A // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + h / 24 + B - 1524.5
def state(p, JD):
    T = (JD - 2451545.0) / 36525.0; e0, r = map(np.array, EL[p]); a, e, I, L, w, O = e0 + r * T
    a *= AU; I, L, w, O = np.radians([I, L, w, O]); om = w - O; M = (L - w + np.pi) % (2 * np.pi) - np.pi
    E = M
    for _ in range(30): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E); n = np.sqrt(MU_SUN / a ** 3); rr = a * (1 - e * np.cos(E))
    vx, vy = -a * n * np.sin(E) / (1 - e * np.cos(E)), a * n * np.sqrt(1 - e * e) * np.cos(E) / (1 - e * np.cos(E))
    co, so, cO, sO, cI, sI = np.cos(om), np.sin(om), np.cos(O), np.sin(O), np.cos(I), np.sin(I)
    R = np.array([[co * cO - so * sO * cI, -so * cO - co * sO * cI], [co * sO + so * cO * cI, -so * sO + co * cO * cI], [so * sI, co * sI]])
    return R @ np.array([x, y]), R @ np.array([vx, vy])
def stumpff(z):
    if z > 1e-8: s = np.sqrt(z); return (1 - np.cos(s)) / z, (s - np.sin(s)) / s ** 3
    if z < -1e-8: s = np.sqrt(-z); return (np.cosh(s) - 1) / -z, (np.sinh(s) - s) / s ** 3
    return 0.5, 1 / 6
def lambert(r1, r2, tof, mu=MU_SUN):
    """Single-revolution prograde Lambert (Curtis, universal variables, bisection on z)."""
    R1, R2 = np.linalg.norm(r1), np.linalg.norm(r2); c = np.cross(r1, r2)
    dth = np.arccos(np.clip(np.dot(r1, r2) / (R1 * R2), -1, 1))
    if c[2] < 0: dth = 2 * np.pi - dth
    A = np.sin(dth) * np.sqrt(R1 * R2 / (1 - np.cos(dth)))
    def y(z): C, S = stumpff(z); return R1 + R2 + A * (z * S - 1) / np.sqrt(C)
    def F(z):
        C, S = stumpff(z); yy = y(z)
        if yy < 0: return -np.inf
        return (yy / C) ** 1.5 * S + A * np.sqrt(yy) - np.sqrt(mu) * tof
    lo, hi = -4 * np.pi ** 2 * 4, 4 * np.pi ** 2 - 1e-6
    while y(lo) < 0 or np.isinf(F(lo)): lo += 0.1
    if F(lo) > 0: return None
    for _ in range(70):
        mid = 0.5 * (lo + hi); f = F(mid)
        if np.isinf(f) or f < 0: lo = mid
        else: hi = mid
    z = 0.5 * (lo + hi); yy = y(z); f = 1 - yy / R1; g = A * np.sqrt(yy / mu); gd = 1 - yy / R2
    v1 = (r2 - f * r1) / g; v2 = (gd * r2 - r1) / g
    return v1, v2
def flyby(vin, vout, p):
    """Given v_inf in and out (planet frame), return |vin|, |vout|, turn angle and the periapsis radius it needs."""
    a, b = np.linalg.norm(vin), np.linalg.norm(vout); d = np.arccos(np.clip(np.dot(vin, vout) / (a * b), -1, 1)); v = 0.5 * (a + b)
    rp = MU[p] / v ** 2 * (1 / np.sin(d / 2) - 1)
    return a, b, np.degrees(d), rp
