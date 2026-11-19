// Oversight as requisite variety. A fleet of agents takes `lam` actions an hour, a fraction h of them harmful. A human
// can review B actions an hour. An optional policy filter (attenuator) blocks some actions before review; an optional
// automated monitor (amplifier) scores every action (harmful ones score d' standard deviations higher on average), and
// the human reviews the highest-scoring ones. Without a monitor the human reviews a random sample.
// Same model as src/cybernetics/agents.py.
function erfc(x) { const z = Math.abs(x), t = 1 / (1 + 0.5 * z);
  const r = t * Math.exp(-z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))));
  return x >= 0 ? r : 2 - r; }
const sf = (z) => 0.5 * erfc(z / Math.SQRT2);
export function caught(lam, B, h, dprime, blockH, blockB) {
  const lh = lam * h * (1 - blockH), lb = lam * (1 - h) * (1 - blockB), n = lh + lb;
  let rev;
  if (n <= B) rev = 1; else if (!dprime) rev = B / n;
  else { const q = B / n, ph = lh / n, f = (z) => ph * sf(z - dprime) + (1 - ph) * sf(z) - q; let lo = -10, hi = 20;
    for (let i = 0; i < 80; i++) { const mid = (lo + hi) / 2; if (f(mid) > 0) lo = mid; else hi = mid; } rev = sf((lo + hi) / 2 - dprime); }
  return { frac: blockH + (1 - blockH) * rev, reviewedLoad: n, blocked: blockH };
}
export function mountOversight(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "ov-wrap"), ctl = el("div", "ov-ctl"), cv = el("canvas", "ov-canvas"), out = el("div", "ov-out"); wrap.append(ctl, cv, out); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "ov-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sL, lL] = mk(1, 5, 0.01, 3), [sH, lH] = mk(0.1, 5, 0.1, 1), [sB, lB] = mk(10, 500, 10, 60), [sD, lD] = mk(0, 4, 0.1, 2), [sA, lA] = mk(0, 0.9, 0.05, 0);
  function draw() {
    const lam = Math.pow(10, +sL.value), h = +sH.value / 100, B = +sB.value, dp = +sD.value, aH = +sA.value, aB = aH / 3;
    lL.textContent = `Agent actions per hour: ${Math.round(lam).toLocaleString()}`; lH.textContent = `Harmful fraction: ${(+sH.value).toFixed(1)}%`;
    lB.textContent = `Human reviews per hour: ${B}`; lD.textContent = dp ? `Automated monitor quality d′: ${dp.toFixed(1)}` : "No automated monitor";
    lA.textContent = aH ? `Policy filter blocks ${(aH * 100).toFixed(0)}% of harmful, ${(aB * 100).toFixed(0)}% of benign actions` : "No policy filter";
    // curve: escape fraction vs action rate
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 640, 720), H = 220; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const ctx = cv.getContext("2d"), X = (lg) => 40 * d + (cv.width - 48 * d) * (lg - 1) / 4, Y = (f) => 10 * d + (cv.height - 36 * d) * (1 - f);
    ctx.font = `${9 * d}px sans-serif`; ctx.fillStyle = "#888"; ctx.strokeStyle = "#eee";
    [0, 0.25, 0.5, 0.75, 1].forEach(f => { ctx.beginPath(); ctx.moveTo(40 * d, Y(f)); ctx.lineTo(cv.width, Y(f)); ctx.stroke(); ctx.fillText(f.toFixed(2), 6 * d, Y(f) + 3 * d); });
    [1, 2, 3, 4, 5].forEach(lg => ctx.fillText("10" + "⁰¹²³⁴⁵"[lg], X(lg) - 6 * d, cv.height - 14 * d));
    ctx.fillStyle = "#555"; ctx.fillText("agent actions per hour", cv.width / 2 - 40 * d, cv.height - 2 * d); ctx.fillText("fraction of harmful actions that escape", 46 * d, 20 * d);
    const curve = (dpx, aHx, col, w) => { ctx.strokeStyle = col; ctx.lineWidth = w * d; ctx.beginPath();
      for (let k = 0; k <= 200; k++) { const lg = 1 + 4 * k / 200, c = caught(Math.pow(10, lg), B, h, dpx, aHx, aHx / 3).frac; k ? ctx.lineTo(X(lg), Y(1 - c)) : ctx.moveTo(X(lg), Y(1 - c)); } ctx.stroke(); };
    curve(0, 0, "#bbb", 1.2); curve(dp, aH, "#1f5fa8", 2.2);
    const c = caught(lam, B, h, dp, aH, aB); ctx.fillStyle = "#d9622b"; ctx.beginPath(); ctx.arc(X(Math.log10(lam)), Y(1 - c.frac), 5 * d, 0, 7); ctx.fill();
    const harm = lam * h, esc = harm * (1 - c.frac);
    out.innerHTML = `<span>Harmful actions per hour: <b>${harm.toFixed(1)}</b></span><span>Stopped: <b>${(harm * c.frac).toFixed(1)}</b> (${(100 * c.frac).toFixed(1)}%)</span>
      <span>Escaping: <b style="color:#d9622b">${esc.toFixed(1)} per hour</b></span>
      <span class="ov-dim">Grey: a human reviewing a random sample, no filter, no monitor. Blue: your configuration. Actions reaching review: ${Math.round(c.reviewedLoad).toLocaleString()} per hour against a capacity of ${B}.</span>`;
  }
  [sL, sH, sB, sD, sA].forEach(s => s.oninput = draw); draw(); window.addEventListener("resize", draw);
}
