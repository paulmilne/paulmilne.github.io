"""The internal model principle: which controllers reject which disturbances, robustly. Part 3."""
import json, numpy as np
from numpy.polynomial import polynomial as Pn
KP, KI, KI2, KR, W0 = 2.0, 1.0, 0.3, 1.5, 1.0
def char_poly(k=1.0, a=1.0, b=0.5, integ=True, dbl=False, res=True):
    """Closed-loop characteristic polynomial for plant k/((a s+1)(b s+1)) and C = KP + KI/s + KI2/s^2 + KR s/(s^2+W0^2).
    Returned in ascending powers. 1 + C G = 0 -> Dc Dg + Nc Ng = 0."""
    # controller numerator/denominator over common denominator s^m (s^2+W0^2)^r
    m = 2 if dbl else (1 if integ else 0); r = 1 if res else 0
    den = Pn.polymul([0] * m + [1], [W0**2, 0, 1] if res else [1])
    num = Pn.polymul([KP], den)
    if integ or dbl: num = Pn.polyadd(num, Pn.polymul([KI], Pn.polymul([0] * (m - 1) + [1], [W0**2, 0, 1] if res else [1])))
    if dbl: num = Pn.polyadd(num, Pn.polymul([KI2], [W0**2, 0, 1] if res else [1]))
    if res: num = Pn.polyadd(num, Pn.polymul([0, KR], [0] * m + [1]))
    Dg = Pn.polymul([1, a], [1, b]); Ng = [k]
    return Pn.polyadd(Pn.polymul(den, Dg), Pn.polymul(num, Ng))
def stable(**kw):
    return np.max(np.roots(char_poly(**kw)[::-1]).real) < -1e-9
rng = np.random.default_rng(3); out = {}
for name, kw in [('P', dict(integ=False, res=False)), ('PI', dict(integ=True, res=False)), ('PI+R', dict(integ=True, res=True)),
                 ('PII', dict(integ=True, dbl=True, res=False)), ('PII+R', dict(integ=True, dbl=True, res=True))]:
    ok = []
    for _ in range(2000):
        k, a, b = rng.uniform(0.6, 1.4), rng.uniform(0.6, 1.4), rng.uniform(0.3, 0.7)
        ok.append(stable(k=k, a=a, b=b, **kw))
    out[name] = float(np.mean(ok)); print(name, 'nominal stable', stable(**kw), 'stable over +/-40% plants', np.mean(ok))

# ---------- time-domain simulation ----------
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3'
OUT = '../../complexity/cybernetics-3-internal-model/'
CTRL = {'P': (1, 0, 0, 0), 'PI': (1, 1, 0, 0), 'PI + resonant': (1, 1, 0, 1), 'PI + double integrator': (1, 1, 1, 0)}
def sim(ctrl, dist, k=1.0, a=1.0, b=0.5, w=1.0, T=60, dt=0.01, where='input', ff=False):
    gp, gi, gi2, gr = ctrl; dfun = {'step': lambda t: 1.0, 'ramp': lambda t: 0.2 * t, 'sine': lambda t: np.sin(w * t)}[dist]
    Gn = 1 / ((1j * w + 1) * (0.5j * w + 1)); Aff, phf = 1 / abs(Gn), -np.angle(Gn)
    def f(t, X):
        x1, x2, zi, zii, q1, q2 = X; d = dfun(t)
        y = x2 + (d if where == 'output' else 0.0); e = -y
        u = gp * KP * e + gi * KI * zi + gi2 * KI2 * zii + gr * KR * q2
        if ff: u += -Aff * np.sin(w * t + phf)
        uin = u + (d if where == 'input' else 0.0)
        return np.array([(-x1 + k * uin) / a, (-x2 + x1) / b, e, zi, q2, -W0**2 * q1 + e])
    n = int(T / dt); X = np.zeros(6); ts = np.arange(n) * dt; es = np.zeros(n)
    for i, t in enumerate(ts):
        k1 = f(t, X); k2 = f(t + dt / 2, X + dt / 2 * k1); k3 = f(t + dt / 2, X + dt / 2 * k2); k4 = f(t + dt, X + dt * k3)
        X = X + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        es[i] = -(X[1] + (dfun(t + dt) if where == 'output' else 0.0))
    return ts, es
tail = lambda e: float(np.sqrt(np.mean(e[-1500:] ** 2)))
res = {}
fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.7), sharey=False)
for j, dist in enumerate(['step', 'ramp', 'sine']):
    for (name, c), col in zip(CTRL.items(), [GR, C1, C3, PU]):
        t, e = sim(c, dist); ax[j].plot(t, e, color=col, lw=1.4, label=name); res[(dist, name)] = tail(e)
    ax[j].axhline(0, color='k', lw=0.6); ax[j].set_xlabel('time'); ax[j].set_title({'step': 'Step disturbance', 'ramp': 'Ramp disturbance', 'sine': 'Sinusoidal disturbance (ω = 1)'}[dist], fontsize=10)
    ax[j].set_ylim(-1.1, 0.6)
ax[0].set_ylabel('error'); ax[2].legend(fontsize=7.5, loc='lower right')
fig.tight_layout(); fig.savefig(OUT + 'fig_disturbances.png'); plt.close(fig)
for kk, v in res.items(): print(kk, round(v, 4))
# robustness: model-based feedforward vs internal model, plants perturbed by up to 40%
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.7), sharey=True)
rr = {'ff': [], 'im': []}
for _ in range(12):
    k, a, b = rng.uniform(0.6, 1.4), rng.uniform(0.6, 1.4), rng.uniform(0.3, 0.7)
    t, e1 = sim((1, 0, 0, 0), 'sine', k, a, b, where='output', ff=True); ax[0].plot(t, e1, color=C2, lw=0.8, alpha=.7); rr['ff'].append(tail(e1))
    t, e2 = sim(CTRL['PI + resonant'], 'sine', k, a, b, where='output'); ax[1].plot(t, e2, color=C3, lw=0.8, alpha=.7); rr['im'].append(tail(e2))
t, e0 = sim((1, 0, 0, 0), 'sine', where='output', ff=True); ax[0].plot(t, e0, color='k', lw=1.5, label='nominal plant')
ax[0].legend(fontsize=8); ax[0].set_title('Cancel the disturbance using a model of the plant\n(feedforward + P): works only for the nominal plant', fontsize=9.5)
ax[1].set_title('Internal model of the disturbance (PI + resonant at ω = 1):\nerror → 0 for every perturbed plant', fontsize=9.5)
for a_ in ax: a_.set_xlabel('time'); a_.axhline(0, color='k', lw=0.6)
ax[0].set_ylabel('error'); fig.tight_layout(); fig.savefig(OUT + 'fig_robust.png'); plt.close(fig)
print('steady-state rms over 12 perturbed plants: feedforward', np.round(rr['ff'], 3), ' internal model', np.round(rr['im'], 4))
# exosystem mismatch
fig, ax = plt.subplots(figsize=(9, 3.4)); mm = {}
for w, col in [(1.0, C3), (1.1, C1), (1.3, C2), (0.7, PU)]:
    t, e = sim(CTRL['PI + resonant'], 'sine', w=w); ax.plot(t, e, color=col, lw=1.2, label=f'disturbance at ω = {w}'); mm[w] = tail(e)
ax.axhline(0, color='k', lw=0.6); ax.set_xlabel('time'); ax.set_ylabel('error'); ax.set_ylim(-0.4, 0.62); ax.legend(fontsize=8, ncol=4, loc='upper right')
ax.set_title('The internal model is of the disturbance: a resonator at ω = 1 stops working when the disturbance changes frequency', fontsize=9.5)
fig.tight_layout(); fig.savefig(OUT + 'fig_mismatch.png'); plt.close(fig)
print('mismatch rms', mm)
json.dump(dict(stability=out, rms={f'{a}|{b}': v for (a, b), v in res.items()}, robust={k: list(map(float, v)) for k, v in rr.items()}, mismatch={str(k): v for k, v in mm.items()}),
          open('imp_results.json', 'w'), indent=1)
