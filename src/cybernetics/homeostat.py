"""Ashby's homeostat: four units, ultrastability by random re-wiring. Part 1 of the cybernetics series."""
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU,BR='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3','#b08d3c'
OUT='../../complexity/cybernetics-1-two-sciences/'
LEVELS = np.linspace(-1, 1, 25)   # each uniselector position sets an input weight to one of 25 values
def stable(A):
    n = len(A); M = np.block([[np.zeros((n, n)), np.eye(n)], [A, -np.eye(n)]])   # x'' = -x' + A x
    return np.max(np.linalg.eigvals(M).real) < 0
def run(T=200, dt=0.01, n=4, rng=None, events=()):
    """x'' = -x' + A x (+ noise). When |x_i| > 1 the uniselector of unit i steps: row i of A is redrawn."""
    rng = rng or np.random.default_rng(); A = rng.choice(LEVELS, (n, n)); x = rng.normal(0, 0.3, n); v = np.zeros(n)
    steps = int(T / dt); X = np.zeros((steps, n)); sw = []; stab = []
    ev = dict(events)
    for k in range(steps):
        t = k * dt
        if k in ev:
            kind = ev[k]
            if kind == 'kick': x = x + np.array([0.8, -0.6, 0.5, -0.4])[:n]
            if kind == 'reverse': A[:, 0] = -A[:, 0]       # reverse the polarity of unit 1's output
        a = -v + A @ x + rng.normal(0, 0.02, n)
        v = v + dt * a; x = x + dt * v
        out = np.abs(x) > 1
        for i in np.flatnonzero(out):
            A[i] = rng.choice(LEVELS, n); sw.append((t, i))
        x = np.clip(x, -1, 1); v[out] = 0
        X[k] = x; stab.append(stable(A)) if k % 100 == 0 else None
    return np.arange(steps) * dt, X, sw, A
if __name__ == '__main__':
    rng = np.random.default_rng(11); R = {}
    # P(stable) for random weights, by number of units (vectorised eigenvalues)
    ns = np.arange(1, 8); ps = []
    for n in ns:
        N = 60000; A = rng.choice(LEVELS, (N, n, n)); M = np.zeros((N, 2 * n, 2 * n)); M[:, :n, n:] = np.eye(n); M[:, n:, :n] = A; M[:, n:, n:] = -np.eye(n)
        ps.append(float(np.mean(np.linalg.eigvals(M).real.max(1) < 0)))
    R['p_stable'] = dict(n=ns.tolist(), p=ps); print('P(stable):', dict(zip(ns.tolist(), np.round(ps, 5))))
    # a run with a kick at t=80 and a reversal at t=130
    for seed in range(40):
        r = np.random.default_rng(seed); t, X, sw, A = run(T=200, rng=r, events=((8000, 'kick'), (13000, 'reverse')))
        s1 = [s for s in sw if s[0] < 80]; s3 = [s for s in sw if s[0] > 130]
        if 3 <= len(s1) <= 12 and len(s3) >= 2 and not [s for s in sw if 82 < s[0] < 130]: break
    print('seed', seed, 'switches', len(sw), 'before kick', len(s1), 'after reversal', len(s3), 'final stable', stable(A))
    R['run'] = dict(seed=seed, switches=len(sw))
    fig, ax = plt.subplots(figsize=(11.5, 4.2))
    cols = [C1, C2, C3, PU]
    for i in range(4): ax.plot(t, X[:, i] + 0 * i, color=cols[i], lw=1, label=f'unit {i + 1}')
    for (ts, i) in sw: ax.plot(ts, 1.12, 'v', color=cols[i], ms=5)
    ax.axhline(1, color=GR, ls=':'); ax.axhline(-1, color=GR, ls=':')
    for x0, lab in [(80, 'kick'), (130, 'reverse unit 1')]: ax.axvline(x0, color='k', lw=0.8, ls='--'); ax.text(x0 + 1, -1.3, lab, fontsize=8.5)
    ax.set_ylim(-1.4, 1.25); ax.set_xlabel('time'); ax.set_ylabel('needle position'); ax.legend(fontsize=8, ncol=4, loc='lower left')
    ax.set_title('The homeostat: when a needle hits its limit (dotted), that unit\'s uniselector steps (▼) and its inputs are re-wired at random', fontsize=10)
    fig.tight_layout(); fig.savefig(OUT + 'fig_homeostat.png'); plt.close(fig)
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.6))
    pz = [p for p in ps if p > 0]; nz = ns[:len(pz)]
    ax[0].semilogy(nz, pz, 'o-', color=C1); ax[0].set_xlabel('number of fully connected units'); ax[0].set_ylabel('P(random wiring is stable)')
    ax[0].set_title('Most random wirings are unstable, more so as units are added', fontsize=10)
    # Ashby's argument: adapting as one whole needs about 1/P(n) trials; adapting as independent pairs needs about (n/2)/P(2)
    whole = [1 / p for p in pz]; pairs = [(n / 2) / ps[1] for n in nz]
    ax[1].semilogy(nz, whole, 'o-', color=C2, label='whole system re-wired until stable: ≈ 1/P(n)')
    ax[1].semilogy(nz, pairs, 's-', color=C3, label='independent pairs, each adapting alone: ≈ (n/2)/P(2)')
    ax[1].set_xlabel('number of units'); ax[1].set_ylabel('expected trials to stability'); ax[1].legend(fontsize=8)
    ax[1].set_title('Why Ashby argued that brains must adapt in loosely coupled parts', fontsize=10)
    fig.tight_layout(); fig.savefig(OUT + 'fig_stability.png'); plt.close(fig)
    json.dump(R, open('homeostat_results.json', 'w'), indent=1)
