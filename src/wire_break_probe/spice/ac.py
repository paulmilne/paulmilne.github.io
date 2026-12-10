import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '../../../electronics/wire-break-probe-1'))
import sys, subprocess, numpy as np, csv
sys.path.insert(0, HERE)
from rx import rx
def ac(kpot=1.0, subs=()):
    deck = rx(kpot=kpot, extra=".control\nac dec 200 10 10Meg\nwrdata /tmp/wbp_ac.dat vm(g) vm(s) vm(c1) vm(c2)\n.endc")
    for a,b in subs: deck = deck.replace(a,b)
    open('/tmp/wbp_ac.cir','w').write(deck)
    subprocess.run(['ngspice','-b','/tmp/wbp_ac.cir'],capture_output=True,text=True,cwd=HERE)
    d=np.loadtxt('/tmp/wbp_ac.dat'); return d[:,0], d[:,1], d[:,3], d[:,5], d[:,7]
if __name__=='__main__':
    f,g,s,c1,c2 = ac()
    with open(os.path.join(OUT, 'spice_rx_ac.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['f', 'g_wire_db', 'c2_g_db'])
        for j in range(0, len(f), 3): w.writerow([f"{f[j]:.5g}", f"{20*np.log10(g[j]):.2f}", f"{20*np.log10(c2[j]/g[j]):.2f}"])
    i=np.argmax(c2/g); print("peak f", round(f[i]), "c2/g dB", round(20*np.log10(c2[i]/g[i]),1), "g/wire", round(20*np.log10(g[i]),1))
    rel = 20*np.log10(c2/g) - 20*np.log10(c2[i]/g[i]); band=f[rel>-3]; print("-3dB", round(band.min()), round(band.max()))
    for fx in [50,1e3,10e3,50e3,100e3,200e3,430e3,455e3,480e3,600e3,1e6]:
        j=np.argmin(abs(f-fx)); print(f"{fx:9.0f} c2/g {20*np.log10(c2[j]/g[j]):6.1f}")
    # tolerance: L and C +-5% both stages
    for sc in [0.95,1.05]:
        L=220*sc; C=470*sc
        f2,g2,_,_,c22 = ac(subs=[('L1   vr l1 220u',f'L1   vr l1 {L}u'),('L2   vr l2 220u',f'L2   vr l2 {L}u'),('470p',f'{C}p')])
        j=np.argmin(abs(f2-455e3)); i2=np.argmax(c22/g2)
        print("scale",sc,"peak",round(f2[i2]),"gain@455",round(20*np.log10(c22[j]/g2[j]),1),"peak gain",round(20*np.log10(c22[i2]/g2[i2]),1))
