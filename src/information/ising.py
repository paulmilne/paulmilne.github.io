"""Small Swendsen–Wang sampler for the 2D Ising model, and majority-rule block-spin coarse-graining."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

TC = 2.0 / np.log(1 + np.sqrt(2))   # 2.269...


def sw_sweep(s, beta, rng):
    L = s.shape[0]; N = L * L
    idx = np.arange(N).reshape(L, L)
    p = 1 - np.exp(-2 * beta)
    right = (s == np.roll(s, -1, 1)) & (rng.random((L, L)) < p)
    down = (s == np.roll(s, -1, 0)) & (rng.random((L, L)) < p)
    rows = np.r_[idx[right], idx[down]]
    cols = np.r_[np.roll(idx, -1, 1)[right], np.roll(idx, -1, 0)[down]]
    G = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(N, N))
    _, lab = connected_components(G, directed=False)
    flip = rng.random(lab.max() + 1) < 0.5
    out = s.ravel().copy(); out[flip[lab]] *= -1
    return out.reshape(L, L)


def sample(L, T, sweeps, rng, s=None):
    if s is None:
        s = np.where(rng.random((L, L)) < .5, 1, -1)
    for _ in range(sweeps):
        s = sw_sweep(s, 1.0 / T, rng)
    return s


def block(s, rng):
    """Majority rule on 2x2 blocks; ties broken at random."""
    b = s[0::2, 0::2] + s[1::2, 0::2] + s[0::2, 1::2] + s[1::2, 1::2]
    tie = b == 0
    out = np.sign(b); out[tie] = np.where(rng.random(tie.sum()) < .5, 1, -1)
    return out.astype(int)


def neighbour_mi(s):
    """Mutual information (bits) between horizontally adjacent spins."""
    a, b = s.ravel(), np.roll(s, -1, 1).ravel()
    J = np.zeros((2, 2))
    for i, u in enumerate((-1, 1)):
        for j, v in enumerate((-1, 1)):
            J[i, j] = np.mean((a == u) & (b == v))
    pa, pb = J.sum(1), J.sum(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = J * np.log2(J / np.outer(pa, pb))
    return np.nansum(t)
