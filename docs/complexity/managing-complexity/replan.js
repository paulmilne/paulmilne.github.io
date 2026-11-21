// Plans as policies. A programme of 30 work packages in three workstreams shared by a pool of teams. Each workstream
// runs slower or faster than estimated by a hidden factor. Compare executing a fixed baseline plan with dispatching work
// as teams free up, with and without re-estimating each workstream from the packages it has finished.
function prng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
const gauss = (r) => Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(2 * Math.PI * r());
export function programme(r, S = 3, per = 10) {
  const n = S * per, ws = [], est = [], pred = [];
  for (let i = 0; i < n; i++) {
    const s = Math.floor(i / per), idx = i - s * per; ws.push(s); est.push(2 + Math.floor(r() * 7)); const p = new Set();
    if (idx > 0) { const k = Math.min(idx, 1 + Math.floor(r() * 2)); while (p.size < k) p.add(s * per + Math.floor(r() * idx)); }
    if (s > 0 && r() < 0.15) p.add(Math.floor(r() * s * per));
    pred.push([...p]);
  }
  return { ws, est, pred, n };
}
function tails(dur, pred) {
  const n = dur.length, succ = Array.from({ length: n }, () => []), t = new Array(n).fill(0);
  pred.forEach((ps, j) => ps.forEach(p => succ[p].push(j)));
  for (let i = n - 1; i >= 0; i--) t[i] = dur[i] + Math.max(0, ...succ[i].map(s => t[s]));
  return t;
}
function dispatch(P, durEst, durTrue, m, learn) {
  const { n, pred, ws, est } = P, fin = new Array(n).fill(Infinity), start = new Array(n).fill(-1), team = new Array(n).fill(-1), free = new Array(m).fill(0);
  let t = 0, pr = tails(durEst, pred);
  const reprio = () => { const b = [1, 1, 1];
    for (let s = 0; s < 3; s++) { let sum = 0, c = 0; for (let j = 0; j < n; j++) if (ws[j] === s && fin[j] <= t + 1e-9) { sum += Math.log(durTrue[j] / est[j]); c++; } b[s] = Math.exp(sum / (c + 2)); }
    pr = tails(est.map((e, j) => e * b[ws[j]]), pred); };
  for (let guard = 0; guard < 10000 && start.some(s => s < 0); guard++) {
    for (let k = 0; k < m; k++) {
      if (free[k] > t + 1e-9) continue;
      let best = -1; for (let j = 0; j < n; j++) if (start[j] < 0 && pred[j].every(p => fin[p] <= t + 1e-9) && (best < 0 || pr[j] > pr[best])) best = j;
      if (best < 0) break; start[best] = t; fin[best] = t + durTrue[best]; team[best] = k; free[k] = fin[best];
    }
    const fut = free.filter(x => x > t + 1e-9); if (!fut.length) break; t = Math.min(...fut); if (learn) reprio();
  }
  return { fin, start, team, makespan: Math.max(...fin) };
}
function fixedPlan(P, durTrue, m) {
  const plan = dispatch(P, P.est, P.est, m, false), { n, pred } = P, queue = Array.from({ length: m }, () => []);
  [...Array(n).keys()].sort((a, b) => plan.start[a] - plan.start[b]).forEach(j => queue[plan.team[j]].push(j));
  const fin = new Array(n).fill(Infinity), start = new Array(n).fill(-1), team = plan.team.slice(), free = new Array(m).fill(0), pos = new Array(m).fill(0);
  for (let moved = true; moved;) { moved = false;
    for (let k = 0; k < m; k++) { if (pos[k] >= queue[k].length) continue; const j = queue[k][pos[k]];
      if (pred[j].every(p => fin[p] < Infinity)) { const s = Math.max(free[k], ...pred[j].map(p => fin[p])); start[j] = s; fin[j] = s + durTrue[j]; free[k] = fin[j]; pos[k]++; moved = true; } } }
  return { fin, start, team, makespan: Math.max(...fin), plan };
}
export function runAll(P, durTrue, m) {
  return { fixed: fixedPlan(P, durTrue, m), dispatch: dispatch(P, P.est, durTrue, m, false), rolling: dispatch(P, P.est, durTrue, m, true), oracle: dispatch(P, durTrue, durTrue, m, false) };
}
export function trueDurations(P, r, sig) { const b = [0, 1, 2].map(() => Math.exp(sig * gauss(r))); return { b, dur: P.est.map((e, j) => e * b[P.ws[j]] * Math.exp(0.25 * gauss(r))) }; }
export function mountReplan(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "rp-wrap"), ctl = el("div", "rp-ctl"), info = el("div", "rp-info"), cv = el("canvas", "rp-canvas"), bars = el("div", "rp-bars");
  wrap.append(ctl, cv, info, bars); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "rp-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [st, lt] = mk(2, 8, 1, 4), [ss, ls] = mk(0, 0.8, 0.05, 0.35);
  const sel = el("select", "rp-sel"); [["fixed", "fixed baseline plan"], ["dispatch", "dispatch when free"], ["rolling", "dispatch + re-estimate"]].forEach(([v, t]) => { const o = el("option", null, t); o.value = v; sel.append(o); });
  const bNew = el("button", "rp-btn", "New programme"), bMany = el("button", "rp-btn", "Run 300 programmes"); ctl.append(sel, bNew, bMany);
  let seed = 7, P, T;
  const COL = ["#1f5fa8", "#d9622b", "#2a9d6f"];
  function fresh() { const r = prng(seed); P = programme(r); T = trueDurations(P, r, +ss.value); draw(); }
  function gantt(ctx, res, dur, y0, m, label, X, row) {
    ctx.fillStyle = "#333"; ctx.font = "bold 11px sans-serif"; ctx.fillText(label, 4, y0 - 6); ctx.font = "9px sans-serif";
    for (let j = 0; j < P.n; j++) { const s = res.start[j]; if (s < 0) continue; const k = res.team[j];
      ctx.fillStyle = COL[P.ws[j]]; ctx.globalAlpha = 0.85; ctx.fillRect(X(s), y0 + k * row + 2, Math.max(1, X(s + dur[j]) - X(s) - 1), row - 4); ctx.globalAlpha = 1; }
    for (let k = 0; k < m; k++) { ctx.fillStyle = "#777"; ctx.fillText(`team ${k + 1}`, 4, y0 + k * row + row / 2 + 3); }
    ctx.strokeStyle = "#111"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X(res.makespan), y0 - 2); ctx.lineTo(X(res.makespan), y0 + m * row + 2); ctx.stroke(); ctx.lineWidth = 1;
  }
  function draw() {
    const m = +st.value; lt.textContent = `Teams: ${m}`; ls.textContent = `Hidden workstream bias: σ = ${(+ss.value).toFixed(2)}`;
    const R = runAll(P, T.dur, m), pol = sel.value, plan = R.fixed.plan, act = R[pol];
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 740), row = Math.max(9, Math.min(18, 90 / m)), H = 2 * (m * row + 30) + 40;
    cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d; const ctx = cv.getContext("2d"); ctx.scale(d, d); ctx.clearRect(0, 0, W, H);
    const Tm = Math.max(plan.makespan, ...Object.values(R).map(x => x.makespan)) * 1.04, L = 52, X = (t) => L + (W - L - 10) * t / Tm;
    ctx.strokeStyle = "#eee"; ctx.fillStyle = "#999"; ctx.font = "9px sans-serif"; const stp = Tm > 60 ? 10 : 5;
    for (let t = 0; t <= Tm; t += stp) { ctx.beginPath(); ctx.moveTo(X(t), 14); ctx.lineTo(X(t), H - 18); ctx.stroke(); ctx.fillText(String(t), X(t) - 4, H - 6); }
    gantt(ctx, plan, P.est, 24, m, `The plan, on estimates: finishes week ${plan.makespan.toFixed(0)}`, X, row);
    gantt(ctx, act, T.dur, 24 + m * row + 34, m, `What happened (${sel.options[sel.selectedIndex].text}): week ${act.makespan.toFixed(1)}`, X, row);
    info.innerHTML = `Workstreams <span style="color:${COL[0]}">■ A</span> <span style="color:${COL[1]}">■ B</span> <span style="color:${COL[2]}">■ C</span> ran at ` +
      T.b.map((b, i) => `<b style="color:${COL[i]}">${(b * 100).toFixed(0)}%</b>`).join(", ") + ` of their estimates. Finish: fixed plan <b>${R.fixed.makespan.toFixed(1)}</b>, dispatch <b>${R.dispatch.makespan.toFixed(1)}</b>, ` +
      `dispatch + re-estimate <b>${R.rolling.makespan.toFixed(1)}</b>; dispatching with the true durations known <b>${R.oracle.makespan.toFixed(1)}</b> weeks.`;
  }
  bMany.onclick = () => { const m = +st.value, r = prng(1000 + seed), acc = { fixed: 0, dispatch: 0, rolling: 0 }, N = 300;
    for (let i = 0; i < N; i++) { const Q = programme(r), U = trueDurations(Q, r, +ss.value), R = runAll(Q, U.dur, m); for (const k in acc) acc[k] += R[k].makespan / R.oracle.makespan; }
    const lab = { fixed: "fixed baseline plan", dispatch: "dispatch when free", rolling: "dispatch + re-estimate" }, mx = Math.max(...Object.values(acc)) / N;
    bars.innerHTML = `<div class="rp-bt">Average finish over ${N} programmes, relative to dispatching with the true durations known (${m} teams, σ = ${(+ss.value).toFixed(2)})</div>` +
      Object.entries(acc).map(([k, v]) => `<div class="rp-row"><span>${lab[k]}</span><div class="rp-bar" style="width:${Math.max(2, (v / N - 0.95) / (mx - 0.95) * 70)}%;background:${k === "fixed" ? "#d9622b" : k === "dispatch" ? "#1f5fa8" : "#2a9d6f"}"></div><b>${(v / N).toFixed(3)}</b></div>`).join(""); };
  bNew.onclick = () => { seed++; fresh(); }; st.oninput = draw; sel.onchange = draw; ss.oninput = fresh;
  fresh();
}
