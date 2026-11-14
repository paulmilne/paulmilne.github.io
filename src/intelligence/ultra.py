"""Using Ultra without blowing it: a convoy war under German statistical surveillance.

For each Axis convoy the Germans observe one of three outcomes:
  covered   : attacked after an Allied aircraft was seen to spot it (the cover story)
  uncovered : attacked with no visible explanation
  untouched : not attacked
If Enigma is secure (H0), they expect these with probabilities P0; if it is broken (H1), with P1.
They watch the running log-likelihood ratio with Page's CUSUM detector, S = max(0, S + llr), and if
S exceeds h = log(19) they conclude that the cipher is compromised and change it: Ultra is lost and
the British fall back to attacking only convoys found by genuine reconnaissance (rate R0).
The British choose x_c (fraction of convoys attacked with cover) and x_u (attacked without)."""
import json, math, numpy as np
rng = np.random.default_rng(5)
P0 = np.array([0.20, 0.02, 0.78])          # covered, uncovered, untouched: what a secure cipher would give
P1 = np.array([0.30, 0.20, 0.50])          # what the Germans would expect if the cipher were read
LLR = np.log(P1/P0); H = math.log(19); R0 = 0.20

def drift(xc, xu): return xc*LLR[0] + xu*LLR[1] + (1 - xc - xu)*LLR[2]

def campaign(xc, xu, N=300, rng=rng, runs=4000, h=H):
    """Returns mean convoys attacked over the campaign, P(Ultra lost), mean convoy at which it is lost."""
    probs = np.clip(np.array([xc, xu, 1 - xc - xu]), 0, 1); probs /= probs.sum(); att = np.zeros(runs); lost_at = np.full(runs, N)
    for r in range(runs):
        S = 0.0; outcomes = rng.choice(3, size=N, p=probs)
        for i, o in enumerate(outcomes):
            S = max(0.0, S + LLR[o])
            if S > h: lost_at[r] = i + 1; break
        k = lost_at[r]; att[r] = (outcomes[:k] < 2).sum() + rng.binomial(N - k, R0)
    return att.mean(), np.mean(lost_at < N), lost_at[lost_at < N].mean() if (lost_at < N).any() else float('nan')

if __name__ == "__main__":
    R = {'LLR': LLR.tolist(), 'H': H}
    print("log-likelihood ratios (covered, uncovered, untouched):", LLR.round(3), " threshold", round(H, 3))
    xc0 = -LLR[2]/(LLR[0] - LLR[2]); xu0 = -LLR[2]/(LLR[1] - LLR[2])
    print(f"zero-drift attack rate: covered only {xc0:.3f}, uncovered only {xu0:.3f}  (genuine reconnaissance alone: {R0})")
    R['zero_drift'] = [xc0, xu0]
    for xc, xu in [(0.2, 0), (0.3, 0), (0.35, 0), (0.4, 0), (0.5, 0), (0.2, 0.05), (0.2, 0.1), (0.2, 0.3), (0.0, 1.0)]:
        a, pl, t = campaign(xc, xu, runs=2000)
        print(f"x_c={xc:.2f} x_u={xu:.2f}: drift {drift(xc, xu):+.3f}  convoys attacked {a:6.1f} of 300  P(Ultra lost) {pl:.3f}  lost at convoy ~{t:.0f}")
    # optimise over a grid
    best = None; grid = []
    for xc in np.arange(0.2, 0.71, 0.025):
        for xu in np.arange(0, 0.21, 0.01):
            if xc + xu > 1: continue
            a, pl, t = campaign(xc, xu, runs=600); grid.append((float(xc), float(xu), float(a), float(pl)))
            if best is None or a > best[2]: best = (float(xc), float(xu), float(a), float(pl))
    a, pl, t = campaign(best[0], best[1], runs=4000); best = (best[0], best[1], float(a), float(pl))
    print("best (x_c, x_u):", best)
    bu = max(((xu, *campaign(0.2, xu, runs=1500)[:2]) for xu in np.arange(0, 0.21, 0.01)), key=lambda z: z[1]); print("  best with genuine reconnaissance plus uncovered Ultra attacks:", bu)
    R['best'] = best; R['best_uncovered_only'] = [float(v) for v in bu]; R['grid'] = grid
    json.dump(R, open('ultra_results.json', 'w'), indent=1)
