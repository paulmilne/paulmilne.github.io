import numpy as np, json
G = 6.674e-11; Ms = 1.989e30; GM = 1.32712440018e20; L = 3.828e26; c = 2.998e8; sig = 5.670374e-8; AU = 1.496e11; h = 6.626e-34; kB = 1.381e-23
out = {}
# shell stress: membrane stress in a self-supporting shell held up against the Sun's gravity, sigma = G M rho / (2 R), independent of thickness
for rho, mat in ((2000, 'rock-like, 2,000 kg/m³'), (3500, 'diamond, 3,500 kg/m³')):
    s = GM * rho / (2 * AU); print(mat, f'{s/1e9:.0f} GPa'); out[f'stress_{rho}'] = s
# area and mass
A = 4 * np.pi * AU ** 2; out['area'] = A; Mmerc = 3.30e23; Mjup = 1.898e27; Mearth = 5.97e24
for S in (1e-3, 0.1, 1.0, 10.0): print(f'Sigma {S} kg/m2: mass {S*A:.2e} kg = {S*A/Mmerc:.2f} Mercury = {S*A/Mearth:.3f} Earth')
# statite critical areal density (radiation pressure = gravity): sigma = L / (4 pi c G M)
scrit = L / (4 * np.pi * c * GM); print('statite critical', scrit * 1000, 'g/m2'); out['statite'] = scrit
# equilibrium temperature of a complete shell radiating outward only, and of a swarm element radiating from both faces
for R in (0.2, 0.5, 1, 2, 5, 10):
    T1 = (L / (4 * np.pi * (R * AU) ** 2 * sig)) ** .25; T2 = (L / (8 * np.pi * (R * AU) ** 2 * sig)) ** .25
    print(f'R = {R} AU: shell T = {T1:.0f} K (peak {2898/T1:.1f} um), two-sided element {T2:.0f} K; Carnot vs 5772 K: {1 - T1/5772:.3f}')
# Mercury: binding energy and an exponential build-out
Rm = 2.44e6; U = 3 * G * Mmerc ** 2 / (5 * Rm); print('Mercury binding energy', U, 'J; = solar output for', U / L, 's')
# simple self-replicating model: collectors (1 kg/m2) at 1 AU capture 1361 W/m2 at 30% efficiency; each kg of new collector costs e J (lifting from Mercury + processing)
e = G * Mmerc / Rm + 2e7; P_per_kg = 1361 * 0.3 / 1.0; td = e / P_per_kg * np.log(2); print('energy per kg', e, 'doubling time (energy limited)', td / 3600, 'h')
for overhead in (1, 10, 100):
    n = np.log2(Mmerc / 1e6); print(f'overhead {overhead}: {n:.0f} doublings from 1,000 t, total {n * td * overhead / 86400 / 365.25:.2f} years')
# Spectral energy distribution of a Sun-like star with a partial swarm at 1 AU (T ~ 394 K), seen from afar: lambda F_lambda (arbitrary)
lam = np.logspace(-1, 2.2, 600) * 1e-6
def B(l, T): return 2 * h * c ** 2 / l ** 5 / np.expm1(h * c / (l * kB * T))
def sed(Ts, f, Tds, Rstar=6.96e8):
    star = (1 - f) * np.pi * B(lam, Ts) * 4 * np.pi * Rstar ** 2
    Lstar = 4 * np.pi * Rstar ** 2 * sig * Ts ** 4; Rds = np.sqrt(f * Lstar / (4 * np.pi * sig * Tds ** 4)) if f > 0 else 0
    ds = np.pi * B(lam, Tds) * 4 * np.pi * Rds ** 2
    return (lam * (star + ds)).tolist()
out['lam_um'] = (lam * 1e6).tolist(); out['sed_sun'] = {str(f): sed(5772, f, 300) for f in (0, 0.1, 0.5, 0.9, 0.99)}
out['sed_m'] = {str(f): sed(3200, f, 300, 0.35 * 6.96e8) for f in (0, 0.05, 0.2)}
json.dump(out, open('part2.json', 'w'))
