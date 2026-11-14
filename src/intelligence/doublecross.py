"""The Double Cross System as a credibility game.

Each month a German agent in Britain sends reports. The Abwehr asks of each report whether it contained
something important that later proved true. From experience they expect a genuine agent to do so with
probability g; an agent captured and controlled by the British, they assume, would give away almost
nothing of value, so would do so with probability h << g. Their belief that the agent is genuine, b,
is updated by Bayes after each report. The British choose s, the fraction of reports that carry real,
important, true information (chicken feed of genuine value). Each such report costs them c.
On D-Day the agent delivers the big lie (Fortitude); the Germans act on it with probability b."""
import json, math, numpy as np
rng = np.random.default_rng(4)
G, Hc = 0.30, 0.05          # rate of important-and-true reports: genuine agent, and the Abwehr's model of a controlled one

def logit(p): return math.log(p/(1 - p))
def sigm(x): return 1/(1 + math.exp(-x))
def drift(s, g=G, h=Hc):
    """Expected change in the Abwehr's log-odds per report, when the British set rate s."""
    return s*math.log(g/h) + (1 - s)*math.log((1 - g)/(1 - h))
def s_steady(g=G, h=Hc):
    a, b = math.log(g/h), math.log((1 - h)/(1 - g)); return b/(a + b)
def simulate(s, N, b0=0.9, rng=rng, runs=20000):
    k = rng.binomial(N, s, size=runs)                # important-and-true reports actually sent
    lo = logit(b0) + k*math.log(G/Hc) + (N - k)*math.log((1 - G)/(1 - Hc))
    return 1/(1 + np.exp(-lo)), k

if __name__ == "__main__":
    R = {}
    ss = s_steady(); R['s_steady'] = ss
    print(f"rate of real secrets needed just to hold credibility steady: s* = {ss:.4f}")
    print(f"drift at s=0: {drift(0):.4f} per report; at s=g: {drift(G):.4f}")
    # months to fall from 0.9 to 0.5 if the British give nothing
    print(f"reports for credibility to fall from 0.90 to 0.50 with s = 0: {logit(0.9)/-drift(0):.1f}")
    # optimum: payoff = W * E[b_N] - c * N * s, N = 36 reports (monthly, 3 years), W/c = 40
    N, W = 36, 40.0
    grid = np.linspace(0, 0.4, 81); pay = []
    for s in grid:
        b, k = simulate(s, N); pay.append(W*b.mean() - k.mean())
    i = int(np.argmax(pay)); R['opt'] = dict(N=N, W=W, s=float(grid[i]), payoff=float(pay[i]))
    b, k = simulate(grid[i], N); print(f"N={N}, W/c={W}: best s = {grid[i]:.3f}, E[b] = {b.mean():.3f}, real secrets given {k.mean():.1f}, payoff {pay[i]:.2f}")
    for s in (0, ss, G):
        b, k = simulate(s, N); print(f"   s={s:.3f}: E[b_N]={b.mean():.3f}, P(b_N > 0.9)={np.mean(b > 0.9):.3f}, secrets {k.mean():.1f}, payoff {W*b.mean() - k.mean():.2f}")
    R['grid'] = [float(x) for x in grid]; R['pay'] = [float(x) for x in pay]
    # corroboration: k controlled agents each report FUSAG; each report has likelihood ratio r for 'Calais is the main attack'
    r, prior = 3.0, 0.3
    for kk in (1, 3, 5, 7):
        naive = sigm(logit(prior) + kk*math.log(r))
        print(f"{kk} 'independent' reports, LR {r} each: Abwehr posterior {naive:.3f}; if one source: {sigm(logit(prior) + math.log(r)):.3f}")
    R['corr'] = dict(r=r, prior=prior)
    json.dump(R, open('doublecross_results.json', 'w'), indent=1)
