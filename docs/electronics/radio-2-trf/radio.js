// radio.js: numerical models for "From Crystal Set to Superhet, Part 1".
// ES module, imported from the post's OJS cells. Real broadcast frequencies throughout.

export const VT = 0.025852;            // thermal voltage kT/q at 300 K (V)

// 1N34A germanium point-contact diode (CircuitJS's built-in SPICE-style fit)
export const D1N34 = { Is: 200e-12, n: 2.19 };

// ---------------------------------------------------------------- AM signal
// s(t) = A [1 + m cos(wm t)] cos(wc t)
export function amWave({ A = 1, m = 0.5, fm = 1000, fc = 30000, cycles = 2, n = 1500 }) {
  const T = cycles / fm, out = [];
  for (let i = 0; i <= n; i++) {
    const t = (i / n) * T;
    const env = A * (1 + m * Math.cos(2 * Math.PI * fm * t));
    out.push({ t: t * 1e3, v: env * Math.cos(2 * Math.PI * fc * t), env, nenv: -env });
  }
  return out;
}

// line spectrum of a tone-modulated AM signal (amplitudes of each component)
export function amLines({ A = 1, m = 0.5, fm = 1000, fc = 909000 }) {
  return [
    { f: (fc - fm) / 1e3, a: A * m / 2, kind: "lower sideband" },
    { f: fc / 1e3, a: A, kind: "carrier" },
    { f: (fc + fm) / 1e3, a: A * m / 2, kind: "upper sideband" },
  ];
}

// ---------------------------------------------------------------- tuned circuit
// Parallel RLC driven from a current source: Z = 1 / (1/R + j w C + 1/(j w L))
export function tankZ(f, { L, C, R }) {
  const w = 2 * Math.PI * f;
  const B = w * C - 1 / (w * L);
  return 1 / Math.sqrt(1 / (R * R) + B * B);
}
export const f0 = (L, C) => 1 / (2 * Math.PI * Math.sqrt(L * C));

// response in dB relative to the peak, over a frequency grid (kHz in, dB out)
export function tankResponse({ L, C, R, fmin = 400e3, fmax = 1700e3, n = 800 }) {
  const out = [];
  for (let i = 0; i <= n; i++) {
    const f = fmin + (fmax - fmin) * i / n;
    out.push({ f: f / 1e3, db: 20 * Math.log10(tankZ(f, { L, C, R }) / R) });
  }
  return out;
}

// ---------------------------------------------------------------- detector
// Diode + parallel RC load, driven by an ideal AM source.
//   C dv/dt = Is (exp((vin - v)/(n VT)) - 1) - v/R
// Backward Euler with Newton iteration at each step (the diode makes it stiff).
export function simulateDetector({
  A = 1, m = 0.5, fm = 1000, fc = 1e6, R = 100e3, C = 2e-9,
  Is = D1N34.Is, n = D1N34.n, cycles = 2, settle = 1, ptsPerRF = 40, bins = null,
}) {
  const nvt = n * VT, dt = 1 / (fc * ptsPerRF);
  const Tset = settle / fm, Tshow = cycles / fm;
  const N0 = Math.ceil(Tset / dt), N = Math.ceil(Tshow / dt);
  const vin = t => A * (1 + m * Math.cos(2 * Math.PI * fm * t)) * Math.cos(2 * Math.PI * fc * t);
  const Gc = C / dt, G = 1 / R;
  const lim = 40;                                   // cap the exponent to avoid overflow
  let v = 0;
  const step = t => {
    const u = vin(t);
    let x = v;
    for (let k = 0; k < 30; k++) {
      const a = Math.min((u - x) / nvt, lim);
      const e = Math.exp(a);
      const id = Is * (e - 1), gd = Is * e / nvt;
      const F = Gc * (x - v) + G * x - id;
      const dF = Gc + G + gd;
      const dx = F / dF;
      x -= dx;
      if (Math.abs(dx) < 1e-9) break;
    }
    v = x;
    return u;
  };
  for (let i = 0; i < N0; i++) step(i * dt);
  // decimate: per bin keep min/max of the RF input (drawn as a band) and the mean output
  // each bin spans at least ~1.5 RF cycles so the min/max band shows the full envelope
  const nb = bins ?? Math.min(900, Math.floor(Tshow * fc / 1.5));
  const per = Math.max(1, Math.floor(N / nb)), out = [];
  let lo = Infinity, hi = -Infinity, acc = 0, cnt = 0;
  for (let i = 0; i < N; i++) {
    const t = Tset + i * dt;
    const u = step(t);
    lo = Math.min(lo, u); hi = Math.max(hi, u); acc += v; cnt++;
    if (cnt === per) {
      const tm = (i * dt) * 1e3;
      const env = A * (1 + m * Math.cos(2 * Math.PI * fm * t));
      out.push({ t: tm, lo, hi, vout: acc / cnt, env });
      lo = Infinity; hi = -Infinity; acc = 0; cnt = 0;
    }
  }
  return out;
}

// ---------------------------------------------------------------- detector transfer curve
// For an unmodulated carrier A cos(wt) the steady-state output V satisfies
//   <Is (exp((A cos wt - V)/nVT) - 1)> = V/R   =>   Is (exp(-V/nVT) I0(A/nVT) - 1) = V/R
// where I0 is the modified Bessel function. Solved by bisection on V in [0, A].
export function logI0(x) {
  x = Math.abs(x);
  if (x < 15) {                                     // power series
    let s = 1, term = 1;
    for (let k = 1; k < 200; k++) {
      term *= (x / 2) * (x / 2) / (k * k);
      s += term;
      if (term < 1e-17 * s) break;
    }
    return Math.log(s);
  }
  // asymptotic expansion
  const t = 1 / (8 * x);
  const corr = 1 + t + 9 * t * t / 2 + 225 * t * t * t / 6;
  return x - 0.5 * Math.log(2 * Math.PI * x) + Math.log(corr);
}

export function detectorDC(A, { R = 100e3, Is = D1N34.Is, n = D1N34.n } = {}) {
  const nvt = n * VT, l0 = logI0(A / nvt);
  const f = V => Is * (Math.exp(l0 - V / nvt) - 1) - V / R;   // decreasing in V
  let lo = 0, hi = Math.max(A, 1e-12);
  for (let k = 0; k < 200; k++) {
    const mid = 0.5 * (lo + hi);
    if (f(mid) > 0) lo = mid; else hi = mid;
  }
  return 0.5 * (lo + hi);
}

export function transferCurve({ R = 100e3, Is = D1N34.Is, n = D1N34.n, amin = 1e-3, amax = 10, pts = 160 } = {}) {
  const out = [];
  const nvt = n * VT, k = Is * R / (1 + Is * R / nvt);
  for (let i = 0; i <= pts; i++) {
    const A = amin * Math.pow(amax / amin, i / pts);
    const V = detectorDC(A, { R, Is, n });
    out.push({ A, V, square: k * (A / nvt) ** 2 / 4, linear: A });
  }
  return out;
}

// Diagonal-clipping limit: largest RC that can follow the envelope's fastest fall
export const rcMax = (m, fm) => Math.sqrt(1 - m * m) / (m * 2 * Math.PI * fm);

// ---------------------------------------------------------------- listening models
// Two AM stations through tuned circuits and the diode detector, at audio sample rate.
//
// Tuned circuit: near resonance a parallel RLC acts on a station's complex envelope as a
// one-pole filter with pole at -(alpha + j*Omega), alpha = w0/(2Q), Omega = 2*pi*(f_station - f0),
// so |H| = 1/sqrt(1 + (2Q df/f0)^2), the narrow-band form of tankZ/R. Each station is filtered
// in its own frame, then the stations are added with their relative carrier phase.
//
// Detector: averaged over each carrier cycle, the diode current is Is(exp(-V/nVT) I0(|z|/nVT) - 1),
// the Bessel-function result made time-dependent:
//   C dV/dt = Is (exp(-V/nVT) I0(|z|/nVT) - 1) - V/R
// This keeps the square law, the knee and diagonal clipping; carrier ripple is ultrasonic and
// is not modelled.
//
// The models are stateful processors, so a player can render short chunks as it plays and
// change parameters between chunks without restarting: p = makeReceiver(kind, params);
// p.set(params); p.run(a, b, i0, n, out, env, V) processes samples i0..i0+n-1 of a and b.

function poleCoef(f, f0, alpha, dt) {
  // exp(-(alpha + jOmega) dt) and the zero-order-hold input gain alpha (1 - p)/(alpha + jOmega)
  const re = alpha, im = 2 * Math.PI * (f - f0);
  const mag = Math.exp(-re * dt), ang = -im * dt;
  const pr = mag * Math.cos(ang), pi = mag * Math.sin(ang);
  const nr = re * (1 - pr), ni = re * (-pi), d = re * re + im * im;
  return { pr, pi, gr: (nr * re + ni * im) / d, gi: (ni * re - nr * im) / d };
}

const RX_DEFAULTS = {
  fs: 48000, fA: 909e3, fB: 918e3, fTune: 909e3, m: 0.8, R: 100e3, C: 220e-12,
  Is: D1N34.Is, nD: D1N34.n,
  // crystal set
  Q: 28, levelA: 2, levelB: 2,
  // TRF
  n: 2, G: 30, track: 0, K: 0, vsat: 8, oscLevel: 3, oscOffset: 400,
};

export function makeReceiver(kind, params = {}) {
  if (kind === "regen") return makeRegenReceiver(params);
  if (kind === "superhet" || kind === "complete") return makeSuperhetReceiver(params);
  const trf = kind === "trf";
  let P, dt, nvt, stages, cA, cB, dphiB, dphiO, oscillating, Gc, Gl, hp, lp;
  let yA = new Float64Array(2), yB = new Float64Array(2);
  let v = 0, hpx = 0, hpy = 0, lpy = 0, phB = 0, phO = 0;

  function set(p) {
    P = { ...RX_DEFAULTS, ...(trf ? { Q: 60, levelA: 0.05, levelB: 0.05 } : {}), ...P, ...p };
    dt = 1 / P.fs; nvt = P.nD * VT;
    const n = trf ? P.n : 1;
    oscillating = trf && P.K >= 1;
    const det = trf ? trackPattern(P.track) : [0];
    stages = [];
    for (let i = 0; i < n; i++) {
      const f0 = P.fTune * (1 + (det[i] || 0));
      const q = trf && i === 0 && !oscillating && P.K > 0 ? P.Q / (1 - Math.min(P.K, 0.97)) : P.Q;
      stages.push({ f0, alpha: Math.PI * f0 / q });
    }
    cA = stages.map(s => poleCoef(P.fA, s.f0, s.alpha, dt));
    cB = stages.map(s => poleCoef(P.fB, s.f0, s.alpha, dt));
    if (yA.length !== 2 * n) { yA = new Float64Array(2 * n); yB = new Float64Array(2 * n); }
    dphiB = 2 * Math.PI * (P.fB - P.fA) * dt;
    dphiO = 2 * Math.PI * (stages[0].f0 - P.oscOffset - P.fA) * dt;
    Gc = P.C / dt; Gl = 1 / P.R;
    hp = Math.exp(-2 * Math.PI * 50 * dt); lp = Math.exp(-2 * Math.PI * 6000 * dt);
  }

  function cascade(c, y, sr, si) {
    let xr = sr, xi = si;
    for (let k = 0; k < c.length; k++) {
      const p = c[k], r = y[2 * k], q = y[2 * k + 1];
      const nr = p.pr * r - p.pi * q + p.gr * xr - p.gi * xi;
      const ni = p.pr * q + p.pi * r + p.gr * xi + p.gi * xr;
      y[2 * k] = nr; y[2 * k + 1] = ni; xr = nr; xi = ni;
    }
    return [xr, xi];
  }

  function run(a, b, i0, count, out, env, V) {
    const G = trf ? P.G : 1, Lb = b && P.levelB > 0;
    const twoPi = 2 * Math.PI;
    for (let j = 0; j < count; j++) {
      const i = i0 + j;
      const sA = G * P.levelA * (1 + P.m * Math.max(-1, Math.min(1, a[i])));
      let [zr, zi] = cascade(cA, yA, sA, 0);
      if (Lb) {
        const sB = G * P.levelB * (1 + P.m * Math.max(-1, Math.min(1, b[i])));
        const [br, bi] = cascade(cB, yB, sB, 0);
        const c = Math.cos(phB), s = Math.sin(phB);
        zr += br * c - bi * s; zi += br * s + bi * c;
      }
      phB += dphiB; if (phB > twoPi) phB -= twoPi; else if (phB < -twoPi) phB += twoPi;
      if (oscillating) {
        zr += P.oscLevel * Math.cos(phO); zi += P.oscLevel * Math.sin(phO);
      }
      phO += dphiO; if (phO > twoPi) phO -= twoPi; else if (phO < -twoPi) phO += twoPi;
      let amp = Math.hypot(zr, zi);
      if (trf) amp = P.vsat * Math.tanh(amp / P.vsat);
      // backward Euler + Newton on the averaged detector equation
      const l0 = logI0(amp / nvt);
      let x = v;
      for (let k = 0; k < 100; k++) {
        const e = Math.exp(Math.min(l0 - x / nvt, 60));
        const F = Gc * (x - v) + Gl * x - P.Is * (e - 1);
        const dF = Gc + Gl + P.Is * e / nvt;
        const dx = F / dF;
        x -= dx;
        if (Math.abs(dx) < 1e-7 * (1 + Math.abs(x))) break;
      }
      v = x;
      // phones: AC coupling (50 Hz high-pass) and an earpiece roll-off (6 kHz low-pass)
      hpy = hp * (hpy + v - hpx); hpx = v;
      lpy = lp * lpy + (1 - lp) * hpy;
      if (out) out[j] = lpy;
      if (env) env[j] = amp;
      if (V) V[j] = v;
    }
  }

  set(params);
  return { set, run, params: () => ({ ...P }) };
}

function renderAll(kind, p) {
  const { a, b } = p;
  const N = Math.min(a.length, b ? b.length : Infinity);
  const proc = makeReceiver(kind, p);
  const env = new Float32Array(N), V = new Float32Array(N), out = new Float32Array(N);
  proc.run(a, b, 0, N, out, env, V);
  return { env, V, out, N, fs: proc.params().fs };
}

// whole-clip renders (used for offline rendering and tests)
export const crystalReceiver = p => renderAll("crystal", p);

export const tankDb = (df, f0, Q) => -10 * Math.log10(1 + (2 * Q * df / f0) ** 2);

// ================================================================ Part 2: the TRF receiver
// Response of one tuned circuit, normalised to its peak: 1/(1 + jQ(f/f0 - f0/f))
export function stageGain(f, f0, Q) {
  const x = Q * (f / f0 - f0 / f);
  return 1 / Math.sqrt(1 + x * x);
}

// n tuned circuits, each with its own resonance f0*(1 + detune[i]) (tracking error), in dB
export function cascadeDb(f, f0, Q, n, detune = []) {
  let g = 1;
  for (let i = 0; i < n; i++) g *= stageGain(f, f0 * (1 + (detune[i] || 0)), Q);
  return 20 * Math.log10(g);
}

// -3 dB bandwidth of n identical synchronously tuned circuits
export const bwCascade = (f0, Q, n) => (f0 / Q) * Math.sqrt(2 ** (1 / n) - 1);

// a fixed, repeatable pattern of tracking errors for up to four ganged sections
export const trackPattern = e => [0, e, -e, 0.5 * e];

// Miller feedback through Cgd into the input tuned circuit.
// Drain load Z = R2/(1 + j xi2), gain Av = -gm Z, input admittance added: j w Cf (1 - Av).
// Its real part is w Cf gm R2 xi2/(1 + xi2^2): negative below the drain circuit's resonance,
// most negative (-w Cf gm R2 / 2) at xi2 = -1. Oscillation when that cancels 1/R1:
//   K = gm w Cf R1 R2 / 2 >= 1, with Cf = Cgd - Cn after neutralisation.
export function millerK({ gm, Cgd, Cn = 0, R1, R2, f }) {
  return gm * 2 * Math.PI * f * Math.abs(Cgd - Cn) * R1 * R2 / 2;
}
export function inputConductance({ gm, Cgd, Cn = 0, R1, R2, f, xi }) {
  const Cf = Cgd - Cn;
  return 1 / R1 + 2 * Math.PI * f * Cf * gm * R2 * xi / (1 + xi * xi);
}


// TRF listening model: as the crystal set, but each station passes through n tuned circuits
// (each a one-pole complex filter with its own tracking error) and an RF gain G. Miller
// feedback raises the first circuit's Q to Q/(1 - K) when K < 1; when K >= 1 the stage
// oscillates near the first circuit's resonance, adding a carrier that beats with the station.
// The amplifier limits softly at vsat. Parameter nD is the diode ideality factor.
export const trfReceiver = p => renderAll("trf", p);

// ================================================================ Part 3: regeneration
// Positive feedback k around a tuned circuit of quality Q0 (k = 1 is the threshold of
// oscillation). Below threshold the feedback is a negative conductance that cancels a
// fraction k of the losses: Q_eff = Q0/(1 - k), gain at resonance 1/(1 - k).
export const qEff = (Q0, k) => Q0 / (1 - k);
export function regenDb(f, f0, Q0, k) {
  const q = Q0 / (1 - k), x = q * (f / f0 - f0 / f);
  return 20 * Math.log10(1 / (1 - k)) - 10 * Math.log10(1 + x * x);
}

// Amplifier with soft saturation: feedback current k * g(|z|) * z, g(r) = Vs tanh(r/Vs)/r.
// Complex-envelope (slowly varying) equation of the regenerative stage, in a frame rotating at
// the tuned frequency f0, with alpha = w0/(2 Q0) and injected signal u:
//   dz/dt = alpha * ( -z + k g(|z|) z + u )
// For k < 1 this is a resonator with Q0/(1 - k); for k > 1 it oscillates with amplitude A where
// k g(A) = 1 (van der Pol-like limiting); an injected carrier pulls and locks it (Adler).
export const satGain = (r, Vs) => (r > 1e-12 ? (Vs * Math.tanh(r / Vs)) / r : 1);

export function oscAmplitude(k, Vs) {
  if (k <= 1) return 0;
  let lo = 0, hi = 50 * Vs;                         // solve k tanh(x)/x = 1, x = A/Vs
  for (let i = 0; i < 200; i++) { const x = (lo + hi) / 2; if (k * Math.tanh(x) / x > 1) lo = x; else hi = x; }
  return Vs * (lo + hi) / 2;
}

// Envelope response to a carrier switched on at t = 0 and off at tOff (real envelope, on tune).
export function envelopeStep({ f0 = 909e3, Q0 = 60, k = 0.9, Vs = 2, u = 0.05, tOff = 2e-3, T = 4e-3, n = 2000 }) {
  const alpha = Math.PI * f0 / Q0, out = [];
  const sub = 20, h = T / (n * sub);
  let a = 1e-6;
  for (let i = 0; i <= n; i++) {
    const t = i * T / n;
    out.push({ t: t * 1e3, a });
    for (let s = 0; s < sub; s++) {
      const tt = t + s * h, uu = tt < tOff ? u : 0;
      const lam = -alpha * (1 - k * satGain(a, Vs));
      const e = Math.exp(lam * h);
      a = e * a + (Math.abs(lam) > 1e-9 ? (e - 1) / lam : h) * alpha * uu;
      a += 1e-9;                                      // a little noise to start oscillation
    }
  }
  return out;
}

// Adler's equation for an oscillator of amplitude Vo injected with Vi at detuning df:
//   dphi/dt = 2 pi df - wL sin(phi),   wL = (w0/2Q) (Vi/Vo)
// Locked (dphi/dt = 0) when |df| <= fL = wL/(2 pi); otherwise the beat is sqrt(df^2 - fL^2).
export const lockHalfWidth = (f0, Q, Vi, Vo) => (f0 / (2 * Q)) * (Vi / Vo);
export const adlerBeat = (df, fL) => (Math.abs(df) <= fL ? 0 : Math.sign(df) * Math.sqrt(df * df - fL * fL));
export function adlerPhase({ df, fL, T = 0.01, n = 1500 }) {
  const out = [], h = T / n, w = 2 * Math.PI;
  let phi = 0;
  for (let i = 0; i <= n; i++) {
    out.push({ t: i * h * 1e3, beat: Math.cos(phi) });
    for (let s = 0; s < 10; s++) {                  // RK4 on dphi/dt = w(df - fL sin phi)
      const H = h / 10, f = p => w * (df - fL * Math.sin(p));
      const k1 = f(phi), k2 = f(phi + H * k1 / 2), k3 = f(phi + H * k2 / 2), k4 = f(phi + H * k3);
      phi += H * (k1 + 2 * k2 + 2 * k3 + k4) / 6;
    }
  }
  return out;
}

// ---------------------------------------------------------------- regenerative listening model
// The complex-envelope equation above, integrated `over` times per audio sample with an
// exponential step (the linear part frozen over each sub-step), driving the same averaged
// diode detector. Both stations are injected at their offsets from the tuned frequency, so
// Q multiplication, oscillation, beats and injection locking all come out of one equation.
function makeRegenReceiver(params) {
  let P, dt, h, alpha, nvt, dphA, dphB, Gc, Gl, hp, lp;
  let zr = 1e-6, zi = 0, phA = 0, phB = 0, v = 0, hpx = 0, hpy = 0, lpy = 0, seed = 12345;
  const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff - 0.5; };
  function set(p) {
    P = { fs: 48000, fA: 909e3, fB: 918e3, fTune: 909e3, Q: 60, k: 0.8, Vs: 5, levelA: 0.1, levelB: 0.1,
          m: 0.8, R: 100e3, C: 220e-12, Is: D1N34.Is, nD: D1N34.n, over: 4, noise: 2e-5, ...P, ...p };
    dt = 1 / P.fs; h = dt / P.over;
    alpha = Math.PI * P.fTune / P.Q;
    nvt = P.nD * VT;
    dphA = 2 * Math.PI * (P.fA - P.fTune) * h;
    dphB = 2 * Math.PI * (P.fB - P.fTune) * h;
    Gc = P.C / dt; Gl = 1 / P.R;
    hp = Math.exp(-2 * Math.PI * 50 * dt); lp = Math.exp(-2 * Math.PI * 6000 * dt);
  }
  function run(a, b, i0, count, out, env, V) {
    const twoPi = 2 * Math.PI, Lb = b && P.levelB > 0;
    for (let j = 0; j < count; j++) {
      const i = i0 + j;
      const sA = P.levelA * (1 + P.m * Math.max(-1, Math.min(1, a[i])));
      const sB = Lb ? P.levelB * (1 + P.m * Math.max(-1, Math.min(1, b[i]))) : 0;
      for (let s = 0; s < P.over; s++) {
        const ur = sA * Math.cos(phA) + sB * Math.cos(phB);
        const ui = sA * Math.sin(phA) + sB * Math.sin(phB);
        const r = Math.hypot(zr, zi);
        const lam = -alpha * (1 - P.k * satGain(r, P.Vs));
        const e = Math.exp(lam * h);
        const gIn = (Math.abs(lam) > 1e-9 ? (e - 1) / lam : h) * alpha;
        zr = e * zr + gIn * ur + P.noise * rnd();
        zi = e * zi + gIn * ui + P.noise * rnd();
        phA += dphA; phB += dphB;
      }
      if (phA > twoPi || phA < -twoPi) phA %= twoPi;
      if (phB > twoPi || phB < -twoPi) phB %= twoPi;
      const amp = Math.hypot(zr, zi);
      const l0 = logI0(amp / nvt);
      let x = v;
      for (let k = 0; k < 100; k++) {
        const ee = Math.exp(Math.min(l0 - x / nvt, 60));
        const F = Gc * (x - v) + Gl * x - P.Is * (ee - 1);
        const dF = Gc + Gl + P.Is * ee / nvt;
        const dx = F / dF;
        x -= dx;
        if (Math.abs(dx) < 1e-7 * (1 + Math.abs(x))) break;
      }
      v = x;
      hpy = hp * (hpy + v - hpx); hpx = v;
      lpy = lp * lpy + (1 - lp) * hpy;
      if (out) out[j] = lpy;
      if (env) env[j] = amp;
      if (V) V[j] = v;
    }
  }
  set(params);
  return { set, run, params: () => ({ ...P }) };
}
export const regenReceiver = p => renderAll("regen", p);

// ================================================================ Part 4: the superheterodyne
// Mixing: a product of the signal at f and the local oscillator at fLO contains fLO - f and
// fLO + f. With the LO above the signal (high-side), the wanted station at fRF = fLO - fIF and
// its image at fLO + fIF = fRF + 2 fIF both produce the intermediate frequency.
export function mixProducts(stations, fLO) {
  const out = [];
  for (const s of stations) {
    out.push({ ...s, fout: Math.abs(fLO - s.f), kind: "difference" });
    out.push({ ...s, fout: fLO + s.f, kind: "sum" });
  }
  return out;
}
export const imageFreq = (fRF, fIF) => fRF + 2 * fIF;
export const imageRejectionDb = (fRF, fIF, Q, n = 1) => cascadeDb(imageFreq(fRF, fIF), fRF, Q, n);

// Double-tuned IF transformer: two identical circuits of quality Q coupled with kQ = eta.
// With xi = Q (f/f0 - f0/f), |H| = 2 eta / sqrt((1 + eta^2 - xi^2)^2 + 4 xi^2), normalised so
// that critical coupling (eta = 1) gives 1 at the centre: maximally flat, 1/sqrt(1 + xi^4/4).
export function doubleTunedGain(f, f0, Q, eta) {
  const xi = Q * (f / f0 - f0 / f);
  return 2 * eta / Math.sqrt((1 + eta * eta - xi * xi) ** 2 + 4 * xi * xi);
}
export function ifDb(f, f0, Q, eta, n) {
  return 20 * n * Math.log10(doubleTunedGain(f, f0, Q, eta));
}
// -3 dB bandwidth of n identical transformers, found numerically
export function ifBandwidth(f0, Q, eta, n) {
  const peak = Math.max(...Array.from({ length: 401 }, (_, i) => ifDb(f0 * (1 + (i - 200) / 2000), f0, Q, eta, n)));
  let lo = 0, hi = f0 / 2;
  for (let i = 0; i < 80; i++) { const m = (lo + hi) / 2; if (ifDb(f0 + m, f0, Q, eta, n) > peak - 3) lo = m; else hi = m; }
  return 2 * (lo + hi) / 2;
}

// ---------------------------------------------------------------- superhet listening model
// Stations: A 909 kHz, B 918 kHz, and C 1109 kHz, which is station A's image when the IF is
// 100 kHz. The front-end tuned circuit (Qrf) is broad, so it is applied as a fixed complex gain
// per station. Each station is then shifted to the IF (offset delta from its centre) and passed
// through n double-tuned transformers, each a pair of complex poles at -alpha +/- j eta alpha
// with alpha = pi fIF/Qif, filtered in the station's own frame. Then IF gain, soft limiting and
// the averaged diode detector, as before.
function makeSuperhetReceiver(params) {
  let P, dt, nvt, st, Gc, Gl, hp, lp;
  let v = 0, hpx = 0, hpy = 0, lpy = 0;
  let ys = [];                                      // per-station filter states
  const fC = 1109.15e3;                           // 150 Hz off the exact image: unsynchronised carriers beat
  function set(p) {
    P = { fs: 48000, fA: 909e3, fB: 918e3, fTune: 909e3, fIF: 455e3, Qrf: 30, Qif: 100, eta: 1, nif: 2,
          G: 20, levelA: 0.1, levelB: 0.1, levelC: 0.1, m: 0.8, R: 100e3, C: 220e-12,
          Is: D1N34.Is, nD: D1N34.n, vsat: 8,
          trackErr: 0, agc: false, tauAgc: 0.2, ka: 3, Vk: 1, Vd: 1, fade: 0, ...P, ...p };
    dt = 1 / P.fs; nvt = P.nD * VT;
    const fLO = P.fTune + P.fIF, alpha = Math.PI * P.fIF / P.Qif;
    const w0 = 2 * Math.PI * P.fTune;
    const stations = [[P.fA, P.levelA], [P.fB, P.levelB], [fC, P.levelC]];
    st = stations.map(([f, level]) => {
      // exact front-end response (complex), conjugated when the mixer inverts the spectrum
      const fFE = P.fTune - P.trackErr;               // where the front end actually sits
      const x = P.Qrf * (f / fFE - fFE / f);
      let hr = 1 / (1 + x * x), hi = -x / (1 + x * x);
      const below = f < fLO;
      if (below) hi = -hi;
      const delta = below ? P.fTune - f : f - fLO - P.fIF;      // offset from the IF centre (Hz)
      const W = 2 * Math.PI * delta;
      // section poles in the station's frame: q = p - jW, p = -alpha +/- j eta alpha
      const secs = [];
      for (let t = 0; t < P.nif; t++) for (const sgn of [1, -1]) {
        const pr = -alpha, pim = sgn * P.eta * alpha;
        const qr = pr, qi = pim - W;
        const er = Math.exp(qr * dt), ec = er * Math.cos(qi * dt), es = er * Math.sin(qi * dt);
        // (e^{q dt} - 1)/q * (-p)
        const nr = ec - 1, ni = es, d = qr * qr + qi * qi;
        const fr = (nr * qr + ni * qi) / d, fi = (ni * qr - nr * qi) / d;
        const gr = -(fr * pr - fi * pim), gi = -(fr * pim + fi * pr);
        secs.push({ ec, es, gr, gi });
      }
      const norm = (2 * P.eta / (1 + P.eta * P.eta)) ** P.nif;
      return { level, hr: hr * norm * P.G, hi: hi * norm * P.G, secs, dph: W * dt, ph: 0 };
    });
    if (ys.length !== st.length || ys[0].length !== 2 * st[0].secs.length) ys = st.map(s => new Float64Array(2 * s.secs.length));
    else st.forEach((s, k) => { s.ph = ys.ph ? ys.ph[k] : 0; });
    Gc = P.C / dt; Gl = 1 / P.R;
    hp = Math.exp(-2 * Math.PI * 50 * dt); lp = Math.exp(-2 * Math.PI * 6000 * dt);
  }
  const phase = [0, 0, 0];
  let vagc = 0, tFade = 0;
  function run(a, b, i0, count, out, env, V) {
    const N = b ? b.length : a.length, half = Math.floor(N / 2), twoPi = 2 * Math.PI;
    for (let j = 0; j < count; j++) {
      const i = i0 + j;
      const src = [a[i], b ? b[i] : 0, b ? b[(i + half) % N] : 0];
      tFade += dt;
      const fadeA = P.fade > 0 ? 10 ** (fadeDb(tFade, P.fade) / 20) : 1;
      let zr = 0, zi = 0;
      for (let k = 0; k < 3; k++) {
        const S = st[k];
        if (S.level <= 0) continue;
        const s = (k === 0 ? fadeA : 1) * S.level * (1 + P.m * Math.max(-1, Math.min(1, src[k])));
        let xr = s * S.hr, xi = s * S.hi;
        const y = ys[k];
        for (let q = 0; q < S.secs.length; q++) {
          const c = S.secs[q], r = y[2 * q], im = y[2 * q + 1];
          const nr = c.ec * r - c.es * im + c.gr * xr - c.gi * xi;
          const ni = c.ec * im + c.es * r + c.gr * xi + c.gi * xr;
          y[2 * q] = nr; y[2 * q + 1] = ni; xr = nr; xi = ni;
        }
        const cph = Math.cos(phase[k]), sph = Math.sin(phase[k]);
        zr += xr * cph - xi * sph; zi += xr * sph + xi * cph;
        phase[k] += S.dph; if (phase[k] > twoPi || phase[k] < -twoPi) phase[k] %= twoPi;
      }
      let amp = Math.hypot(zr, zi) * (P.agc ? Math.exp(-vagc / P.Vk) : 1);
      amp = P.vsat * Math.tanh(amp / P.vsat);
      const l0 = logI0(amp / nvt);
      let x = v;
      for (let k = 0; k < 100; k++) {
        const e = Math.exp(Math.min(l0 - x / nvt, 60));
        const F = Gc * (x - v) + Gl * x - P.Is * (e - 1);
        const dF = Gc + Gl + P.Is * e / nvt;
        const dx = F / dF;
        x -= dx;
        if (Math.abs(dx) < 1e-7 * (1 + Math.abs(x))) break;
      }
      v = x;
      // AGC: the detector's DC output, above the delay voltage, biases the IF stages
      if (P.agc) vagc += (P.ka * Math.max(0, v - P.Vd) - vagc) * dt / P.tauAgc;
      else vagc = 0;
      hpy = hp * (hpy + v - hpx); hpx = v;
      lpy = lp * lpy + (1 - lp) * hpy;
      if (out) out[j] = lpy;
      if (env) env[j] = amp;
      if (V) V[j] = v;
    }
  }
  set(params);
  return { set, run, params: () => ({ ...P }) };
}
export const superhetReceiver = p => renderAll("superhet", p);

// ================================================================ Part 5: the complete receiver
// ---------------------------------------------------------------- tracking
// A two-gang capacitor C (Cmin..Cmax) tunes both circuits. Front end: L1 with C + Cs.
// Oscillator: L2 with a padder Cp in series and a trimmer Ct in parallel with the gang:
//   C_osc = Cp (C + Ct) / (Cp + C + Ct),  f_LO = 1/(2 pi sqrt(L2 C_osc)).
// Choosing L2, Cp, Ct so that f_LO = f_RF + f_IF exactly at three frequencies is three-point
// tracking; between them the error is small but not zero.
export const GANG = { Cmin: 10e-12, Cmax: 500e-12, fLow: 531e3, fHigh: 1602e3 };
export function frontEnd(g = GANG) {
  // strays Cs and L1 so the front end covers fLow..fHigh exactly
  const r = (g.fHigh / g.fLow) ** 2;
  const Cs = (g.Cmax - r * g.Cmin) / (r - 1);
  const L1 = 1 / ((2 * Math.PI * g.fLow) ** 2 * (g.Cmax + Cs));
  return { Cs, L1 };
}
const fRes = (L, C) => 1 / (2 * Math.PI * Math.sqrt(L * C));
export function gangFor(fRF, fe = frontEnd()) {
  return 1 / ((2 * Math.PI * fRF) ** 2 * fe.L1) - fe.Cs;
}
export function fLOof(C, o) {
  const Cser = isFinite(o.Cp) ? (o.Cp * (C + o.Ct)) / (o.Cp + C + o.Ct) : C + o.Ct;
  return fRes(o.L2, Cser);
}
// Solve for the oscillator components. points: tracking frequencies (3 with padder, 2 without).
export function solveTracking(points = [600e3, 1000e3, 1500e3], fIF = 455e3, fe = frontEnd()) {
  const C = points.map(f => gangFor(f, fe)), target = points.map(f => f + fIF);
  const three = points.length === 3;
  // unknowns in log space: [L2, Ct, Cp]
  let x = three ? [Math.log(100e-6), Math.log(30e-12), Math.log(500e-12)] : [Math.log(100e-6), Math.log(30e-12)];
  const make = x => ({ L2: Math.exp(x[0]), Ct: Math.exp(x[1]), Cp: three ? Math.exp(x[2]) : Infinity });
  const F = x => C.map((c, i) => Math.log(fLOof(c, make(x)) / target[i]));
  for (let it = 0; it < 100; it++) {
    const f0 = F(x), n = x.length, J = [];
    for (let j = 0; j < n; j++) {
      const xp = x.slice(); xp[j] += 1e-6;
      const fp = F(xp); J.push(fp.map((v, i) => (v - f0[i]) / 1e-6));
    }
    // solve J^T-arranged system: sum_j J[j][i] dx_j = -f0[i]
    const A = f0.map((_, i) => J.map(col => col[i])), b = f0.map(v => -v);
    for (let p = 0; p < n; p++) {                     // Gaussian elimination with pivoting
      let m = p; for (let r = p + 1; r < n; r++) if (Math.abs(A[r][p]) > Math.abs(A[m][p])) m = r;
      [A[p], A[m]] = [A[m], A[p]]; [b[p], b[m]] = [b[m], b[p]];
      for (let r = p + 1; r < n; r++) { const k = A[r][p] / A[p][p]; for (let c = p; c < n; c++) A[r][c] -= k * A[p][c]; b[r] -= k * b[p]; }
    }
    const dx = new Array(n).fill(0);
    for (let p = n - 1; p >= 0; p--) { let s = b[p]; for (let c = p + 1; c < n; c++) s -= A[p][c] * dx[c]; dx[p] = s / A[p][p]; }
    for (let j = 0; j < n; j++) x[j] += Math.max(-0.5, Math.min(0.5, dx[j]));
    if (Math.max(...f0.map(Math.abs)) < 1e-12) break;
  }
  return make(x);
}
// Tracking error (Hz) across the band: f_LO - f_IF - f_RF at each setting of the gang.
export function trackingError(fRF, osc, fIF = 455e3, fe = frontEnd()) {
  return fLOof(gangFor(fRF, fe), osc) - fIF - fRF;
}
// Same coil ratio, no padder or trimmer: oscillator coil chosen to track at one frequency only.
export function oneComponentOsc(fAt = 1000e3, fIF = 455e3, fe = frontEnd()) {
  const C = gangFor(fAt, fe);
  return { L2: 1 / ((2 * Math.PI * (fAt + fIF)) ** 2 * (C + fe.Cs)), Ct: fe.Cs, Cp: Infinity };
}

// ---------------------------------------------------------------- automatic gain control
// Gain of a remote cut-off (variable-mu) stage falls exponentially with its bias:
//   G(v) = G0 exp(-v/Vk).  The detector output D = A G(v) is fed back, above a delay voltage Vd
//   and amplified by ka, as the bias:  v = ka max(0, D - Vd), filtered with time constant tau.
export function agcSteady(A, { G0 = 1000, Vk = 1, ka = 3, Vd = 1, on = true } = {}) {
  if (!on) return A * G0;
  let lo = 0, hi = A * G0;                          // D - A G0 exp(-ka max(0,D-Vd)/Vk) is increasing
  for (let i = 0; i < 200; i++) {
    const D = (lo + hi) / 2;
    if (D - A * G0 * Math.exp(-ka * Math.max(0, D - Vd) / Vk) > 0) hi = D; else lo = D;
  }
  return (lo + hi) / 2;
}
// Small-signal loop gain at an operating point, and how much of an audio modulation at f
// survives when the AGC filter is not slow enough: 1/(1 + L/(1 + j w tau)).
export const agcLoopGain = (D, { ka = 3, Vk = 1, Vd = 1 } = {}) => (D > Vd ? ka * D / Vk : 0);
export function agcModulationLoss(f, L, tau) {
  const wt = 2 * Math.PI * f * tau;
  // 1 + L/(1 + j wt) = (1 + L + j wt)/(1 + j wt)
  return 20 * Math.log10(Math.sqrt(1 + wt * wt) / Math.sqrt((1 + L) ** 2 + wt * wt));
}
// Slow fading of a sky-wave signal: depth in dB, two incommensurate rates.
export function fadeDb(t, depth) {
  const w = 0.5 + 0.3 * Math.sin(2 * Math.PI * 0.11 * t) + 0.2 * Math.sin(2 * Math.PI * 0.29 * t + 1);
  return -depth * w;
}
export function agcFading({ A0 = 1e-3, depth = 30, T = 20, dt = 1e-3, tau = 0.2, on = true, G0 = 1000, Vk = 1, ka = 3, Vd = 1 } = {}) {
  const out = [];
  let v = 0;
  for (let i = 0, n = Math.round(T / dt); i <= n; i++) {
    const t = i * dt, A = A0 * 10 ** (fadeDb(t, depth) / 20);
    const D = A * G0 * Math.exp(-v / Vk);
    if (on) v += (ka * Math.max(0, D - Vd) - v) * dt / tau;
    if (i % 20 === 0) out.push({ t, A, D, Doff: A * G0 });
  }
  return out;
}

// ---------------------------------------------------------------- complex mixing (SDR)
// Multiplying by cos(w_LO t) shifts the spectrum both ways and folds the image onto the IF;
// multiplying by exp(-j w_LO t) (an I/Q mixer, then complex arithmetic) shifts it one way only.
export function mixSpectrum(stations, fLO, complex) {
  const out = [];
  for (const s of stations) {
    out.push({ ...s, fout: s.f - fLO, a: complex ? s.a : s.a / 2 });
    if (!complex) out.push({ ...s, fout: -(s.f - fLO), a: s.a / 2 });
  }
  return out;
}
