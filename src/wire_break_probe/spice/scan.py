import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '../../../electronics/wire-break-probe-1'))
# Transient: probe moved at 10 cm/s across a break; gate drive follows the dipole-kernel profile.
import sys, subprocess, numpy as np, csv
sys.path.insert(0, HERE)
from rx import rx
G = 10**(-31.7/20)            # gate/wire for Cp = 0.3 pF  -> rescale for Cp = 0.1 pF
Cin = 0.3e-12/G - 0.3e-12     # effective input capacitance
Cp = 0.1e-12
gw = Cp/(Cp+Cin)
Vwire = 2.7                   # fundamental on the live core, V peak
h = 2e-3; v = 0.10; x0 = -15e-3; T = 0.30
rdead = 10**(-66/20)
# envelope as PWL table: A(t) at the gate
ts = np.linspace(0, T, 601); xs = x0 + v*ts
d = -xs                        # distance on the live side (break at x = 0, live for x < 0)
F = 0.5*(1 + d/np.sqrt(h*h + d*d))
A = Vwire*gw*(F + rdead*(1-F))
pwl = " ".join(f"{t:.5g} {a/gw:.6g}" for t, a in zip(ts, A))   # wire-equivalent amplitude
src = f"VENV env 0 PWL({pwl})\nBW wire 0 V=v(env)*sin(2*3.14159265*455e3*time)"
deck = rx(cp='0.1p', wiresrc=src, extra=f".control\nset noaskquit\ntran 0.2u {T} 0 0.1u\nlinearize v(det)\n.endc")
deck = deck.replace('.control\nset noaskquit', '.options interp\n.control\nset noaskquit')
# save decimated det via wrdata at 0.5 ms
deck = deck.replace('linearize v(det)', f'wrdata /tmp/wbp_scan.dat v(det) v(env)')
open('/tmp/wbp_scan.cir','w').write(deck)
r = subprocess.run(['ngspice','-b','/tmp/wbp_scan.cir'],capture_output=True,text=True,cwd=HERE)
print(r.stdout[-500:], r.stderr[-500:])
dat = np.loadtxt('/tmp/wbp_scan.dat')
t = dat[:,0]; det = dat[:,1]
# decimate to 0.25 ms grid by taking the mean in each bin
edges = np.arange(0, T+1e-9, 0.25e-3)
idx = np.digitize(t, edges)
rows=[]
for k in range(1, len(edges)):
    m = idx==k
    if m.any():
        tc = 0.5*(edges[k-1]+edges[k]); xc = (x0 + v*tc)*1e3
        dd = -(x0+v*tc); FF = 0.5*(1 + dd/np.sqrt(h*h+dd*dd)); vg = Vwire*gw*(FF + rdead*(1-FF))
        rows.append((round(tc*1e3,3), round(xc,3), round(vg*1e3,5), round(det[m].mean(),4)))
with open(os.path.join(OUT, 'spice_scan.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['t_ms','x_mm','vg_mv','vdet']); w.writerows(rows)
print("gw", gw, "Cin", Cin, "touch gate mV", Vwire*gw*1e3)
for r_ in rows[::40]: print(r_)
