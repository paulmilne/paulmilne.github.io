// notegen-core.js — transient simulator for "The Prof's Musical Note Generator".
// Two BC109 transistors (Ebers–Moll transport model with B–E reverse breakdown),
// solved by backward Euler with Newton–Raphson on five unknown node voltages.
// Used both by the page (scope, frequency) and by the AudioWorklet (sound).

const VT = 0.025852;          // thermal voltage at 27 °C
const LIM = 40;               // limexp knee

function limexp(x) { return x < LIM ? Math.exp(x) : Math.exp(LIM) * (1 + x - LIM); }
function dlimexp(x) { return x < LIM ? Math.exp(x) : Math.exp(LIM); }

// node indices: 0 b1, 1 c1 (= b2), 2 c2, 3 e2, 4 out ; GND = -1, VCC = -2
const B1 = 0, C1N = 1, C2N = 2, E2 = 3, OUT = 4, GND = -1, VCC = -2, N = 5;
export const NODES = ["b1", "c1", "c2", "e2", "out"];

export const DEFAULTS = {
  Vcc: 9, R1: 33e3, R2: 47e3, R3: 2.2e3, RV: 47e3,
  C1: 0.1e-6, C2: 0.1e-6, Cear: 10e-9, Rear: 1e6,
  Is: 1.8e-14, BF: 520, BR: 5, Vz: 7, Iz: 10e-6, Cp: 20e-12,
};

export class NoteGen {
  constructor(p = {}) {
    this.p = { ...DEFAULTS, ...p };
    this.v = new Float64Array(N);       // all nodes start at 0 V: switch-on
    this.vp = new Float64Array(N);
    this.t = 0;
    this.J = Array.from({ length: N }, () => new Float64Array(N));
    this.F = new Float64Array(N);
    this.dx = new Float64Array(N);
  }
  set(p) { Object.assign(this.p, p); }
  reset() { this.v.fill(0); this.t = 0; }

  V(i) { return i >= 0 ? this.v[i] : i === GND ? 0 : this.p.Vcc; }
  Vp(i) { return i >= 0 ? this.vp[i] : i === GND ? 0 : this.p.Vcc; }

  // two-terminal branch a→b carrying current i with conductance g = di/dv_ab
  branch(a, b, i, g) {
    const F = this.F, J = this.J;
    if (a >= 0) { F[a] += i; J[a][a] += g; if (b >= 0) J[a][b] -= g; }
    if (b >= 0) { F[b] -= i; J[b][b] += g; if (a >= 0) J[b][a] -= g; }
  }
  res(a, b, R) { const v = this.V(a) - this.V(b); this.branch(a, b, v / R, 1 / R); }
  cap(a, b, C, dt) {
    const g = C / dt;
    const dv = (this.V(a) - this.V(b)) - (this.Vp(a) - this.Vp(b));
    this.branch(a, b, g * dv, g);
  }
  // B–E reverse breakdown: current emitter→base once V_EB exceeds Vz
  zener(b, e) {
    const { Vz, Iz } = this.p;
    const x = (this.V(e) - this.V(b) - Vz) / VT;
    this.branch(e, b, Iz * limexp(x), Iz * dlimexp(x) / VT);
  }
  bjt(c, b, e) {
    const { Is, BF, BR } = this.p;
    const vbe = this.V(b) - this.V(e), vbc = this.V(b) - this.V(c);
    const ef = limexp(vbe / VT), er = limexp(vbc / VT);
    const def = dlimexp(vbe / VT) / VT, der = dlimexp(vbc / VT) / VT;
    const ic = Is * (ef - er) - Is / BR * (er - 1);
    const ib = Is / BF * (ef - 1) + Is / BR * (er - 1);
    const dic_be = Is * def, dic_bc = -Is * der - Is / BR * der;
    const dib_be = Is / BF * def, dib_bc = Is / BR * der;
    const gmin = 1e-12, F = this.F, J = this.J;
    // currents leaving each node into the device terminal: +ic, +ib, -(ic+ib)
    // d/dvb = d/dvbe + d/dvbc, d/dve = -d/dvbe, d/dvc = -d/dvbc
    const stamp = (n, i, dbe, dbc) => {
      if (n < 0) return;
      F[n] += i;
      if (b >= 0) J[n][b] += dbe + dbc;
      if (e >= 0) J[n][e] -= dbe;
      if (c >= 0) J[n][c] -= dbc;
    };
    stamp(c, ic, dic_be, dic_bc);
    stamp(b, ib, dib_be, dib_bc);
    stamp(e, -(ic + ib), -(dic_be + dib_be), -(dic_bc + dib_bc));
    this.branch(b, e, gmin * (this.V(b) - this.V(e)), gmin);
    this.branch(b, c, gmin * (this.V(b) - this.V(c)), gmin);
  }

  assemble(dt) {
    const p = this.p;
    this.F.fill(0); for (const r of this.J) r.fill(0);
    this.res(VCC, C1N, p.R1);
    this.res(VCC, C2N, p.R2);
    this.res(E2, GND, p.R3);
    this.res(E2, B1, p.RV);
    this.res(OUT, GND, p.Rear);
    this.cap(C2N, B1, p.C1, dt);
    this.cap(C1N, OUT, p.C2, dt);
    this.cap(OUT, GND, p.Cear, dt);
    for (let i = 0; i < N; i++) this.cap(i, GND, p.Cp, dt);
    this.bjt(C1N, B1, GND);   // TR1
    this.bjt(C2N, C1N, E2);   // TR2
    this.zener(B1, GND);
    this.zener(C1N, E2);
  }

  solve() { // J dx = -F, Gaussian elimination with partial pivoting
    const J = this.J, x = this.dx;
    for (let i = 0; i < N; i++) x[i] = -this.F[i];
    for (let k = 0; k < N; k++) {
      let piv = k;
      for (let i = k + 1; i < N; i++) if (Math.abs(J[i][k]) > Math.abs(J[piv][k])) piv = i;
      if (piv !== k) { [J[k], J[piv]] = [J[piv], J[k]]; const t = x[k]; x[k] = x[piv]; x[piv] = t; }
      for (let i = k + 1; i < N; i++) {
        const f = J[i][k] / J[k][k];
        if (f === 0) continue;
        for (let j = k; j < N; j++) J[i][j] -= f * J[k][j];
        x[i] -= f * x[k];
      }
    }
    for (let k = N - 1; k >= 0; k--) {
      let s = x[k];
      for (let j = k + 1; j < N; j++) s -= J[k][j] * x[j];
      x[k] = s / J[k][k];
    }
    return x;
  }

  // One Newton solve of a backward-Euler step from vp; true if converged.
  newton(dt, maxIt = 25) {
    for (let it = 0; it < maxIt; it++) {
      this.assemble(dt);
      const dx = this.solve();
      let m = 0;
      for (let i = 0; i < N; i++) m = Math.max(m, Math.abs(dx[i]));
      if (!(m < 1e9)) return false;                 // NaN or blow-up
      const s = m > 0.3 ? 0.3 / m : 1;     // damped Newton: at most 0.3 V per iteration
      for (let i = 0; i < N; i++) this.v[i] += s * dx[i];
      this.iters++;
      if (m < 1e-6) return true;
    }
    return false;
  }

  // Advance by dt, halving the step where Newton fails (the regenerative edges).
  sub(dt, depth) {
    const start = Float64Array.from(this.v);
    this.vp.set(start);
    if (this.newton(dt) || depth >= 10) return;
    this.v.set(start);
    this.sub(dt / 2, depth + 1);
    this.sub(dt / 2, depth + 1);
  }

  step(dt) {
    this.iters = 0;
    // predictor: extrapolate the last step as the Newton starting point
    const start = Float64Array.from(this.v);
    if (this.last && this.lastDt === dt) {
      for (let i = 0; i < N; i++) { const d = this.v[i] - this.last[i]; this.v[i] += Math.max(-0.05, Math.min(0.05, d)); }
      this.vp.set(start);
      if (!this.newton(dt, 6)) { this.v.set(start); this.sub(dt, 0); }
    } else this.sub(dt, 0);
    this.last = start; this.lastDt = dt;
    this.t += dt;
    return this.v;
  }
}

// Run for `T` seconds, record every node every `rec` seconds after `t0`.
export function run(p, { T = 0.5, dt = 5e-6, t0 = 0, rec = dt } = {}) {
  const g = new NoteGen(p);
  const out = { t: [], v: NODES.map(() => []) };
  let next = t0;
  while (g.t < T) {
    g.step(dt);
    if (g.t >= next) { out.t.push(g.t); g.v.forEach((x, i) => out.v[i].push(x)); next += rec; }
  }
  return out;
}

// Frequency of oscillation from a trace (rising mid-level crossings); 0 if it has settled.
export function frequency(t, y) {
  let lo = Infinity, hi = -Infinity;
  for (const x of y) { if (x < lo) lo = x; if (x > hi) hi = x; }
  if (hi - lo < 0.5) return { f: 0, lo, hi };
  const th = (lo + hi) / 2, ups = [];
  for (let i = 1; i < y.length; i++) if (y[i - 1] < th && y[i] >= th) ups.push(t[i - 1] + (th - y[i - 1]) / (y[i] - y[i - 1]) * (t[i] - t[i - 1]));
  if (ups.length < 3) return { f: 0, lo, hi };
  return { f: (ups.length - 1) / (ups[ups.length - 1] - ups[0]), lo, hi };
}
