"""Fit Koren models for the 7B7 (Sylvania data) and the 7S7 triode (7J7 triode-section data)."""
import numpy as np
from scipy.optimize import least_squares
def ipent(p,Va,Vs,Vg,MU,EX):
    KG1,KP,KVB=p
    E1=Vs/KP*np.log1p(np.exp(KP*(1/MU+Vg/Vs))); return 2*max(E1,0)**EX/KG1*np.arctan(Va/KVB)
def itri(p,Va,Vg,MU,EX):
    KG1,KP,KVB=p
    E1=Va/KP*np.log1p(np.exp(KP*(1/MU+Vg/np.sqrt(KVB+Va**2)))); return 2*max(E1,0)**EX/KG1
def small(f,Va,Vg):
    I=f(Va,Vg); gm=(f(Va,Vg+.001)-f(Va,Vg-.001))/.002; ra=0.2/(f(Va+.1,Vg)-f(Va-.1,Vg)); return I,gm,ra
# 7B7: Va 250, Vs 100, Vg -3 -> 8.5 mA, gm 1.7 mA/V, ra 700k.  MU (g1-g2) and EX fixed (ASSUMED 18, 1.4)
MUb,EXb=18,1.4
def rb(p):
    I,gm,ra=small(lambda a,g: ipent(p,a,100,g,MUb,EXb),250,-3)
    return [np.log(I/8.5e-3),np.log(gm/1.7e-3),np.log(ra/700e3)]
b=least_squares(rb,[1000,20,10],bounds=([10,1,0.1],[1e5,500,1000])).x
print('7B7 MU',MUb,'EX',EXb,'KG1 KP KVB',np.round(b,3), 'check', [round(x,6) for x in small(lambda a,g: ipent(b,a,100,g,MUb,EXb),250,-3)])
# 7S7 triode (7J7 triode data): Va 150 -> 7.5 mA, gm 1.35 mA/V, ra 10.4k, mu 14. Bias unknown: fit Vg too.
MUt,EXt=14,1.4
def rt(q):
    KG1,KP,KVB,Vg=q
    I,gm,ra=small(lambda a,g: itri((KG1,KP,KVB),a,g,MUt,EXt),150,Vg)
    return [np.log(I/7.5e-3),np.log(gm/1.35e-3),np.log(ra/10.4e3)]
t=least_squares(rt,[1000,300,300,-3],bounds=([10,10,1,-15],[1e5,3000,1e5,0])).x
print('7S7 triode MU',MUt,'EX',EXt,'KG1 KP KVB',np.round(t[:3],3),'Vg',round(t[3],3),'check',[round(x,6) for x in small(lambda a,g: itri(t[:3],a,g,MUt,EXt),150,t[3])])
