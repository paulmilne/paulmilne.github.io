import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '../../../electronics/wire-break-probe-1'))
# Generate an ngspice ladder netlist: driven core (with a break) + neighbour core, N segments over L metres.
import sys
def ladder(L=5.0, xb=2.5, N=100, Cg=0.1e-12, Rb=None, cm=70e-12, ce=10e-12, rcore=0.026, mode='grounded', f=455e3, title='cable'):
    dx = L/N; ib = int(round(xb/dx))
    out = [f"* {title}: L={L} m, break at {xb} m, {N} segments, neighbour {mode}",
           "VIN a0 0 DC 0 AC 1", "RSRC a0 c0 470", ]
    for i in range(N):
        n0, n1 = f"c{i}", f"c{i+1}"
        if i == ib:
            if Rb is None: out.append(f"CG {n0} {n1} {Cg}")
            else: out.append(f"RB {n0} {n1} {Rb}")
            out.append(f"CGX {n0} {n1} {Cg}") if Rb is not None else None
        else:
            out.append(f"R{i} {n0} {n1} {rcore*dx}")
        out.append(f"CE{i} {n1} 0 {ce*dx}")
        out.append(f"RL{i} {n1} 0 100G")
        if mode != 'none':
            out.append(f"CM{i} {n1} m{i+1} {cm*dx}")
            if mode == 'grounded': out.append(f"RM{i} m{i+1} 0 1m")
            else:
                out.append(f"CME{i} m{i+1} 0 {ce*dx}")
                out.append(f"RML{i} m{i+1} 0 1G")
                if i < N-1: out.append(f"RMS{i} m{i+1} m{i+2} {rcore*dx}")
    out = [l for l in out if l]
    return "\n".join(out), ib
if __name__ == '__main__':
    pass
