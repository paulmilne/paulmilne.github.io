"""Checks for the diagonalisation explainer. Prints every number quoted in the text."""
import numpy as np, sympy as sp, mpmath as mp, json
from scipy.linalg import expm, sqrtm, eigh
R = {}
t = sp.symbols('t', real=True)
# 1. worked example: A = [[4, 1], [2, 3]] -> eigenvalues 5, 2
A = sp.Matrix([[4, 1], [2, 3]]); P, D = A.diagonalize(); R['ex_eig'] = [int(x) for x in D.diagonal()]; R['ex_V'] = str(P.tolist())
R['ex_A10'] = str((A**10).tolist())
print("A =", A.tolist(), "eigen", D.diagonal(), "V", P.tolist(), "A^10", (A**10).tolist())
# closed form A^k
k = sp.symbols('k', integer=True, nonnegative=True)
Ak = sp.simplify(P*sp.diag(*[d**k for d in D.diagonal()])*P.inv()); print("A^k =", Ak)
assert sp.simplify(Ak.subs(k, 10) - A**10) == sp.zeros(2)
# 2. matrix exponential for coupled tanks: x' = Bx, B = [[-2, 1], [1, -2]]
B = sp.Matrix([[-2, 1], [1, -2]]); eB = sp.simplify((B*t).exp()); print("exp(Bt) =", eB)
R['tanks_eig'] = [int(x) for x in B.eigenvals()]
assert sp.simplify(sp.diff(eB, t) - B*eB) == sp.zeros(2)
# square root of a positive definite matrix
C = np.array([[5., 2.], [2., 2.]]); w, Q = np.linalg.eigh(C); S = Q@np.diag(np.sqrt(w))@Q.T
print("sqrt C via eigen:", S.round(4), "check", np.allclose(S@S, C), np.allclose(S, sqrtm(C)), "eig", w)
# 3. shear: A^k and Jordan form
J = sp.Matrix([[1, 1], [0, 1]]); print("shear^k:", sp.simplify(J**k) if False else (J**5).tolist(), "jordan", sp.Matrix([[3, 1], [-1, 1]]).jordan_form()[1].tolist())
# 4. quadratic form 5x^2 + 4xy + 2y^2 = matrix [[5,2],[2,2]]: eigen 6 and 1, rotation angle
w, Q = np.linalg.eigh(C); ang = np.degrees(0.5*np.arctan2(2*2, 5 - 2)); print("quadform eig", w, "major-axis angle (largest eig dir)", ang, "Q", Q.round(4))
R['qf_eig'] = w.round(6).tolist(); R['qf_angle'] = float(ang)
# Hessian test example f = x^2 + 3xy + y^2 at 0: H = [[2,3],[3,2]] eig -1, 5 -> saddle
print("Hessian eig:", np.linalg.eigvalsh(np.array([[2., 3.], [3., 2.]])))
# 5. generalised problem: masses m and 2m, springs k (wall-m-spring-2m-wall, three springs)
K = np.array([[2., -1.], [-1., 2.]]); M = np.diag([1., 2.]); lam, Vg = eigh(K, M)
print("generalised omega^2 (k/m):", lam.round(6), "omega", np.sqrt(lam).round(6), "modes", Vg.round(4), "M-orthogonal", np.allclose(Vg.T@M@Vg, np.eye(2)))
R['gen_omega2'] = lam.round(6).tolist()
# commuting matrices share eigenvectors
A1 = np.array([[2., 1.], [1., 2.]]); A2 = np.array([[0., 3.], [3., 0.]]); print("commute:", np.allclose(A1@A2, A2@A1), "same eigvecs:", np.allclose(np.abs(np.linalg.eigh(A1)[1]), np.abs(np.linalg.eigh(A2)[1])))
# 6. circulant: discrete Laplacian on a ring of n=8: eigen 2cos(2pi k/n)-2, eigenvectors Fourier modes
n = 8; L = -2*np.eye(n) + np.roll(np.eye(n), 1, 1) + np.roll(np.eye(n), -1, 1)
F = np.exp(2j*np.pi*np.outer(np.arange(n), np.arange(n))/n)/np.sqrt(n)
Dl = F.conj().T@L@F; print("DFT diagonalises circulant:", np.allclose(Dl - np.diag(np.diag(Dl)), 0), "eig", np.sort(np.diag(Dl).real).round(4), "formula", np.sort(2*np.cos(2*np.pi*np.arange(n)/n) - 2).round(4))
# convolution theorem
x = np.random.default_rng(0).normal(size=n); h = np.array([0.5, 0.25, 0, 0, 0, 0, 0, 0.25]); Cm = np.array([np.roll(h, i) for i in range(n)]).T
print("circulant @ x == ifft(fft(h) fft(x)):", np.allclose(Cm@x, np.fft.ifft(np.fft.fft(h)*np.fft.fft(x)).real))
# 7. SVD of a 2x2 and rank-k approximation error (Eckart-Young)
G = np.array([[3., 1.], [1., 1.5]]) @ np.array([[np.cos(.5), -np.sin(.5)], [np.sin(.5), np.cos(.5)]]); U, s, Vt = np.linalg.svd(G); print("SVD singular values", s.round(4), "eig of G^T G", np.sqrt(np.linalg.eigvalsh(G.T@G))[::-1].round(4))
Mimg = np.random.default_rng(1).normal(size=(60, 40)); U, s, Vt = np.linalg.svd(Mimg, full_matrices=False)
for r in (1, 5, 20):
    Ar = U[:, :r]@np.diag(s[:r])@Vt[:r]; assert np.isclose(np.linalg.norm(Mimg - Ar, 2), s[r]) and np.isclose(np.linalg.norm(Mimg - Ar, 'fro'), np.sqrt((s[r:]**2).sum()))
print("Eckart-Young error identities: ok")
# 8. Wilkinson's polynomial: change coefficient of x^19 (which is -210) by -2^-23
mp.mp.dps = 60; x_ = sp.symbols('x'); W = sp.Poly(sp.prod([x_ - i for i in range(1, 21)]), x_); c = [mp.mpf(int(v)) for v in W.all_coeffs()]
c2 = list(c); c2[1] -= mp.mpf(2)**-23
roots = sorted(mp.polyroots(c2, maxsteps=300, extraprec=500), key=lambda z: (mp.re(z)))
print("Wilkinson coefficient of x^19:", c[1], " relative change", float(mp.mpf(2)**-23/210))
cplx = [(round(float(mp.re(z)), 3), round(float(mp.im(z)), 3)) for z in roots if abs(mp.im(z)) > 1e-6]
print("complex roots after perturbation:", cplx)
R['wilk_complex'] = cplx; R['wilk_roots'] = [(float(mp.re(z)), float(mp.im(z))) for z in roots]
# numpy route from coefficients (double precision) vs eigvals of the diagonal matrix
print("numpy roots of exact Wilkinson coefficients (max error):", np.max(np.abs(np.sort(np.roots([float(v) for v in c]).real) - np.arange(1, 21))))
# 9. QR algorithm and Jacobi on a 4x4 symmetric matrix
A4 = np.array([[4., 1, 2, 0.5], [1, 3, 0, 1], [2, 0, 1, 1.5], [0.5, 1, 1.5, 2.5]]); R['A4'] = A4.tolist()
true = np.sort(np.linalg.eigvalsh(A4))[::-1]; print("A4 eigenvalues", true.round(6))
X = A4.copy(); offs = []
for it in range(40):
    Qq, Rr = np.linalg.qr(X); X = Rr@Qq; offs.append(np.sqrt(2*(np.tril(X, -1)**2).sum()))
print("unshifted QR: off-diagonal norm after 10, 20, 40 steps", [f"{offs[i]:.2e}" for i in (9, 19, 39)], "diag", np.diag(X).round(6))
def jacobi(A, sweeps=10):
    A = A.copy(); n = len(A); V = np.eye(n); hist = [np.sqrt(((A - np.diag(np.diag(A)))**2).sum())]
    while hist[-1] > 1e-12 and len(hist) < 200:
        off = np.abs(np.triu(A, 1)); p, q = np.unravel_index(off.argmax(), off.shape)
        th = 0.5*np.arctan2(2*A[p, q], A[q, q] - A[p, p]); c_, s_ = np.cos(th), np.sin(th)
        Rm = np.eye(n); Rm[p, p] = c_; Rm[q, q] = c_; Rm[p, q] = s_; Rm[q, p] = -s_
        A = Rm.T@A@Rm; V = V@Rm; hist.append(np.sqrt(((A - np.diag(np.diag(A)))**2).sum()))
    return A, V, hist
Aj, Vj, hj = jacobi(A4); print("Jacobi rotations to 1e-12:", len(hj) - 1, "diag", np.sort(np.diag(Aj))[::-1].round(6), "V columns are eigenvectors:", np.allclose(A4@Vj, Vj@np.diag(np.diag(Aj))))
R['jacobi_steps'] = len(hj) - 1; R['A4_eig'] = true.round(6).tolist()
# 10. non-normal transient growth: A = [[-1, 10], [0, -2]]
Nn = np.array([[-1., 10.], [0., -2.]]); ts = np.linspace(0, 6, 601); norms = [np.linalg.norm(expm(Nn*tt), 2) for tt in ts]
i = int(np.argmax(norms)); print("non-normal: max ||e^{At}|| =", round(norms[i], 3), "at t =", ts[i], " eigenvector matrix condition number", round(np.linalg.cond(np.linalg.eig(Nn)[1]), 2))
R['nn_peak'] = [round(norms[i], 3), float(ts[i])]
json.dump(R, open('results.json', 'w'), indent=1, default=str)
