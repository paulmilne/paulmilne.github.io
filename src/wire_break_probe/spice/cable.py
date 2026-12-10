import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '../../../electronics/wire-break-probe-1'))
# Analytic capacitive model of a broken conductor with a neighbouring core.
import numpy as np
def dead_fraction(L, xb, Cg, cm, ce, mode):
    a, b = xb, L-xb
    if mode=='grounded':   # neighbour tied to 0 V
        return Cg/(Cg + cm*b + ce*b)
    if mode=='none':       # single conductor, no neighbour
        return Cg/(Cg + ce*b)
    # floating neighbour: solve 2x2 for VD, VN with V0=1
    A = np.array([[Cg+cm*b+ce*b, -cm*b],[-cm*b, cm*a+cm*b+ce*L]])
    rhs = np.array([Cg, cm*a])
    VD, VN = np.linalg.solve(A, rhs)
    return VD
for mode in ['grounded','none','floating']:
    for xb in [1,2.5,4,4.9]:
        f = dead_fraction(5, xb, 0.1e-12, 60e-12, 10e-12, mode)
        print(mode, xb, f"{f:.3e}", f"{20*np.log10(f):.1f} dB")
