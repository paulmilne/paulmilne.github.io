// Counting points on elliptic curves modulo primes: the Hasse bound (the Riemann Hypothesis for these curves)
// and the Sato–Tate distribution, which is the Haar measure of a symmetry group.
const CURVES = [
  {id: "nocm", name: "y² = x³ + x + 1", a: 1, b: 1, bad: [2, 31], note: "No complex multiplication. Its Frobenius angles follow the Sato–Tate law: the distribution of rotation angles in the group SU(2)."},
  {id: "cm", name: "y² = x³ − x", a: -1, b: 0, bad: [2], note: "Complex multiplication by i. For primes p ≡ 3 (mod 4), a(p) is exactly 0; the rest follow the arcsine law. The symmetry group is the normaliser of a circle inside SU(2)."}
];
function primes(n) { const s = new Uint8Array(n + 1), out = []; for (let i = 2; i <= n; i++) { if (!s[i]) { out.push(i); for (let j = i * i; j <= n; j += i) s[j] = 1; } } return out; }
function ap(p, a, b) {
  const sq = new Int8Array(p).fill(-1); sq[0] = 0; for (let y = 1; y < p; y++) sq[(y * y) % p] = 1;
  let s = 0; const A = ((a % p) + p) % p, B = ((b % p) + p) % p;
  for (let x = 0; x < p; x++) { const v = (((x * x) % p) * x + A * x + B) % p; s += sq[v]; }
  return -s; // a(p) = p + 1 - #E(F_p)
}
export function mount(host, {Plot, htl}) {
  const cache = {}; let cur = "nocm", lim = 20000;
  const root = htl.html`<div class="rh-panel"><div class="rh-btns"></div><div class="rh-grid"><div class="rh-a"></div><div class="rh-b"></div></div><div class="rh-note"></div></div>`;
  const btns = root.querySelector(".rh-btns"), A = root.querySelector(".rh-a"), B = root.querySelector(".rh-b"), note = root.querySelector(".rh-note");
  const cb = CURVES.map(c => { const b = htl.html`<button class="rh-b1">${c.name}</button>`; b.onclick = () => { cur = c.id; draw(); }; btns.append(b); return [c.id, b]; });
  const lims = [1000, 5000, 20000].map(L => { const b = htl.html`<button class="rh-b1">primes up to ${L.toLocaleString("en-GB")}</button>`; b.onclick = () => { lim = L; draw(); }; btns.append(b); return [L, b]; });
  function data(c) {
    if (!cache[c.id]) { const ps = primes(20000).filter(p => !c.bad.includes(p)); cache[c.id] = ps.map(p => { const a = ap(p, c.a, c.b); return {p, a, x: a / (2 * Math.sqrt(p))}; }); }
    return cache[c.id].filter(d => d.p <= lim);
  }
  function draw() {
    cb.forEach(([id, b]) => b.classList.toggle("on", id === cur)); lims.forEach(([L, b]) => b.classList.toggle("on", L === lim));
    const c = CURVES.find(k => k.id === cur), d = data(c), maxP = lim;
    const bound = Array.from({length: 200}, (_, i) => { const p = 2 + i * (maxP - 2) / 199; return {p, u: 2 * Math.sqrt(p), l: -2 * Math.sqrt(p)}; });
    A.innerHTML = ""; B.innerHTML = "";
    A.append(htl.html`<h4>a(p) for each prime, with the bound ±2√p</h4>`);
    A.append(Plot.plot({width: 340, height: 260, marginLeft: 46, x: {label: "p", domain: [0, maxP]}, y: {label: "a(p)", grid: true},
      marks: [Plot.areaY(bound, {x: "p", y1: "l", y2: "u", fill: "#2a9d8f", fillOpacity: 0.08}), Plot.line(bound, {x: "p", y: "u", stroke: "#2a9d8f"}), Plot.line(bound, {x: "p", y: "l", stroke: "#2a9d8f"}),
        Plot.dot(d, {x: "p", y: "a", r: d.length > 1500 ? 0.9 : 1.6, fill: "#e76f51", fillOpacity: 0.7})]}));
    const nb = 24, bins = new Array(nb).fill(0); for (const r of d) { const k = Math.min(nb - 1, Math.max(0, Math.floor((r.x + 1) / 2 * nb))); bins[k]++; }
    const hist = bins.map((n, k) => ({x1: -1 + 2 * k / nb, x2: -1 + 2 * (k + 1) / nb, y: n / d.length / (2 / nb)}));
    const xs = Array.from({length: 199}, (_, i) => -0.995 + i * 0.01);
    const dens = cur === "nocm" ? xs.map(x => ({x, y: 2 / Math.PI * Math.sqrt(1 - x * x)})) : xs.map(x => ({x, y: 0.5 / (Math.PI * Math.sqrt(1 - x * x))}));
    const zeroFrac = d.filter(r => r.a === 0).length / d.length;
    B.append(htl.html`<h4>a(p) / 2√p: histogram against the predicted law</h4>`);
    B.append(Plot.plot({width: 340, height: 260, marginLeft: 40, x: {domain: [-1, 1], label: "a(p) / 2√p"}, y: {label: "density", domain: [0, 1.6], grid: true},
      marks: [Plot.rectY(hist, {x1: "x1", x2: "x2", y: "y", fill: "#e76f51", fillOpacity: 0.55, inset: 0.5}), Plot.line(dens, {x: "x", y: "y", stroke: "#264653", strokeWidth: 2.2})]}));
    note.innerHTML = `<b>${c.name}.</b> ${c.note} ${d.length.toLocaleString("en-GB")} primes; largest |a(p)|/2√p = ${Math.max(...d.map(r => Math.abs(r.x))).toFixed(4)} (the Hasse bound says it is always below 1)${cur === "cm" ? `; a(p) = 0 for ${(zeroFrac * 100).toFixed(1)}% of primes, shown as the spike at 0 (the curve is the law for the other half)` : ""}.`;
  }
  host.append(root); draw();
}
