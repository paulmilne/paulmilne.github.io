import numpy as np, json, time
from scipy.integrate import solve_ivp
# 1. integrator comparison on an eccentric Kepler orbit (mu = 1, a = 1, e = 0.6), 200 orbits
mu = 1.0; e = 0.6; a = 1.0; rp = a * (1 - e); vp = np.sqrt(mu * (1 + e) / rp)
def acc(r): return -mu * r / np.linalg.norm(r) ** 3
def energy(r, v): return 0.5 * v @ v - mu / np.linalg.norm(r)
T = 2 * np.pi; h = T / 400; N = 400 * 200
out = {}
for name in ('rk4', 'leapfrog'):
    r = np.array([rp, 0.0]); v = np.array([0.0, vp]); E0 = energy(r, v); Es = []
    for k in range(N):
        if name == 'rk4':
            k1v = acc(r); k1r = v; k2v = acc(r + h / 2 * k1r); k2r = v + h / 2 * k1v; k3v = acc(r + h / 2 * k2r); k3r = v + h / 2 * k2v; k4v = acc(r + h * k3r); k4r = v + h * k3v
            r = r + h / 6 * (k1r + 2 * k2r + 2 * k3r + k4r); v = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        else:
            v = v + h / 2 * acc(r); r = r + h * v; v = v + h / 2 * acc(r)
        if k % 100 == 0: Es.append((energy(r, v) - E0) / abs(E0))
    out[name] = Es; print(name, 'final relative energy error', Es[-1])
# 2. Pythagorean three-body problem (Burrau 1913): masses 3, 4, 5 at rest at the vertices of a 3-4-5 triangle, G = 1
m = np.array([3.0, 4.0, 5.0])
def f(t, y):
    p = y[:6].reshape(3, 2); v = y[6:].reshape(3, 2); a_ = np.zeros((3, 2))
    for i in range(3):
        for j in range(3):
            if i != j: d = p[j] - p[i]; a_[i] += m[j] * d / np.linalg.norm(d) ** 3
    return np.r_[v.ravel(), a_.ravel()]
p0 = np.array([[1.0, 3.0], [-2.0, -1.0], [1.0, -1.0]]); y0 = np.r_[p0.ravel(), np.zeros(6)]
runs = []
for eps in (0.0, 1e-6):
    y = y0.copy(); y[0] += eps; t0 = time.time()
    s = solve_ivp(f, (0, 70), y, method='DOP853', rtol=1e-12, atol=1e-12, dense_output=True)
    ts = np.linspace(0, 70, 7001); Y = s.sol(ts); runs.append(Y[:6].T.tolist()); print('pythagorean run', eps, s.status, time.time() - t0)
out['pyth'] = runs; out['pyth_t'] = np.linspace(0, 70, 7001).tolist()
json.dump(out, open('twobody.json', 'w'))
