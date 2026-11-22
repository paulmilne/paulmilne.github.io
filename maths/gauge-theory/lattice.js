// Compact U(1) lattice gauge theory in two dimensions. Each link carries an angle θ (a group element e^{iθ});
// each plaquette's angle is the lattice curvature. Monte Carlo (Metropolis) at coupling β, Wilson loops measured
// and compared with the exact two-dimensional result <W> = (I1(β)/I0(β))^area: an area law, i.e. confinement.
const L = 24;
function I(n, x) { let s = 0, term = Math.pow(x / 2, n); let fn = 1; for (let j = 2; j <= n; j++) fn *= j; term /= fn; for (let k = 0; k < 60; k++) { s += term; term *= (x * x / 4) / ((k + 1) * (k + 1 + n)); } return s; }
export function mount(host, {Plot, htl}) {
  const BETAS = [0.5, 1, 2, 4];
  let beta = 1, sweeps = 0, acc = {}, raf, R = 1;
  const th = new Float64Array(L * L * 2); // link (x,y,mu)
  const idx = (x, y, mu) => (((x + L) % L) * L + ((y + L) % L)) * 2 + mu;
  const plaq = (x, y) => th[idx(x, y, 0)] + th[idx(x + 1, y, 1)] - th[idx(x, y + 1, 0)] - th[idx(x, y, 1)];
  const rnd = (() => { let a = 12345; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();
  function reset() { for (let i = 0; i < th.length; i++) th[i] = (rnd() * 2 - 1) * Math.PI; sweeps = 0; acc = {}; }
  function sweep() {
    for (let x = 0; x < L; x++) for (let y = 0; y < L; y++) for (let mu = 0; mu < 2; mu++) {
      const i = idx(x, y, mu), old = th[i];
      const pl = mu === 0 ? [[x, y], [x, y - 1]] : [[x, y], [x - 1, y]];
      const S = () => pl.reduce((s, [a, b]) => s - beta * Math.cos(plaq(a, b)), 0);
      const s0 = S(); th[i] = old + (rnd() * 2 - 1) * 1.6; const s1 = S();
      if (s1 > s0 && rnd() > Math.exp(s0 - s1)) th[i] = old;
    }
    sweeps++;
  }
  function wilson(r, t) { let sc = 0, ss = 0; for (let x = 0; x < L; x++) for (let y = 0; y < L; y++) { let a = 0; for (let i = 0; i < r; i++) for (let j = 0; j < t; j++) a += plaq(x + i, y + j); sc += Math.cos(a); } return sc / (L * L); }
  function measure() { if (sweeps < 30) return; for (let r = 1; r <= 4; r++) for (let t = r; t <= 4; t++) { const k = `${r}x${t}`; acc[k] = acc[k] || {s: 0, n: 0, A: r * t}; acc[k].s += wilson(r, t); acc[k].n++; } }
  const root = htl.html`<div class="gt-panel"><div class="gt-btns"><span class="gt-lab">Coupling β = 1/g²:</span></div><div class="gt-grid"><div><canvas class="gt-lat"></canvas><div class="gt-cap"></div></div><div class="gt-plot"></div></div><div class="gt-note"></div></div>`;
  const btns = root.querySelector(".gt-btns"), cv = root.querySelector("canvas"), cap = root.querySelector(".gt-cap"), P = root.querySelector(".gt-plot"), note = root.querySelector(".gt-note");
  const bs = BETAS.map(b => { const e = htl.html`<button class="gt-b">${b}</button>`; e.onclick = () => { beta = b; reset(); upd(); }; btns.append(e); return e; });
  function upd() { bs.forEach((e, i) => e.classList.toggle("on", BETAS[i] === beta)); }
  function drawLat() {
    const W = cv.clientWidth || 300, dpr = window.devicePixelRatio || 1; if (cv.width !== W * dpr) { cv.width = W * dpr; cv.height = W * dpr; cv.style.height = W + "px"; }
    const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); const s = W / L;
    for (let x = 0; x < L; x++) for (let y = 0; y < L; y++) { let p = plaq(x, y); p = Math.atan2(Math.sin(p), Math.cos(p)); const v = Math.abs(p) / Math.PI;
      c.fillStyle = `hsl(${p > 0 ? 12 : 190}, 70%, ${95 - v * 55}%)`; c.fillRect(x * s, (L - 1 - y) * s, s + 0.5, s + 0.5); }
    cap.textContent = `Plaquette angles (the lattice field strength) after ${sweeps} sweeps; white = no curvature`;
  }
  function drawPlot() {
    const ratio = I(1, beta) / I(0, beta), sigma = -Math.log(ratio);
    const pts = Object.values(acc).filter(a => a.n > 0 && Math.pow(ratio, a.A) > 3 / Math.sqrt(a.n * L * L)).map(a => ({A: a.A, W: a.s / a.n})).filter(p => p.W > 0);
    const exact = Array.from({length: 17}, (_, i) => ({A: i, W: Math.pow(ratio, i)})).filter(p => p.W > 1e-6);
    P.innerHTML = "";
    P.append(Plot.plot({width: 330, height: 280, marginLeft: 50, x: {label: "loop area (plaquettes)", domain: [0, 16]}, y: {type: "log", label: "Wilson loop ⟨W⟩", domain: [1e-5, 1], grid: true, ticks: [1, 0.1, 0.01, 0.001, 1e-4, 1e-5], tickFormat: d => d >= 0.001 ? String(d) : d.toExponential(0)},
      marks: [Plot.line(exact, {x: "A", y: "W", stroke: "#264653", strokeWidth: 2}), Plot.dot(pts, {x: "A", y: "W", fill: "#e76f51", r: 4, tip: true})]}));
    P.append(htl.html`<p class="gt-stat">String tension σ = −ln(I₁(β)/I₀(β)) = <b>${sigma.toFixed(3)}</b> per plaquette. Straight line on a log scale = area law = confinement.</p>`);
  }
  let frame = 0, seen = false;
  function loop() {
    if (!root.isConnected) { if (seen) return; raf = requestAnimationFrame(loop); return; } seen = true;
    const r = root.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight && sweeps < 4000) { for (let k = 0; k < 3; k++) { sweep(); if (sweeps % 2 === 0) measure(); } frame++; drawLat(); if (frame % 15 === 0) drawPlot(); }
    raf = requestAnimationFrame(loop);
  }
  note.innerHTML = "Red dots: Monte Carlo averages for loops from 1×1 to 4×4. Larger loops appear as the statistics become good enough to measure them, since their values are tiny. Small β is strong coupling: big curvature everywhere and a steep line (strong confinement). Large β is weak coupling: the field is nearly smooth and the line is shallow, but in two dimensions it is never flat, so charges are always confined.";
  host.append(root); reset(); upd(); drawLat(); drawPlot(); loop();
}
