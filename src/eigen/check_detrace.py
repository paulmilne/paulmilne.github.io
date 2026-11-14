"""Numerical checks of the determinant, trace and vector-product identities used in the
eigenvectors explainer."""
import numpy as np
from scipy.linalg import expm
rng = np.random.default_rng(7); ok = {}
A = rng.normal(size=(5, 5)); B = rng.normal(size=(5, 5)); lam = np.linalg.eigvals(A)
ok["det = product of eigenvalues"] = np.isclose(np.prod(lam).real, np.linalg.det(A))
ok["trace = sum of eigenvalues"] = np.isclose(np.sum(lam).real, np.trace(A))
ok["det(AB) = det A det B"] = np.isclose(np.linalg.det(A@B), np.linalg.det(A)*np.linalg.det(B))
ok["tr(AB) = tr(BA)"] = np.isclose(np.trace(A@B), np.trace(B@A))
V = rng.normal(size=(5, 5)); ok["trace, det unchanged by change of basis"] = np.isclose(np.trace(np.linalg.inv(V)@A@V), np.trace(A)) and np.isclose(np.linalg.det(np.linalg.inv(V)@A@V), np.linalg.det(A))
ok["det(exp A) = exp(tr A)"] = np.isclose(np.linalg.det(expm(A)), np.exp(np.trace(A)))
e = 1e-6; ok["d/de det(I + eA) at 0 = tr A"] = np.isclose((np.linalg.det(np.eye(5) + e*A) - np.linalg.det(np.eye(5) - e*A))/(2*e), np.trace(A), rtol=1e-6)
# characteristic polynomial coefficients
c = np.poly(A); ok["char poly: coefficient of l^(n-1) is -tr, constant is (-1)^n det"] = np.isclose(c[1], -np.trace(A)) and np.isclose(c[-1], (-1)**5*np.linalg.det(A))
# 3x3: middle coefficient = sum of principal 2x2 minors
C = rng.normal(size=(3, 3)); m2 = sum(np.linalg.det(C[np.ix_(ij, ij)]) for ij in ([0, 1], [0, 2], [1, 2]))
ok["3x3: lambda coefficient = sum of principal 2x2 minors"] = np.isclose(np.poly(C)[2], m2)
# cross product and triple product
u, v, w = rng.normal(size=(3, 3))
ok["|u x v|^2 = Gram determinant"] = np.isclose(np.dot(np.cross(u, v), np.cross(u, v)), np.linalg.det(np.array([[u@u, u@v], [v@u, v@v]])))
ok["u . (v x w) = det[u v w]"] = np.isclose(u@np.cross(v, w), np.linalg.det(np.array([u, v, w])))
# data
X = rng.multivariate_normal([1, 2], [[3, 1.6], [1.6, 1.4]], 400); Xc = X - X.mean(0); n = len(X)
S = Xc.T@Xc/(n - 1)
ok["covariance = X^T X/(n-1) of centred data"] = np.allclose(S, np.cov(X.T))
ok["covariance = average of outer products"] = np.allclose(S, sum(np.outer(r, r) for r in Xc)/(n - 1))
a_, b_ = Xc[:, 0], Xc[:, 1]; cosang = a_@b_/np.linalg.norm(a_)/np.linalg.norm(b_)
ok["correlation = cosine of angle between centred variables"] = np.isclose(cosang, np.corrcoef(X.T)[0, 1])
ok["tr S = mean squared distance from the mean (n-1)"] = np.isclose(np.trace(S), (Xc**2).sum()/(n - 1))
ok["tr S = sum of eigenvalues of S"] = np.isclose(np.trace(S), np.linalg.eigvalsh(S).sum())
r = np.corrcoef(X.T)[0, 1]; ok["det S = sx^2 sy^2 (1 - r^2)"] = np.isclose(np.linalg.det(S), S[0, 0]*S[1, 1]*(1 - r*r))
e1 = np.linalg.eigvalsh(Xc.T@Xc); e2 = np.linalg.eigvalsh(Xc@Xc.T)
ok["X^T X and X X^T share their nonzero eigenvalues"] = np.allclose(np.sort(e1), np.sort(e2)[-2:])
for k, v in ok.items(): print(("PASS " if v else "FAIL ") + k)
ev = np.linalg.eigvalsh(S); print("S =", S.round(3).tolist(), "eig", ev.round(3), "tr", np.trace(S).round(3), "det", np.linalg.det(S).round(3), "r", round(r, 3))
