// Send a picture over a noisy channel. Each 8-bit pixel is transmitted as BPSK symbols with Gaussian noise. Choose
// the code: none, Hamming (7,4), Golay (24,12) (both decoded from hard decisions), or the k = 7 rate-1/2 convolutional
// code decoded with soft-decision Viterbi. The energy per *information* bit is held fixed, so a code must pay for its
// extra symbols out of the same budget.
function prng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
function gaussFactory(r) { let spare = null; return () => { if (spare !== null) { const v = spare; spare = null; return v; } let u, v, q; do { u = 2 * r() - 1; v = 2 * r() - 1; q = u * u + v * v; } while (q >= 1 || q === 0); const m = Math.sqrt(-2 * Math.log(q) / q); spare = v * m; return u * m; }; }
const N = 96;
export function planetImage() {
  const img = new Uint8Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const dx = (x - N / 2 + 0.5) / (N * 0.44), dy = (y - N / 2 + 0.5) / (N * 0.44), r2 = dx * dx + dy * dy; let v = 8;
    if (r2 < 1) { const limb = 0.55 + 0.45 * Math.sqrt(1 - r2), band = 0.5 + 0.5 * Math.sin(dy * 13 + 0.6 * Math.sin(dx * 4)); v = 70 + 150 * limb * (0.55 + 0.45 * band);
      const sx = (dx - 0.32) / 0.2, sy = (dy - 0.28) / 0.11; if (sx * sx + sy * sy < 1) v = 230 * limb; }
    img[y * N + x] = Math.max(0, Math.min(255, Math.round(v)));
  }
  return img;
}
const toBits = (img) => { const b = new Uint8Array(img.length * 8); for (let i = 0; i < img.length; i++) for (let k = 0; k < 8; k++) b[i * 8 + k] = (img[i] >> (7 - k)) & 1; return b; };
const toImg = (b) => { const img = new Uint8Array(b.length / 8); for (let i = 0; i < img.length; i++) { let v = 0; for (let k = 0; k < 8; k++) v = (v << 1) | b[i * 8 + k]; img[i] = v; } return img; };
// ---- block codes ----
const HG = [[1,0,0,0,1,1,0],[0,1,0,0,1,0,1],[0,0,1,0,0,1,1],[0,0,0,1,1,1,1]], HH = [[1,1,0,1,1,0,0],[1,0,1,1,0,1,0],[0,1,1,1,0,0,1]];
const BG = [[1,1,0,1,1,1,0,0,0,1,0,1],[1,0,1,1,1,0,0,0,1,0,1,1],[0,1,1,1,0,0,0,1,0,1,1,1],[1,1,1,0,0,0,1,0,1,1,0,1],[1,1,0,0,0,1,0,1,1,0,1,1],[1,0,0,0,1,0,1,1,0,1,1,1],
            [0,0,0,1,0,1,1,0,1,1,1,1],[0,0,1,0,1,1,0,1,1,1,0,1],[0,1,0,1,1,0,1,1,1,0,0,1],[1,0,1,1,0,1,1,1,0,0,0,1],[0,1,1,0,1,1,1,0,0,0,1,1],[1,1,1,1,1,1,1,1,1,1,1,0]];
const GG = BG.map((row, i) => [...Array(12)].map((_, j) => (i === j ? 1 : 0)).concat(row)), HGy = [...Array(12)].map((_, i) => BG.map(r => r[i]).concat([...Array(12)].map((_, j) => (i === j ? 1 : 0))));
const synd = (H, c) => H.reduce((s, row, i) => s | ((row.reduce((a, h, j) => a ^ (h & c[j]), 0)) << i), 0);
const hamTable = new Map(); for (let i = 0; i < 7; i++) { const e = new Array(7).fill(0); e[i] = 1; hamTable.set(synd(HH, e), i); }
let golayTable = null;
function buildGolay() { golayTable = new Map(); const e = new Array(24).fill(0); golayTable.set(0, []);
  for (let a = 0; a < 24; a++) { golayTable.set(synd(HGy, (e.fill(0), e[a] = 1, e)), [a]);
    for (let b = a + 1; b < 24; b++) { e.fill(0); e[a] = e[b] = 1; const s = synd(HGy, e); if (!golayTable.has(s)) golayTable.set(s, [a, b]);
      for (let c = b + 1; c < 24; c++) { e.fill(0); e[a] = e[b] = e[c] = 1; const s3 = synd(HGy, e); if (!golayTable.has(s3)) golayTable.set(s3, [a, b, c]); } } } }
function blockCode(bits, G, k, n, decode, sigma, gauss) {
  const out = new Uint8Array(bits.length); let ch = 0;
  for (let i = 0; i < bits.length; i += k) {
    const m = bits.slice(i, i + k), c = G[0].map((_, j) => G.reduce((a, row, r) => a ^ (row[j] & m[r]), 0));
    const r = c.map(b => ((1 - 2 * b) + sigma * gauss() < 0 ? 1 : 0)); ch += r.reduce((a, b, j) => a + (b !== c[j]), 0);
    const d = decode(r); for (let j = 0; j < k; j++) out[i + j] = d[j];
  }
  return { out, ch };
}
const decHam = (r) => { const s = synd(HH, r); if (s) { const i = hamTable.get(s); if (i !== undefined) r[i] ^= 1; } return r; };
const decGolay = (r) => { const e = golayTable.get(synd(HGy, r)); if (e) e.forEach(i => (r[i] ^= 1)); return r; };
// ---- convolutional k = 7, r = 1/2, generators 171, 133 (octal); soft-decision Viterbi ----
const par = (x) => { x ^= x >> 4; x ^= x >> 2; x ^= x >> 1; return x & 1; };
const NS = 64, P0 = new Int32Array(NS), P1 = new Int32Array(NS), O0 = [], O1 = [];
for (let s = 0; s < NS; s++) { const ns = ((s << 1) & 63); }
(() => { const prev = [...Array(NS)].map(() => []);
  for (let s = 0; s < NS; s++) for (const b of [0, 1]) { const reg = (b << 6) | s, n = reg >> 1; prev[n].push([s, b, [par(reg & 0o171), par(reg & 0o133)]]); }
  for (let n = 0; n < NS; n++) { P0[n] = prev[n][0][0]; P1[n] = prev[n][1][0]; O0[n] = prev[n][0][2]; O1[n] = prev[n][1][2]; } })();
function convCode(bits, sigma, gauss) {
  const n = bits.length + 6, y = new Float32Array(2 * n); let s = 0, ch = 0;
  for (let t = 0; t < n; t++) { const b = t < bits.length ? bits[t] : 0, reg = (b << 6) | s, o = [par(reg & 0o171), par(reg & 0o133)]; s = reg >> 1;
    for (let j = 0; j < 2; j++) { const v = (1 - 2 * o[j]) + sigma * gauss(); y[2 * t + j] = v; ch += (v < 0 ? 1 : 0) !== o[j]; } }
  let pm = new Float64Array(NS).fill(-1e9); pm[0] = 0; const dec = new Uint8Array(n * NS), npm = new Float64Array(NS);
  for (let t = 0; t < n; t++) { const a = y[2 * t], b = y[2 * t + 1];
    for (let k = 0; k < NS; k++) { const m0 = pm[P0[k]] + (1 - 2 * O0[k][0]) * a + (1 - 2 * O0[k][1]) * b, m1 = pm[P1[k]] + (1 - 2 * O1[k][0]) * a + (1 - 2 * O1[k][1]) * b;
      if (m1 > m0) { npm[k] = m1; dec[t * NS + k] = 1; } else { npm[k] = m0; dec[t * NS + k] = 0; } }
    pm.set(npm); }
  let st = 0, best = -Infinity; for (let k = 0; k < NS; k++) if (pm[k] > best) { best = pm[k]; st = k; }
  const out = new Uint8Array(n); for (let t = n - 1; t >= 0; t--) { out[t] = (st >> 5) & 1; st = dec[t * NS + st] ? P1[st] : P0[st]; }
  return { out: out.slice(0, bits.length), ch };
}
export function transmit(img, code, ebn0, seed = 1) {
  const bits = toBits(img), r = prng(seed), gauss = gaussFactory(r), rate = { none: 1, hamming: 4 / 7, golay: 0.5, conv: 0.5 }[code];
  const sigma = Math.sqrt(1 / (2 * rate * 10 ** (ebn0 / 10))); let res;
  if (code === "none") { const out = new Uint8Array(bits.length); let ch = 0; for (let i = 0; i < bits.length; i++) { out[i] = (1 - 2 * bits[i]) + sigma * gauss() < 0 ? 1 : 0; ch += out[i] !== bits[i]; } res = { out, ch, nsym: bits.length }; }
  else if (code === "hamming") res = { ...blockCode(bits, HG, 4, 7, decHam, sigma, gauss), nsym: bits.length * 7 / 4 };
  else if (code === "golay") { if (!golayTable) buildGolay(); res = { ...blockCode(bits, GG, 12, 24, decGolay, sigma, gauss), nsym: bits.length * 2 }; }
  else res = { ...convCode(bits, sigma, gauss), nsym: bits.length * 2 + 12 };
  let errs = 0; for (let i = 0; i < bits.length; i++) errs += res.out[i] !== bits[i];
  return { img: toImg(res.out), ber: errs / bits.length, chBer: res.ch / res.nsym, errs, nbits: bits.length };
}
export function mountECC(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "ec-wrap"), ctl = el("div", "ec-ctl"), row = el("div", "ec-row"), info = el("div", "ec-info"); wrap.append(ctl, row, info); host.append(wrap);
  const l = el("label", "ec-lab"), sp = el("span"), sl = el("input"); sl.type = "range"; Object.assign(sl, { min: -1, max: 9, step: 0.25, value: 3 }); l.append(sp, sl); ctl.append(l);
  const sel = el("select", "ec-sel"); [["hamming", "Hamming (7,4)"], ["golay", "Golay (24,12)"], ["conv", "convolutional + Viterbi"]].forEach(([v, t]) => { const o = el("option", null, t); o.value = v; sel.append(o); }); sel.value = "conv"; ctl.append(sel);
  const bNew = el("button", "ec-btn", "New noise"); ctl.append(bNew);
  const panels = [0, 1, 2].map(() => { const f = el("figure", "ec-fig"), cv = el("canvas", "ec-canvas"), cap = el("figcaption"); cv.width = N; cv.height = N; f.append(cv, cap); row.append(f); return [cv, cap]; });
  const orig = planetImage(); let seed = 1;
  const paint = (cv, img) => { const ctx = cv.getContext("2d"), id = ctx.createImageData(N, N); for (let i = 0; i < N * N; i++) { id.data[4 * i] = id.data[4 * i + 1] = id.data[4 * i + 2] = img[i]; id.data[4 * i + 3] = 255; } ctx.putImageData(id, 0, 0); };
  function draw() {
    const e = +sl.value; sp.textContent = `Eb/N0 = ${e.toFixed(2)} dB`;
    const a = transmit(orig, "none", e, seed), b = transmit(orig, sel.value, e, seed + 7);
    paint(panels[0][0], orig); panels[0][1].textContent = "sent";
    paint(panels[1][0], a.img); panels[1][1].innerHTML = `uncoded: ${a.errs.toLocaleString()} bit errors`;
    paint(panels[2][0], b.img); panels[2][1].innerHTML = `${sel.options[sel.selectedIndex].text}: ${b.errs.toLocaleString()} bit errors`;
    info.innerHTML = `${a.nbits.toLocaleString()} bits sent. Raw channel error rate: uncoded ${(a.chBer * 100).toFixed(2)}%, coded ${(b.chBer * 100).toFixed(2)}% per symbol ` +
      `(each coded symbol gets less energy, so more of them flip). After decoding: <b>${(b.ber * 100).toFixed(3)}%</b> against <b>${(a.ber * 100).toFixed(3)}%</b> uncoded.`;
  }
  sl.oninput = draw; sel.onchange = draw; bNew.onclick = () => { seed += 13; draw(); };
  draw();
}
