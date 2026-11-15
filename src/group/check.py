"""Numerical checks for the group theory explainer."""
import math, itertools, numpy as np
from collections import Counter
from sympy.utilities.iterables import partitions
from sympy.combinatorics import Permutation
rng = np.random.default_rng(0)
# class sizes in S_n sum to n!
def class_size(n, part):   # part: {k: m_k}
    d = 1
    for k, m in part.items(): d *= k**m * math.factorial(m)
    return math.factorial(n) // d
for n in range(1, 11):
    assert sum(class_size(n, p) for p in partitions(n)) == math.factorial(n)
print('p(26) =', sum(1 for _ in partitions(26)), ' p(13) =', sum(1 for _ in partitions(13)))
inv = lambda n, k: math.factorial(n) // (math.factorial(n - 2*k) * math.factorial(k) * 2**k)
print('fixed-point-free involutions of 26 =', inv(26, 13), ' =25!! ', math.prod(range(1, 26, 2)))
print('10-pair plugboards =', inv(26, 10), ' all involutions of 26 =', sum(inv(26, k) for k in range(14)))
print('largest plugboard count at k =', max(range(14), key=lambda k: inv(26, k)), inv(26, 11))
# conjugation relabels cycles
s = Permutation([[0, 3, 5], [1, 7], [2, 6, 4]], size=8); t = Permutation(list(rng.permutation(8)))
c = t * s * t**-1   # sympy composes left to right: (t*s)(x) = s(t(x))
print('sigma', s.cyclic_form, 'tau', t.array_form, 'conj', c.cyclic_form)
# products of fixed-point-free involutions: paired cycles (exhaustive for n=8 from a fixed X)
def fpf(n):
    if n == 0: yield []; return
    for j in range(1, n):
        for rest in fpf(n - 2):
            # pair element 0 with j, relabel rest onto remaining
            rem = [x for x in range(1, n) if x != j]
            yield [(0, j)] + [(rem[a], rem[b]) for a, b in rest]
def perm(pairs, n):
    p = list(range(n))
    for a, b in pairs: p[a], p[b] = b, a
    return Permutation(p)
n = 8; invs = [perm(x, n) for x in fpf(n)]; print('fpf involutions on 8:', len(invs), '=7!! =', 7*5*3)
types = Counter()
for X in invs:
    for Y in invs:
        ct = sorted(Counter((X * Y).cycle_structure).items())
        types[tuple(sorted(sum([[k]*m for k, m in (X*Y).cycle_structure.items()], []), reverse=True))] += 1
        assert all(m % 2 == 0 for k, m in (X * Y).cycle_structure.items())
print('cycle types of XY, n=8:', dict(types))
# random permutations of 26: fixed points and cycles
N = 200000; fp = np.zeros(N, int); nc = np.zeros(N, int); longest = np.zeros(N, int)
for i in range(N):
    p = rng.permutation(26); fp[i] = (p == np.arange(26)).sum()
    seen = np.zeros(26, bool); L = []
    for a in range(26):
        if not seen[a]:
            k = 0; b = a
            while not seen[b]: seen[b] = True; b = p[b]; k += 1
            L.append(k)
    nc[i] = len(L); longest[i] = max(L)
np.savez('random26.npz', fp=fp, nc=nc, longest=longest)
H = sum(1 / k for k in range(1, 27))
print(f'P(no fixed point) {np.mean(fp == 0):.4f} vs exact {sum((-1)**k / math.factorial(k) for k in range(27)):.4f}, 1/e={1/math.e:.4f}')
print(f'mean cycles {nc.mean():.3f} vs H_26 {H:.3f}; P(longest > 13) {np.mean(longest > 13):.4f} vs exact {sum(1/k for k in range(14, 27)):.4f}, ln2={math.log(2):.4f}')
