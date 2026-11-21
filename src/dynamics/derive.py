"""Symbolic derivations with SymPy: the double pendulum by Lagrange, its Hamiltonian, and a Newtonian count."""
import sympy as sp, json
t = sp.symbols('t'); m1, m2, l1, l2, g = sp.symbols('m1 m2 l1 l2 g', positive=True)
th1, th2 = sp.Function('theta1')(t), sp.Function('theta2')(t)
x1, y1 = l1 * sp.sin(th1), -l1 * sp.cos(th1); x2, y2 = x1 + l2 * sp.sin(th2), y1 - l2 * sp.cos(th2)
T = sp.Rational(1, 2) * m1 * (x1.diff(t) ** 2 + y1.diff(t) ** 2) + sp.Rational(1, 2) * m2 * (x2.diff(t) ** 2 + y2.diff(t) ** 2)
V = m1 * g * y1 + m2 * g * y2; L = sp.simplify(T - V)
eqs = [sp.simplify(sp.diff(L.diff(q.diff(t)), t) - L.diff(q)) for q in (th1, th2)]
print('L =', sp.simplify(sp.trigsimp(L)))
for e in eqs: print('EL:', e, '\n')
# Hamiltonian
w1, w2, p1, p2 = sp.symbols('omega1 omega2 p1 p2'); a1, a2 = sp.symbols('theta1 theta2')
Ls = L.subs({th1.diff(t): w1, th2.diff(t): w2}).subs({th1: a1, th2: a2})
P = [sp.diff(Ls, w) for w in (w1, w2)]; sol = sp.solve([P[0] - p1, P[1] - p2], [w1, w2], dict=True)[0]
H = sp.simplify((p1 * w1 + p2 * w2 - Ls).subs(sol)); print('H =', H)
json.dump(dict(L=sp.latex(sp.trigsimp(Ls)), H=sp.latex(H), EL=[sp.latex(e) for e in eqs]), open('derive.json', 'w'), indent=1)
