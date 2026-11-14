// Run a double agent. Each month the agent sends a report; with probability s it carries something real,
// important and true. The Abwehr expects a genuine agent to manage that with probability g = 0.30 and
// assumes a controlled agent would manage only h = 0.05, and updates its belief b by Bayes. On D-Day
// the agent delivers the big lie, which the Germans act on with probability b. Each real secret costs
// one unit; the lie is worth W units. Same model as src/intelligence/doublecross.py.
const G = 0.30, HC = 0.05, LH = Math.log(G / HC), LM = Math.log((1 - G) / (1 - HC));
export function mountDcross(host) {
  host.innerHTML = "";
  const el = (t, cls, txt) => { const e = document.createElement(t); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const wrap = el("div", "dx-wrap"), cv = el("canvas", "dx-canvas"), side = el("div", "dx-side"); wrap.append(cv, side); host.append(wrap);
  const mk = (min, max, step, val) => { const lab = el("label", "dx-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); lab.append(s, i); side.append(lab); return [i, s]; };
  const [ss, ls] = mk(0, 0.45, 0.01, 0.15), [sn, ln] = mk(6, 60, 1, 36), [sw, lw] = mk(5, 200, 5, 40);
  const btns = el("div", "dx-btns"), bRun = el("button", "dx-btn", "Run the war"), bMany = el("button", "dx-btn", "Run 5,000 wars"); btns.append(bRun, bMany); side.append(btns);
  const out = el("div", "dx-out"); side.append(out);
  const ctx = cv.getContext("2d"); let path = [], hits = [], timer = null, result = null;
  function size() { const w = Math.min(cv.parentElement.clientWidth - 280, 470) || 400, d = window.devicePixelRatio || 1;
    cv.style.width = w + "px"; cv.style.height = Math.round(w * 0.62) + "px"; cv.width = w * d; cv.height = Math.round(w * 0.62) * d; draw(); }
  function labels() { const s = +ss.value; ls.textContent = `Real secrets in ${(100 * s).toFixed(0)}% of reports (break-even 14.6%, a genuine agent 30%)`;
    ln.textContent = `Monthly reports before D-Day: ${sn.value}`; lw.textContent = `The D-Day lie is worth ${sw.value} real secrets`; }
  function draw() {
    const W = cv.width, H = cv.height, d = window.devicePixelRatio || 1, m = 34 * d, N = +sn.value;
    const X = (k) => m + (W - m - 12 * d) * k / N, Y = (b) => H - m + (-(H - m - 12 * d)) * b;
    ctx.clearRect(0, 0, W, H); ctx.strokeStyle = "#ddd"; ctx.lineWidth = d; ctx.font = `${10 * d}px sans-serif`; ctx.fillStyle = "#666";
    for (const b of [0, 0.25, 0.5, 0.75, 1]) { ctx.beginPath(); ctx.moveTo(X(0), Y(b)); ctx.lineTo(X(N), Y(b)); ctx.stroke(); ctx.fillText(b.toFixed(2), 2 * d, Y(b) + 3 * d); }
    ctx.fillText("month", X(N) - 34 * d, H - 6 * d); ctx.save(); ctx.translate(30 * d, Y(0.5) + 34 * d); ctx.rotate(-Math.PI / 2); ctx.fillText("Abwehr trust", 0, 0); ctx.restore();
    if (!path.length) return;
    ctx.strokeStyle = "#1f5fa8"; ctx.lineWidth = 2 * d; ctx.beginPath(); path.forEach((b, k) => (k ? ctx.lineTo(X(k), Y(b)) : ctx.moveTo(X(k), Y(b)))); ctx.stroke();
    hits.forEach((h, k) => { if (h) { ctx.fillStyle = "#2a9d6f"; ctx.beginPath(); ctx.arc(X(k + 1), Y(path[k + 1]), 3 * d, 0, 7); ctx.fill(); } });
    if (result) { ctx.fillStyle = result.ok ? "#2a9d6f" : "#d9622b"; ctx.font = `bold ${12 * d}px sans-serif`; ctx.fillText(result.ok ? "D-Day: the lie is believed" : "D-Day: the lie is doubted", X(N) - 150 * d, Y(0.08)); }
  }
  bRun.onclick = () => { clearTimeout(timer); const s = +ss.value, N = +sn.value; let lo = Math.log(0.9 / 0.1); path = [0.9]; hits = []; result = null; let k = 0;
    const tick = () => { if (k >= N) { const b = path[path.length - 1], ok = Math.random() < b; result = { ok }; draw();
        const secrets = hits.filter(Boolean).length, W = +sw.value;
        out.innerHTML = `<div><b>Final German trust:</b> ${(100 * b).toFixed(1)}%</div><div><b>Real secrets sacrificed:</b> ${secrets}</div>` +
          `<div><b>Outcome:</b> ${ok ? `the Germans act on the lie: +${W}` : "the lie is not believed: +0"}, net ${(ok ? W : 0) - secrets}</div>`; return; }
      const h = Math.random() < s; hits.push(h); lo += h ? LH : LM; path.push(1 / (1 + Math.exp(-lo))); k++; draw(); timer = setTimeout(tick, 2600 / N); };
    tick(); };
  bMany.onclick = () => { const s = +ss.value, N = +sn.value, W = +sw.value, R = 5000; let pb = 0, sec = 0, net = 0;
    for (let r = 0; r < R; r++) { let lo = Math.log(9), k = 0; for (let i = 0; i < N; i++) { const h = Math.random() < s; k += h; lo += h ? LH : LM; }
      const b = 1 / (1 + Math.exp(-lo)); pb += b; sec += k; net += (Math.random() < b ? W : 0) - k; }
    out.innerHTML = `<div><b>5,000 wars</b> with these settings:</div><div>German trust on D-Day: ${(100 * pb / R).toFixed(1)}% on average</div>` +
      `<div>real secrets sacrificed: ${(sec / R).toFixed(1)} on average</div><div><b>average net payoff: ${(net / R).toFixed(1)}</b> (out of a possible ${W})</div>` +
      `<div class="dx-dim">Try other values of s to find the best one for these settings.</div>`; };
  for (const s of [ss, sn, sw]) s.oninput = () => { labels(); path = []; result = null; draw(); };
  labels(); new ResizeObserver(size).observe(wrap); size(); return host;
}
