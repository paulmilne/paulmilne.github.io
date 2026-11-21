"""The EDOS reduction, run. Each random 3-SAT formula is translated into a stack-selection problem (components with
versions, 'requires' and the implicit one-version-per-component conflict) and handed to clingo. Random formulas at the
threshold are compared with 'modular' ones whose clauses only mix variables within a window of w neighbours."""
import clingo, random, json, sys, time, numpy as np
ENC = """
1 { use(C,V) : version(C,V) } 1 :- component(C).
:- use(C,V), requires(C,V,D,W), not use(D,W).
:- use(C,V), conflicts(C,V,D,W), use(D,W).
"""
def formula(n, m, rng, w=None):
    cl = []
    for _ in range(m):
        if w is None: vs = rng.sample(range(1, n + 1), 3)
        else: s = rng.randrange(1, n - w + 2); vs = rng.sample(range(s, s + w), 3)
        cl.append([v if rng.random() < .5 else -v for v in vs])
    return cl
def to_stack(n, cl):
    f = [f"component(x{i}). version(x{i},t). version(x{i},f)." for i in range(1, n + 1)]
    for j, c in enumerate(cl):
        f.append(f"component(c{j}). version(c{j},1..3).")
        for k, l in enumerate(c, 1):
            f.append(f"requires(c{j},{k},x{abs(l)},{'t' if l > 0 else 'f'}).")
    return "\n".join(f)
def solve(prog, seed=1):
    ctl = clingo.Control(["--stats", f"--seed={seed}", "--warn=none"]); ctl.add("base", [], ENC + prog); ctl.ground([("base", [])])
    t = time.time(); r = ctl.solve(); dt = time.time() - t; s = ctl.statistics["solving"]["solvers"]
    return bool(r.satisfiable), s["conflicts"], dt
if __name__ == "__main__":
    rng = random.Random(7); out = {"random": {}, "modular": {}}
    for n in [50, 100, 150, 200, 250, 300]:
        for kind, w in (("random", None), ("modular", 12)):
            res = [solve(to_stack(n, formula(n, round(4.26 * n), rng, w))) for _ in range(30)]
            out[kind][n] = dict(psat=float(np.mean([r[0] for r in res])), conflicts=[r[1] for r in res], secs=[r[2] for r in res])
            print(n, kind, out[kind][n]["psat"], np.median(out[kind][n]["conflicts"]), round(float(np.median(out[kind][n]["secs"])), 4), flush=True)
    json.dump(out, open("sat_stack.json", "w"))
