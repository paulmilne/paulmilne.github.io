// Counting calculator: exact factorials and binomial coefficients with BigInt, Stirling's approximation, the entropy
// approximation to log2 C(n, k), and the row of Pascal's triangle against the normal curve. Plus a birthday-problem slider.
const LOG2E = Math.LOG2E;
export function lgam(x) { // ln Gamma(x), Lanczos
  const c = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61571892, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
  if (x < 0.5) return Math.log(Math.PI / Math.sin(Math.PI * x)) - lgam(1 - x);
  x -= 1; let a = c[0]; for (let i = 1; i < 9; i++) a += c[i] / (x + i);
  const t = x + 7.5; return 0.5 * Math.log(2 * Math.PI) + (x + 0.5) * Math.log(t) - t + Math.log(a);
}
export function factBig(n) { let r = 1n; for (let i = 2n; i <= BigInt(n); i++) r *= i; return r; }
export function chooseBig(n, k) { if (k < 0 || k > n) return 0n; k = Math.min(k, n - k); let r = 1n;
  for (let i = 1; i <= k; i++) r = r * BigInt(n - k + i) / BigInt(i); return r; }
const fmtBig = (b) => { const s = b.toString(); return s.length <= 24 ? s.replace(/\B(?=(\d{3})+(?!\d))/g, ",") : `${s[0]}.${s.slice(1, 4)} × 10^${s.length - 1}`; };
const h2 = (p) => (p <= 0 || p >= 1) ? 0 : -(p * Math.log2(p) + (1 - p) * Math.log2(1 - p));
export function mountCount(host) {
  host.innerHTML = `
  <div class="ct-wrap">
    <div class="ct-ctl">
      <label>n = <input class="ct-n" type="range" min="1" max="200" step="1" value="20"> <b class="ct-nv"></b></label>
      <label>k = <input class="ct-k" type="range" min="0" max="20" step="1" value="6"> <b class="ct-kv"></b></label>
      <div class="ct-out"></div>
    </div>
    <canvas class="ct-cv" width="560" height="220"></canvas>
  </div>
  <div class="ct-bday">
    <label>people = <input class="ct-p" type="range" min="1" max="100" step="1" value="23"> <b class="ct-pv"></b></label>
    <label>days in the year = <input class="ct-d" type="range" min="2" max="1000" step="1" value="365"> <b class="ct-dv"></b></label>
    <div class="ct-bout"></div>
  </div>`;
  const $ = (s) => host.querySelector(s), cv = $(".ct-cv"), ctx = cv.getContext("2d");
  function draw() {
    const n = +$(".ct-n").value, ks = $(".ct-k"); ks.max = n; const k = Math.min(+ks.value, n);
    $(".ct-nv").textContent = n; $(".ct-kv").textContent = k;
    const fn = factBig(n), C = chooseBig(n, k), P = fn / factBig(n - k);
    const lnf = lgam(n + 1), st = 0.5 * Math.log(2 * Math.PI * n) + n * Math.log(n) - n;
    const log2C = (lgam(n + 1) - lgam(k + 1) - lgam(n - k + 1)) * LOG2E;
    const p = k / n, ent = n * h2(p), entc = (k > 0 && k < n) ? ent - 0.5 * Math.log2(2 * Math.PI * n * p * (1 - p)) : 0;
    $(".ct-out").innerHTML = `
      <div>n! = <b>${fmtBig(fn)}</b> &nbsp;(${(lnf * LOG2E).toFixed(1)} bits)</div>
      <div>Stirling √(2πn)(n/e)ⁿ is ${(100 * (Math.exp(lnf - st) - 1)).toFixed(3)}% low; with ×(1 + 1/12n): ${(100 * (Math.exp(lnf - st) / (1 + 1 / (12 * n)) - 1)).toExponential(1)}%</div>
      <div>ordered selections n!/(n−k)! = <b>${fmtBig(P)}</b></div>
      <div>combinations C(n, k) = <b>${fmtBig(C)}</b></div>
      <div>log₂ C(n, k) = <b>${log2C.toFixed(2)}</b> bits; n·h(k/n) = ${ent.toFixed(2)}; with the Stirling correction ${entc.toFixed(2)}</div>
      <div>P(exactly k heads in n fair flips) = ${(Math.exp((log2C - n) / LOG2E)).toPrecision(4)}</div>`;
    const W = cv.width, H = cv.height, pad = 24; ctx.clearRect(0, 0, W, H);
    const row = []; for (let j = 0; j <= n; j++) row.push(Math.exp(lgam(n + 1) - lgam(j + 1) - lgam(n - j + 1) - n * Math.LN2));
    const mx = Math.max(...row), bw = (W - 2 * pad) / (n + 1);
    row.forEach((v, j) => { ctx.fillStyle = j === k ? "#d9622b" : "rgba(31,95,168,.6)";
      const h = (H - 2 * pad) * v / mx; ctx.fillRect(pad + j * bw, H - pad - h, Math.max(1, bw - 1), h); });
    ctx.strokeStyle = "#7b4fa3"; ctx.lineWidth = 1.6; ctx.beginPath();
    const sd = Math.sqrt(n) / 2;
    for (let x = 0; x <= n; x += n / 200) { const v = Math.exp(-((x - n / 2) ** 2) / (2 * sd * sd)) / (sd * Math.sqrt(2 * Math.PI));
      const X = pad + (x + 0.5) * bw, Y = H - pad - (H - 2 * pad) * v / mx; x ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y); }
    ctx.stroke(); ctx.fillStyle = "#555"; ctx.font = "11px sans-serif";
    ctx.fillText(`row n = ${n} of Pascal's triangle, divided by 2ⁿ; purple: normal curve, mean n/2, sd √n/2`, pad, 14);
  }
  function bday() {
    const m = +$(".ct-p").value, d = +$(".ct-d").value; $(".ct-pv").textContent = m; $(".ct-dv").textContent = d;
    let lp = 0; for (let i = 0; i < m; i++) lp += Math.log(Math.max(0, d - i) / d);
    const exact = m > d ? 1 : 1 - Math.exp(lp), approx = 1 - Math.exp(-m * (m - 1) / (2 * d));
    const half = Math.ceil(0.5 + Math.sqrt(0.25 + 2 * d * Math.LN2));
    $(".ct-bout").innerHTML = `P(at least two share a day) = <b>${(100 * exact).toFixed(2)}%</b> &nbsp; approximation 1 − e^(−n(n−1)/2d) = ${(100 * approx).toFixed(2)}%
      <br><span class="ct-dim">About √(2 d ln 2) ≈ ${half} people give even odds: collisions arrive after about the square root of the number of possibilities.</span>`;
  }
  $(".ct-n").oninput = draw; $(".ct-k").oninput = draw; $(".ct-p").oninput = bday; $(".ct-d").oninput = bday;
  draw(); bday();
}
