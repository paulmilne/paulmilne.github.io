import numpy as np, json, time
from scipy.integrate import solve_ivp
out = {}
# --- action along trial paths: harmonic oscillator x'' = -x (m = w = 1), fixed endpoints, for T below and above half a period
def action(T, a, k=1, n=2001):
    t = np.linspace(0, T, n); A = 1.0
    # true path joining x(0)=0 and x(T)=A*sin(T) is x = A sin t (exists for T != m pi)
    x = A * np.sin(t) + a * np.sin(k * np.pi * t / T); xd = np.gradient(x, t)
    return np.trapezoid(0.5 * xd ** 2 - 0.5 * x ** 2, t)
amps = np.linspace(-1, 1, 81)
out['act'] = {str(T): [float(action(T, a)) for a in amps] for T in (2.0, 4.0)}; out['act_a'] = amps.tolist()
# --- bead on a rotating hoop: equilibria vs omega (g/R = 1)
w = np.linspace(0, 3, 301); out['hoop_w'] = w.tolist(); out['hoop_eq'] = [float(np.degrees(np.arccos(1 / x ** 2))) if x > 1 else 0.0 for x in w]
# --- pendulum: Liouville cloud, symplectic Euler vs explicit Euler
def flow(q, p, h, n, method):
    for _ in range(n):
        if method == 'symp': p = p - h * np.sin(q); q = q + h * p
        elif method == 'euler': q, p = q + h * p, p - h * np.sin(q)
    return q, p
th = np.linspace(0, 2 * np.pi, 400); q0 = 1.0 + 0.35 * np.cos(th); p0 = 0.0 + 0.35 * np.sin(th)
def area(q, p): return 0.5 * abs(np.dot(q, np.roll(p, -1)) - np.dot(p, np.roll(q, -1)))
res = {}
for m in ('symp', 'euler'):
    snaps = []
    for k in (0, 60, 120, 240):
        q, p = flow(q0.copy(), p0.copy(), 0.05, k, m); snaps.append([q.tolist(), p.tolist(), float(area(q, p))])
    res[m] = snaps; print(m, [round(s[2], 4) for s in snaps])
out['cloud'] = res
# --- double pendulum Poincare sections (m = l = g = 1): section theta1 = 0, p1 > 0; plot (theta2, p2)
def H(q1, q2, p1, p2):
    d = q1 - q2; return (p1 ** 2 + 2 * p2 ** 2 - 2 * p1 * p2 * np.cos(d)) / (2 * (1 + np.sin(d) ** 2)) - 2 * np.cos(q1) - np.cos(q2)
def rhs(t, y):
    q1, q2, p1, p2 = y; d = q1 - q2; den = 1 + np.sin(d) ** 2
    A = p1 * p2 * np.sin(d) / den; B = (p1 ** 2 + 2 * p2 ** 2 - 2 * p1 * p2 * np.cos(d)) * np.sin(2 * d) / (2 * den ** 2)
    return [(p1 - p2 * np.cos(d)) / den, (2 * p2 - p1 * np.cos(d)) / den, -2 * np.sin(q1) - A + B, -np.sin(q2) + A - B]
def ev(t, y): return np.sin(y[0] / 2) if False else y[0]
def cross(t, y): return np.sin(y[0])
cross.direction = 1
secs = {}
rng = np.random.default_rng(0)
for E in (-2.0, -1.0, 0.0, 1.0):
    pts = []; t0 = time.time(); n_ok = 0
    for k in range(60):
        q2 = rng.uniform(-np.pi, np.pi); p2 = rng.uniform(-2, 2)
        # solve for p1 > 0 with q1 = 0: a p1^2 + b p1 + c = 0
        d = -q2; den = 1 + np.sin(d) ** 2; a_ = 1 / (2 * den); b_ = -p2 * np.cos(d) / den; c_ = p2 ** 2 / den - 2 - np.cos(q2) - E
        disc = b_ * b_ - 4 * a_ * c_
        if disc < 0: continue
        p1 = (-b_ + np.sqrt(disc)) / (2 * a_)
        if p1 <= 0: continue
        n_ok += 1
        s = solve_ivp(rhs, (0, 400), [0, q2, p1, p2], method='DOP853', rtol=1e-9, atol=1e-9, events=cross)
        Y = s.y_events[0]
        if len(Y): Y = Y[np.abs(np.mod(Y[:, 0] + np.pi, 2 * np.pi) - np.pi) < 0.1]
        if len(Y): pts += [[float((y[1] + np.pi) % (2 * np.pi) - np.pi), float(y[3]), k] for y in Y if y[2] > 0 or True]
        if n_ok >= 28: break
    secs[str(E)] = pts; print('E', E, n_ok, len(pts), round(time.time() - t0, 1))
out['poincare'] = secs
json.dump(out, open('sims.json', 'w'))
