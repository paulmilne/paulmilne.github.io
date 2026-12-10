"""Turn the ngspice output in out/ into the CSV files used by the Circuit Fundamentals posts,
and check every simulation against the closed-form result quoted in the text.

Usage: python3 analyse.py <path to electronics/circuit-fundamentals>
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import quad

POSTS = Path(sys.argv[1] if len(sys.argv) > 1 else "../../../electronics/circuit-fundamentals")
P1, P2, P3 = POSTS / "part-1-dc-networks", POSTS / "part-2-ac-impedance", POSTS / "part-3-time-frequency"


def load(name):
    d = np.loadtxt(f"out/{name}.dat", skiprows=1)
    return d


def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([f"{x:.6g}" for x in r])
    print(f"wrote {path} ({len(rows)} rows)")


# ---------------------------------------------------------------- Part 1: bridge
V, R1, R2, R3 = 5.0, 1e3, 1e3, 1e3
a = load("bridge_rg500")
b = load("bridge_open")
Rx = a[:, 0]
ig_sim = a[:, 1]
den = R1 * R2 * (R3 + Rx) + R3 * Rx * (R1 + R2) + 500 * (R1 + R2) * (R3 + Rx)
ig_th = V * (R2 * R3 - R1 * Rx) / den
vg_sim = b[:, 2] - b[:, 3]                       # V_B - V_D, detector open
vg_th = V * (R2 / (R1 + R2) - Rx / (R3 + Rx))
assert np.max(np.abs(ig_sim - ig_th)) < 1e-12 and np.max(np.abs(vg_sim - vg_th)) < 1e-6
delta = Rx / 1e3 - 1
print(f"bridge: ngspice matches the closed form; 1% change gives {vg_th[np.argmin(abs(delta-0.01))]*1e3:.3f} mV open-circuit")
write(P1 / "bridge_sweep.csv", ["Rx", "delta_pct", "ig_uA_spice", "ig_uA_formula", "vg_mV_spice", "vg_mV_formula", "vg_mV_linear"],
      np.column_stack([Rx, 100 * delta, ig_sim * 1e6, ig_th * 1e6, vg_sim * 1e3, vg_th * 1e3, -V * delta / 4 * 1e3]))

# ---------------------------------------------------------------- Part 2: series RLC impedance
a = load("rlc_ac")
f = a[:, 0]
vin = a[:, 1] + 1j * a[:, 2]
i = -(a[:, 3] + 1j * a[:, 4])                    # current out of the source + terminal
Z = vin / i
w = 2 * np.pi * f
Zth = 10 + 1j * (w * 100e-6 - 1 / (w * 1e-9))
assert np.max(np.abs(Z - Zth) / np.abs(Zth)) < 1e-6
f0 = 1 / (2 * np.pi * np.sqrt(100e-6 * 1e-9))
print(f"rlc_ac: ngspice impedance matches R + j(wL - 1/wC); f0 = {f0/1e3:.2f} kHz, |Z|min = {np.abs(Z).min():.3f} ohm")
keep = slice(None, None, 2)
write(P2 / "rlc_ac.csv", ["f_Hz", "R", "X", "absZ", "phase_deg"],
      np.column_stack([f[keep], Z.real[keep], Z.imag[keep], np.abs(Z)[keep], np.degrees(np.angle(Z))[keep]]))

# ---------------------------------------------------------------- Part 2: AC bridges
rows = {}
for name in ("maxwell_bal", "maxwell_r1", "maxwell_c1", "wien"):
    a = load(name)
    vd = (a[:, 1] + 1j * a[:, 2]) - (a[:, 3] + 1j * a[:, 4])
    rows[name] = (a[:, 0], np.abs(vd))
fb, bal = rows["maxwell_bal"]
print(f"maxwell balanced: largest detector voltage {bal.max():.2e} V across 10 Hz - 100 kHz")
assert bal.max() < 1e-9
fw, wien = rows["wien"]
print(f"wien: null at {fw[np.argmin(wien)]:.0f} Hz (theory 1591.5 Hz)")
# analytic checks for the two unbalanced Maxwell cases
wv = 2 * np.pi * fb
def maxwell_vd(R1, C1):
    Z1 = 1 / (1 / R1 + 1j * wv * C1); Zx = 50 + 1j * wv * 10e-3
    return np.abs(1e3 / (Z1 + 1e3) - Zx / (1e3 + Zx))
assert np.allclose(rows["maxwell_r1"][1], maxwell_vd(20.4e3, 10e-9), rtol=1e-5)
assert np.allclose(rows["maxwell_c1"][1], maxwell_vd(20e3, 10.2e-9), rtol=1e-5)
db = lambda x: 20 * np.log10(np.maximum(x, 1e-12))
write(P2 / "ac_bridges.csv", ["f_Hz", "maxwell_R1_dB", "maxwell_C1_dB", "wien_dB"],
      np.column_stack([fb, db(rows["maxwell_r1"][1]), db(rows["maxwell_c1"][1]), db(wien)]))

# ---------------------------------------------------------------- Part 3: step responses
L, C = 10e-3, 100e-9
w0 = 1 / np.sqrt(L * C)
out = []
for z, tag in ((0.2, "0p2"), (1.0, "1"), (2.0, "2")):
    a = load(f"step_{tag}")
    t, v = a[:, 0], a[:, 1]
    if z < 1:
        wd = w0 * np.sqrt(1 - z**2)
        vt = 1 - np.exp(-z * w0 * t) * (np.cos(wd * t) + z / np.sqrt(1 - z**2) * np.sin(wd * t))
    elif z == 1:
        vt = 1 - np.exp(-w0 * t) * (1 + w0 * t)
    else:
        s1, s2 = -w0 * (z - np.sqrt(z**2 - 1)), -w0 * (z + np.sqrt(z**2 - 1))
        vt = 1 + (s2 * np.exp(s1 * t) - s1 * np.exp(s2 * t)) / (s1 - s2)
    err = np.max(np.abs(v - vt))
    print(f"step zeta={z}: max |ngspice - analytic| = {err:.2e} V, peak {v.max():.4f}")
    assert err < 2e-3
    tg = np.linspace(0, 1.2e-3, 481)
    out += [[z, tt * 1e6, np.interp(tt, t, v), np.interp(tt, t, vt)] for tt in tg]
write(P3 / "rlc_step.csv", ["zeta", "t_us", "v_spice", "v_formula"], np.array(out))

# ---------------------------------------------------------------- Part 3: Kramers-Kronig demonstration
zeta = 0.3
H = lambda u: 1 / (1 - u**2 + 2j * zeta * u)
def hilb(fun, u0, lim=400.0):
    g = lambda up: (fun(up) - fun(u0)) / (u0 - up)
    val = quad(g, -lim, lim, points=[u0], limit=800)[0]
    val += fun(u0) * np.log(abs((u0 + lim) / (u0 - lim)))
    return val / np.pi
us = np.linspace(0.02, 3.0, 150)
kk = []
for u in us:
    kk.append([u, H(u).real, H(u).imag, hilb(lambda x: H(x).imag, u), -hilb(lambda x: H(x).real, u)])
kk = np.array(kk)
print(f"kk: max reconstruction error {np.max(np.abs(kk[:,3]-kk[:,1])):.1e} (real), {np.max(np.abs(kk[:,4]-kk[:,2])):.1e} (imag)")
write(P3 / "kramers_kronig.csv", ["u", "Hr", "Hi", "Hr_from_Hi", "Hi_from_Hr"], kk)
