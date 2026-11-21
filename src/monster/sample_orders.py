# Draw uniformly random elements of the Monster with mmgroup and record their orders. Dumps incrementally.
import json, time, sys
from mmgroup import MM
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
out, t0 = [], time.time()
for k in range(N):
    out.append(MM('r').order())
    if (k + 1) % 1000 == 0:
        json.dump({'orders': out, 'secs': time.time() - t0}, open(f'orders_sample_{sys.argv[2]}.json', 'w')); print(k + 1, round(time.time() - t0, 1), flush=True)
json.dump({'orders': out, 'secs': time.time() - t0}, open(f'orders_sample_{sys.argv[2]}.json', 'w'))
