// Interactives for the automorphic forms explainer: the modular tiling, theta series and sums of squares,
// and Ramanujan's tau following the Sato–Tate law.

// ---------- 1. The modular group tiles the upper half-plane ----------
export function mountTiling(host, {htl}) {
  const mul = (A, B) => [A[0] * B[0] + A[1] * B[2], A[0] * B[1] + A[1] * B[3], A[2] * B[0] + A[3] * B[2], A[2] * B[1] + A[3] * B[3]];
  const norm = (M) => (M[2] < 0 || (M[2] === 0 && M[3] < 0)) ? M.map(v => -v) : M;
  const S = [0, -1, 1, 0], T = [1, 1, 0, 1], Ti = [1, -1, 0, 1];
  const seen = new Map(), tiles = []; let frontier = [[1, 0, 0, 1]]; seen.set("1,0,0,1", 0); tiles.push({M: [1, 0, 0, 1], par: 0});
  for (let L = 1; L <= 14; L++) {
    const nf = [];
    for (const M of frontier) for (const G of [S, T, Ti]) { const N = norm(mul(M, G)), k = N.join(","); if (!seen.has(k) && Math.max(...N.map(Math.abs)) <= 30) { seen.set(k, L); tiles.push({M: N, par: L % 2}); nf.push(N); } }
    frontier = nf;
  }
  const mob = (M, x, y) => { const [a, b, c, d] = M, nr = (a * x + b) * (c * x + d) + a * c * y * y, den = (c * x + d) ** 2 + (c * y) ** 2; return [nr / den, y / den]; };
  const F = []; for (let i = 0; i <= 40; i++) { const t = Math.PI * (2 / 3 - i / 120); F.push([Math.cos(t), Math.sin(t)]); }
  const ys = Array.from({length: 60}, (_, i) => Math.sqrt(3) / 2 * Math.pow(400 / (Math.sqrt(3) / 2), i / 59));
  ys.forEach(y => F.push([0.5, y])); ys.slice().reverse().forEach(y => F.push([-0.5, y]));
  let pt = null;
  const root = htl.html`<div class="af-panel"><canvas class="af-cv"></canvas><div class="af-note">Click anywhere in the upper half-plane. The steps move the point into the shaded fundamental domain using only z ↦ z + 1 and z ↦ −1/z.</div></div>`;
  const cv = root.querySelector("canvas"), note = root.querySelector(".af-note");
  const X0 = -2.2, X1 = 2.2, Y1 = 1.9;
  function draw() {
    const W = cv.clientWidth || 600, H = Math.round(W * Y1 / (X1 - X0)), dpr = window.devicePixelRatio || 1;
    cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + "px";
    const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
    const P = (x, y) => [(x - X0) / (X1 - X0) * W, H - y / Y1 * H];
    for (const t of tiles) {
      const pts = F.map(([x, y]) => mob(t.M, x, y)); if (Math.max(...pts.map(p => p[1])) < 0.004) continue;
      c.beginPath(); pts.forEach(([x, y], i) => { const [u, v] = P(x, y); i ? c.lineTo(u, v) : c.moveTo(u, v); }); c.closePath();
      const home = t.M.join(",") === "1,0,0,1";
      c.fillStyle = home ? "#e9c46a" : (t.par ? "#2a9d8f33" : "#e76f5122"); c.fill(); c.strokeStyle = "rgba(80,80,80,0.35)"; c.lineWidth = 0.6; c.stroke();
    }
    c.strokeStyle = "#555"; c.lineWidth = 1; c.beginPath(); c.moveTo(0, H - 0.5); c.lineTo(W, H - 0.5); c.stroke();
    c.fillStyle = "#555"; c.font = "11px system-ui"; c.textAlign = "center";
    for (let k = -2; k <= 2; k++) { const [u] = P(k, 0); c.fillText(String(k), u, H - 4); }
    const [ui, vi] = P(0, 1); c.fillText("i", ui + 8, vi - 4);
    if (pt) {
      let [x, y] = pt; const steps = [[x, y]], log = [];
      for (let k = 0; k < 40; k++) { const n = Math.round(x); if (n) { x -= n; steps.push([x, y]); log.push(`z ↦ z ${n > 0 ? "−" : "+"} ${Math.abs(n)}`); }
        if (x * x + y * y < 1 - 1e-12) { const r = x * x + y * y; x = -x / r; y = y / r; steps.push([x, y]); log.push("z ↦ −1/z"); } else break; }
      c.strokeStyle = "#264653"; c.lineWidth = 1.6; c.beginPath(); steps.forEach(([a, b], i) => { const [u, v] = P(a, Math.min(b, Y1 * 1.2)); i ? c.lineTo(u, v) : c.moveTo(u, v); }); c.stroke();
      steps.forEach(([a, b], i) => { const [u, v] = P(a, Math.min(b, Y1 * 1.2)); c.fillStyle = i === 0 ? "#e76f51" : i === steps.length - 1 ? "#264653" : "#888"; c.beginPath(); c.arc(u, v, i === 0 || i === steps.length - 1 ? 5 : 3, 0, 7); c.fill(); });
      note.innerHTML = `Start at z = ${pt[0].toFixed(3)} + ${pt[1].toFixed(3)}i. ${log.length ? log.join(", then ") + "." : "Already in the fundamental domain."} End at ${x.toFixed(3)} + ${y.toFixed(3)}i, inside the shaded region.`;
    }
  }
  cv.addEventListener("click", (e) => { const r = cv.getBoundingClientRect(); const x = X0 + (e.clientX - r.left) / r.width * (X1 - X0), y = (1 - (e.clientY - r.top) / r.height) * Y1; if (y > 0.01) { pt = [x, y]; draw(); } });
  host.append(root); requestAnimationFrame(() => { pt = [1.37, 0.12]; draw(); });
  window.addEventListener("resize", draw);
}

// ---------- 2. Theta series count sums of squares ----------
export function mountSquares(host, {Plot, htl}) {
  const N = 40;
  const theta = new Array(N + 1).fill(0); theta[0] = 1; for (let m = 1; m * m <= N; m++) theta[m * m] += 2;
  const mulS = (a, b) => { const c = new Array(N + 1).fill(0); for (let i = 0; i <= N; i++) if (a[i]) for (let j = 0; i + j <= N; j++) c[i + j] += a[i] * b[j]; return c; };
  const pow = (k) => { let r = new Array(N + 1).fill(0); r[0] = 1; for (let i = 0; i < k; i++) r = mulS(r, theta); return r; };
  const divs = (n) => { const d = []; for (let i = 1; i <= n; i++) if (n % i === 0) d.push(i); return d; };
  const F = {
    2: {name: "two squares", f: n => 4 * divs(n).reduce((s, d) => s + (d % 4 === 1 ? 1 : d % 4 === 3 ? -1 : 0), 0), tex: "r₂(n) = 4 × (number of divisors ≡ 1 mod 4 − number ≡ 3 mod 4)", who: "Fermat, Euler, Jacobi"},
    4: {name: "four squares", f: n => 8 * divs(n).filter(d => d % 4).reduce((s, d) => s + d, 0), tex: "r₄(n) = 8 × (sum of the divisors of n not divisible by 4)", who: "Jacobi, 1834"},
    8: {name: "eight squares", f: n => 16 * divs(n).reduce((s, d) => s + ((n + d) % 2 ? -1 : 1) * d ** 3, 0), tex: "r₈(n) = 16 × Σ (−1)^(n+d) d³ over divisors d of n", who: "Jacobi"}
  };
  let k = 4;
  const root = htl.html`<div class="af-panel"><div class="af-btns"></div><div class="af-plot"></div><div class="af-note"></div></div>`;
  const btns = root.querySelector(".af-btns"), P = root.querySelector(".af-plot"), note = root.querySelector(".af-note");
  const bs = [2, 4, 8].map(K => { const b = htl.html`<button class="af-b">${F[K].name}</button>`; b.onclick = () => { k = K; draw(); }; btns.append(b); return [K, b]; });
  function draw() {
    bs.forEach(([K, b]) => b.classList.toggle("on", K === k));
    const c = pow(k), rows = []; for (let n = 1; n <= N; n++) rows.push({n, count: c[n], formula: F[k].f(n)});
    const ok = rows.every(r => r.count === r.formula);
    P.innerHTML = "";
    P.append(Plot.plot({width: 620, height: 250, marginLeft: 50, x: {label: "n", tickFormat: d => d % 5 ? "" : d}, y: {label: `ways to write n as a sum of ${k} squares`, grid: true},
      marks: [Plot.barY(rows, {x: "n", y: "count", fill: "#2a9d8f", fillOpacity: 0.6, tip: true, title: r => `n = ${r.n}: ${r.count} ways (coefficient of qⁿ in θᵏ); formula gives ${r.formula}`}), Plot.dot(rows, {x: "n", y: "formula", fill: "#e76f51", r: 3.5})]}));
    note.innerHTML = `Bars: coefficients of θ(q)<sup>${k}</sup>, which count every way of writing n as a sum of ${k} squares (signs and order matter). Dots: <b>${F[k].tex}</b> (${F[k].who}). ${ok ? "They agree for every n up to " + N + "." : ""}`;
  }
  host.append(root); draw();
}

// ---------- 3. Ramanujan's tau and the Sato–Tate law ----------
export async function mountTau(host, {Plot, htl, url}) {
  const data = await (await fetch(url)).json();
  let lim = 20000;
  const root = htl.html`<div class="af-panel"><div class="af-btns"></div><div class="af-grid"><div class="af-a"></div><div class="af-b2"></div></div><div class="af-note"></div></div>`;
  const btns = root.querySelector(".af-btns"), A = root.querySelector(".af-a"), B = root.querySelector(".af-b2"), note = root.querySelector(".af-note");
  const bs = [200, 2000, 20000].map(L => { const b = htl.html`<button class="af-b">primes up to ${L.toLocaleString("en-GB")}</button>`; b.onclick = () => { lim = L; draw(); }; btns.append(b); return [L, b]; });
  function draw() {
    bs.forEach(([L, b]) => b.classList.toggle("on", L === lim));
    const d = data.p.map((p, i) => ({p, x: data.x[i]})).filter(r => r.p <= lim);
    const nb = 24, bins = new Array(nb).fill(0); for (const r of d) bins[Math.min(nb - 1, Math.floor((r.x + 1) / 2 * nb))]++;
    const hist = bins.map((n, k) => ({x1: -1 + 2 * k / nb, x2: -1 + 2 * (k + 1) / nb, y: n / d.length / (2 / nb)}));
    const semi = Array.from({length: 199}, (_, i) => { const x = -0.995 + i * 0.01; return {x, y: 2 / Math.PI * Math.sqrt(1 - x * x)}; });
    A.innerHTML = ""; B.innerHTML = "";
    A.append(htl.html`<h4>τ(p) / 2p<sup>11/2</sup> for each prime</h4>`);
    A.append(Plot.plot({width: 330, height: 250, marginLeft: 40, x: {label: "p", type: lim > 500 ? "log" : "linear"}, y: {domain: [-1.05, 1.05], grid: true, label: null},
      marks: [Plot.ruleY([-1, 1], {stroke: "#2a9d8f", strokeDasharray: "4,3"}), Plot.dot(d, {x: "p", y: "x", r: d.length > 1000 ? 1 : 2, fill: "#e76f51", fillOpacity: 0.7})]}));
    B.append(htl.html`<h4>Histogram against the semicircle</h4>`);
    B.append(Plot.plot({width: 330, height: 250, marginLeft: 40, x: {domain: [-1, 1], label: "τ(p) / 2p^(11/2)"}, y: {domain: [0, 1.4], grid: true, label: "density"},
      marks: [Plot.rectY(hist, {x1: "x1", x2: "x2", y: "y", fill: "#e76f51", fillOpacity: 0.55, inset: 0.5}), Plot.line(semi, {x: "x", y: "y", stroke: "#264653", strokeWidth: 2.2})]}));
    note.innerHTML = `${d.length.toLocaleString("en-GB")} primes. Every value lies inside ±1, which is Deligne's 1974 proof of Ramanujan's conjecture |τ(p)| ≤ 2p<sup>11/2</sup>; the largest here is ${Math.max(...d.map(r => Math.abs(r.x))).toFixed(4)}. The distribution is the semicircle of SU(2), the Sato–Tate law for Δ, proved in 2011. First values: τ(1), τ(2), … = ${data.first.slice(0, 10).join(", ")}, …`;
  }
  host.append(root); draw();
}
