"""The mole hunt: Bayesian suspicion, canary traps, and group testing with noisy leaks.

A 'test' feeds a planted secret (a barium meal) to a group S of suspects. If the mole is in S, the
secret leaks with probability q (the mole's handlers may sit on it). If not, it may still appear to
leak, through coincidence or another source, with probability f. The hunter updates the posterior
over who the mole is, by Bayes, after each test."""
import json, math, numpy as np
rng = np.random.default_rng(2)

def update(post, S, leaked, q, f):
    like = np.where(S, q if leaked else 1 - q, f if leaked else 1 - f); post = post*like; return post/post.sum()

def entropy(p): p = p[p > 0]; return -(p*np.log2(p)).sum()

def choose(post, strategy, q, f, rng):
    n = len(post)
    if strategy == "one":                      # feed one suspect at a time: the current favourite... in order
        S = np.zeros(n, bool); S[np.argmax(post)] = True; return S
    if strategy == "random_half":
        S = np.zeros(n, bool); S[rng.choice(n, n//2, replace=False)] = True; return S
    # 'smiley': greedy expected information gain, over groups made of the most suspected k
    order = np.argsort(-post); best, bestS = -1, None
    for k in range(1, n):
        S = np.zeros(n, bool); S[order[:k]] = True; m = post[S].sum()
        pl = m*q + (1 - m)*f; H0 = entropy(post); gain = H0
        for leaked, pr in ((True, pl), (False, 1 - pl)):
            if pr > 0: gain -= pr*entropy(update(post, S, leaked, q, f))
        if gain > best: best, bestS = gain, S
    return bestS

def hunt(n, strategy, q=1.0, f=0.0, conf=0.95, max_tests=400, rng=rng):
    mole = rng.integers(n); post = np.ones(n)/n; t = 0
    while post.max() < conf and t < max_tests:
        S = choose(post, strategy, q, f, rng)
        leaked = rng.random() < (q if S[mole] else f); post = update(post, S, leaked, q, f); t += 1
    return t, int(np.argmax(post)) == mole

if __name__ == "__main__":
    R = {}
    # 1. base rates: one mole among N officers, a screen with sensitivity s and false-positive rate fp
    for N, s, fp in [(500, 0.9, 0.1), (500, 0.9, 0.01), (50, 0.9, 0.1), (5, 0.9, 0.1)]:
        prior = 1/N; postpos = s*prior/(s*prior + fp*(1 - prior)); flagged = s + fp*(N - 1)
        print(f"N={N} sens={s} fp={fp}: P(mole | flagged) = {postpos:.4f}; officers flagged on average {flagged:.1f}")
        R[f"base_{N}_{fp}"] = [postpos, flagged]
    # 2. information bound and strategies
    for n in (5, 16, 64):
        print(f"n={n}: log2 n = {math.log2(n):.2f} bits; noiseless halving needs ceil = {math.ceil(math.log2(n))} tests")
    res = {}
    for n in (16, 64):
        for (q, f) in [(1.0, 0.0), (0.7, 0.05)]:
            for strat in ("one", "random_half", "smiley"):
                runs = [hunt(n, strat, q, f) for _ in range(400 if n == 16 else 150)]
                t = np.array([r[0] for r in runs]); ok = np.mean([r[1] for r in runs])
                res[f"{n}_{q}_{f}_{strat}"] = (float(t.mean()), float(np.percentile(t, 90)), float(ok))
                print(f"n={n} q={q} f={f} {strat:12s}: mean tests {t.mean():6.2f}  90th pct {np.percentile(t, 90):5.1f}  correct {ok:.3f}")
    R["strategies"] = res
    # noisy channel capacity bound: each test gives at most C bits, C = max over leak prob of I(X;Y)
    def capacity(q, f):
        best = 0
        for m in np.linspace(0, 1, 2001):
            pl = m*q + (1 - m)*f; h = lambda x: 0 if x in (0, 1) else -(x*np.log2(x) + (1 - x)*np.log2(1 - x))
            best = max(best, h(pl) - (m*h(q) + (1 - m)*h(f)))
        return best
    C = capacity(0.7, 0.05); print(f"capacity per test, q=0.7 f=0.05: {C:.3f} bits -> at least {math.log2(64)/C:.1f} tests for n=64 (to learn log2 n bits)")
    R["capacity"] = C
    # 3. fingerprinting: m binary tweaks identify 2^m copies; two colluders comparing see the bits where they differ
    for n in (16, 64, 1000): print(f"{n} copies need {math.ceil(math.log2(n))} independent variations")
    # Tardos code length for c colluders: m = 100 c^2 ceil(ln(1/eps1)), eps1 = chance of accusing a given innocent;
    # to keep the chance of accusing anyone innocent below eps, take eps1 = eps/n
    for c in (2, 3):
        for n in (16, 1000): print(f"Tardos (original constant) c={c}, n={n}, eps=1e-3: m = {100*c*c*math.ceil(math.log(n/1e-3))}")
    json.dump(R, open("mole_results.json", "w"), indent=1)
