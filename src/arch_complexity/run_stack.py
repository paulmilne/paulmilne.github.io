from sat_stack import *
import random, json, numpy as np
rng = random.Random(7); out = {"random": {}, "modular": {}}
for n in [50, 75, 100, 125, 150, 175, 200]:
    r = [solve(to_stack(n, formula(n, round(4.26 * n), rng))) for _ in range(20)]
    out["random"][n] = dict(alpha=4.26, psat=float(np.mean([x[0] for x in r])), conflicts=[x[1] for x in r], secs=[x[2] for x in r])
    print("random", n, out["random"][n]["psat"], np.median(out["random"][n]["conflicts"]), flush=True)
for n in [50, 100, 200, 400, 800, 1600]:
    r = [solve(to_stack(n, formula(n, round(3.4 * n), rng, 12))) for _ in range(20)]
    out["modular"][n] = dict(alpha=3.4, w=12, psat=float(np.mean([x[0] for x in r])), conflicts=[x[1] for x in r], secs=[x[2] for x in r])
    print("modular", n, out["modular"][n]["psat"], np.median(out["modular"][n]["conflicts"]), flush=True)
json.dump(out, open("sat_stack.json", "w"))
