// Using Ultra without blowing it. Each convoy is attacked after a reconnaissance "sighting" (covered) with
// probability xc, attacked with no visible explanation (uncovered) with probability xu, or left alone.
// Genuine reconnaissance alone finds 20% of convoys. German analysts compare the pattern with what a secure
// cipher would produce (covered 0.20, uncovered 0.02, untouched 0.78) and with a broken cipher (0.30, 0.20,
// 0.50), and run a CUSUM of the log-likelihood ratio. When it passes log 19 they change the cipher and Ultra
// is lost: from then on only genuine reconnaissance finds convoys. Same model as src/intelligence/ultra.py.
const P0 = [0.20, 0.02, 0.78], P1 = [0.30, 0.20, 0.50], LLR = P1.map((p, i) => Math.log(p / P0[i])), TH = Math.log(19), R0 = 0.20;
export function simulate(xc, xu, N, rnd = Math.random) {
  let S = 0, lost = -1; const trace = [0], obs = [];
  for (let i = 0; i < N; i++) {
    if (lost >= 0) { obs.push(rnd() < R0 ? 3 : 4); trace.push(null); continue; }   // 3 = reconnaissance attack after loss, 4 = untouched
    const u = rnd(), o = u < xc ? 0 : u < xc + xu ? 1 : 2; obs.push(o);
    S = Math.max(0, S + LLR[o]); trace.push(S); if (S > TH) lost = i + 1;
  }
  const attacked = obs.filter(o => o === 0 || o === 1 || o === 3).length;
  return { trace, obs, lost, attacked };
}
export function mountUltra(host) {
  host.innerHTML = "";
  const el = (t, cls, txt) => { const e = document.createElement(t); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const wrap = el("div", "ux-wrap"), cv = el("canvas", "ux-canvas"), side = el("div", "ux-side"); wrap.append(cv, side); host.append(wrap);
  const mk = (min, max, step, val) => { const lab = el("label", "ux-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); lab.append(s, i); side.append(lab); return [i, s]; };
  const [sc, lc] = mk(0.2, 0.7, 0.005, 0.3), [su, lu] = mk(0, 0.1, 0.005, 0), [sn, ln] = mk(50, 500, 10, 300);
  const btns = el("div", "ux-btns"), bRun = el("button", "ux-btn", "Fight the campaign"), bMany = el("button", "ux-btn", "Fight 2,000 campaigns"); btns.append(bRun, bMany); side.append(btns);
  const out = el("div", "ux-out"); side.append(out);
  const ctx = cv.getContext("2d"); let sim = null, shown = 0, timer = null;
  function size() { const w = Math.min(cv.parentElement.clientWidth - 280, 500) || 420, h = Math.round(w * 0.66), d = window.devicePixelRatio || 1;
    cv.style.width = w + "px"; cv.style.height = h + "px"; cv.width = w * d; cv.height = h * d; draw(); }
  function labels() {
    lc.textContent = `Attacks with a cover story: ${(100 * +sc.value).toFixed(1)}% of convoys (20% = reconnaissance alone)`;
    lu.textContent = `Attacks with no cover: ${(100 * +su.value).toFixed(1)}% of convoys`;
    ln.textContent = `Convoys in the campaign: ${sn.value}`;
  }
  function draw() {
    const W = cv.width, H = cv.height, d = window.devicePixelRatio || 1, mL = 34 * d, mR = 10 * d, top = 10 * d, N = +sn.value;
    const strip = 40 * d, gH = H - top - strip - 30 * d, ymax = 4.2, X = (k) => mL + (W - mL - mR) * k / N, Y = (v) => top + gH * (1 - v / ymax);
    ctx.clearRect(0, 0, W, H); ctx.font = `${10 * d}px sans-serif`; ctx.lineWidth = d;
    ctx.strokeStyle = "#eee"; ctx.fillStyle = "#777";
    for (let v = 0; v <= 4; v++) { ctx.beginPath(); ctx.moveTo(mL, Y(v)); ctx.lineTo(W - mR, Y(v)); ctx.stroke(); ctx.fillText(String(v), mL - 14 * d, Y(v) + 3 * d); }
    ctx.save(); ctx.translate(11 * d, top + gH / 2); ctx.rotate(-Math.PI / 2); ctx.textAlign = "center"; ctx.fillText("German evidence (CUSUM)", 0, 0); ctx.restore();
    ctx.setLineDash([5 * d, 4 * d]); ctx.strokeStyle = "#222"; ctx.beginPath(); ctx.moveTo(mL, Y(TH)); ctx.lineTo(W - mR, Y(TH)); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = "#222"; ctx.textAlign = "right"; ctx.fillText("alarm: change the cipher", W - mR - 2 * d, Y(TH) - 4 * d); ctx.textAlign = "left";
    const sy = top + gH + 12 * d, cw = (W - mL - mR) / N;
    ctx.fillStyle = "#777"; ctx.fillText("convoys", mL, H - 4 * d);
    if (!sim) return;
    ctx.strokeStyle = "#1f5fa8"; ctx.lineWidth = 1.6 * d; ctx.beginPath(); let started = false;
    for (let k = 0; k <= Math.min(shown, N); k++) { const v = sim.trace[k]; if (v == null) break; const x = X(k), y = Y(Math.min(v, ymax)); started ? ctx.lineTo(x, y) : ctx.moveTo(x, y); started = true; }
    ctx.stroke();
    if (sim.lost > 0 && shown >= sim.lost) { const x = X(sim.lost), y = Y(Math.min(sim.trace[sim.lost], ymax));
      ctx.strokeStyle = "#d9622b"; ctx.lineWidth = 2.5 * d; ctx.beginPath(); ctx.moveTo(x - 5 * d, y - 5 * d); ctx.lineTo(x + 5 * d, y + 5 * d); ctx.moveTo(x + 5 * d, y - 5 * d); ctx.lineTo(x - 5 * d, y + 5 * d); ctx.stroke();
      ctx.fillStyle = "rgba(217,98,43,0.07)"; ctx.fillRect(x, top, W - mR - x, gH + strip); ctx.fillStyle = "#d9622b"; ctx.fillText("Ultra lost", Math.min(x + 6 * d, W - 60 * d), top + 12 * d); }
    const col = ["#1f5fa8", "#d9622b", "#e3e3e3", "#2a9d6f", "#f0f0f0"], hgt = [1, 1, 0.35, 1, 0.35];
    for (let k = 0; k < Math.min(shown, N); k++) { const o = sim.obs[k], h = (strip - 14 * d) * hgt[o]; ctx.fillStyle = col[o]; ctx.fillRect(mL + k * cw, sy + (strip - 14 * d) - h, Math.max(cw - 0.4 * d, 0.8 * d), h); }
  }
  function report() {
    if (!sim) { out.innerHTML = `<span class="ux-dim">Blue bars: attacks with a cover story. Orange: attacks with none. Green: attacks found by reconnaissance after Ultra is lost.</span>`; return; }
    const k = Math.min(shown, +sn.value), o = sim.obs.slice(0, k), n = (v) => o.filter(x => x === v).length;
    out.innerHTML = `<b>Convoy ${k} of ${sn.value}</b>
      <span>Attacked with cover: ${n(0)}; without: ${n(1)}</span>
      <span>${sim.lost > 0 && k >= sim.lost ? `<b style="color:#d9622b">Ultra lost after convoy ${sim.lost}</b>; since then reconnaissance found ${n(3)}` : "Ultra still secret"}</span>
      <span>Total attacked: <b>${n(0) + n(1) + n(3)}</b> (reconnaissance alone: about ${Math.round(R0 * k)})</span>`;
  }
  function run() { clearInterval(timer); labels(); sim = simulate(+sc.value, +su.value, +sn.value); shown = 0; const N = +sn.value, step = Math.max(1, Math.round(N / 150));
    timer = setInterval(() => { shown += step; if (shown >= N) { shown = N; clearInterval(timer); } draw(); report(); }, 20); }
  function many() { clearInterval(timer); labels(); const N = +sn.value, R = 2000; let att = 0, lostN = 0, when = 0;
    for (let r = 0; r < R; r++) { const s = simulate(+sc.value, +su.value, N); att += s.attacked; if (s.lost > 0) { lostN++; when += s.lost; } }
    sim = simulate(+sc.value, +su.value, N); shown = N; draw();
    out.innerHTML = `<b>2,000 campaigns of ${N} convoys</b>
      <span>Average convoys attacked: <b>${(att / R).toFixed(1)}</b> (reconnaissance alone: ${(R0 * N).toFixed(0)})</span>
      <span>Ultra lost in <b>${(100 * lostN / R).toFixed(1)}%</b> of campaigns${lostN ? `, on average after convoy ${Math.round(when / lostN)}` : ""}</span>
      <span class="ux-dim">The chart shows one of them.</span>`; }
  [sc, su, sn].forEach(s => s.oninput = () => { labels(); clearInterval(timer); sim = null; draw(); report(); });
  bRun.onclick = run; bMany.onclick = many;
  labels(); report(); size(); window.addEventListener("resize", size);
}
