import json, time, numpy as np, sys
from multiprocessing import Pool
from transformation import *
R = int(sys.argv[1]) if len(sys.argv) > 1 else 200   # python3 run_transformation.py 200 full
BASE = dict(org='by technical layer', split=False, rule='WSJF', method='greedy WSJF', sig=.6)
STEPS = [('split features', dict(split=True)), ('organise around value', dict(org='local search')),
         ('chain WSJF sequencing', dict(rule='chain WSJF')), ('optimal commitment', dict(method='optimal')), ('better estimates', dict(sig=.3))]
def job(a): r, c = a; return year(backlog(1000 + r), **c)
def runs(c, pool): return pool.map(job, [(r, c) for r in range(R)])
def summ(rs): return {k: float(np.mean([x[k] for x in rs])) for k in ('value', 'features', 'predictability', 'handoffs', 'cross_art', 'board_deps', 'enablers_done')}
if __name__ == '__main__':
    t0 = time.time(); out = {}
    with Pool(2) as pool:
        cfg = dict(BASE); cum = [('baseline', dict(cfg))]
        for n, ch in STEPS: cfg.update(ch); cum.append((n, dict(cfg)))
        out['cumulative'] = {n: runs(c, pool) for n, c in cum}
        for n, rs in out['cumulative'].items(): print(f"{n:24s}", {k: round(v, 2) for k, v in summ(rs).items()}, f"{time.time()-t0:.0f}s", flush=True)
        if len(sys.argv) > 2:
            out['alone'] = {n: runs({**BASE, **ch}, pool) for n, ch in STEPS}
            full = dict(cfg); out['all_but'] = {}
            for n, ch in STEPS:
                c = dict(full); c.update({k: BASE[k] for k in ch}); out['all_but'][n] = runs(c, pool)
            out['vs_planted'] = runs({**full, 'org': 'by value stream'}, pool)
            out['oracle'] = runs({**full, 'sig': 0.0}, pool)
            for g in ('alone', 'all_but'):
                for n, rs in out[g].items(): print(g, f"{n:24s}", {k: round(v, 2) for k, v in summ(rs).items()}, flush=True)
            print('planted', summ(out['vs_planted'])); print('oracle', summ(out['oracle']))
            out['latency'] = {f'{o}|{l}': runs({**full, 'org': o, 'lat': l}, pool) for o in ('by technical layer', 'local search') for l in (0, 1, 2, 4)}
            for k, rs in out['latency'].items(): print('latency', k, {q: round(v, 2) for q, v in summ(rs).items()}, flush=True)
    json.dump(out, open('transformation_results.json', 'w')); print(time.time() - t0)
