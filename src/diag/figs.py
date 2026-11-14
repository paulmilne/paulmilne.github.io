"""Figures for the diagonalisation explainer."""
import numpy as np, matplotlib, mpmath as mp, sympy as sp
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.linalg import expm
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'axes.grid':True,'grid.alpha':.25,'legend.frameon':False})
C1,C2,C3,GR,BR,PU='#1f5fa8','#d9622b','#2a9d6f','#888888','#b08d3c','#7b4fa3'
out='../../explainers/diagonalisation/'

# ---- 1. the recipe: change to eigen-coordinates, stretch, change back ----
A = np.array([[4., 1.], [2., 3.]]); V = np.array([[1., -1.], [1., 2.]])/np.array([np.sqrt(2), np.sqrt(5)]); lam = np.array([5., 2.])
V = np.array([[1., -1.], [1., 2.]]); Vi = np.linalg.inv(V)
th = np.linspace(0, 2*np.pi, 300); circ = np.c_[np.cos(th), np.sin(th)]
pts = np.array([[1, 0.3], [-0.4, 0.9], [0.6, -0.8]])
fig, ax = plt.subplots(1, 3, figsize=(12, 4))
def grid(a, M, lim):
    for g in np.arange(-4, 4.01, 0.5):
        L1 = np.array([[g, -4], [g, 4]])@M.T; L2 = np.array([[-4, g], [4, g]])@M.T
        a.plot(*L1.T, color='#d6e0ee', lw=.6); a.plot(*L2.T, color='#d6e0ee', lw=.6)
    a.set_xlim(-lim, lim); a.set_ylim(-lim, lim); a.set_aspect('equal')
a = ax[0]; grid(a, np.eye(2), 6); a.plot(*circ.T, color=GR, ls='--'); a.plot(*(circ@A.T).T, color='k', lw=1.5)
for v, c, l in zip(V.T, (C2, C3), (5, 2)):
    u = v/np.linalg.norm(v); a.plot(*np.c_[-6*u, 6*u], color=c, ls=':', lw=1.2); a.annotate('', l*u, (0, 0), arrowprops=dict(arrowstyle='-|>', color=c, lw=2))
for p, c in zip(pts, (C1, PU, BR)): a.annotate('', A@p, p, arrowprops=dict(arrowstyle='->', color=c, lw=1.2)); a.plot(*p, 'o', color=c, ms=4)
a.set_title('A in ordinary coordinates: every point\nmoves in its own direction', fontsize=9.5)
a = ax[1]; grid(a, np.eye(2), 6)
cE = circ@Vi.T                                            # the circle, in eigen-coordinates
a.plot(*cE.T, color=GR, ls='--'); a.plot(*(cE*lam).T, color='k', lw=1.5)
a.axhline(0, color=C3, ls=':'); a.axvline(0, color=C2, ls=':')
for p, c in zip(pts@Vi.T, (C1, PU, BR)): a.annotate('', p*lam, p, arrowprops=dict(arrowstyle='->', color=c, lw=1.2)); a.plot(*p, 'o', color=c, ms=4)
a.set_xlabel('coordinate along eigenvector 1 (λ = 5)'); a.set_ylabel('along eigenvector 2 (λ = 2)')
a.set_title('the same map in eigen-coordinates, V⁻¹x:\njust stretch by 5 and by 2 (Λ)', fontsize=9.5)
a = ax[2]; a.axis('off'); a.set_xlim(0, 10); a.set_ylim(0, 6)
for (x0, y0, txt) in [(1, 4.6, 'x'), (5, 4.6, 'V⁻¹x'), (9, 4.6, 'ΛV⁻¹x'), (9, 1.2, 'VΛV⁻¹x = Ax')]:
    a.text(x0, y0, txt, ha='center', fontsize=12, bbox=dict(fc='#eef2f8', ec=GR, boxstyle='round'))
a.annotate('', (3.9, 4.75), (1.6, 4.75), arrowprops=dict(arrowstyle='-|>', lw=1.5)); a.text(2.75, 5.15, 'change to\neigen-coords', ha='center', fontsize=8.5)
a.annotate('', (8.0, 4.75), (6.1, 4.75), arrowprops=dict(arrowstyle='-|>', lw=1.5)); a.text(7.05, 5.15, 'stretch each\ncoordinate', ha='center', fontsize=8.5)
a.annotate('', (9, 1.8), (9, 4.1), arrowprops=dict(arrowstyle='-|>', lw=1.5)); a.text(8.6, 2.9, 'change\nback', ha='right', fontsize=8.5)
a.annotate('', (7.6, 1.35), (1.2, 4.2), arrowprops=dict(arrowstyle='-|>', lw=1.2, ls='--', color=GR)); a.text(3.6, 2.4, 'A directly', color=GR, fontsize=9, rotation=-27)
a.set_title('A = V Λ V⁻¹', fontsize=11)
fig.tight_layout(); fig.savefig(out+'fig_recipe.png'); plt.close(fig)

# ---- 2. coupled tanks via the matrix exponential ----
B = np.array([[-2., 1.], [1., -2.]]); t = np.linspace(0, 3, 300); x0 = np.array([1., 0.])
X = np.array([expm(B*tt)@x0 for tt in t])
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
ax[0].plot(t, X[:, 0], color=C1, lw=2, label='tank 1'); ax[0].plot(t, X[:, 1], color=C2, lw=2, label='tank 2')
ax[0].set_xlabel('time'); ax[0].set_ylabel('amount'); ax[0].legend(); ax[0].set_title('x(t) = e^(Bt) x(0), starting with everything in tank 1', fontsize=9.5)
ax[1].semilogy(t, X.sum(1), color=C3, lw=2, label='sum: decays as e^(−t)  (λ = −1, mode (1, 1))')
ax[1].semilogy(t, X[:, 0] - X[:, 1], color=PU, lw=2, label='difference: decays as e^(−3t)  (λ = −3, mode (1, −1))')
ax[1].semilogy(t, np.exp(-t), color='k', lw=.6, ls=':'); ax[1].semilogy(t, np.exp(-3*t), color='k', lw=.6, ls=':')
ax[1].set_xlabel('time'); ax[1].legend(fontsize=8); ax[1].set_title('in eigen-coordinates: two independent decays', fontsize=9.5)
fig.tight_layout(); fig.savefig(out+'fig_tanks.png'); plt.close(fig)

# ---- 3. Wilkinson's polynomial ----
mp.mp.dps = 60; x_ = sp.symbols('x'); c = [mp.mpf(int(v)) for v in sp.Poly(sp.prod([x_ - i for i in range(1, 21)]), x_).all_coeffs()]
c2 = list(c); c2[1] -= mp.mpf(2)**-23
r2 = mp.polyroots(c2, maxsteps=300, extraprec=500)
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.plot(np.arange(1, 21), np.zeros(20), 'o', color=C1, ms=6, label='roots of (x − 1)(x − 2)···(x − 20)')
ax.plot([float(mp.re(z)) for z in r2], [float(mp.im(z)) for z in r2], 'x', color=C2, ms=8, mew=2, label='after changing the x¹⁹ coefficient by 2⁻²³ (6 parts in 10¹⁰)')
ax.set_xlabel('real part'); ax.set_ylabel('imaginary part'); ax.legend(fontsize=8.5, loc='upper left'); ax.set_ylim(-3.5, 4.2)
ax.set_title("Wilkinson's polynomial: roots are hypersensitive to the coefficients", fontsize=10)
fig.tight_layout(); fig.savefig(out+'fig_wilkinson.png'); plt.close(fig)

# ---- 4. how fast the algorithms diagonalise ----
A4 = np.array([[4., 1, 2, 0.5], [1, 3, 0, 1], [2, 0, 1, 1.5], [0.5, 1, 1.5, 2.5]])
off = lambda M: np.sqrt(((M - np.diag(np.diag(M)))**2).sum())   # directly: subtracting the diagonal's share loses precision
Xq = A4.copy(); hq = [off(Xq)]
for _ in range(60): Q, Rr = np.linalg.qr(Xq); Xq = Rr@Q; hq.append(off(Xq))
def jacobi(A):
    A = A.copy(); n = len(A); hist = [off(A)]
    while hist[-1] > 1e-15 and len(hist) < 60:
        o = np.abs(np.triu(A, 1)); p, q = np.unravel_index(o.argmax(), o.shape)
        th = 0.5*np.arctan2(2*A[p, q], A[q, q] - A[p, p]); cs, sn = np.cos(th), np.sin(th)
        Rm = np.eye(n); Rm[p, p] = cs; Rm[q, q] = cs; Rm[p, q] = sn; Rm[q, p] = -sn
        A = Rm.T@A@Rm; hist.append(off(A))
    return A, hist
Aj, hj = jacobi(A4)
# shifted QR with deflation: record the size of the row currently being converged
A = A4.copy(); m = 4; rows = []
while m > 1 and len(rows) < 40:
    a_, b_, c_ = A[m-2, m-2], A[m-2, m-1], A[m-1, m-1]; d = (a_ - c_)/2
    mu = c_ - np.sign(d if d != 0 else 1)*b_*b_/(abs(d) + np.sqrt(d*d + b_*b_))
    Q, Rr = np.linalg.qr(A[:m, :m] - mu*np.eye(m)); A[:m, :m] = Rr@Q + mu*np.eye(m)
    rows.append((m, np.abs(A[m-1, :m-1]).max()))
    if rows[-1][1] < 1e-14*(abs(A[m-1, m-1]) + abs(A[m-2, m-2])): A[m-1, :m-1] = 0; A[:m-1, m-1] = 0; m -= 1
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
fl = lambda v: np.maximum(v, 1e-17)
ax[0].semilogy(fl(np.array(hq)), 'o-', ms=3, color=GR, label='QR algorithm, unshifted')
ax[0].semilogy(fl(np.array(hj)), '^-', ms=4, color=C1, label='Jacobi rotations')
ax[0].set_ylim(1e-17, 20); ax[0].set_xlabel('step'); ax[0].set_ylabel('size of the whole off-diagonal part'); ax[0].legend(fontsize=8.5)
ax[0].set_title('steady progress over the whole matrix', fontsize=9.5)
cols = {4: C2, 3: C3, 2: PU}
for mm in (4, 3, 2):
    idx = [i for i, (r, v) in enumerate(rows) if r == mm]
    ax[1].semilogy([i + 1 for i in idx], fl(np.array([rows[i][1] for i in idx])), 's-', color=cols[mm], ms=5, label=f'row {mm}: converged, then set aside' if mm > 2 else 'last 2 × 2 block')
ax[1].set_ylim(1e-25, 5); ax[1].set_xlabel('step'); ax[1].set_ylabel('off-diagonal size of the active row'); ax[1].legend(fontsize=8.5)
ax[1].set_title(f'QR with shifts: one row at a time, digits roughly tripling\neach step; finished in {len(rows)} steps', fontsize=9.5)
fig.tight_layout(); fig.savefig(out+'fig_algorithms.png'); plt.close(fig)
print('jacobi rotations to 1e-12:', next(i for i, v in enumerate(hj) if v < 1e-12), ' shifted QR steps:', len(rows), [('%d' % r, '%.1e' % v) for r, v in rows])

# ---- 5. circulant: Fourier modes diagonalise the ring Laplacian; heat flow ----
n = 64; L = -2*np.eye(n) + np.roll(np.eye(n), 1, 1) + np.roll(np.eye(n), -1, 1)
fig, ax = plt.subplots(1, 2, figsize=(11, 3.7))
j = np.arange(n)
for kk, c in [(0, GR), (1, C1), (2, C3), (8, C2)]:
    mode = np.cos(2*np.pi*kk*j/n); ax[0].plot(j, mode + 0*kk, color=c, lw=1.6, label=f'k = {kk}: λ = 2cos(2πk/n) − 2 = {2*np.cos(2*np.pi*kk/n) - 2:.3f}')
    assert np.allclose(L@mode, (2*np.cos(2*np.pi*kk/n) - 2)*mode)
ax[0].set_xlabel('position round the ring'); ax[0].set_ylim(-1.3, 1.9); ax[0].legend(fontsize=7.5, loc='upper right'); ax[0].set_title('eigenvectors of the ring Laplacian are Fourier modes', fontsize=9.5)
u0 = np.zeros(n); u0[n//2] = 1.0; D = 1.0
for tt, c in [(0, 'k'), (2, C1), (10, C3), (60, C2)]:
    uhat = np.fft.fft(u0)*np.exp(D*tt*(2*np.cos(2*np.pi*np.fft.fftfreq(n)*1) - 2)); u = np.fft.ifft(uhat).real
    assert np.allclose(u, expm(D*tt*L)@u0)
    ax[1].plot(j, u, color=c, lw=1.6, label=f't = {tt}')
ax[1].set_ylim(0, 0.35); ax[1].set_xlabel('position round the ring'); ax[1].legend(fontsize=8); ax[1].set_title('heat spreading from a hot spot: each Fourier mode decays\nat its own rate e^(λt); the FFT does the change of basis', fontsize=9.5)
fig.tight_layout(); fig.savefig(out+'fig_fourier.png'); plt.close(fig)

# ---- 6. SVD: rotate, stretch, rotate; and low-rank approximation ----
G = np.array([[3., 1.], [1., 1.5]]) @ np.array([[np.cos(.5), -np.sin(.5)], [np.sin(.5), np.cos(.5)]]); U, s, Vt = np.linalg.svd(G)
if np.linalg.det(U) < 0: U[:, 1] *= -1; Vt[1] *= -1
fig, ax = plt.subplots(1, 4, figsize=(12, 3.3))
stages = [np.eye(2), Vt, np.diag(s)@Vt, U@np.diag(s)@Vt]; names = ['unit circle', 'Vᵀ: rotate', 'Σ: stretch by σ₁, σ₂', 'U: rotate again = G']
e1 = np.array([1., 0.]); e2 = np.array([0., 1.])
for a, M, nm in zip(ax, stages, names):
    a.plot(*(circ@M.T).T, color='k', lw=1.5); w1, w2 = Vt[0], Vt[1]
    a.annotate('', M@w1, (0, 0), arrowprops=dict(arrowstyle='-|>', color=C2, lw=2)); a.annotate('', M@w2, (0, 0), arrowprops=dict(arrowstyle='-|>', color=C3, lw=2))
    a.set_xlim(-3.8, 3.8); a.set_ylim(-3.8, 3.8); a.set_aspect('equal'); a.set_title(nm, fontsize=9.5)
fig.text(0.5, 0.01, f'Any matrix G = UΣVᵀ. The arrows are the right singular vectors v₁, v₂ and their images. Here σ₁ = {s[0]:.2f}, σ₂ = {s[1]:.2f}.', ha='center', fontsize=8.5)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(out+'fig_svd.png'); plt.close(fig)
yy, xx = np.mgrid[0:1:160j, 0:1:240j]
img = (0.6*np.exp(-((xx - .3)**2 + (yy - .6)**2)/0.02) + 0.5*np.exp(-((xx - .72)**2 + (yy - .35)**2)/0.05) + 0.25*np.sin(18*xx)*(yy > .75)
       + 0.35*((np.abs(xx - .78) < .1) & (np.abs(yy - .72) < .12)) + 0.3*(((xx - .2)**2 + (yy - .2)**2) < .01)
       + 0.3*np.sin(25*(xx + 0.7*yy))*(((xx - .5)**2/.02 + (yy - .3)**2/.01) < 1) + 0.25*((((xx - .55)*np.cos(.6) + (yy - .65)*np.sin(.6))**2/.012 + (-(xx - .55)*np.sin(.6) + (yy - .65)*np.cos(.6))**2/.002) < 1))
U2, s2, V2 = np.linalg.svd(img, full_matrices=False)
fig, ax = plt.subplots(1, 5, figsize=(13, 2.6))
for a, r in zip(ax, [1, 3, 10, 30, None]):
    Ar = img if r is None else U2[:, :r]@np.diag(s2[:r])@V2[:r]
    a.imshow(Ar, cmap='viridis', vmin=img.min(), vmax=img.max()); a.axis('off')
    a.set_title('original (rank 160)' if r is None else f'rank {r}: {r*(160 + 240 + 1)/(160*240):.1%} of the numbers,\nerror {np.sqrt((s2[r:]**2).sum()/(s2**2).sum()):.2%}', fontsize=8.5)
fig.tight_layout(); fig.savefig(out+'fig_lowrank.png'); plt.close(fig)

# ---- 7. non-normal transient growth ----
Nn = np.array([[-1., 10.], [0., -2.]]); Nd = np.diag([-1., -2.]); ts = np.linspace(0, 6, 400)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
ax[0].plot(ts, [np.linalg.norm(expm(Nd*tt), 2) for tt in ts], color=C1, lw=2, label='normal: A = diag(−1, −2)')
ax[0].plot(ts, [np.linalg.norm(expm(Nn*tt), 2) for tt in ts], color=C2, lw=2, label='non-normal: A = [−1 10; 0 −2]')
ax[0].set_xlabel('time'); ax[0].set_ylabel('largest amplification ‖e^(At)‖'); ax[0].legend(fontsize=8.5); ax[0].set_title('same eigenvalues, −1 and −2; very different start', fontsize=9.5)
x0 = np.array([0., 1.]); Xn = np.array([expm(Nn*tt)@x0 for tt in ts]); w, Vv = np.linalg.eig(Nn)
ax[1].plot(Xn[:, 0], Xn[:, 1], color=C2, lw=2); ax[1].plot(*x0, 'o', color='k')
for v, c in zip(Vv.T, (C1, C3)): ax[1].plot([-3*v[0], 3*v[0]], [-3*v[1], 3*v[1]], color=c, ls=':', lw=1.4)
ax[1].set_xlim(-0.5, 3); ax[1].set_ylim(-0.3, 1.2); ax[1].set_xlabel('x₁'); ax[1].set_ylabel('x₂')
ax[1].set_title('the eigenvectors (dotted) are nearly parallel,\nso a small start can swing out before decaying', fontsize=9.5)
fig.tight_layout(); fig.savefig(out+'fig_nonnormal.png'); plt.close(fig)
