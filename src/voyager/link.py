"""Voyager X-band link budget. Received power, noise, Eb/N0 and the data rate supported, against distance."""
import numpy as np, json
c = 299792458.0; k = 1.380649e-23; AU = 1.495978707e11
f = 8.4205e9; lam = c / f
def dB(x): return 10 * np.log10(x)
def gain(D, eff): return eff * (np.pi * D / lam) ** 2
Pt = 18.0                          # W, X-band TWTA high power (Ludwig & Taylor)
Gt = 10 ** (48.2 / 10)             # 3.66 m HGA
G70 = gain(70, 0.60); G64 = gain(64, 0.58); G34 = gain(34, 0.62)
Tsys = 22.0                        # K, 70 m at X-band near zenith, approx
L_other = 10 ** (-3.0 / 10)        # pointing, polarisation, atmosphere, implementation, carrier power: ~3 dB
EbN0_req = {'uncoded (BER 1e-5)': 9.6, 'convolutional k=7 r=1/2 (BER 5e-3)': 2.5, 'conv + Reed-Solomon (BER 1e-6)': 2.5, 'turbo / LDPC today': 1.0, 'Shannon limit': -1.59}
def rate(d_m, Gr, T=Tsys, req=2.5, margin=3.0):
    Pr = Pt * Gt * Gr * (lam / (4 * np.pi * d_m)) ** 2 * L_other
    N0 = k * T
    return Pr, Pr / N0 / 10 ** ((req + margin) / 10)
print(f'70 m gain {dB(G70):.1f} dBi, 64 m {dB(G64):.1f}, 34 m {dB(G34):.1f}; EIRP {dB(Pt*Gt):.1f} dBW')
for name, d_au, G, T in [('Jupiter 1979 (64 m)', 4.6, G64, 25), ('Saturn 1981 (64 m)', 9.6, G64, 25), ('Uranus 1986 (64 m + arrays ~ +3 dB)', 19.6, G64 * 2.0, 25), ('Neptune 1989 (70 m + VLA ~ +5.6 dB)', 29.2, G70 * 10 ** 0.56, 22), ('V1 2026 one light-day (70 m)', 173.1, G70, 22), ('V1 2026 (34 m)', 173.1, G34, 25)]:
    Pr, R = rate(d_au * AU, G, T)
    print(f'{name:38s} Pr = {Pr:.2e} W ({dB(Pr):.1f} dBW = {dB(Pr)+30:.1f} dBm)  supportable rate ~ {R:,.0f} bit/s')
