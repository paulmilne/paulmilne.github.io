"""Billiard balls in a wormhole time machine, after Echeverria, Klinkhammer and Thorne (1991).

A two-dimensional model. Balls are discs of diameter 1 and equal mass that collide elastically.
The wormhole has two mouths, circles of radius D centred at R (the way in) and L (the way out).
A ball whose centre crosses R's circle at the point R + D n emerges from L at the point L + D S n,
a time TAU earlier. S is a reflection, which is what makes the wormhole a smooth, orientable
space: the velocity's radial part is reversed (in at one mouth, out at the other) and its
tangential part is carried through unchanged,

    v  ->  S (v - 2 (v.n) n).

(With S the identity the space would be non-orientable: a trip through the wormhole would turn
left-handed things into right-handed ones. That version has no glancing solutions in this setup.)

The initial condition is the "dangerous" one. Left alone, the ball heads straight into R,
emerges from L earlier and hits its younger self dead centre, knocking it away from R, so it
never enters the wormhole and the collision never happens. We look for every self-consistent
history instead.

Unknowns: the contact direction psi and time tc of the collision, and the older ball's velocity
U as it arrives. The younger ball's new velocity follows from the collision; flying it into R and
out of L gives the older ball's emergence; consistency means the older ball, flown from there,
arrives at the contact point at time tc with velocity U. Four equations, four unknowns.
"""
import numpy as np
from scipy.optimize import fsolve


def first_hit(p, v, c, rad, t0=0.0):
    """Earliest t >= t0 at which the point p + v (t - t0) is at distance rad from c."""
    d = p - c
    a, b, cc = v @ v, 2 * d @ v, d @ d - rad**2
    disc = b * b - 4 * a * cc
    if a == 0 or disc < 0:
        return None
    s = (-b - np.sqrt(disc)) / (2 * a)
    return None if s < 0 else t0 + s


def reflection(alpha):
    return np.array([[np.cos(2 * alpha), np.sin(2 * alpha)],
                     [np.sin(2 * alpha), -np.cos(2 * alpha)]])


class Wormhole:
    """Mouths placed so that the undisturbed ball would hit its younger self dead centre at C, tC."""

    def __init__(self, D=1.5, Rx=12.0, off=0.6, alpha=0.0, s0=5.0, C=(4.0, 0.0), tC=10.0):
        self.D, self.S = D, reflection(alpha)
        self.P0, self.V0 = np.array([-6.0, 0.0]), np.array([1.0, 0.0])
        self.R = np.array([Rx, -off * D])
        tin = first_hit(self.P0, self.V0, self.R, D)
        n0 = (self.P0 + self.V0 * tin - self.R) / D
        U = self.vmap(self.V0, n0)
        E = np.array(C) - U * s0
        self.L = E - D * self.S @ n0
        self.TAU = tin - (tC - s0)
        self.t_undisturbed = tin

    def vmap(self, v, n):
        return self.S @ (v - 2 * (v @ n) * n)

    def through(self, pin, v, tin):
        """Ball entering R at pin with velocity v at time tin: where, how and when it leaves L."""
        n = (pin - self.R) / self.D
        return self.L + self.D * self.S @ n, self.vmap(v, n), tin - self.TAU

    # -- the dangerous history ------------------------------------------------------------
    def dangerous(self):
        tin = self.t_undisturbed
        E, U, te = self.through(self.P0 + self.V0 * tin, self.V0, tin)
        s = first_hit(E - (self.P0 + self.V0 * te), U - self.V0, np.zeros(2), 1.0)
        tc = te + s
        pcy, pco = self.P0 + self.V0 * tc, E + U * (tc - te)
        nh = (pco - pcy) / np.linalg.norm(pco - pcy)
        j = (self.V0 - U) @ nh
        return dict(E=E, U=U, te=te, tc=tc, pcy=pcy, pco=pco,
                    V1=self.V0 - j * nh, U1=U + j * nh, tin=tin)

    # -- self-consistent histories --------------------------------------------------------
    def history(self, x):
        psi, tc, ux, uy = x
        U = np.array([ux, uy])
        nh = np.array([np.cos(psi), np.sin(psi)])
        pcy = self.P0 + self.V0 * tc
        pco = pcy + nh
        j = (self.V0 - U) @ nh
        V1 = self.V0 - j * nh
        tin = first_hit(pcy, V1, self.R, self.D, tc)
        if tin is None:
            return None
        pin = pcy + V1 * (tin - tc)
        E, U2, te = self.through(pin, V1, tin)
        return dict(psi=psi, tc=tc, U=U, j=j, V1=V1, U1=U + j * nh, pcy=pcy, pco=pco,
                    tin=tin, pin=pin, E=E, U2=U2, te=te)

    def residual(self, x):
        h = self.history(x)
        if h is None:
            return np.full(4, 5.0)
        return np.concatenate([h['E'] + h['U2'] * (h['tc'] - h['te']) - h['pco'], h['U2'] - h['U']])

    def problems(self, h):
        """Reasons a root of the equations is not an acceptable single-loop history."""
        out = []
        if h['j'] <= 0:
            out.append('balls separating at contact')
        if not (0 < h['te'] <= h['tc'] < self.t_undisturbed):
            out.append('wrong time order')
        s = first_hit(h['E'] - (self.P0 + self.V0 * h['te']), h['U'] - self.V0, np.zeros(2), 1.0)
        if s is None or abs(h['te'] + s - h['tc']) > 1e-6:
            out.append('balls touch earlier')
        for name, c in (('R', self.R), ('L', self.L)):
            if first_hit(h['pco'], h['U1'], c, self.D, h['tc']) is not None:
                out.append(f'older ball enters {name} again')
        t = first_hit(h['pcy'], h['V1'], self.L, self.D, h['tc'])
        if t is not None and t < h['tin']:
            out.append('younger ball hits L first')
        return out

    def solve(self, n=5000, seed=2):
        rng = np.random.default_rng(seed)
        roots = []
        for _ in range(n):
            x0 = [rng.uniform(-np.pi, np.pi), rng.uniform(2, 15), rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5)]
            x, _, ier, _ = fsolve(self.residual, x0, full_output=True)
            if np.linalg.norm(self.residual(x)) < 1e-10:
                x[0] = (x[0] + np.pi) % (2 * np.pi) - np.pi
                if not any(np.allclose(x, r, atol=1e-7) for r in roots):
                    roots.append(x)
        roots.sort(key=lambda r: r[0])
        return [(self.history(r), self.problems(self.history(r))) for r in roots]


if __name__ == '__main__':
    w = Wormhole()
    print('R', w.R, 'L', w.L, 'tau', round(w.TAU, 3))
    d = w.dangerous()
    print('dangerous: collision at t=%.3f, younger sent off at %.1f deg, enters R: %s' % (
        d['tc'], np.degrees(np.arctan2(*d['V1'][::-1])), first_hit(d['pcy'], d['V1'], w.R, w.D, d['tc']) is not None))
    for h, p in w.solve():
        print('psi=%+.4f tc=%.4f  younger turned %+.2f deg, speed %.4f, impulse %.4f  %s' % (
            h['psi'], h['tc'], np.degrees(np.arctan2(h['V1'][1], h['V1'][0])), np.linalg.norm(h['V1']),
            h['j'], p or 'OK'))
