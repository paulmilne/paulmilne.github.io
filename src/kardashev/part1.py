import numpy as np, json
# World primary energy, EJ per year (approximate: Smil 2017 to 1965, Energy Institute thereafter; 2024 = 592 EJ, 2025 just over 600 EJ)
hist = {1800: 20, 1850: 25, 1900: 44, 1925: 63, 1950: 103, 1965: 160, 1980: 290, 1990: 350, 2000: 415, 2010: 520, 2020: 565, 2024: 592, 2025: 602}
YR = 365.25 * 86400
K = lambda P: (np.log10(P) - 6) / 10
rows = []
for y, ej in hist.items():
    P = ej * 1e18 / YR; rows.append([y, P, K(P)]); print(y, f'{P/1e12:6.2f} TW  K = {K(P):.3f}')
P0 = hist[2025] * 1e18 / YR
targets = {'Sagan Type I (10^16 W)': 1e16, 'all sunlight hitting Earth (1.74e17 W)': 1.74e17, 'Sagan Type II (10^26 W)': 1e26, "the Sun's output (3.83e26 W)": 3.83e26, 'Type III, a galaxy (~4e37 W)': 4e37}
grow = {}
for g in (0.01, 0.023, 0.03):
    grow[g] = {k: float(np.log(v / P0) / np.log(1 + g)) for k, v in targets.items()}
    print(g, {k: round(v) for k, v in grow[g].items()})
# waste heat: Earth absorbs ~1.22e17 W of sunlight; extra power P raises effective (and, holding the greenhouse effect fixed, surface) temperature by (1 + P/Pabs)^(1/4)
Pabs = 240 * 5.1e14; T0 = 288.0
def Tsurf(P): return T0 * (1 + P / Pabs) ** 0.25
Pboil = Pabs * ((373.15 / T0) ** 4 - 1); print('P to boil', Pboil, 'years at 2.3%', np.log(Pboil / P0) / np.log(1.023))
for P in (P0, 1e15, 1e16, 1e17): print(f'{P:.1e} W  dT = {Tsurf(P) - T0:.3f} K')
json.dump(dict(hist=rows, P0=P0, grow={str(k): v for k, v in grow.items()}, Pabs=Pabs, Pboil=Pboil), open('part1.json', 'w'), indent=1)
