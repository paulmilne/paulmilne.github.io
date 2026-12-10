import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '../../../electronics/wire-break-probe-1'))
import subprocess, re, numpy as np, csv
from mkladder import ladder
rows=[]
for Rb in np.logspace(2, 8, 25):
    net, ib = ladder(xb=2.5, N=50, Rb=f"{Rb:.4g}", mode='grounded')
    deck = net + "\n.control\nac lin 1 455e3 455e3\nprint vm(c0) vm(c50)\n.endc\n.end\n"
    open('/tmp/wbp_d.cir','w').write(deck)
    r = subprocess.run(["ngspice","-b","/tmp/wbp_d.cir"],capture_output=True,text=True)
    v = [float(x) for x in re.findall(r"^vm\(\w+\) = ([\d.e+-]+)", r.stdout, re.M)]
    db = 20*np.log10(v[1]/v[0]); rows.append((Rb, db))
    print(f"{Rb:10.3g} {db:7.1f}")
csv.writer(open(os.path.join(OUT, 'spice_rbreak.csv'),'w',newline='')).writerows([('rb','db')]+rows)
# analytic corner
Cd = 2.5*80e-12
print("corner R = 1/(2 pi f Cd) =", 1/(2*np.pi*455e3*Cd))
