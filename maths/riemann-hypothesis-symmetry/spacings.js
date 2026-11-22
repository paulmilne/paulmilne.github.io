// Spacings between consecutive zeros of the Riemann zeta function, compared with random matrices (GUE) and with
// random uncorrelated points (Poisson). The zeros are computed, not sampled.
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export async function mount(host, {Plot, htl, url}) {
  const zeros = await (await fetch(url)).json();
  // unfold: mean spacing at height t is 2π / log(t / 2π)
  const unf = []; for (let i = 0; i + 1 < zeros.length; i++) unf.push((zeros[i + 1] - zeros[i]) * Math.log(zeros[i] / (2 * Math.PI)) / (2 * Math.PI));
  const R = mulberry(3), pois = Array.from({length: unf.length}, () => -Math.log(1 - R()));
  const sets = {zeta: {name: `Zeta zeros (first ${zeros.length.toLocaleString("en-GB")})`, s: unf, col: "#e76f51"}, poisson: {name: "Random uncorrelated points", s: pois, col: "#6f7ddc"}};
  let cur = "zeta";
  const root = htl.html`<div class="rh-panel"><div class="rh-btns"></div><div class="rh-grid"><div class="rh-a"></div><div class="rh-b"></div></div><div class="rh-note"></div></div>`;
  const btns = root.querySelector(".rh-btns"), A = root.querySelector(".rh-a"), B = root.querySelector(".rh-b"), note = root.querySelector(".rh-note");
  const bs = Object.entries(sets).map(([k, v]) => { const b = htl.html`<button class="rh-b1">${v.name}</button>`; b.onclick = () => { cur = k; draw(); }; btns.append(b); return [k, b]; });
  const xs = Array.from({length: 121}, (_, i) => i * 0.025);
  const gue = xs.map(s => ({s, y: 32 / Math.PI ** 2 * s * s * Math.exp(-4 * s * s / Math.PI), k: "GUE (random Hermitian matrices)"}));
  const poi = xs.map(s => ({s, y: Math.exp(-s), k: "Poisson (no correlation)"}));
  const goe = xs.map(s => ({s, y: Math.PI / 2 * s * Math.exp(-Math.PI * s * s / 4), k: "GOE (time-reversal symmetric, like nuclei)"}));
  function draw() {
    bs.forEach(([k, b]) => b.classList.toggle("on", k === cur));
    const S = sets[cur].s, nb = 30, w = 3 / nb, bins = new Array(nb).fill(0); for (const s of S) { const k = Math.floor(s / w); if (k < nb) bins[k]++; }
    const hist = bins.map((n, k) => ({x1: k * w, x2: (k + 1) * w, y: n / S.length / w}));
    const small = S.filter(s => s < 0.25).length / S.length;
    A.innerHTML = ""; B.innerHTML = "";
    A.append(htl.html`<h4>Normalised gaps between neighbours</h4>`);
    A.append(Plot.plot({width: 360, height: 290, marginLeft: 40, x: {label: "gap / mean gap", domain: [0, 3]}, y: {label: "density", domain: [0, 1.15], grid: true},
      color: {domain: ["GUE (random Hermitian matrices)", "GOE (time-reversal symmetric, like nuclei)", "Poisson (no correlation)"], range: ["#264653", "#2a9d8f", "#999"], legend: true},
      marks: [Plot.rectY(hist, {x1: "x1", x2: "x2", y: "y", fill: sets[cur].col, fillOpacity: 0.55, inset: 0.5}), Plot.line(poi, {x: "s", y: "y", stroke: "k", strokeDasharray: "4,3", strokeWidth: 1.8}), Plot.line(goe, {x: "s", y: "y", stroke: "k", strokeWidth: 1.8, strokeDasharray: "1.5,2.5"}), Plot.line(gue, {x: "s", y: "y", stroke: "k", strokeWidth: 2.4})]}));
    const N = 60, start = cur === "zeta" ? 0 : 0, pts = []; let acc = 0; for (let i = 0; i < N; i++) { pts.push(acc); acc += S[start + i]; }
    B.append(htl.html`<h4>The first ${N} points, laid out with their gaps</h4>`);
    B.append(Plot.plot({width: 320, height: 120, marginLeft: 10, marginRight: 10, x: {label: null, ticks: []}, y: {axis: null, domain: [-1, 1]},
      marks: [Plot.ruleY([0], {stroke: "#bbb"}), Plot.tickX(pts, {x: d => d, stroke: sets[cur].col, strokeWidth: 2})]}));
    B.append(htl.html`<p class="rh-stat">Gaps smaller than a quarter of the mean: <b>${(small * 100).toFixed(1)}%</b> (GUE predicts about 1.6%, GOE 4.8% and Poisson 22%; at these low heights the zeros are even more rigid than the GUE limit).</p>`);
    note.innerHTML = cur === "zeta" ? "The zeros repel: very small gaps are rare, as for the eigenvalues of a large random Hermitian matrix, and unlike points scattered at random. Gaps are scaled by the local mean spacing 2π / log(t/2π)." : "Points scattered independently at random clump together: small gaps are the most common of all.";
  }
  host.append(root); draw();
}
