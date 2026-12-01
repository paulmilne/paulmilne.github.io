"""Generate the ngspice decks for the Cossor 501AC audio chain and power supply.

Valve models are Koren equations fitted to published data for the equivalent types:
  7C5 = 6V6GT (beam tetrode), 7C6 triode = 6SQ7 triode, 7Y4 = 6X5 (Child-law diode).
Component values are from BRTR Service Data Sheet R95 (Loctal version).
Assumed values (not on the sheet) are marked ASSUMED.
"""
import sys

MODELS = r"""
* ---- 7C5 beam tetrode, Koren pentode fitted to 6V6GT data ----
.subckt V7C5 a g2 g1 k
Be e 0 V={V(g2,k)/30.49*ln(1+exp(30.49*(1/10.97+V(g1,k)/max(V(g2,k),1))))}
Re e 0 1G
Bp a k I={2*pwr(max(V(e),0),1.44)/2306*atan(V(a,k)/39.32)}
Bs g2 k I={pwr(max(V(g1,k)+V(g2,k)/10.97,0),1.44)/6500}
Dg g1 k DGRID
Cgk g1 k 5p
Cgp g1 a 0.7p
.ends
* ---- 7C6 high-mu triode, Koren triode fitted to 6SQ7 data ----
.subckt V7C6T a g k
Be e 0 V={V(a,k)/563*ln(1+exp(563*(1/110+V(g,k)/sqrt(14825+V(a,k)*V(a,k)))))}
Re e 0 1G
Bp a k I={2*pwr(max(V(e),0),1.2)/1217}
* contact-potential grid current: what biases V3 through its 4.7M grid leak
Bc g k I={1e-6*exp(min(max((V(g,k)+0.6)/0.1,-60),6))}
Dg g k DGRID
Cgk g k 3.2p
Cgp g a 1.6p
.ends
* ---- 7Y4 full-wave rectifier, one anode: Child-law diode fitted to 6X5 (22 V at 70 mA) ----
.subckt V7Y4A a k
Bd a k I={6.8e-4*pwr(max(V(a,k),0),1.5)}
.ends
.model DGRID D(IS=1e-12 N=1.5 RS=1k)
"""

def deck(name, *, supply="mains", humbuck=True, c31="16u", c25_leak=None,
         feedback=True, signal=None, analysis="tran", meter=None, c30="25u"):
    L = [f"* Cossor 501AC: {name}", MODELS]
    # ---------------- power supply ----------------
    if supply == "mains":
        L += [
            "* T2 HT winding 250-0-250 V: each half 265 ohm (sheet) plus primary referred (ASSUMED 45 ohm)",
            "VS1 s1 0 SIN(0 392 50)",
            "VS2 s2 0 SIN(0 392 50 0 0 180)",
            "RW1 s1 p1 310", "RW2 s2 p2 310",
            "XV5A p1 raw V7Y4A", "XV5B p2 raw V7Y4A",
        ]
    else:
        L += ["VRAW raw 0 DC 280"]
    L += [f"C31 raw 0 {c31} IC=0"]
    # ---------------- output transformer T1 ----------------
    # winding: top --L14-- tap --Lp-- anode.  Primary 280 ohm, L14 13 ohm, secondary very low (sheet).
    # ASSUMED: 8 H total primary, turns ratio 41:1 to the 3 ohm speaker, coupling 0.995.
    if humbuck:
        L += ["* raw HT enters at the tap (hum bucking)",
              "RTAP raw tap 1e-3",
              "LP tap an1 7.30", "RLP an1 an 280",
              "L14 top tap2 16.2m", "RL14 tap2 tap 13",
              "R17 top rail 2.7k"]
    else:
        L += ["* conventional: whole primary in the anode circuit, R17 straight from the reservoir",
              "RTAP raw top 1e-3",
              "L14 top tap2 16.2m", "RL14 tap2 tap 13",
              "LP tap an1 7.30", "RLP an1 an 280",
              "R17 raw rail 2.7k"]
    # secondary phased so that sec1 swings with V4 anode: R15 then gives negative feedback
    L += ["LS sec0 sec1 4.34m", "RLS sec0 0 0.3",
          "K1 LP LS 0.995", "K2 LP L14 0.995", "K3 L14 LS 0.995",
          "C29 tap an 0.005u",
          "RSPK sec1 0 3"]
    # ---------------- HT rail and the rest of the set ----------------
    L += ["C26 rail 0 32u IC=0",
          "* V1, V2, oscillator and screen divider lumped (ASSUMED 9.1k, about 23 mA)",
          "RREST rail 0 9.1k"]
    # ---------------- V4 output stage ----------------
    L += ["XV4 an rail g4 k4 V7C5",
          "R18 k4 0 270", f"C30 k4 0 {c30}",
          "R16 g4 w 47k", "C28 w 0 100p",
          "* tone control R14 at minimum cut: wiper at the C25 end",
          "RTONE cg w 1", "R14 w t14 500k", "C27 t14 0 0.002u",
          "R13 cg 0 470k",
          "C25 a3 cg 0.1u"]
    if c25_leak:
        L += [f"RLEAK a3 cg {c25_leak}"]
    # ---------------- V3 triode ----------------
    L += ["XV3 a3 g3 k3 V7C6T",
          "R11 rail a3 680k",
          "R12 k3 0 100",
          f"R15 sec1 k3 {'470' if feedback else '1G'}",
          "R10 g3 0 4.7Meg",
          "C24 in g3 0.005u",
          "* source: volume control wiper, about 125k"]
    if meter:
        L += [f"RMETER a3 0 {meter}"]
    if signal is None:
        L += ["VIN src 0 DC 0 AC 1"]
    else:
        L += [f"VIN src 0 DC 0 SIN(0 {signal} 1k) AC 1"]
    L += ["RSRC src in 125k"]
    if analysis == "tran":
        L += [".options method=gear reltol=1e-4",
              ".tran 20u 1.0 0.6 20u uic" if signal is not None else ".tran 50u 1.2 0.8 50u uic"]
    elif analysis == "ac":
        L += [".ac dec 40 10 100k"]
    elif analysis == "op":
        L += [".op"]
    L += [".end"]
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "decks"
    import os
    os.makedirs(out, exist_ok=True)
    D = {
        "op":            deck("operating point", supply="dc", analysis="op"),
        "op_meter":      deck("V3 anode read with a 1 kohm/V meter on its 250 V range", supply="dc", analysis="op", meter="250k"),
        "op_c25leak":    deck("C25 leaking 2 Mohm", supply="dc", analysis="op", c25_leak="2Meg"),
        "hum_buck":      deck("hum, tapped primary", supply="mains"),
        "hum_plain":     deck("hum, conventional primary", supply="mains", humbuck=False),
        "hum_c31_4u":    deck("hum, reservoir C31 down to 4 uF", supply="mains", c31="4u"),
        "ac_fb":         deck("frequency response with feedback", supply="dc", analysis="ac"),
        "ac_nofb":       deck("frequency response without feedback", supply="dc", analysis="ac", feedback=False),
        "ac_c30_open":   deck("frequency response, C30 open", supply="dc", analysis="ac", c30="1p"),
    }
    for amp in [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.1, 1.2, 1.3, 1.4]:
        D[f"sig_{int(amp*1000):04d}"] = deck(f"1 kHz, {amp} V peak at the volume wiper", supply="dc", signal=amp)
    for k, v in D.items():
        open(f"{out}/{k}.cir", "w").write(v)
    print(" ".join(D))
