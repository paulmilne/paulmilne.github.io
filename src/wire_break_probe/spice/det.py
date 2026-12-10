import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '../../../electronics/wire-break-probe-1'))
import sys, subprocess, numpy as np, csv, re
sys.path.insert(0, HERE)
from rx import rx
G = 10**(-31.7/20)
rows=[]
for vg in np.logspace(-4.3, -1, 23):
    aw = vg/G
    deck = rx(wiresrc=f"VW wire 0 SIN(0 {aw:.5g} 455k)", extra=
      ".control\nset noaskquit\ntran 0.1u 3m 0 0.1u\nmeas tran vdet AVG v(det) from=2.5m to=3m\nmeas tran c2pp PP v(c2) from=2.9m to=3m\nmeas tran gpp PP v(g) from=2.9m to=3m\n.endc")
    open('/tmp/wbp_t.cir','w').write(deck)
    r=subprocess.run(['ngspice','-b','/tmp/wbp_t.cir'],capture_output=True,text=True,cwd=HERE)
    m={k:float(v) for k,v in re.findall(r"^(vdet|c2pp|gpp)\s*=\s*([-\d.e+]+)", r.stdout, re.M)}
    rows.append((vg*1e3, m['gpp']/2*1e3, m['c2pp']/2, m['vdet']))
    print(f"vg {vg*1e3:8.3f} mV  gate(meas) {m['gpp']/2*1e3:8.3f}  c2pk {m['c2pp']/2:6.3f} V  det {m['vdet']:6.3f} V")
with open(os.path.join(OUT, 'spice_det.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['vg_mv','vg_meas_mv','c2_pk','vdet']); w.writerows([[f"{x:.4g}" for x in r] for r in rows])
