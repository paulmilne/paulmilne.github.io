"""Switch-on model for the raw HT on C31 (Part 5). Same equations as the post's widget.

C31 dV/dt = g_r e_r(t) max(V_pk - V, 0) - G_l e_l(t) V, with logistic emission onsets
e(t) = 1 / (1 + exp(-(t - t0)/w)). In the steady state V = V_pk / (1 + G_l/g_r); G_l/g_r = 0.4 makes
the running HT 392/1.4 = 280 V, matching the service sheet and Part 2's mains model (392 V peak per
half-winding). G_l is the sheet's 58 mA at 280 V. The onset times are guesses for a logger to replace.
"""
import numpy as np

V_PK, C31 = 392.0, 16e-6
G_L = 0.058 / 280.0
G_R = G_L / 0.4


def ht(t, t_r=12.0, t_l=15.0, w=2.0):
    e = lambda tt, t0: 1 / (1 + np.exp(-(tt - t0) / w))
    v = np.zeros_like(t)
    for i in range(1, len(t)):
        dt = t[i] - t[i - 1]
        vi = v[i - 1]
        dv = (G_R * e(t[i], t_r) * max(V_PK - vi, 0) - G_L * e(t[i], t_l) * vi) / C31
        v[i] = vi + dv * dt
    return v


if __name__ == "__main__":
    t = np.linspace(0, 60, 60001)
    for tr, tl in ((12, 15), (12, 12), (15, 12), (10, 18)):
        h = ht(t, tr, tl)
        i = h.argmax()
        print(f"rectifier onset {tr:4.1f} s, load onset {tl:4.1f} s: peak {h[i]:.0f} V at {t[i]:.1f} s, "
              f"final {h[-1]:.0f} V")
    ratio = (3e6 + 16e3) / 16e3
    print(f"divider ratio {ratio:.1f}: 280 V -> {280/ratio:.2f} V, 392 V -> {392/ratio:.2f} V, "
          f"3.1 V full scale -> {3.1*ratio:.0f} V; divider current {280/3.016e6*1e6:.0f} uA")
    vc = 6.3 / 2 * 0.25
    print(f"heater: half winding 3.15 V rms -> {vc:.3f} V rms at the ADC, peak swing +/-{vc*2**0.5:.2f} V "
          f"about {1.65*30/40:.3f} V")
    for surf, d, th in ((74, 20, 10), (74, 20, 8), (85, 20, 10), (95, 20, 10)):
        print(f"surface {surf} C, hot spot +{d}: ageing x{2**((surf+d-105)/th):.2f} (theta {th} K)")
