// notegen-worker.js — renders the note generator off the main thread.
// Message in:  { id, p: circuit parameters, sr: audio sample rate }
// Message out: { id, f, latched, audio (Float32Array), loopStart, loopEnd (samples or -1),
//                scope: { t, b1, c1, c2, e2 }, scopeKind: "steady" | "switch-on", ms }
import { NoteGen } from "./notegen-core.js";

const SUB = 4;            // circuit steps per audio sample
const GAIN = 0.12;        // audio units per volt at the earpiece

function render(p, sr) {
  const t0 = performance.now();
  const g = new NoteGen(p), dt = 1 / (SUB * sr);
  const out = [], c1 = [], nodes = [[], [], [], []]; // b1 c1 c2 e2 per sample
  const step = () => {
    let a = 0;
    for (let k = 0; k < SUB; k++) { g.step(dt); a += g.v[4]; }
    out.push(a / SUB);
    nodes[0].push(g.v[0]); nodes[1].push(g.v[1]); nodes[2].push(g.v[2]); nodes[3].push(g.v[3]);
  };
  // run until settled: at least 0.3 s, and long enough to see several cycles of a slow note
  const ups = (from) => {
    const y = nodes[1].slice(from);
    let lo = Infinity, hi = -Infinity;
    for (const x of y) { lo = Math.min(lo, x); hi = Math.max(hi, x); }
    if (hi - lo < 0.5) return { ups: [], lo, hi };
    const th = (lo + hi) / 2, u = [];
    for (let i = 1; i < y.length; i++) if (y[i - 1] < th && y[i] >= th) u.push(from + i);
    return { ups: u, lo, hi };
  };
  let n = Math.round(0.3 * sr);
  for (let i = 0; i < n; i++) step();
  let u = ups(Math.round(0.12 * sr));
  while (u.ups.length < 8 && out.length < 2.5 * sr) {
    for (let i = 0; i < Math.round(0.2 * sr); i++) step();
    u = ups(Math.round(Math.max(0.12, out.length / sr * 0.4) * sr));
  }
  const latched = u.ups.length < 3;
  let f = 0, loopStart = -1, loopEnd = -1, audio;
  if (latched) {
    audio = Float32Array.from(out, (x) => Math.tanh(GAIN * x));
  } else {
    let U = u.ups.slice(1);                            // skip the first, possibly incomplete
    const P = (U[U.length - 1] - U[0]) / (U.length - 1); // period in samples
    f = sr / P;
    // loop: whole periods totalling at least 0.25 s, ending on a crossing,
    // with a short crossfade so the join is seamless.
    const k = Math.max(1, Math.ceil(0.25 * sr / P));
    const N = Math.round(k * P), F = Math.round(0.004 * sr);
    const need = Math.round(0.15 * sr) + N + F + Math.round(1.5 * P);
    while (out.length < need) step();
    U = ups(Math.round(0.12 * sr)).ups.filter((i) => i + F < out.length);
    const end = U[U.length - 1];
    const a = end - N;
    const S = (i) => out[a + i];
    const body = new Float32Array(N);
    for (let i = 0; i < N; i++) {
      const v = i < F ? (S(i) * (i / F) + S(N + i) * (1 - i / F)) : S(i);
      body[i] = Math.tanh(GAIN * v);
    }
    audio = new Float32Array(a + N);
    for (let i = 0; i < a; i++) audio[i] = Math.tanh(GAIN * out[i]);
    audio.set(body, a);
    loopStart = a; loopEnd = a + N;
  }
  // scope: three cycles of the settled waveform, or the first 60 ms after switch-on
  let i0, i1, scopeKind;
  if (latched) { i0 = 0; i1 = Math.min(out.length, Math.round(0.06 * sr)); scopeKind = "switch-on"; }
  else {
    const U = u.ups;
    const P = sr / f, span = Math.min(Math.max(3 * P, 0.02 * sr), 0.4 * sr);
    i1 = U[U.length - 1] + Math.round(0.15 * P); i0 = Math.max(0, Math.round(i1 - span)); scopeKind = "steady";
  }
  const every = Math.max(1, Math.floor((i1 - i0) / 700));
  const scope = { t: [], b1: [], c1: [], c2: [], e2: [] };
  for (let i = i0; i < i1; i += every) {
    scope.t.push((i - i0) / sr);
    scope.b1.push(nodes[0][i]); scope.c1.push(nodes[1][i]); scope.c2.push(nodes[2][i]); scope.e2.push(nodes[3][i]);
  }
  const last = nodes.map((a) => a[a.length - 1]);
  return { f, latched, audio, loopStart, loopEnd, scope, scopeKind, dc: last, ms: performance.now() - t0 };
}

self.onmessage = (e) => {
  const { id, p, sr } = e.data;
  try {
    const r = render(p, sr);
    self.postMessage({ id, ...r }, [r.audio.buffer]);
  } catch (err) {
    self.postMessage({ id, error: String(err) });
  }
};
