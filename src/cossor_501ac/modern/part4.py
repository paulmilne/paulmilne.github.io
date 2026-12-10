"""Numbers for Cossor 501AC Part 4: gram streaming, magic eye, LED dial lamps, fuses.

Run: python3 part4.py   (prints every figure quoted in the post)
"""
from math import sqrt, pi, sin, log10
import numpy as np

# ---------------------------------------------------------------- 1. gram input level
P_FULL, R_SPK = 2.5, 3.0            # service sheet
GAIN_WIPER = 4.0                     # Part 2: volume wiper to speaker, with feedback
v_spk = sqrt(P_FULL * R_SPK)
v_gram_full = v_spk / GAIN_WIPER     # at full volume the wiper is at the top, where the gram socket is

DAC_FS = 2.1                         # PCM5102A full scale, V rms
RA, RB = 1500.0, 1000.0              # divider: DAC -> RA -> node -> RB -> ground
v_node = DAC_FS * RB / (RA + RB)
z_src = RA * RB / (RA + RB)

R8, R9, R6 = 47e3, 500e3, 2.2e6
z_gram = 1 / (1 / R9 + 1 / R6)        # what the socket sees with the detector diode off


def h2_from_diode(rs, rd=R8, n=4096):
    """Second-harmonic distortion when positive half-cycles see an extra load of rd (diode through R8)."""
    t = np.arange(n) / n
    vs = np.sin(2 * pi * t)
    zl_neg = z_gram
    zl_pos = 1 / (1 / z_gram + 1 / rd)
    v = np.where(vs > 0, vs * zl_pos / (zl_pos + rs), vs * zl_neg / (zl_neg + rs))
    spec = np.abs(np.fft.rfft(v)) / n * 2
    return spec[2] / spec[1]


# ---------------------------------------------------------------- 2. magic eye interface
R_AGC_SRC = R6                        # AGC line is fed through R6
RIN, RF = 47e6, 4.7e6                 # inverting buffer
gain = -RF / RIN
loading = R_AGC_SRC / (R_AGC_SRC + RIN)
for v in (-1, -5, -16, -30):
    pass

# ---------------------------------------------------------------- 3. heater budget and LED lamps
HEATERS = {"7S7": 0.30, "7B7": 0.15, "7C6": 0.15, "7C5": 0.45, "7Y4": 0.50}
I_TOTAL_SHEET = 2.2
i_valves = sum(HEATERS.values())
i_lamps = I_TOTAL_SHEET - i_valves

V_RMS, VF_SCHOTTKY, V_LED, N_LED, I_LED = 6.3, 0.35, 2.9, 2, 0.020
C_RES, F_MAINS = 470e-6, 50.0
v_pk = V_RMS * sqrt(2) - 2 * VF_SCHOTTKY
ripple = I_LED / (2 * F_MAINS * C_RES)
v_avg = v_pk - ripple / 2
r_led = (v_avg - N_LED * V_LED) / I_LED
R_CHOSEN = 120.0
i_led = (v_avg - N_LED * V_LED) / R_CHOSEN
p_lamp_incand = 6.3 * 0.3
p_lamp_led = V_RMS * i_led * 1.1       # rough: rms current a little above average for a capacitor-input rectifier

# ---------------------------------------------------------------- 4. mains fuse
P_IN, V_TAP = 40.0, 240.0
i_primary = P_IN / V_TAP

if __name__ == "__main__":
    print("== Gram input")
    print(f"speaker {v_spk:.2f} V rms for 2.5 W; gram/top of volume control {v_gram_full:.2f} V rms for full output")
    print(f"DAC divider: node {v_node:.2f} V rms at full scale, source {z_src:.0f} ohm, DAC load {RA+RB:.0f} ohm")
    print(f"headroom: full scale is {20*log10(v_node/v_gram_full):.1f} dB above full output")
    print(f"gram socket impedance (diode off) {z_gram/1e3:.0f}k; coupling 1 uF corner {1/(2*pi*1e-6*z_gram):.2f} Hz")
    for rs in (100, z_src, 2200, 10e3, 47e3):
        print(f"  source {rs:7.0f} ohm: diode asymmetry gives H2 = {100*h2_from_diode(rs):.2f} %")

    print("\n== Magic-eye buffer")
    print(f"gain {gain:.2f}; AGC loading {100*loading:.1f} %")
    for v in (-1, -5, -16, -30):
        print(f"  AGC {v:4d} V -> buffer out {v*gain*(1-loading):.2f} V")

    print("\n== Heater budget")
    print(f"valves {i_valves:.2f} A; sheet total {I_TOTAL_SHEET} A; left for dial lighting {i_lamps:.2f} A")

    print("\n== LED lamp")
    print(f"peak after Schottky bridge {v_pk:.2f} V, ripple {ripple:.2f} V pk-pk, average {v_avg:.2f} V")
    print(f"R for 20 mA {r_led:.0f} ohm; with 120 ohm: {1e3*i_led:.1f} mA, ripple current {1e3*ripple/R_CHOSEN:.1f} mA pk-pk")
    print(f"per lamp: incandescent {p_lamp_incand:.2f} W, LED about {p_lamp_led:.2f} W")
    print(f"two lamps: {2*(p_lamp_incand-p_lamp_led):.1f} W less heat, {2*(0.3-i_led*1.1):.2f} A less on the heater winding")

    print("\n== Mains")
    print(f"primary current about {1e3*i_primary:.0f} mA at the 240 V tapping")
