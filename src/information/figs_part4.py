"""Figures and data for Information, Part 4: Information and Agent Cybernetics.

Uses the semi-synthetic benchmark stream from the agent-cybernetics repository (experiments/paper/data/bulk_log_v3.jsonl):
2,000 requests drawn from a Zipf–Mandelbrot distribution over 149 disturbance classes (alpha = 1.5, offset 2.7), each sent to a
deployed agent. The ground-truth class probabilities come from event_plan_meta.json. Only the class labels and probabilities are
used here; ledger_stream.csv and ledger_true_dist.csv are extracts of those files.
"""
import csv, json
import numpy as np
import matplotlib.pyplot as plt
from common import save, SRC, ROOT, BLUE, ORANGE, PURPLE, GREY, GREEN

S, SL = "information", "part-4-agent-cybernetics"
rng = np.random.default_rng(5)

rows = sorted(csv.DictReader(open(SRC / "ledger_stream.csv")), key=lambda r: int(r["event_idx"]))
x = np.array([int(r["true_rank"]) for r in rows])
true = sorted(csv.DictReader(open(SRC / "ledger_true_dist.csv")), key=lambda r: int(r["true_rank"]))
ptrue = np.array([float(r["true_prob"]) for r in true]); ptrue /= ptrue.sum()
domains = [r["domain"] for r in true]
K = len(ptrue); N = len(x)
Htrue = -(ptrue * np.log2(ptrue)).sum()
print(f"{N} events, {K} classes in the generator, H_true = {Htrue:.3f} bits, log2 K = {np.log2(K):.3f}")


def estimators(xs):
    n = len(xs); c = np.bincount(xs, minlength=K); seen = c > 0
    k = seen.sum(); n1 = (c == 1).sum(); n2 = (c == 2).sum()
    p = c[seen] / n
    Hml = -(p * np.log2(p)).sum()
    Hmm = Hml + (k - 1) / (2 * n * np.log(2))
    C = 1 - n1 / n if n1 < n else 1 - (n1 - 1) / n
    pa = C * p
    Hcs = -(pa * np.log2(pa) / (1 - (1 - pa) ** n)).sum()
    chao1 = k + (n1 * (n1 - 1) / (2 * (n2 + 1)))
    return dict(k=k, n1=n1, gt=n1 / n, true_missing=1 - ptrue[seen].sum(), Hml=Hml, Hmm=Hmm, Hcs=Hcs, chao1=chao1)


ns = np.unique(np.round(np.logspace(1, np.log10(N), 80)).astype(int))
E = {n: estimators(x[:n]) for n in ns}
kk = np.array([E[n]["k"] for n in ns])
fit = ns >= 50
beta, logc = np.polyfit(np.log(ns[fit]), np.log(kk[fit]), 1)
gt = np.array([E[n]["gt"] for n in ns]); tm = np.array([E[n]["true_missing"] for n in ns])
slope_tm = np.polyfit(np.log(ns[fit]), np.log(tm[fit]), 1)[0]
slope_gt = np.polyfit(np.log(ns[fit]), np.log(np.maximum(gt[fit], 1e-4)), 1)[0]
last = E[N]
print(f"Heaps beta (n >= 50) = {beta:.3f}; eta = 1 - beta = {1-beta:.3f}")
print(f"missing-mass slope: true {slope_tm:.3f}, Good–Turing {slope_gt:.3f}  (theory: -(1-beta) = {beta-1:.3f})")
print("at n = %d: k = %d, N1 = %d, GT missing = %.4f, true missing = %.4f, Chao1 = %.1f" %
      (N, last["k"], last["n1"], last["gt"], last["true_missing"], last["chao1"]))
print("entropy at n = %d: ML %.3f, Miller–Madow %.3f, Chao–Shen %.3f, true %.3f" % (N, last["Hml"], last["Hmm"], last["Hcs"], Htrue))
json.dump(dict(beta=beta, eta=1 - beta, slope_true=slope_tm, slope_gt=slope_gt, **{k: float(v) for k, v in last.items()}, Htrue=Htrue),
          open(SRC / "part4_numbers.json", "w"), indent=1)

# ---- Figure 1: coverage, missing mass, entropy --------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(11.8, 3.5))
ax[0].loglog(ns, kk, "o", ms=3, color=BLUE, label="classes seen K(n)")
ax[0].loglog(ns, np.exp(logc) * ns ** beta, color=ORANGE, label=f"Heaps fit, β̂ = {beta:.2f}")
ax[0].axhline(K, color=GREY, ls=":", lw=1); ax[0].text(12, K * 1.1, f"{K} classes exist", color=GREY, fontsize=8)
ax[0].loglog(ns, [E[n]["chao1"] for n in ns], ":", color=PURPLE, label="Chao1 estimate of all classes")
ax[0].set_xlabel("events n"); ax[0].set_ylabel("distinct disturbance classes"); ax[0].set_title("Discovery curve")
ax[0].legend(fontsize=8, loc="lower right")

ax[1].loglog(ns, tm, color="k", lw=1.6, label="true unseen probability")
ax[1].loglog(ns, np.maximum(gt, 1e-4), "o", ms=3, color=BLUE, label="Good–Turing estimate N₁/n")
ax[1].text(150, 1.4e-3, "plug-in estimate: 0 at every n", color=GREY, fontsize=8)
ax[1].set_xlabel("events n"); ax[1].set_ylabel("probability the next event is new")
ax[1].set_title("Missing mass: what the ledger has not seen"); ax[1].legend(fontsize=8, loc="lower left"); ax[1].set_ylim(1e-3, 1.2)

ax[2].semilogx(ns, [E[n]["Hml"] for n in ns], color=ORANGE, label="plug-in (maximum likelihood)")
ax[2].semilogx(ns, [E[n]["Hmm"] for n in ns], color=PURPLE, label="Miller–Madow")
ax[2].semilogx(ns, [E[n]["Hcs"] for n in ns], color=BLUE, label="Chao–Shen (coverage-adjusted)")
ax[2].axhline(Htrue, color="k", ls="--", lw=1, label=f"true H = {Htrue:.2f} bits")
ax[2].axhline(np.log2(K), color=GREY, ls=":", lw=1, label=f"variety log₂ {K} = {np.log2(K):.2f}")
ax[2].set_xlabel("events n"); ax[2].set_ylabel("bits"); ax[2].set_title("Disturbance entropy H(D)"); ax[2].legend(fontsize=7.5)
save(fig, S, SL, "fig_ledger_coverage.png")

# ---- Figure 2: drift detection with the Fisher–Rao distance -----------------------------------------
W, REF, SHIFT = 300, 600, 1200


def fr(p, q):
    return 2 * np.arccos(np.clip(np.sqrt(p * q).sum(), 0, 1))


def hist(xs):
    return np.bincount(xs, minlength=K) / len(xs)


# synthetic drift: from event SHIFT on, coding and health requests become five times as common (reweighted generator)
w = ptrue.copy()
for i, d in enumerate(domains):
    if d in ("coding_data_transform", "health_wellness"): w[i] *= 5
w /= w.sum()
x_drift = x.copy(); x_drift[SHIFT:] = rng.choice(K, size=N - SHIFT, p=w)
print("synthetic drift: Fisher–Rao distance between generators = %.3f, KL = %.3f bits; coding+health share %.3f -> %.3f" %
      (fr(ptrue, w), (ptrue * np.log2(ptrue / w)).sum(),
       sum(ptrue[i] for i, d in enumerate(domains) if d in ("coding_data_transform", "health_wellness")),
       sum(w[i] for i, d in enumerate(domains) if d in ("coding_data_transform", "health_wellness"))))

starts = np.arange(REF, N - W + 1, 25)
fig, ax = plt.subplots(2, 1, figsize=(9.5, 5.4), sharex=True)
for xs, a_, title in [(x, ax[0], "Recorded stream (stationary generator)"),
                      (x_drift, ax[1], f"Same stream with a synthetic shift at event {SHIFT}")]:
    ref = xs[:REF]; d, thr, pv = [], [], []
    for s0 in starts:
        win = xs[s0:s0 + W]; dd = fr(hist(ref), hist(win)); pool = np.r_[ref, win]
        perm = np.empty(1000)
        for j in range(1000):
            rng.shuffle(pool); perm[j] = fr(hist(pool[:REF]), hist(pool[REF:]))
        d.append(dd); thr.append(np.quantile(perm, 0.99)); pv.append((1 + (perm >= dd).sum()) / 1001)
    d, thr, pv = map(np.array, (d, thr, pv)); c = starts + W
    alarm, state = [], False
    for p_ in pv:                      # hysteresis: raise below p = 0.01, clear only above p = 0.05
        state = (p_ < 0.01) if not state else (p_ < 0.05)
        alarm.append(state)
    alarm = np.array(alarm)
    a_.plot(c, d, "o-", ms=3, color=BLUE, label=f"Fisher–Rao distance: last {W} events vs reference (events 0–{REF})")
    a_.plot(c, thr, "--", color=ORANGE, lw=1, label="99th percentile under permutation (no change)")
    a_.fill_between(c, 0, 1, where=alarm, transform=a_.get_xaxis_transform(), color=ORANGE, alpha=.15, step="mid",
                    label="alarm (raise at p < 0.01, clear at p > 0.05)")
    a_.set_ylabel("d_FR"); a_.set_title(title, fontsize=9.5)
    print(title, "| min p %.3f | alarm fraction %.2f | first alarm at" % (pv.min(), alarm.mean()), c[alarm][0] if alarm.any() else None)
ax[1].axvline(SHIFT, color=GREY, ls=":"); ax[0].legend(fontsize=7.5, loc="lower left")
ax[0].set_ylim(0.4, 1.3); ax[1].set_ylim(0.4, 1.3)
ax[1].set_xlabel("event index at the end of the window")
save(fig, S, SL, "fig_ledger_drift.png")

# ---- Figure 3: open world against closed world --------------------------------------------------------
# The generator has only 149 classes. An open-world version: the same Zipf–Mandelbrot law with no cut-off (10^6 classes).
alpha, off = 1.5, 2.7
r = np.arange(1_000_000); po = (r + off) ** -alpha; po /= po.sum()
n_open = 200_000
xo = rng.choice(len(po), size=n_open, p=po)
ns_o = np.unique(np.round(np.logspace(1, np.log10(n_open), 60)).astype(int))
first = np.full(len(po), n_open + 1); u, idx = np.unique(xo, return_index=True); first[u] = idx
seen_by = np.sort(first[first <= n_open])
k_o = np.searchsorted(seen_by, ns_o, side="left")
cum_p = np.zeros(n_open + 1)
order = np.argsort(first[u]); add = np.zeros(n_open + 1); add[first[u][order]] = po[u][order]
missing_o = 1 - np.cumsum(add)[ns_o - 1]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
def loc_slope(n_, k_, half=0.3):
    """Slope of ln K against ln n, fitted over +-half a decade around each point."""
    ln, lk = np.log10(n_), np.log(k_)
    return np.array([np.polyfit(ln[np.abs(ln - c) <= half] * np.log(10), lk[np.abs(ln - c) <= half], 1)[0] for c in ln])
ax[0].semilogx(ns_o, loc_slope(ns_o, k_o), color=PURPLE, label="open world (no cut-off)")
ax[0].semilogx(ns, loc_slope(ns, kk.astype(float)), color=BLUE, label=f"recorded stream ({K} classes)")
ax[0].axhline(1 / alpha, color="k", ls="--", lw=1, label=f"1/α = {1/alpha:.3f}")
ax[0].set_xlabel("events n"); ax[0].set_ylabel("local Heaps exponent d ln K / d ln n"); ax[0].set_ylim(0, 1.05); ax[0].set_xlim(30, 2.5e5)
ax[0].set_title("β is a property of the window"); ax[0].legend(fontsize=8)
ax[1].loglog(ns_o, missing_o, color=PURPLE, label="open world: true missing mass")
ax[1].loglog(ns_o, missing_o[10] * (ns_o / ns_o[10]) ** (1 / alpha - 1), "--", color="k", lw=1, label=f"slope −(1 − β) = {1/alpha-1:.3f}")
ax[1].loglog(ns, tm, color=BLUE, label="recorded stream: true missing mass")
ax[1].set_xlabel("events n"); ax[1].set_ylabel("unseen probability"); ax[1].set_title("Open world: η = 1 − β holds; closed world: it runs out")
ax[1].legend(fontsize=8)
save(fig, S, SL, "fig_open_closed.png")
fit_o = ns_o > 1000
print("open world: Heaps beta %.3f, missing-mass slope %.3f (theory %.3f)" % (
    np.polyfit(np.log(ns_o[fit_o]), np.log(k_o[fit_o]), 1)[0], np.polyfit(np.log(ns_o[fit_o]), np.log(missing_o[fit_o]), 1)[0], 1 / alpha - 1))

# ---- data for the interactive ---------------------------------------------------------------------
json.dump({"stream": x.tolist(), "ptrue": [round(v, 8) for v in ptrue.tolist()]},
          open(ROOT / S / SL / "ledger_data.json", "w"), separators=(",", ":"))
print("wrote ledger_data.json")
