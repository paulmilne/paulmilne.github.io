// Replay the recorded disturbance stream. Grey bars: the generator's true class probabilities by rank. Blue dots: observed
// frequencies after n events. Orange bars: classes not yet seen, whose total probability is the missing mass.
const log2 = (x) => Math.log(x) / Math.LN2;
export function estimate(stream, n, K) {
  const c = new Array(K).fill(0); for (let i = 0; i < n; i++) c[stream[i]]++;
  let k = 0, n1 = 0, n2 = 0, Hml = 0; const ps = [];
  c.forEach(v => { if (v > 0) { k++; const p = v / n; Hml -= p * log2(p); ps.push(p); } if (v === 1) n1++; if (v === 2) n2++; });
  const C = n1 < n ? 1 - n1 / n : 1 - (n1 - 1) / n;
  let Hcs = 0; ps.forEach(p => { const pa = C * p; Hcs -= pa * log2(pa) / (1 - Math.pow(1 - pa, n)); });
  return { c, k, n1, n2, gt: n1 / n, Hml, Hmm: Hml + (k - 1) / (2 * n * Math.LN2), Hcs, chao1: k + n1 * (n1 - 1) / (2 * (n2 + 1)) };
}
export function heaps(stream, n) {
  // least-squares slope of ln K(m) on ln m for m from 50 to n on a log grid
  if (n < 100) return NaN;
  const seen = new Set(), K = []; for (let i = 0; i < n; i++) { seen.add(stream[i]); K.push(seen.size); }
  const xs = [], ys = []; for (let m = 50; m <= n; m = Math.ceil(m * 1.05)) { xs.push(Math.log(m)); ys.push(Math.log(K[m - 1])); }
  const mx = xs.reduce((a, b) => a + b) / xs.length, my = ys.reduce((a, b) => a + b) / ys.length;
  let sxy = 0, sxx = 0; xs.forEach((x, i) => { sxy += (x - mx) * (ys[i] - my); sxx += (x - mx) ** 2; });
  return sxy / sxx;
}
export async function mountLedger(host, url) {
  const data = await (await fetch(url)).json(), stream = data.stream, pt = data.ptrue, K = pt.length;
  const Htrue = -pt.reduce((a, p) => a + p * log2(p), 0);
  host.innerHTML = `<div class="lg4-wrap">
    <div class="lg4-ctl"><label>events seen n = <input class="lg4-n" type="range" min="10" max="${stream.length}" step="1" value="200"> <b class="lg4-nv"></b></label>
      <button class="lg4-play">Play</button></div>
    <canvas class="lg4-cv" width="680" height="260"></canvas>
    <div class="lg4-stats"></div></div>`;
  const $ = (s) => host.querySelector(s), cv = $(".lg4-cv"), ctx = cv.getContext("2d");
  let timer = null;
  function draw() {
    const n = +$(".lg4-n").value, e = estimate(stream, n, K), b = heaps(stream, n);
    $(".lg4-nv").textContent = n;
    let miss = 0; e.c.forEach((v, i) => { if (!v) miss += pt[i]; });
    const W = cv.width, H = cv.height, pad = 40, bw = (W - pad - 10) / K;
    const lo = -4, hi = 0, Y = (p) => H - pad - (H - pad - 10) * (Math.log10(Math.max(p, 1e-4)) - lo) / (hi - lo);
    ctx.clearRect(0, 0, W, H); ctx.font = "11px sans-serif"; ctx.fillStyle = "#666";
    for (let d = lo; d <= hi; d++) { ctx.strokeStyle = "#eee"; ctx.beginPath(); ctx.moveTo(pad, Y(10 ** d)); ctx.lineTo(W - 10, Y(10 ** d)); ctx.stroke(); ctx.fillText(`1e${d}`, 4, Y(10 ** d) + 4); }
    pt.forEach((p, i) => { ctx.fillStyle = e.c[i] ? "rgba(120,120,120,.35)" : "rgba(217,98,43,.85)";
      ctx.fillRect(pad + i * bw, Y(p), Math.max(1, bw - 0.5), H - pad - Y(p)); });
    ctx.fillStyle = "#1f5fa8"; e.c.forEach((v, i) => { if (v) { ctx.beginPath(); ctx.arc(pad + (i + 0.5) * bw, Y(v / n), 2.2, 0, 2 * Math.PI); ctx.fill(); } });
    ctx.fillStyle = "#666"; ctx.fillText("class rank (by true probability) →", pad, H - 12);
    $(".lg4-stats").innerHTML = `
      <div>classes seen K = <b>${e.k}</b> of ${K}; singletons N₁ = ${e.n1}; Chao1 estimate of all classes = ${e.chao1.toFixed(1)}</div>
      <div><span style="color:#d9622b">■</span> true missing mass = <b>${miss.toFixed(4)}</b> &nbsp; Good–Turing N₁/n = <b>${e.gt.toFixed(4)}</b> &nbsp; plug-in = 0</div>
      <div>Heaps β̂ (events 50–n) = <b>${isNaN(b) ? "–" : b.toFixed(3)}</b> &nbsp; η = 1 − β̂ = ${isNaN(b) ? "–" : (1 - b).toFixed(3)}</div>
      <div>H(D): plug-in ${e.Hml.toFixed(3)}, Miller–Madow ${e.Hmm.toFixed(3)}, Chao–Shen ${e.Hcs.toFixed(3)}; true ${Htrue.toFixed(3)} bits</div>`;
  }
  $(".lg4-n").oninput = draw;
  $(".lg4-play").onclick = () => {
    if (timer) { clearInterval(timer); timer = null; $(".lg4-play").textContent = "Play"; return; }
    $(".lg4-play").textContent = "Pause"; const s = $(".lg4-n"); if (+s.value >= stream.length) s.value = 10;
    timer = setInterval(() => { s.value = Math.min(stream.length, Math.ceil(+s.value * 1.03) + 1); draw();
      if (+s.value >= stream.length) { clearInterval(timer); timer = null; $(".lg4-play").textContent = "Play"; } }, 60);
  };
  draw();
}
