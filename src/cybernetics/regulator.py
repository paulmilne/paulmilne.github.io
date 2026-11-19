"""Requisite variety and the Good Regulator theorem. Part 2 of the cybernetics series."""
import json, math, itertools, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#7b4fa3'
OUT='../../complexity/cybernetics-2-requisite-variety/'; rng = np.random.default_rng(1970); R = {}
H = lambda q: -sum(x * math.log2(x) for x in np.ravel(q) if x > 1e-15)

# ---- 1. the Good Regulator: all deterministic policies vs random stochastic ones ----
nS, nR, nZ = 5, 3, 4
pS = np.array([0.35, 0.25, 0.2, 0.12, 0.08])
psi = rng.integers(0, nZ, (nS, nR))          # outcome table Z = psi(S, R)
def HZ(P):                                     # P[s, r] = p(r | s)
    pz = np.zeros(nZ)
    for s in range(nS):
        for r in range(nR): pz[psi[s, r]] += pS[s] * P[s, r]
    return H(pz)
det = []
for pol in itertools.product(range(nR), repeat=nS):
    P = np.zeros((nS, nR)); P[np.arange(nS), pol] = 1; det.append((HZ(P), pol))
det.sort(); best = det[0][0]; opt = [p for h, p in det if abs(h - best) < 1e-12]
sto = []
for _ in range(20000):
    P = rng.dirichlet(np.full(nR, 0.4), nS); sto.append(HZ(P))
sto = np.array(sto)
print('psi table:\n', psi); print('min H(Z) deterministic', best, 'optimal policies', opt, 'min stochastic', sto.min())
# simplest optimal: the one with least H(R)
def HR(pol):
    pr = np.zeros(nR)
    for s, r in enumerate(pol): pr[r] += pS[s]
    return H(pr)
simplest = min(opt, key=HR)
R['good_regulator'] = dict(psi=psi.tolist(), pS=pS.tolist(), min_HZ=best, optimal=[list(o) for o in opt], simplest=list(simplest), HR_simplest=HR(simplest),
                           min_stochastic=float(sto.min()), H_S=H(pS), n_det=len(det))
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2), gridspec_kw=dict(width_ratios=[1, 1.5]))
ax[0].axis('off'); tab = ax[0].table(cellText=[[f'z{v + 1}' for v in row] for row in psi], rowLabels=[f's{i + 1}  (p={p:.2f})' for i, p in enumerate(pS)],
                                    colLabels=['r1', 'r2', 'r3'], loc='center', cellLoc='center')
tab.scale(1, 1.6)
for s, r in enumerate(simplest): tab[s + 1, r].set_facecolor('#d6e6f7')
ax[0].set_title('Outcome table Z = ψ(S, R); shaded: the simplest optimal regulator', fontsize=9.5)
ax[1].hist([h for h, _ in det], bins=40, color=C1, alpha=.8, density=True, label=f'all {len(det)} deterministic policies r = h(s)')
ax[1].hist(sto, bins=60, color=C2, alpha=.45, density=True, label='20,000 random stochastic policies p(r | s)')
ax[1].axvline(best, color='k', ls='--'); ax[1].text(best + 0.02, ax[1].get_ylim()[1] * 0.45, f'best: {best:.3f} bits\n(deterministic)', fontsize=8.5)
ax[1].axvline(H(pS), color=GR, ls=':'); ax[1].text(H(pS) + 0.02, ax[1].get_ylim()[1] * 0.5, f'H(S) = {H(pS):.2f}', fontsize=8.5, color='#555')
ax[1].set_xlabel('outcome entropy H(Z) (bits)'); ax[1].set_ylabel('density'); ax[1].legend(fontsize=8, loc='upper left', bbox_to_anchor=(0.03, 1.0), framealpha=1, frameon=True)
ax[1].set_title('No stochastic policy beats the best deterministic one', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_good_regulator.png'); plt.close(fig)

# ---- 2. requisite variety with limited responses and a noisy sensor ----
def game(N, K, eps, pS=None):
    """S uniform (or pS) on N states; sensor X = S w.p. 1-eps else uniform; regulator R = block of X, K blocks; Z = (S - R) mod N."""
    pS = np.full(N, 1 / N) if pS is None else pS
    blk = np.floor(np.arange(N) * K / N).astype(int); rep = np.array([np.flatnonzero(blk == b)[0] for b in range(K)])
    pZ = np.zeros(N); pSR = np.zeros((N, K))
    for s in range(N):
        for x in range(N):
            px = (1 - eps) * (x == s) + eps / N
            r = blk[x]; pZ[(s - rep[r]) % N] += pS[s] * px; pSR[s, r] += pS[s] * px
    I_SR = H(pSR.sum(1)) + H(pSR.sum(0)) - H(pSR)
    pSX = np.array([[pS[s] * ((1 - eps) * (x == s) + eps / N) for x in range(N)] for s in range(N)]); I_SX = H(pSX.sum(1)) + H(pSX.sum(0)) - H(pSX)
    return H(pZ), H(pS) - min(math.log2(K), I_SX), H(pS) - I_SR, I_SX
N = 16; eps = np.linspace(0, 1, 41)
fig, ax = plt.subplots(figsize=(10, 4))
rows = {}
for K, col in [(16, C1), (4, C3), (2, C2)]:
    vals = np.array([game(N, K, e) for e in eps]); rows[K] = vals[:, 0].tolist()
    ax.plot(eps, vals[:, 0], color=col, lw=2, label=f'{K} responses: achieved H(Z)')
    ax.plot(eps, vals[:, 1], color=col, lw=1.2, ls='--', label=f'{K} responses: bound H(S) − min(log₂ {K}, I(S;X))')
ax.axhline(4, color=GR, ls=':'); ax.text(0.01, 4.05, 'H(S) = 4 bits: no regulation', fontsize=8.5, color='#555')
ax.set_xlabel('sensor noise ε (probability the regulator sees a random state)'); ax.set_ylabel('outcome entropy H(Z) (bits)'); ax.set_ylim(-0.1, 4.4)
ax.legend(fontsize=7.5, ncol=2, loc='lower right'); ax.set_title('16 disturbances: outcome variety is limited by the regulator\'s responses and by what its sensor tells it', fontsize=10)
fig.tight_layout(); fig.savefig(OUT + 'fig_requisite.png'); plt.close(fig)
R['game'] = dict(N=N, eps=eps.tolist(), achieved=rows)
for K in (16, 4, 2): print(K, 'eps=0', game(N, K, 0)[:2], 'eps=0.3', game(N, K, 0.3)[:2])
json.dump(R, open('regulator_results.json', 'w'), indent=1)
