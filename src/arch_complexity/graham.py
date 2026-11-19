"""Graham's (1966/1969) scheduling anomalies. Greedy list scheduling: whenever a team is free, it takes the first task in
the priority list whose predecessors are all finished. The classic instance has nine tasks and makespan 12 on three teams;
adding a team, shortening every task, or removing dependencies all make it LONGER."""
import json, itertools
D = [3, 2, 2, 2, 4, 4, 4, 4, 9]                      # durations of T1..T9
P = {9: [1], 5: [4], 6: [4], 7: [4], 8: [4]}         # predecessors (1-based)

def list_schedule(dur, pred, m, order=None):
    n = len(dur); order = order or list(range(1, n + 1)); done = {}; start = {}; team = {}
    free = [0.0] * m; t = 0.0; running = []
    while len(start) < n:
        # finish tasks up to time t
        for (f, j, k) in list(running):
            if f <= t + 1e-9: done[j] = f; running.remove((f, j, k))
        idle = [k for k in range(m) if all(r[2] != k for r in running)]
        for k in idle:
            ready = [j for j in order if j not in start and all(p in done for p in pred.get(j, []))]
            if not ready: break
            j = ready[0]; start[j] = t; team[j] = k; running.append((t + dur[j - 1], j, k))
        t = min(f for (f, _, _) in running) if running else t
    for (f, j, k) in running: done[j] = f
    return max(done.values()), [(j, team[j], start[j], dur[j - 1]) for j in sorted(start)]

def optimum(dur, pred, m):
    # exact optimum by trying every priority list (list schedules include an optimal one for non-delay... use brute force)
    best = 1e9
    for perm in itertools.permutations(range(1, len(dur) + 1)):
        best = min(best, list_schedule(dur, pred, m, list(perm))[0])
    return best

cases = {
  'base: 3 teams': (D, P, 3),
  'add a team: 4 teams': (D, P, 4),
  'every task 1 week shorter': ([d - 1 for d in D], P, 3),
  'drop 4→5, 4→6': (D, {9: [1], 7: [4], 8: [4]}, 3),
}
out = {}
for name, (d, p, m) in cases.items():
    ms, sched = list_schedule(d, p, m)
    out[name] = dict(makespan=ms, schedule=sched, dur=d, m=m)
    print(f'{name:28s} greedy makespan {ms}')
json.dump(out, open('graham.json', 'w'), indent=1)
