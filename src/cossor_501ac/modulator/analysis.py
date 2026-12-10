"""Design numbers for the three-channel AM modulator in Cossor 501AC Part 3.

Run:  python3 analysis.py
Writes spectrum.csv and spurs.csv next to the post, and prints every number
quoted in the text (detector limits, Si5351 settings, filter values, level budget).
"""
from fractions import Fraction
from math import pi, sin, sqrt, log10, ceil
from pathlib import Path
import csv
import numpy as np

POST = Path(__file__).resolve().parents[3] / "electronics" / "cossor-501ac-3"

# ---------------------------------------------------------------- the set
IF = 470.0                                # kc/s, from the service sheet
BANDS = {                                 # from the wavelength ranges on the dial
    "LW": (299792.458 / 2050, 299792.458 / 940),
    "MW": (299792.458 / 575, 299792.458 / 187),
    "SW": (299792.458 / 51.3, 299792.458 / 15.8),
}
Q_AERIAL = 80                             # the same assumption as Part 1

# ---------------------------------------------------------------- 1. detector limits
R8, R9, R6, R10 = 47e3, 500e3, 2.2e6, 4.7e6
C21 = C22 = 100e-12


def par(*rs):
    return 1 / sum(1 / r for r in rs)


R_dc = R8 + R9
R_ac_max = R8 + par(R9, R6, R10)          # volume at maximum: grid leak across the whole track
R_ac_min = R8 + par(R9, R6)               # volume at minimum
tau = (C21 + C22) * R_ac_max
m_max = R_ac_max / R_dc


def f_diag(m):
    """Highest modulating frequency without diagonal clipping, omega*tau <= sqrt(1-m^2)/m."""
    return sqrt(1 - m * m) / m / tau / (2 * pi)


# ---------------------------------------------------------------- 2. Si5351 plan
XTAL = 25_000_000
PLL_MULT = 32
F_PLL = XTAL * PLL_MULT                   # 800 MHz, inside 600-900 MHz


def si5351_plan(f_out):
    """MultiSynth a + b/c and R divider for f_out (Hz). Divider must be 8..2048 (4 is integer-only)."""
    r = 1
    while F_PLL / (f_out * r) > 2048:
        r *= 2
    ratio = Fraction(F_PLL, int(round(f_out * r)))
    a = ratio.numerator // ratio.denominator
    rem = ratio - a
    b, c = rem.numerator, rem.denominator
    assert 8 <= a <= 2048 and c <= 0xFFFFF
    f_actual = F_PLL / (a + Fraction(b, c)) / r
    return a, b, c, r, float(f_actual)


# ---------------------------------------------------------------- 3. filters
R0 = 1000.0                               # filter and combiner impedance


def butterworth_g(n):
    return [2 * sin((2 * k - 1) * pi / (2 * n)) for k in range(1, n + 1)]


def ladder(n, fc, r0=R0):
    """Shunt-C first Butterworth low-pass: list of ('C'|'L', value)."""
    w = 2 * pi * fc
    out = []
    for k, g in enumerate(butterworth_g(n)):
        out.append(("C", g / (w * r0)) if k % 2 == 0 else ("L", g * r0 / w))
    return out


E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]


def e12(x):
    d = 10 ** np.floor(log10(x))
    m = x / d
    best = min(E12 + [10.0], key=lambda v: abs(log10(v / m)))
    return best * d


def ladder_response(elems, f, rs=R0, rl=R0):
    """Gain V_load / (V_source/2) of a doubly terminated ladder, via ABCD matrices."""
    s = 2j * pi * np.asarray(f, dtype=float)
    A = np.ones_like(s); B = np.zeros_like(s); C = np.zeros_like(s); D = np.ones_like(s)
    for kind, v in elems:
        if kind == "C":       # shunt admittance
            y = s * v
            A, B, C, D = A + B * y, B, C + D * y, D
        else:                 # series impedance
            z = s * v
            A, B, C, D = A, A * z + B, C, C * z + D
    vl_over_vs = rl / (A * rl + B + rs * (C * rl + D))
    return np.abs(2 * vl_over_vs)


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-30))


FILTERS = {"LW": (7, 250e3), "MW": (7, 1.1e6)}

# ---------------------------------------------------------------- 4. combiner and level budget
N_PORTS = 4                                # three inputs, one output
R_ARM = R0 * (N_PORTS - 2) / N_PORTS    # resistive star: every port then sees R0


def combiner_gain():
    """Voltage at the output port over the voltage at one driven input port, others matched."""
    # node voltage Vn; driven port: source Vs through R0 (the filter's output impedance) then R_ARM
    # every other port: R_ARM + R0 to ground
    g_driven = 1 / (R0 + R_ARM)
    g_other = 1 / (R_ARM + R0)
    vs = 1.0
    vn = vs * g_driven / (g_driven + (N_PORTS - 1) * g_other)
    v_out = vn * R0 / (R_ARM + R0)
    i_in = (vs - vn) / (R0 + R_ARM)
    v_in_port = vs - i_in * R0
    z_in = v_in_port / i_in
    return v_out / v_in_port, z_in


V0 = 1.25                                  # bias at the switch input
R_TERM, R_TOP, R_BOT = 1000.0, 22000.0, 470.0  # port termination, then 22k into a 470 ohm level pot

# ---------------------------------------------------------------- 5. line spectrum and spurs
def c_k(k, D):
    return D if k == 0 else 2 * sin(k * pi * D) / (k * pi)


def image_rejection_db(fs, fi, q=Q_AERIAL):
    return 20 * log10(sqrt(1 + q * q * (fi / fs - fs / fi) ** 2))


def band_of(f):
    for name, (lo, hi) in BANDS.items():
        if lo <= f <= hi:
            return name
    return None


def channel_lines(ch, D, kmax=15):
    """Carrier and harmonic lines of one channel, in dB relative to its own wanted carrier at the output."""
    n, fc_filt = FILTERS[ch["filter"]]
    elems = ladder(n, fc_filt)
    ref = abs(c_k(1, D)) * ladder_response(elems, [ch["f"] * 1e3])[0]
    lines = []
    for k in range(1, kmax + 1):
        a = abs(c_k(k, D))
        if a < 1e-9:
            continue
        f = k * ch["f"]
        h = ladder_response(elems, [f * 1e3])[0]
        lines.append({"channel": ch["name"], "k": k, "f": f, "level": float(db(a * h / ref))})
    return lines


def spurs(lines):
    out = []
    for ln in lines:
        b = band_of(ln["f"])
        if b:
            out.append({**ln, "dial": ln["f"], "band": b, "how": "direct", "at_dial": ln["level"]})
        fd = ln["f"] - 2 * IF
        b2 = band_of(fd) if fd > 0 else None
        if b2:
            rej = image_rejection_db(fd, ln["f"])
            out.append({**ln, "dial": fd, "band": b2, "how": "image", "at_dial": ln["level"] - rej})
    return out


CHANNELS = [
    {"name": "Light (Radio 2)", "f": 200.0, "filter": "LW"},
    {"name": "Third (Radio 3)", "f": 647.0, "filter": "MW"},
    {"name": "Home (Radio 4)", "f": 908.0, "filter": "MW"},
]

if __name__ == "__main__":
    print("== Detector")
    print(f"R_dc = {R_dc/1e3:.0f}k, R_ac = {R_ac_max/1e3:.0f}k (vol max) .. {R_ac_min/1e3:.0f}k (vol min)")
    print(f"m_max = R_ac/R_dc = {m_max:.3f} .. {R_ac_min/R_dc:.3f}")
    print(f"tau = {tau*1e6:.1f} us")
    for m in (0.3, 0.5, 0.75):
        print(f"  m = {m}: diagonal clipping above {f_diag(m):.0f} Hz")

    print("\n== Si5351 (PLL A = 25 MHz x 32 = 800 MHz), outputs at twice the carrier")
    for ch in CHANNELS:
        a, b, c, r, fa = si5351_plan(2 * ch["f"] * 1e3)
        print(f"  {ch['name']:16s} 2 x {ch['f']:.0f} kHz: divider {a} + {b}/{c}, R/{r}, "
              f"out {fa:.4f} Hz, carrier {fa/2:.4f} Hz")

    print("\n== Filters (1 kOhm, shunt C first)")
    for name, (n, fc) in FILTERS.items():
        el = ladder(n, fc)
        el_std = [(k, e12(v)) for k, v in el]
        print(f"  {name}: {n}-pole Butterworth, fc = {fc/1e3:.0f} kHz")
        for (k, v), (_, vs) in zip(el, el_std):
            unit = "pF" if k == "C" else "uH"
            sc = 1e12 if k == "C" else 1e6
            print(f"     {k} = {v*sc:8.1f} {unit}   E12 {vs*sc:8.1f}")
        fs = np.array([200, 400, 600, 647, 908, 1000, 1294, 1400, 1941, 2724]) * 1e3
        ex, st = ladder_response(el, fs), ladder_response(el_std, fs)
        for f, x, y in zip(fs, db(ex), db(st)):
            print(f"     {f/1e3:6.0f} kHz: {x:7.1f} dB (exact)  {y:7.1f} dB (E12)")

    print("\n== Combiner and level")
    g, zin = combiner_gain()
    print(f"  arm resistors {R_ARM:.0f} ohm, input impedance {zin:.0f} ohm, gain {g:.4f} ({db(g):.1f} dB)")
    v_switch = c_k(1, 0.5) * V0
    v_port = v_switch / 2
    v_comb = v_port * g
    v_ae = v_comb * R_BOT / (R_TOP + R_BOT)
    print(f"  carrier at switch {v_switch:.3f} V pk, after filter {v_port:.3f} V pk, "
          f"after combiner {v_comb*1e3:.0f} mV pk, at cable {v_ae*1e3:.2f} mV pk (pot at max)")

    print("\n== Spurs on the dial")
    with open(POST / "spectrum.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case", "channel", "k", "f_khz", "level_db"])
        all_spurs = {}
        for case, D in (("divide-by-two, 50 % duty", 0.5), ("Si5351 direct, 45 % duty", 0.45)):
            lines = [ln for ch in CHANNELS for ln in channel_lines(ch, D)]
            for ln in lines:
                w.writerow([case, ln["channel"], ln["k"], f"{ln['f']:.1f}", f"{ln['level']:.2f}"])
            all_spurs[case] = sorted(spurs(lines), key=lambda s: -s["at_dial"])
    with open(POST / "spurs.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case", "channel", "k", "f_khz", "dial_khz", "band", "how", "level_db"])
        for case, sp in all_spurs.items():
            print(f"  {case}")
            for s in sp:
                w.writerow([case, s["channel"], s["k"], f"{s['f']:.1f}", f"{s['dial']:.1f}",
                            s["band"], s["how"], f"{s['at_dial']:.1f}"])
                if s["k"] > 1 or s["how"] == "image":
                    if s["at_dial"] > -100:
                        print(f"    {s['channel']:16s} k={s['k']:2d} {s['f']:7.0f} kHz -> dial "
                              f"{s['dial']:7.0f} {s['band']} ({s['how']}): {s['at_dial']:6.1f} dB")
