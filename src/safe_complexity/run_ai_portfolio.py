"""Experiments for Part 6. python3 run_ai_portfolio.py  (about ten minutes on two cores)"""
import json, time, numpy as np
from multiprocessing import Pool
from ai_portfolio import *
S = ['big bets', 'stage gate', 'data platform first', 'Pandora index']
def one(args):
    r, over = args; Q = {**P, **over}; W = portfolio(np.random.default_rng(r), Q)
    out = {k: run(W, k, Q) for k in S}; out['oracle'] = oracle(W, Q); return out
def batch(pool, R, over):
    rs = pool.map(one, [(r, over) for r in range(R)])
    return {k: [x[k] for x in rs] for k in rs[0]}
def summ(b): return {k: {q: float(np.nanmean([x[q] for x in v])) for q in v[0]} for k, v in b.items()}
if __name__ == '__main__':
    t0 = time.time(); out = {'params': P}
    with Pool(2) as pool:
        out['main'] = batch(pool, 1000, {}); print({k: round(v['net']) for k, v in summ(out['main']).items()}, round(time.time() - t0), flush=True)
        sens = {'s0': [0.3, 0.6, 0.9, 1.2], 'c_a': [10.0, 30.0, 60.0, 120.0], 'spike_acc': [0.6, 0.75, 0.85, 0.95], 'ready': [0.2, 0.5, 0.8, 1.0], 'slots': [2, 3, 5]}
        out['sens'] = {}
        for k, vals in sens.items():
            out['sens'][k] = {str(v): summ(batch(pool, 400, {k: v})) for v in vals}
            print(k, {v: {s: round(x['net']) for s, x in d.items()} for v, d in out['sens'][k].items()}, round(time.time() - t0), flush=True)
    json.dump(out, open('ai_portfolio_results.json', 'w'))
