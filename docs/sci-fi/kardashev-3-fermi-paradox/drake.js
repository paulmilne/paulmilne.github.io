// The Drake equation, two ways. Each factor has a range; the classic method multiplies the middle values, the
// Monte Carlo method draws every factor at random (log-uniformly) across its range and looks at the distribution of N.
// Following Sandberg, Drexler and Ord (2018), the chance that life arises on a suitable planet is f_l = 1 − exp(−λ),
// with log10 λ drawn from a normal distribution of width σ, because nobody knows whether abiogenesis is easy or very hard.
function prng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
export const FACTORS = [
  ["R*", "new stars per year", 0, 2], ["f_p", "fraction with planets", -1, 0], ["n_e", "habitable planets per system", -1, 0],
  ["f_i", "fraction of life that becomes intelligent", -3, 0], ["f_c", "fraction that becomes detectable", -2, 0], ["L", "years a civilisation stays detectable", 2, 10]];
export function simulate(ranges, sigmaLife, n = 100000, seed = 1) {
  const r = prng(seed), gauss = () => Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(2 * Math.PI * r()), logs = new Float64Array(n); let alone = 0, sum = 0;
  for (let k = 0; k < n; k++) {
    let lg = 0; for (const [lo, hi] of ranges) lg += lo + (hi - lo) * r();
    const ll = sigmaLife * gauss(), fl = ll > 2 ? 1 : -Math.expm1(-(10 ** ll)); lg += fl > 0 ? Math.log10(fl) : -300;
    logs[k] = lg; if (lg < 0) alone++; sum += 10 ** Math.min(lg, 300);
  }
  const sorted = Array.from(logs).sort((a, b) => a - b);
  return { logs, pAlone: alone / n, median: sorted[Math.floor(n / 2)], mean: sum / n, point: ranges.reduce((a, [lo, hi]) => a + (lo + hi) / 2, 0) + (sigmaLife > 0 ? 0 : 0) };
}
export function mountDrake(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "dk-wrap"), grid = el("div", "dk-grid"), out = el("div", "dk-out"), cv = el("canvas", "dk-canvas"); wrap.append(grid, cv, out); host.append(wrap);
  const ins = FACTORS.map(([sym, name, lo, hi]) => { const row = el("div", "dk-row"); row.append(el("span", "dk-name", `<b>${sym}</b> ${name}`));
    const a = el("input"), b = el("input"); [a, b].forEach((x, i) => { x.type = "range"; Object.assign(x, { min: -4, max: 11, step: 0.5, value: i ? hi : lo }); }); const v = el("span", "dk-val"); row.append(a, b, v); grid.append(row); return [a, b, v]; });
  const rowL = el("div", "dk-row"), sl = el("input"), vl = el("span", "dk-val"); sl.type = "range"; Object.assign(sl, { min: 0, max: 60, step: 1, value: 50 });
  rowL.append(el("span", "dk-name", "<b>f_l</b> life arises: spread of log₁₀ λ (0 = life is certain)"), sl, vl); grid.append(rowL);
  const fmt = (e) => (e >= -2 && e <= 6 ? (10 ** e).toLocaleString(undefined, { maximumSignificantDigits: 2 }) : `10^${e % 1 ? e.toFixed(1) : e}`);
  function draw() {
    const ranges = ins.map(([a, b, v]) => { let lo = +a.value, hi = +b.value; if (lo > hi) [lo, hi] = [hi, lo]; v.textContent = `${fmt(lo)} to ${fmt(hi)}`; return [lo, hi]; });
    vl.textContent = `σ = ${sl.value} decades`;
    const S = simulate(ranges, +sl.value), pointLog = ranges.reduce((a, [lo, hi]) => a + (lo + hi) / 2, 0);
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 720), H = 200; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H);
    const lo = -40, hi = 12, nb = 52, counts = new Array(nb).fill(0); for (const x of S.logs) { const i = Math.floor((Math.max(lo, Math.min(hi - 1e-9, x)) - lo) / (hi - lo) * nb); counts[i]++; }
    const mx = Math.max(...counts.slice(1)) * 1.08, L = 10, bw = (W - 2 * L) / nb, X = (x) => L + (x - lo) / (hi - lo) * (W - 2 * L);
    counts.forEach((k, i) => { const x0 = lo + i * (hi - lo) / nb; c.fillStyle = x0 < 0 ? "#d9622b" : "#1f5fa8"; const h = (H - 40) * Math.min(k, mx) / mx; c.fillRect(L + i * bw + 1, H - 26 - h, bw - 2, h); });
    c.strokeStyle = "#111"; c.setLineDash([4, 3]); c.beginPath(); c.moveTo(X(pointLog), 8); c.lineTo(X(pointLog), H - 26); c.stroke(); c.setLineDash([]);
    c.fillStyle = "#777"; c.font = "10px sans-serif"; for (let x = -40; x <= 10; x += 10) c.fillText(x === 0 ? "N = 1" : `10^${x}`, X(x) - 10, H - 12); c.fillText(`leftmost bar (cut off): all draws below 10^-40, ${(counts[0] / S.logs.length * 100).toFixed(0)}% of the total`, L + 14, 12);
    out.innerHTML = `Point estimate from the middle of each range: <b>N ≈ ${fmt(Math.round(pointLog * 2) / 2)}</b> (dashed line, with f_l = 1). Drawing every factor across its range: ` +
      `the chance that we are alone in the galaxy (N < 1) is <b>${(S.pAlone * 100).toFixed(0)}%</b>; the median N is ${fmt(Math.round(S.median * 2) / 2)}, while the mean is ${S.mean.toExponential(1)}, dragged up by rare enormous values.`;
  }
  ins.forEach(([a, b]) => { a.oninput = draw; b.oninput = draw; }); sl.oninput = draw; draw();
}
