import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '../../../electronics/wire-break-probe-1'))
import subprocess, numpy as np, re, csv
from mkladder import ladder
def run(net, nodes, fstart=455e3, fstop=455e3, pts=1):
    deck = net + f"\n.control\nset filetype=ascii\nac lin {pts} {fstart} {fstop}\n" + \
        "".join(f"print vm({n})\n" for n in nodes) + ".endc\n.end\n"
    open("/tmp/wbp_deck.cir","w").write(deck)
    r = subprocess.run(["ngspice","-b","/tmp/wbp_deck.cir"], capture_output=True, text=True)
    vals = {}
    for n in nodes:
        m = re.findall(rf"^\s*0\s+[\d.e+-]+\s+([\d.e+-]+)", r.stdout, re.M)
    # parse simpler: collect lines "0  freq  value" in order
    res = re.findall(r"^vm\((\w+)\) = ([\d.e+-]+)", r.stdout, re.M)
    return [float(v) for _, v in res], r
N=100
rows=[]
for mode in ['grounded','none','floating']:
    for xb in [1.0, 2.5, 4.0]:
        net, ib = ladder(xb=xb, N=N, mode=mode)
        probe = [f"c{i}" for i in range(0, N+1, 5)]
        vals, r = run(net, probe)
        if len(vals)!=len(probe): print(r.stdout[-2000:], r.stderr[-2000:]); raise SystemExit
        v0 = vals[0]
        for n, v in zip(probe, vals):
            x = int(n[1:])*5.0/N
            rows.append((mode, xb, x, 20*np.log10(v/v0)))
        print(mode, xb, "dead/live dB at far end:", round(20*np.log10(vals[-1]/v0),1), " just past break:", round(20*np.log10(vals[ib//5+1]/v0),1))
with open(os.path.join(OUT, 'spice_cable.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['mode','xb','x','db']); w.writerows(rows)
