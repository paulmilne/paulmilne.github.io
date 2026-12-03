// Flip a biased coin. Three observers score their surprise: one who knows the true bias, one who is fixed on a wrong bias q,
// and one who learns (Laplace's rule of succession). Their running average surprise tends to H(p), H(p) + D(p||q), and H(p).
const log2 = (x) => Math.log(x) / Math.LN2;
const h2 = (p) => (p <= 0 || p >= 1) ? 0 : -(p * log2(p) + (1 - p) * log2(1 - p));
const kl2 = (p, q) => (p > 0 ? p * log2(p / q) : 0) + (p < 1 ? (1 - p) * log2((1 - p) / (1 - q)) : 0);
export function mountSurprise(host) {
  host.innerHTML = `
  <div class="sp-wrap">
    <div class="sp-ctl">
      <label>true P(heads) p = <input class="sp-p" type="range" min="0.02" max="0.98" step="0.01" value="0.2"> <b class="sp-pv"></b></label>
      <label>fixed observer's belief q = <input class="sp-q" type="range" min="0.02" max="0.98" step="0.01" value="0.5"> <b class="sp-qv"></b></label>
      <div><button class="sp-1">Flip 1</button> <button class="sp-100">Flip 100</button> <button class="sp-1000">Flip 1000</button> <button class="sp-r">Reset</button></div>
      <div class="sp-stats"></div>
    </div>
    <canvas class="sp-cv" width="640" height="300"></canvas>
  </div>`;
  const $ = (c) => host.querySelector(c), cv = $(".sp-cv"), ctx = cv.getContext("2d");
  let flips = [], know = [], fixed = [], learn = [], heads = 0, sk = 0, sf = 0, sl = 0, bayesTotal = 0;
  const reset = () => { flips = []; know = []; fixed = []; learn = []; heads = 0; sk = sf = sl = bayesTotal = 0; draw(); };
  function lbeta(a, b) { return lgamma(a) + lgamma(b) - lgamma(a + b); }
  function lgamma(z) { // Lanczos
    const g = 7, c = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61571892, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
    if (z < 0.5) return Math.log(Math.PI / Math.sin(Math.PI * z)) - lgamma(1 - z);
    z -= 1; let x = c[0]; for (let i = 1; i < g + 2; i++) x += c[i] / (z + i);
    const t = z + g + 0.5; return 0.5 * Math.log(2 * Math.PI) + (z + 0.5) * Math.log(t) - t + Math.log(x);
  }
  function flip(n) {
    const p = +$(".sp-p").value, q = +$(".sp-q").value;
    for (let i = 0; i < n; i++) {
      const x = Math.random() < p, t = flips.length, a = heads + 1, b = t - heads + 1, pl = a / (a + b);
      sk += -log2(x ? p : 1 - p); sf += -log2(x ? q : 1 - q); sl += -log2(x ? pl : 1 - pl);
      // Bayesian surprise of the learner: KL(Beta(a', b') || Beta(a, b)) in bits, via the closed form for one observation
      const a1 = a + (x ? 1 : 0), b1 = b + (x ? 0 : 1);
      const kl = (lbeta(a, b) - lbeta(a1, b1) + (a1 - a) * dig(a1) + (b1 - b) * dig(b1) + (a - a1 + b - b1) * dig(a1 + b1)) / Math.LN2;
      bayesTotal += kl;
      flips.push(x); if (x) heads++;
      const m = flips.length; know.push(sk / m); fixed.push(sf / m); learn.push(sl / m);
    }
    draw();
  }
  function dig(x) { let r = 0; while (x < 6) { r -= 1 / x; x += 1; } const f = 1 / (x * x);
    return r + Math.log(x) - 0.5 / x - f * (1 / 12 - f * (1 / 120 - f * (1 / 252 - f * (1 / 240 - f / 132)))); }
  function draw() {
    const p = +$(".sp-p").value, q = +$(".sp-q").value, H = h2(p), D = kl2(p, q);
    $(".sp-pv").textContent = p.toFixed(2); $(".sp-qv").textContent = q.toFixed(2);
    const n = flips.length;
    $(".sp-stats").innerHTML = `
      <div>flips: <b>${n}</b>, heads: ${heads}</div>
      <div><span style="color:#1f5fa8">■</span> knows p: ${n ? know[n - 1].toFixed(3) : "–"} bits/flip → H(p) = ${H.toFixed(3)}</div>
      <div><span style="color:#d9622b">■</span> fixed on q: ${n ? fixed[n - 1].toFixed(3) : "–"} → H(p) + D(p‖q) = ${(H + D).toFixed(3)}</div>
      <div><span style="color:#2e8b57">■</span> learns: ${n ? learn[n - 1].toFixed(3) : "–"} → H(p), with a regret of about ½log₂n / n</div>
      <div>learner's total Bayesian surprise: <b>${bayesTotal.toFixed(2)}</b> bits (≈ information gained about p)</div>`;
    const W = cv.width, Ht = cv.height, pad = 40; ctx.clearRect(0, 0, W, Ht);
    const ymax = Math.max(1.2, H + D + 0.3), N = Math.max(10, n);
    const X = (i) => pad + (W - pad - 10) * Math.log(i + 1) / Math.log(N + 1), Y = (v) => Ht - pad + (-(Ht - pad - 10)) * Math.min(v, ymax) / ymax;
    ctx.strokeStyle = "#ccc"; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(pad, 10); ctx.lineTo(pad, Ht - pad); ctx.lineTo(W - 10, Ht - pad); ctx.stroke();
    ctx.fillStyle = "#555"; ctx.font = "11px sans-serif";
    for (let v = 0; v <= ymax; v += 0.5) { ctx.fillText(v.toFixed(1), 8, Y(v) + 4); }
    ctx.fillText("flips (log scale)", W / 2 - 40, Ht - 12); ctx.save(); ctx.translate(12, Ht / 2 + 60); ctx.rotate(-Math.PI / 2); ctx.restore();
    const hline = (v, col) => { ctx.setLineDash([5, 4]); ctx.strokeStyle = col; ctx.beginPath(); ctx.moveTo(pad, Y(v)); ctx.lineTo(W - 10, Y(v)); ctx.stroke(); ctx.setLineDash([]); };
    hline(H, "#1f5fa8"); hline(H + D, "#d9622b");
    const line = (arr, col) => { if (!arr.length) return; ctx.strokeStyle = col; ctx.lineWidth = 1.6; ctx.beginPath();
      arr.forEach((v, i) => i ? ctx.lineTo(X(i + 1), Y(v)) : ctx.moveTo(X(1), Y(v))); ctx.stroke(); };
    line(fixed, "#d9622b"); line(learn, "#2e8b57"); line(know, "#1f5fa8");
  }
  $(".sp-1").onclick = () => flip(1); $(".sp-100").onclick = () => flip(100); $(".sp-1000").onclick = () => flip(1000);
  $(".sp-r").onclick = reset; $(".sp-p").oninput = reset; $(".sp-q").oninput = reset;
  reset();
}
