"""RTG power: plutonium-238 decay (half-life 87.7 years) times an exponential thermocouple degradation fitted to two
published points: 470 W at launch (1977.7) and about 285 W (Voyager 1) at the start of 2008."""
import numpy as np, json
t0 = 1977.67; P0 = 470.0; T12 = 87.7
tau = -(2008.0 - t0) / np.log(285.0 / (P0 * 2 ** (-(2008.0 - t0) / T12)))
P = lambda y: P0 * 2 ** (-(y - t0) / T12) * np.exp(-(y - t0) / tau)
for y in (1979, 1989, 2000, 2008, 2020, 2026.9, 2030, 2035):
    print(y, round(float(P(y)), 1), 'slope', round(float(-(P(y) * (np.log(2) / T12 + 1 / tau))), 2))
print('tau', tau)
json.dump(dict(tau=tau, years=np.arange(1977.7, 2040, 0.1).tolist(), P=[float(P(y)) for y in np.arange(1977.7, 2040, 0.1)], decay_only=[float(P0 * 2 ** (-(y - t0) / T12)) for y in np.arange(1977.7, 2040, 0.1)]), open('power.json', 'w'))
