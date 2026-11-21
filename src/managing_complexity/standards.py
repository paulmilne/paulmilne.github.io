"""A reference architecture as a variety attenuator. Take satisfiable random stack-selection instances (the EDOS
encoding of 3-SAT at alpha = 4.26, n = 200), and fix a fraction f of the feature components to versions taken from a
known working stack, as a standard written by people who have solved similar problems would. Measure solver effort.
Then the cost of a bad standard: fix the same fraction at random."""
import random, json, numpy as np, clingo, time
from sat_stack import formula, to_stack, ENC
def run(prog, fixed):
    ctl = clingo.Control(["--stats", "--seed=1", "--warn=none"])
    ctl.add("base", [], ENC + prog + "\n" + "\n".join(f":- not use(x{v},{'t' if b else 'f'})." for v, b in fixed))
    ctl.ground([("base", [])]); model = []
    r = ctl.solve(on_model=lambda m: model.extend(str(s) for s in m.symbols(shown=True)))
    return bool(r.satisfiable), ctl.statistics["solving"]["solvers"]["conflicts"], model
rng = random.Random(11); n = 200; insts = []
while len(insts) < 20:
    cl = formula(n, round(4.26 * n), rng); p = to_stack(n, cl); s, c, m = run(p, [])
    if s:
        sol = {int(a[5:a.index(',')]): a.endswith('t)') for a in m if a.startswith('use(x')}; insts.append((p, sol, c))
out = {"good": {}, "random": {}}
for f in [0, .05, .1, .2, .3, .5]:
    g, b = [], []
    for p, sol, c0 in insts:
        vs = rng.sample(range(1, n + 1), int(f * n))
        g.append(run(p, [(v, sol[v]) for v in vs])[:2]); b.append(run(p, [(v, rng.random() < .5) for v in vs])[:2])
    out["good"][f] = dict(conf=[x[1] for x in g], sat=[x[0] for x in g]); out["random"][f] = dict(conf=[x[1] for x in b], sat=[x[0] for x in b])
    print(f, 'good', np.median([x[1] for x in g]), 'random-standard sat', np.mean([x[0] for x in b]), 'conf', np.median([x[1] for x in b]), flush=True)
json.dump(out, open('standards.json', 'w'))
