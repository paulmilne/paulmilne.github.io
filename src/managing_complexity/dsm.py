"""Design structure matrix. 48 components in 6 hidden modules; dependencies dense inside modules and sparse between.
In an arbitrary order the matrix looks like noise. Spectral clustering of the dependency graph recovers the modules."""
import numpy as np, json
from scipy.cluster.vq import kmeans2
rng = np.random.default_rng(5); n, k = 48, 6; mod = np.repeat(np.arange(k), n // k)
P = np.where(mod[:, None] == mod[None, :], .45, .025); A = (rng.random((n, n)) < P).astype(int); A = np.triu(A, 1); A = A + A.T
perm = rng.permutation(n); As = A[np.ix_(perm, perm)]
d = As.sum(1); L = np.eye(n) - As / np.sqrt(np.outer(d, d) + 1e-9)
w, V = np.linalg.eigh(L); X = V[:, :k]; X /= np.linalg.norm(X, axis=1, keepdims=True)
np.random.seed(0); best = None
for s in range(20):
    _, lab = kmeans2(X, k, minit='++', seed=s)
    cut = sum(As[i, j] for i in range(n) for j in range(i + 1, n) if lab[i] != lab[j])
    if best is None or cut < best[0]: best = (cut, lab)
cut, lab = best; order = np.argsort(lab, kind='stable'); Ac = As[np.ix_(order, order)]
true_cut = sum(A[i, j] for i in range(n) for j in range(i + 1, n) if mod[i] != mod[j])
rand_cut = np.mean([sum(As[i, j] for i in range(n) for j in range(i + 1, n) if l[i] != l[j]) for l in [rng.permutation(np.repeat(np.arange(k), n // k)) for _ in range(200)]])
print('edges', A.sum() // 2, 'cut: found', cut, 'true', true_cut, 'random balanced', rand_cut, 'sizes', np.bincount(lab))
json.dump(dict(As=As.tolist(), Ac=Ac.tolist(), lab=np.sort(lab).tolist(), cut=int(cut), true_cut=int(true_cut), rand_cut=float(rand_cut), edges=int(A.sum() // 2)), open('dsm.json', 'w'))
