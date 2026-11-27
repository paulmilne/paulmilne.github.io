"""Reduce the ngspice output to small CSVs for the post (standard library only)."""
import csv, os, sys

post = sys.argv[1]
SI = {"k": 1e3, "Meg": 1e6}

def val(s):
    for k, m in SI.items():
        if s.endswith(k):
            return float(s[: -len(k)]) * m
    return float(s)

def load(name):
    rows = []
    with open(f"out/{name}.dat") as f:
        next(f)  # header
        for line in f:
            p = line.split()
            if p:
                rows.append([float(x) for x in p])
    return rows  # t, b1, c1, c2, e2, out

def freq(rows, col=2, frac=0.45):
    """Mean frequency from rising mid-level crossings over the settled part of the run."""
    rows = rows[int(len(rows) * frac):]
    y = [r[col] for r in rows]
    lo, hi = min(y), max(y)
    if hi - lo < 0.5:
        return 0.0, hi - lo
    th = (lo + hi) / 2
    ups = []
    for a, b in zip(rows, rows[1:]):
        if a[col] < th <= b[col]:
            ups.append(a[0] + (th - a[col]) / (b[col] - a[col]) * (b[0] - a[0]))
    if len(ups) < 3:
        return 0.0, hi - lo
    return (len(ups) - 1) / (ups[-1] - ups[0]), hi - lo

def write(name, header, rows):
    with open(os.path.join(post, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

# sweeps
out = []
for line in open("out/sweep_list.txt"):
    kind, name, r2, r3, rv = line.split()
    f, pp = freq(load(name))
    out.append([kind, val(r2), val(r3), val(rv), round(f, 2), round(pp, 4)])
    print(f"{kind:3s} R2={r2:5s} RV={rv:5s}  f={f:7.1f} Hz  Vc1 p-p={pp:.3g} V")
write("spice_sweep.csv", ["sweep", "R2", "R3", "RV", "f_Hz", "vc1_pp"], out)

# waveforms: last 30 ms of the R2 = 4.7k run, and the first 150 ms of the printed values
def thin(rows, t0, t1, every):
    return [[round(r[0] - t0, 7)] + [round(x, 4) for x in r[1:]] for r in rows[::every] if t0 <= r[0] <= t1]

w = load("wave")
write("spice_wave.csv", ["t", "b1", "c1", "c2", "e2", "out"], thin(w, 0.57, 0.6, 2))
l = load("latch")
write("spice_latch.csv", ["t", "b1", "c1", "c2", "e2", "out"], thin(l, 0.0, 0.15, 4))
