"""Symbolic and numerical checks for every formula quoted in the Circuit Fundamentals series.

Run:  python3 verify.py
Each check prints PASS or raises AssertionError. Needs sympy, numpy, scipy, networkx.
"""
import itertools
import numpy as np
import sympy as sp
import networkx as nx
from scipy.integrate import quad

def ok(name):
    print(f"PASS  {name}")

# ---------------------------------------------------------------------------
# Part 1: Wheatstone bridge
# Nodes: A (top, +V), C (bottom, 0 V), B (left middle), D (right middle)
# Arms: R1 A-B, R2 B-C, R3 A-D, Rx D-C, detector Rg B-D
# ---------------------------------------------------------------------------
R1, R2, R3, Rx, Rg, V = sp.symbols("R1 R2 R3 R_x R_g V", positive=True)
eB, eD = sp.symbols("e_B e_D")
kcl_B = (eB - V) / R1 + eB / R2 + (eB - eD) / Rg
kcl_D = (eD - V) / R3 + eD / Rx + (eD - eB) / Rg
sol = sp.solve([kcl_B, kcl_D], [eB, eD], dict=True)[0]
Ig = sp.simplify((sol[eB] - sol[eD]) / Rg)  # current from B to D through the detector
claimed = V * (R2 * R3 - R1 * Rx) / (R1 * R2 * (R3 + Rx) + R3 * Rx * (R1 + R2) + Rg * (R1 + R2) * (R3 + Rx))
assert sp.simplify(Ig - claimed) == 0
ok("bridge detector current, closed form")

# Thevenin equivalent seen by the detector
Vth = V * (R2 / (R1 + R2) - Rx / (R3 + Rx))
Rth = R1 * R2 / (R1 + R2) + R3 * Rx / (R3 + Rx)
assert sp.simplify(Vth / (Rth + Rg) - claimed) == 0
ok("bridge Thevenin equivalent")

# The eight denominator terms are the co-tree products of the network with the battery shorted
den = sp.expand(R1 * R2 * (R3 + Rx) + R3 * Rx * (R1 + R2) + Rg * (R1 + R2) * (R3 + Rx))
G = nx.MultiGraph()
# battery shorted: merge A and C into node "AC"
edges = {"R1": ("AC", "B"), "R2": ("B", "AC"), "R3": ("AC", "D"), "Rx": ("D", "AC"), "Rg": ("B", "D")}
sym = {"R1": R1, "R2": R2, "R3": R3, "Rx": Rx, "Rg": Rg}
nodes = {"AC", "B", "D"}
trees = []
for combo in itertools.combinations(edges, len(nodes) - 1):
    H = nx.MultiGraph(); H.add_nodes_from(nodes)
    for e in combo:
        H.add_edge(*edges[e])
    if nx.is_tree(nx.Graph(H)) and H.number_of_edges() == len(nodes) - 1 and nx.is_connected(H):
        trees.append(combo)
cotree_sum = sum(sp.Mul(*[sym[e] for e in edges if e not in t]) for t in trees)
assert len(trees) == 8 and sp.expand(cotree_sum - den) == 0
ok(f"bridge denominator = sum over {len(trees)} spanning-tree co-tree products")

# K4 (the full bridge graph with the battery branch) has 16 spanning trees
assert round(nx.number_of_spanning_trees(nx.complete_graph(4))) == 16
ok("K4 has 16 spanning trees")

# Open-circuit sensitivity at balance, ratio r = R3/Rx0
r, delta = sp.symbols("r delta", positive=True)
Rx0 = sp.Symbol("R0", positive=True)
VD = V * Rx / (R3 + Rx)
sens = sp.simplify((sp.diff(VD, Rx) * Rx).subs({Rx: Rx0, R3: r * Rx0}))
assert sp.simplify(sens - V * r / (1 + r) ** 2) == 0
ok("bridge sensitivity V r/(1+r)^2, maximum V/4 at r = 1")
# Quarter bridge with equal arms, Rx = R(1+delta): V_D - V_B = V delta / (2(2+delta))
R = sp.Symbol("R", positive=True)
vout = (V * R * (1 + delta) / (R + R * (1 + delta))) - V / 2
assert sp.simplify(vout - V * delta / (2 * (2 + delta))) == 0
ok("quarter bridge output V delta/(2(2+delta))")
# Half bridge: active gauges in R3 (R(1-d)) and Rx (R(1+d)) on the same side
vhalf = V * R * (1 + delta) / (R * (1 - delta) + R * (1 + delta)) - V / 2
assert sp.simplify(vhalf - V * delta / 2) == 0
ok("half bridge output V delta/2 (linear)")

# ---------------------------------------------------------------------------
# Part 1: Laplacian, effective resistance, matrix-tree theorem (weighted)
# ---------------------------------------------------------------------------
rng = np.random.default_rng(1)
Gr = nx.gnm_random_graph(7, 13, seed=3)
for u, v in Gr.edges:
    Gr[u][v]["g"] = rng.uniform(0.2, 2.0)
L = nx.laplacian_matrix(Gr, weight="g").toarray()
a, b = 0, 5
Lp = np.linalg.pinv(L)
x = np.zeros(7); x[a], x[b] = 1, -1
Reff_pinv = x @ Lp @ x
keep_a = [i for i in range(7) if i != a]
keep_ab = [i for i in range(7) if i not in (a, b)]
Reff_det = np.linalg.det(L[np.ix_(keep_ab, keep_ab)]) / np.linalg.det(L[np.ix_(keep_a, keep_a)])
# weighted tree sum by brute force
tree_sum = 0.0
for combo in itertools.combinations(Gr.edges, 6):
    H = nx.Graph(); H.add_nodes_from(Gr.nodes); H.add_edges_from(combo)
    if nx.is_tree(H):
        tree_sum += np.prod([Gr[u][v]["g"] for u, v in combo])
assert np.isclose(np.linalg.det(L[np.ix_(keep_a, keep_a)]), tree_sum)
assert np.isclose(Reff_pinv, Reff_det)
ok(f"weighted matrix-tree theorem and R_eff = det(L_ab)/det(L_a) = {Reff_det:.4f}")

# Tellegen: v^T i = 0 for any KVL-consistent v and KCL-consistent i on the same graph
Ainc = -nx.incidence_matrix(Gr, oriented=True).toarray()  # nodes x branches
e = rng.normal(size=7); vbr = Ainc.T @ e
null = np.linalg.svd(Ainc)[2][np.linalg.matrix_rank(Ainc):].T  # basis of KCL solutions
ibr = null @ rng.normal(size=null.shape[1])
assert abs(vbr @ ibr) < 1e-10
ok("Tellegen's theorem on a random graph")

# ---------------------------------------------------------------------------
# Part 1: parasitic self-resonance of a 100 nF capacitor with 1 nH ESL
# ---------------------------------------------------------------------------
f_srf = 1 / (2 * np.pi * np.sqrt(1e-9 * 100e-9))
assert abs(f_srf / 1e6 - 15.9) < 0.05
ok(f"100 nF + 1 nH self-resonates at {f_srf/1e6:.1f} MHz")

# ---------------------------------------------------------------------------
# Part 2: series <-> parallel conversion, admittance, resonance, power
# ---------------------------------------------------------------------------
Rs, Xs = sp.symbols("R_s X_s", real=True)
Y = 1 / (Rs + sp.I * Xs)
Gp, Bp = sp.simplify(sp.re(Y)), sp.simplify(sp.im(Y))
assert sp.simplify(Gp - Rs / (Rs**2 + Xs**2)) == 0 and sp.simplify(Bp + Xs / (Rs**2 + Xs**2)) == 0
Q = sp.Symbol("Q", positive=True)
Rp = sp.simplify((1 / Gp).subs(Xs, Q * Rs))
Xp = sp.simplify((-1 / Bp).subs(Xs, Q * Rs))
assert sp.simplify(Rp - Rs * (1 + Q**2)) == 0 and sp.simplify(Xp - Q * Rs * (1 + 1 / Q**2)) == 0
ok("G = R/(R^2+X^2), B = -X/(R^2+X^2); Rp = Rs(1+Q^2), Xp = Xs(1+1/Q^2)")

# crystal set and NMR tanks
w = 2 * np.pi * 1e6; XL = w * 230e-6
assert abs(XL - 1445) < 1 and abs(150 * XL / 1e3 - 216.8) < 0.5
w = 2 * np.pi * 20e6; XL = w * 0.8e-6
assert abs(XL - 100.5) < 0.1 and abs(80 * XL / 1e3 - 8.04) < 0.01
ok("crystal-set tank (1445 ohm, 217 k) and NMR tank (100.5 ohm, 8.0 k)")

# Series RLC numbers used in the post
Rn, Ln, Cn = 10.0, 100e-6, 1e-9
f0 = 1 / (2 * np.pi * np.sqrt(Ln * Cn)); Qn = np.sqrt(Ln / Cn) / Rn
print(f"      series RLC example: f0 = {f0/1e3:.1f} kHz, Q = {Qn:.2f}, BW = {f0/Qn/1e3:.2f} kHz")

# Universal resonance curve, and the half-power bandwidth is exactly R/L for the series circuit
wv = sp.Symbol("omega", positive=True)
Ls, Cs, Rs_ = sp.symbols("L C R", positive=True)
Zs = Rs_ + sp.I * (wv * Ls - 1 / (wv * Cs))
Xs_ = wv * Ls - 1 / (wv * Cs)  # half-power points where X = +R and X = -R
disc = sp.sqrt(Rs_**2 + 4 * Ls / Cs)
w_hi, w_lo = (Rs_ + disc) / (2 * Ls), (-Rs_ + disc) / (2 * Ls)
assert sp.simplify(Xs_.subs(wv, w_hi) - Rs_) == 0 and sp.simplify(Xs_.subs(wv, w_lo) + Rs_) == 0
assert sp.simplify(w_hi - w_lo - Rs_ / Ls) == 0
assert sp.simplify(w_hi * w_lo - 1 / (Ls * Cs)) == 0  # geometric symmetry about omega0
ok("series RLC half-power bandwidth = R/L = omega0/Q exactly")

# Complex power: S = P + j 2 omega (Wm - We) for a series RLC with peak current I
I0 = 1.0
for (Rv, Lv, Cv, wv_) in [(10, 1e-4, 1e-9, 2.9e6), (5, 2e-3, 3e-7, 4e4)]:
    Zv = Rv + 1j * (wv_ * Lv - 1 / (wv_ * Cv))
    S = 0.5 * (Zv * I0) * np.conj(I0)
    Wm = 0.25 * Lv * I0**2
    We = 0.25 * Cv * (I0 / (wv_ * Cv)) ** 2
    assert np.isclose(S.real, 0.5 * Rv * I0**2) and np.isclose(S.imag, 2 * wv_ * (Wm - We))
ok("complex power S = P + j 2 omega (Wm - We)")

# ---------------------------------------------------------------------------
# Part 2: AC bridges. General balance Z1 Zx = Z2 Z3 (Z1 A-B, Z2 B-C, Z3 A-D, Zx D-C)
# ---------------------------------------------------------------------------
j = sp.I
R1, R2, R3, C1, C3, w = sp.symbols("R1 R2 R3 C1 C3 omega", positive=True)
# Maxwell-Wien: Z1 = R1 || C1
Zx = R2 * R3 * (1 / R1 + j * w * C1)
assert sp.simplify(sp.re(Zx) - R2 * R3 / R1) == 0 and sp.simplify(sp.im(Zx) / w - R2 * R3 * C1) == 0
ok("Maxwell-Wien: Rx = R2 R3/R1, Lx = R2 R3 C1")
# Hay: Z1 = R1 + 1/(j w C1)
Zx = sp.simplify(R2 * R3 / (R1 + 1 / (j * w * C1)))
Rx_h = w**2 * R1 * C1**2 * R2 * R3 / (1 + w**2 * R1**2 * C1**2)
Lx_h = R2 * R3 * C1 / (1 + w**2 * R1**2 * C1**2)
assert sp.simplify(sp.re(sp.expand_complex(Zx)) - Rx_h) == 0
assert sp.simplify(sp.im(sp.expand_complex(Zx)) / w - Lx_h) == 0
ok("Hay: Rx, Lx frequency dependent")
# Schering: Z1 = R1 || C1, Z3 = 1/(j w C3), Z2 = R2, Zx = Rx + 1/(j w Cx)
Zx = sp.expand(R2 * (1 / (j * w * C3)) * (1 / R1 + j * w * C1))
Rx_s = sp.re(Zx); Cx_s = sp.simplify(-1 / (w * sp.im(Zx)))
assert sp.simplify(Rx_s - R2 * C1 / C3) == 0 and sp.simplify(Cx_s - C3 * R1 / R2) == 0
assert sp.simplify(w * Cx_s * Rx_s - w * R1 * C1) == 0
ok("Schering: Rx = R2 C1/C3, Cx = C3 R1/R2, tan(delta) = omega R1 C1")
# Wien: Z1 = Ra + 1/(j w Ca), Z2 = Rb || Cb, Z3 = Rc, Zx = Rd. Balance Z1 Rd = Z2 Rc
Ra, Rb, Rc, Rd, Ca, Cb = sp.symbols("R_a R_b R_c R_d C_a C_b", positive=True)
ratio = sp.simplify((Rb / (1 + j * w * Rb * Cb)) / (Ra + 1 / (j * w * Ca)))  # = Rd/Rc at balance
w0 = 1 / sp.sqrt(Ra * Rb * Ca * Cb)
assert sp.simplify(sp.im(sp.expand_complex(ratio.subs(w, w0)))) == 0
assert sp.simplify(1 / ratio.subs(w, w0) - (Ra / Rb + Cb / Ca)) == 0
ok("Wien: omega0^2 = 1/(Ra Rb Ca Cb), Rc/Rd = Ra/Rb + Cb/Ca (= 2 for equal parts)")

# ---------------------------------------------------------------------------
# Part 2: mutual inductance, reflected impedance, double-tuned critical coupling
# ---------------------------------------------------------------------------
L1, L2, M, ZL = sp.symbols("L1 L2 M Z_L")
I1, I2 = sp.symbols("I1 I2")
eqs = [sp.Eq(0, j * w * M * I1 + (j * w * L2 + ZL) * I2)]
I2s = sp.solve(j * w * M * I1 + (j * w * L2 + ZL) * I2, I2)[0]
Zin = sp.simplify((j * w * L1 * I1 + j * w * M * I2s) / I1)
assert sp.simplify(Zin - (j * w * L1 + w**2 * M**2 / (ZL + j * w * L2))) == 0
ok("reflected impedance Zin = j w L1 + w^2 M^2/(ZL + j w L2)")

# Two identical parallel tanks (L, C, Rp), coupled by M = kL, driven by a current source on tank 1.
def double_tuned(kQ, x):
    """normalised transfer |V2| vs normalised detuning x = 2 Q df/f0 (high-Q approx), exact network."""
    f0 = 1e6; Lv = 100e-6; Cv = 1 / ((2 * np.pi * f0) ** 2 * Lv); Qv = 100; Rp = Qv * 2 * np.pi * f0 * Lv
    k = kQ / Qv; Mv = k * Lv
    f = f0 * (1 + x / (2 * Qv)); wv = 2 * np.pi * f
    # nodal: each tank node voltage; inductors coupled. Use inductor currents as unknowns.
    # V1 = jwL iL1 + jwM iL2 ; V2 = jwM iL1 + jwL iL2
    # KCL node1: Is = V1/Rp + jwC V1 + iL1 ; node2: 0 = V2/Rp + jwC V2 + iL2
    A = np.array([[1 / Rp + 1j * wv * Cv, 0, 1, 0],
                  [0, 1 / Rp + 1j * wv * Cv, 0, 1],
                  [-1, 0, 1j * wv * Lv, 1j * wv * Mv],
                  [0, -1, 1j * wv * Mv, 1j * wv * Lv]])
    rhs = np.array([1, 0, 0, 0])
    return abs(np.linalg.solve(A, rhs)[1])
xs = np.linspace(-4, 4, 801)
peaks = {}
for kQ in (0.5, 1.0, 2.0):
    resp = np.array([double_tuned(kQ, x) for x in xs])
    peaks[kQ] = xs[np.argmax(resp)]
    if kQ == 1.0:
        # flat top: the second derivative at the centre is ~0 (maximally flat), and the centre is the maximum
        c = len(xs) // 2
        assert resp[c] >= resp.max() * 0.999
assert abs(peaks[0.5]) < 0.05 and abs(peaks[1.0]) < 0.25 and abs(abs(peaks[2.0]) - np.sqrt(3)) < 0.15
ok("double-tuned: single peak below kQ = 1, flat at kQ = 1, split to x = +-sqrt(k^2Q^2-1) above")
# the closed-form shape quoted in Part 2, |H| ~ kQ / sqrt((1 + k^2Q^2 - x^2)^2 + 4x^2), in the high-Q limit
def double_tuned_hiQ(kQ, x, Qv=2000):
    f0 = 1e6; Lv = 100e-6; Cv = 1 / ((2 * np.pi * f0) ** 2 * Lv); Rp = Qv * 2 * np.pi * f0 * Lv
    Mv = kQ / Qv * Lv; wv = 2 * np.pi * f0 * (1 + x / (2 * Qv))
    A = np.array([[1 / Rp + 1j * wv * Cv, 0, 1, 0], [0, 1 / Rp + 1j * wv * Cv, 0, 1],
                  [-1, 0, 1j * wv * Lv, 1j * wv * Mv], [0, -1, 1j * wv * Mv, 1j * wv * Lv]])
    return abs(np.linalg.solve(A, np.array([1, 0, 0, 0]))[1])
for kQ in (0.5, 1.0, 2.0):
    xs = np.linspace(-4, 4, 17)
    num = np.array([double_tuned_hiQ(kQ, x) for x in xs]); form = kQ / np.sqrt((1 + kQ**2 - xs**2) ** 2 + 4 * xs**2)
    assert np.allclose(num / num[8], form / form[8], atol=2e-3)
ok("double-tuned closed form kQ/sqrt((1+k^2Q^2-x^2)^2+4x^2)")

# ---------------------------------------------------------------------------
# Part 3: first and second order time/frequency relations
# ---------------------------------------------------------------------------
assert abs(np.log(9) / (2 * np.pi) - 0.3497) < 1e-4
ok("single-pole rise time x bandwidth = ln 9 / 2 pi = 0.350")

# energy dissipated charging C through R from a step is CV^2/2, independent of R
Rv, Cv, Vv = 470.0, 1e-6, 5.0
Ediss = quad(lambda t: (Vv / Rv * np.exp(-t / (Rv * Cv))) ** 2 * Rv, 0, 50 * Rv * Cv)[0]
assert np.isclose(Ediss, 0.5 * Cv * Vv**2, rtol=1e-6)
ok("energy lost in R when charging C from a step = C V^2 / 2")

z = sp.Symbol("zeta", positive=True)
# peaking of 2nd-order low-pass
u = sp.Symbol("u", positive=True)  # u = (omega/omega0)^2
mag2 = 1 / ((1 - u) ** 2 + 4 * z**2 * u)
ur = sp.solve(sp.diff(1 / mag2, u), u)[0]
assert sp.simplify(ur - (1 - 2 * z**2)) == 0
peak = sp.sqrt(mag2.subs(u, ur))
for zz in (0.1, 0.3, 0.6):
    assert abs(float(peak.subs(z, zz)) - 1 / (2 * zz * np.sqrt(1 - zz**2))) < 1e-12
ok("2nd-order peaking 1/(2 zeta sqrt(1-zeta^2)) at omega0 sqrt(1-2 zeta^2)")
# overshoot
for zz in (0.1, 0.3, 0.7):
    wn = 1.0; wd = wn * np.sqrt(1 - zz**2)
    t = np.linspace(0, 40, 400001)
    y = 1 - np.exp(-zz * wn * t) * (np.cos(wd * t) + zz / np.sqrt(1 - zz**2) * np.sin(wd * t))
    assert np.isclose(y.max() - 1, np.exp(-np.pi * zz / np.sqrt(1 - zz**2)), atol=1e-6)
ok("overshoot exp(-pi zeta / sqrt(1-zeta^2))")
# series RLC: zeta = (R/2) sqrt(C/L) = 1/(2Q), decay rate alpha = R/2L = omega0/2Q; tau_A * BW_Hz = 1/pi
Lv, Cv = 10e-3, 100e-9
w0 = 1 / np.sqrt(Lv * Cv)
for Rv in (126.49, 632.46, 1264.9):
    zz = Rv / 2 * np.sqrt(Cv / Lv); Qv = np.sqrt(Lv / Cv) / Rv
    assert np.isclose(zz, 1 / (2 * Qv))
    tauA = 2 * Lv / Rv; bw = (Rv / Lv) / (2 * np.pi)
    assert np.isclose(tauA * bw, 1 / np.pi)
print(f"      step example: f0 = {w0/2/np.pi:.1f} Hz, zeta = 0.2, 1, 2 for R = 126.5, 632.5, 1265 ohm")
ok("zeta = 1/2Q, tau_A = 2Q/omega0, tau_A x bandwidth(Hz) = 1/pi")

# Foster: dX/domega = 4 (Wm + We) / |I|^2 for a lossless one-port (check on a ladder numerically)
def ladder_Z(wv):
    # series L1, then shunt (C2 parallel (L3 series C4))
    L1v, C2v, L3v, C4v = 1e-3, 2e-6, 3e-3, 0.5e-6
    Zb = 1j * wv * L3v + 1 / (1j * wv * C4v)
    Zsh = 1 / (1j * wv * C2v + 1 / Zb)
    return 1j * wv * L1v + Zsh, (L1v, C2v, L3v, C4v)
for wv in (5e3, 2.1e4, 4e4):
    Zv, (L1v, C2v, L3v, C4v) = ladder_Z(wv)
    dX = (ladder_Z(wv * (1 + 1e-6))[0].imag - ladder_Z(wv * (1 - 1e-6))[0].imag) / (2e-6 * wv)
    I = 1.0
    Vsh = Zv - 1j * wv * L1v  # voltage across shunt (I = 1)
    Zb = 1j * wv * L3v + 1 / (1j * wv * C4v)
    Ib = Vsh / Zb
    Wm = 0.25 * (L1v * abs(I) ** 2 + L3v * abs(Ib) ** 2)
    We = 0.25 * (C2v * abs(Vsh) ** 2 + C4v * abs(Ib / (1j * wv * C4v)) ** 2)
    assert dX > 0 and np.isclose(dX, 4 * (Wm + We) / abs(I) ** 2, rtol=1e-5)
ok("Foster: dX/domega = 4(Wm+We)/|I|^2 > 0")

# Kramers-Kronig for H(jw) = 1/(1 - u + 2j zeta sqrt(u)); Hr = Hilb[Hi], Hi = -Hilb[Hr]
zz = 0.3
H = lambda wv: 1 / (1 - wv**2 + 2j * zz * wv)
def hilbert_pv(f, w0_, lim=400.0):
    # (1/pi) PV int f(w')/(w0 - w') dw'
    g = lambda wp: (f(wp) - f(w0_)) / (w0_ - wp)
    val = quad(g, -lim, lim, points=[w0_], limit=800)[0]
    val += f(w0_) * np.log(abs((w0_ + lim) / (w0_ - lim)))  # PV of 1/(w0-w') over [-lim, lim]
    return val / np.pi
for wv in (0.3, 0.9, 1.0, 1.7):
    Hr_from_Hi = hilbert_pv(lambda x: H(x).imag, wv)
    Hi_from_Hr = -hilbert_pv(lambda x: H(x).real, wv)
    assert abs(Hr_from_Hi - H(wv).real) < 2e-3 and abs(Hi_from_Hr - H(wv).imag) < 2e-3
ok("Kramers-Kronig with e^{j w t}: H_r = Hilbert[H_i], H_i = -Hilbert[H_r]")

# NMR tank time constant: tau_A = 2Q/omega0 at 20 MHz, Q = 80
print(f"      NMR tank: tau_A = {2*80/(2*np.pi*20e6)*1e6:.2f} us, bandwidth = {20e6/80/1e3:.0f} kHz")
print("all checks passed")
