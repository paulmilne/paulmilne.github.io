import numpy as np
from scipy.optimize import least_squares
# Koren pentode (6V6GT data, for the 7C5)
def ipent(p,Va,Vs,Vg):
    MU,EX,KG1,KP,KVB=p
    E1=Vs/KP*np.log1p(np.exp(KP*(1/MU+Vg/Vs)))
    return 2*E1**EX/KG1*np.arctan(Va/KVB)
pts=[(250,250,-12.5,45e-3,4.1e-3,52e3),(315,225,-13,34e-3,3.75e-3,77e3),(180,180,-8.5,29e-3,3.7e-3,58e3)]
def res(p):
    r=[]
    for Va,Vs,Vg,I,gm,ra in pts:
        i=ipent(p,Va,Vs,Vg); g=(ipent(p,Va,Vs,Vg+0.01)-ipent(p,Va,Vs,Vg-0.01))/0.02
        rr=2/(ipent(p,Va+1,Vs,Vg)-ipent(p,Va-1,Vs,Vg))
        r+= [(i-I)/I*3, (g-gm)/gm, 0.5*np.log(rr/ra)]
    return r
s=least_squares(res,[10,1.35,1500,40,15],bounds=([6,1.2,200,5,5],[20,1.7,8000,300,200]))
P=s.x; print("7C5/6V6 MU EX KG1 KP KVB",np.round(P,3))
for Va,Vs,Vg,I,gm,ra in pts:
    i=ipent(P,Va,Vs,Vg); g=(ipent(P,Va,Vs,Vg+.01)-ipent(P,Va,Vs,Vg-.01))/.02; rr=2/(ipent(P,Va+1,Vs,Vg)-ipent(P,Va-1,Vs,Vg))
    print(f"  {Va}/{Vs}/{Vg}: Ia {i*1e3:.1f} (data {I*1e3}) gm {g*1e3:.2f} ({gm*1e3}) ra {rr/1e3:.0f}k ({ra/1e3:.0f}k)")
# screen KG2 from Is points: Is=(Vg+Vs/MU)^EX/KG2
MU,EX=P[0],P[1]
k2=[ (Vg+Vs/MU)**EX/Is for (Va,Vs,Vg,_,_,_),Is in zip(pts,[4.5e-3,2.2e-3,3e-3]) if Vg+Vs/MU>0]
print("KG2 candidates",np.round(k2,0))
# sheet in-circuit point
print("sheet point 268/202/-9:", ipent(P,268,202,-9)*1e3,"mA (sheet 32)")
# Koren triode (6SQ7 data, for the 7C6 triode)
def itri(p,Va,Vg):
    MU,EX,KG1,KP,KVB=p
    E1=Va/KP*np.log1p(np.exp(KP*(1/MU+Vg/np.sqrt(KVB+Va**2))))
    return 2*E1**EX/KG1
tp=[(250,-2,0.9e-3,1.1e-3,91e3),(100,-1,0.4e-3,0.9e-3,110e3)]
def rt(p):
    r=[]
    for Va,Vg,I,gm,ra in tp:
        i=itri(p,Va,Vg); g=(itri(p,Va,Vg+.01)-itri(p,Va,Vg-.01))/.02; rr=2/(itri(p,Va+1,Vg)-itri(p,Va-1,Vg))
        r+=[(i-I)/I*2,(g-gm)/gm,np.log(rr/ra)]
    return r
t=least_squares(rt,[100,1.4,1000,600,300],bounds=([90,1.2,50,50,1],[110,1.6,20000,3000,20000]))
T=t.x; print("7C6 triode MU EX KG1 KP KVB",np.round(T,3))
for Va,Vg,I,gm,ra in tp:
    i=itri(T,Va,Vg); g=(itri(T,Va,Vg+.01)-itri(T,Va,Vg-.01))/.02; rr=2/(itri(T,Va+1,Vg)-itri(T,Va-1,Vg))
    print(f"  {Va}/{Vg}: Ia {i*1e3:.2f} ({I*1e3}) gm {g*1e3:.2f} ({gm*1e3}) ra {rr/1e3:.0f}k ({ra/1e3:.0f}k)")
