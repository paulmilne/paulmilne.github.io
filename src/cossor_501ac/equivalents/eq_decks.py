"""ngspice decks comparing idealised equivalent circuits with full Koren valve models,
for each valve stage of the Cossor 501AC.  Values from BRTR sheet R95 unless marked ASSUMED."""
import os, sys


def lnexp(x):
    # ln(1+exp(x)) without overflow
    return f"(ln(1+exp(min({x},50)))+max(({x})-50,0))"

MODELS = f"""
.subckt V7C5 a g2 g1 k
Be e 0 V={{V(g2,k)/30.49*{lnexp('30.49*(1/10.97+V(g1,k)/max(V(g2,k),1))')}}}
Re e 0 1G
Bp a k I={{2*pwr(max(V(e),0),1.44)/2306*atan(V(a,k)/39.32)}}
Bs g2 k I={{pwr(max(V(g1,k)+V(g2,k)/10.97,0),1.44)/6500}}
Dg g1 k DGRID
.ends
.subckt V7C6T a g k
Be e 0 V={{V(a,k)/563*{lnexp('563*(1/110+V(g,k)/sqrt(14825+V(a,k)*V(a,k)))')}}}
Re e 0 1G
Bp a k I={{2*pwr(max(V(e),0),1.2)/1217}}
Bc g k I={{1e-6*exp(min(max((V(g,k)+0.6)/0.1,-60),6))}}
Dg g k DGRID
.ends
* 7B7: single-point Koren fit to Sylvania data (250/100/-3 V: 8.5 mA, 1.7 mA/V, 700k); MU, EX ASSUMED
.subckt V7B7 a g2 g1 k
Be e 0 V={{V(g2,k)/22.858*{lnexp('22.858*(1/18+V(g1,k)/max(V(g2,k),1))')}}}
Re e 0 1G
Bp a k I={{2*pwr(max(V(e),0),1.4)/2907.5*atan(V(a,k)/15.9)}}
Dg g1 k DGRID
.ends
* 7S7 triode section: single-point Koren fit to 7J7 triode data (150 V: 7.5 mA, 1.35 mA/V, 10.4k, mu 14)
.subckt V7S7T a g k
Be e 0 V={{V(a,k)/1019.1*{lnexp('1019.1*(1/14+V(g,k)/sqrt(1.407+V(a,k)*V(a,k)))')}}}
Re e 0 1G
Bp a k I={{2*pwr(max(V(e),0),1.4)/4720.9}}
Dg g k DGRID
.ends
.subckt V7Y4A a k
Bd a k I={{6.8e-4*pwr(max(V(a,k),0),1.5)}}
.ends
.model DGRID D(IS=1e-12 N=1.5 RS=1k)
.model DIDEAL D(IS=1e-12 N=0.2 RS=0.01)
"""

D = {}

# ---------------- rectifier: ideal diode, ideal diode + 200 ohm, Child-law 7Y4 ----------------
for name, rect in [("ideal", "D1 p1 raw DIDEAL\nD2 p2 raw DIDEAL"),
                   ("ideal_r", "D1 p1 q1 DIDEAL\nR1 q1 raw 200\nD2 p2 q2 DIDEAL\nR2 q2 raw 200"),
                   ("child", "X1 p1 raw V7Y4A\nX2 p2 raw V7Y4A")]:
    D[f"rect_{name}"] = f"""rectifier {name}
{MODELS}
VS1 s1 0 SIN(0 392 50)
VS2 s2 0 SIN(0 392 50 0 0 180)
RW1 s1 p1 310
RW2 s2 p2 310
{rect}
C31 raw 0 16u
RLOAD raw 0 4.83k
.tran 50u 1.0 0.8 50u
.end
"""

# ---------------- detector: ideal diode, 470 kc/s carrier 5 V peak, 30 % modulated at 1 kHz ----------------
D["detector"] = f"""diode detector
{MODELS}
* source between L13 bottom (fn) and L13 top (an); strapped diodes from an to chassis
BIF an fn V={{5*(1+0.3*sin(2*pi*1000*time))*sin(2*pi*470e3*time)}}
DDET an 0 DIDEAL
C21 fn 0 100p
R8 fn dn 47k
C22 dn 0 100p
R9 dn 0 500k
R6 dn agc 2.2Meg
C17 agc 0 0.1u
.tran 50n 3m 0 50n
.end
"""

# ---------------- triode audio stage: Koren 7C6 vs Thevenin mu*vgk + ra ----------------
D["triode_full"] = f"""V3 full
{MODELS}
VR rail 0 208
XV3 a g k V7C6T
R11 rail a 680k
R12 k 0 100
R10 g 0 4.7Meg
VIN in 0 DC 0 AC 1
C24 in g 0.005u
C25 a o 0.1u
R13 o 0 470k
.ac dec 40 10 100k
.end
"""
D["triode_ideal"] = """V3 Thevenin model: mu = 80, ra = 157k at the contact-bias operating point
VIN in 0 DC 0 AC 1
C24 in g 0.005u
R10 g 0 4.7Meg
E1 x k g k -80
RA x a 157k
R12 k 0 100
R11 a 0 680k
C25 a o 0.1u
R13 o 0 470k
.ac dec 40 10 100k
.end
"""

# ---------------- IF amplifier: Koren 7B7 vs Norton gm*vg || ra into the tuned primary ----------------
TANK = "L12 a hta 1.146m\nC20 a hta 100p\nRD a hta 339k"   # ASSUMED Q = 100 at 470 kc/s
D["if_full"] = f"""V2 full
{MODELS}
VHT ht 0 250
VSC sc 0 100
VG gb 0 -3
VIN g gb DC 0 AC 1
XV2 a sc g 0 V7B7
{TANK.replace('hta','ht')}
.ac lin 281 400k 540k
.end
"""
D["if_ideal"] = f"""V2 Norton model: gm = 1.7 mA/V, ra = 700k
VIN g 0 DC 0 AC 1
G1 a 0 g 0 1.7m
RA a 0 700k
{TANK.replace('hta','0')}
.ac lin 281 400k 540k
.end
"""

# ---------------- output stage: Koren 7C5 vs Norton, with C30 in and out ----------------
for c30, tag in [("25u", "byp"), ("1p", "open")]:
    D[f"out_full_{tag}"] = f"""V4 full
{MODELS}
VHT ht 0 270.7
VSC sc 0 208.5
LBIG ht a 1000
CBIG a o 1000u
RLOAD o 0 5k
VIN g 0 DC 0 AC 1
XV4 a sc g k V7C5
R18 k 0 270
C30 k 0 {c30}
.ac dec 20 100 10k
.end
"""
    D[f"out_ideal_{tag}"] = f"""V4 Norton model: gm = 3.79 mA/V, ra = 75.5k
VIN g 0 DC 0 AC 1
G1 a k g k 3.79m
RA a k 75.5k
RLOAD a 0 5k
R18 k 0 270
C30 k 0 {c30}
.ac dec 20 100 10k
.end
"""

# ---------------- oscillator: tuned grid, anode feedback winding ----------------
# ASSUMED tank: L9 100 uH with Q 80, 250 pF of gang + trimmer (about 1 Mc/s); feedback winding 11 uH, k 0.45
OSC_PASSIVE = """LT t 0 100u
RT t 0 50k
CT t 0 250p
C9 t g 100p
R3 g 0 100k
C10 a f 100p
LF f 0 11u
K1 LT LF -0.45"""
D["osc_linear"] = f"""oscillator, linear Norton model only (no grid conduction)
G1 a 0 g 0 1.35m
RA a 0 10.4k
R4 a 0 33k
{OSC_PASSIVE}
.ic v(t)=0.01
.tran 10n 150u 0 10n uic
.end
"""
D["osc_diode"] = f"""oscillator, piecewise-linear valve (gm 1.35 mA/V, cut off below -Va/mu = -10.7 V) plus ideal grid diode
{MODELS}
BV a 0 I={{1.35m*max(V(g)+10.7,0)}}
RA a 0 10.4k
R4 a 0 33k
DG g 0 DIDEAL
{OSC_PASSIVE}
.ic v(t)=0.01
.tran 10n 150u 0 10n uic
.end
"""
D["osc_full"] = f"""oscillator, Koren 7S7 triode
{MODELS}
VR rail 0 208
R4 rail a 33k
XT a g 0 V7S7T
{OSC_PASSIVE}
.ic v(t)=0.01
.tran 10n 150u 0 10n uic
.end
"""

# ---------------- mixer: product model of the heptode ----------------
# i = (I0/VX) * vs * h(vo), h = 1/(1+exp(-vo/2)); calibrated so the conversion conductance is 0.31 mA/V (7J7)
D["mixer"] = f"""heptode as a multiplier
VS s 0 SIN(0 1m 1000k)
VO o 0 SIN(0 8 1470k)
BMIX ht a I={{GSC*V(s)/(1+exp(-V(o)/2))}}
.param GSC=1.109m
VHT ht 0 0
L12 a 0 1.146m
C20 a 0 100p
RD a 0 339k
RA a 0 1.5Meg
.tran 20n 400u 0 20n
.end
"""

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "decks"
    os.makedirs(out, exist_ok=True)
    for k, v in D.items():
        open(f"{out}/{k}.cir", "w").write(v)
    print(" ".join(D))
