// Graham's nine work packages as an ART backlog with costs of delay, planned greedily by one of three priority rules.
// Whenever a team is free it starts the highest-priority feature whose predecessors are finished (list scheduling).
// Shows the finish week and the total cost of delay (sum of cost of delay per week x completion week) for each rule.
const BASE = [3, 2, 2, 2, 4, 4, 4, 4, 9];
const COD = BASE.map((p, i) => p * (9 - i));               // WSJF = 9, 8, ..., 1 so WSJF reproduces Graham's list
const EDGES = [[1, 9], [4, 5], [4, 6], [4, 7], [4, 8]];
const RULES = { wsjf: "WSJF", cp: "critical path first", chain: "chain WSJF" };

// build the backlog: optional one-week shortening, and optionally split one feature into two chained halves
export function backlog(shorter, split) {
  let F = BASE.map((p, i) => ({ id: String(i + 1), p: shorter ? p - 1 : p, w: COD[i], c: i }));
  let E = EDGES.map(([a, b]) => [String(a), String(b)]);
  if (split) {
    const f = F.find(x => x.id === split);
    if (f && f.p >= 2) {
      const a = Math.floor(f.p / 2), b = f.p - a, w = f.w / 2;
      F = F.flatMap(x => x.id === split ? [{ id: split + "a", p: a, w, c: x.c }, { id: split + "b", p: b, w, c: x.c }] : [x]);
      E = E.map(([u, v]) => [u === split ? split + "b" : u, v === split ? split + "a" : v]);
      E.push([split + "a", split + "b"]);
    }
  }
  return { F, E };
}
function graph(F, E) {
  const ix = Object.fromEntries(F.map((f, i) => [f.id, i])), pred = F.map(() => []), succ = F.map(() => []);
  for (const [u, v] of E) { pred[ix[v]].push(ix[u]); succ[ix[u]].push(ix[v]); }
  return { pred, succ };
}
export function priorities(F, E, rule) {
  const { succ } = graph(F, E), n = F.length;
  if (rule === "wsjf") return F.map(f => f.w / f.p);
  const tail = new Array(n).fill(0), memo = j => tail[j] || (tail[j] = F[j].p + Math.max(0, ...succ[j].map(memo)));
  if (rule === "cp") return F.map((f, j) => memo(j) + 1e-6 * f.w / f.p);
  const desc = j => { const s = new Set(), st = [...succ[j]]; while (st.length) { const d = st.pop(); if (!s.has(d)) { s.add(d); st.push(...succ[d]); } } return [...s]; };
  return F.map((f, j) => { const D = desc(j); return (f.w + D.reduce((a, d) => a + F[d].w, 0)) / (f.p + D.reduce((a, d) => a + F[d].p, 0)); });
}
// non-delay list scheduling with a priority list (array of indices, highest priority first)
export function schedule(F, E, m, order) {
  const n = F.length, { pred } = graph(F, E);
  const start = new Array(n).fill(-1), fin = new Array(n).fill(Infinity), team = new Array(n).fill(-1), busy = new Array(m).fill(0);
  let t = 0, placed = 0;
  while (placed < n) {
    for (let k = 0; k < m; k++) {
      if (busy[k] > t + 1e-9) continue;
      let pick = -1;
      for (const j of order) if (start[j] < 0 && pred[j].every(q => fin[q] <= t + 1e-9)) { pick = j; break; }
      if (pick < 0) break;
      start[pick] = t; fin[pick] = t + F[pick].p; team[pick] = k; busy[k] = fin[pick]; placed++;
    }
    let nt = Infinity; for (let k = 0; k < m; k++) if (busy[k] > t + 1e-9) nt = Math.min(nt, busy[k]);
    if (nt === Infinity) break; t = nt;
  }
  let ms = 0, cost = 0; for (let j = 0; j < n; j++) { ms = Math.max(ms, fin[j]); cost += F[j].w * fin[j]; }
  return { makespan: ms, cost, start, team };
}
export function byRule(F, E, m, rule) {
  const pr = priorities(F, E, rule), order = F.map((_, j) => j).sort((a, b) => pr[b] - pr[a] || a - b);
  return { ...schedule(F, E, m, order), order };
}
// best priority list for cost of delay, by trying every order (Heap's algorithm)
export function bestForCost(F, E, m) {
  const n = F.length, a = F.map((_, j) => j); let best = schedule(F, E, m, a), bestA = a.slice(), tried = 1;
  const c = new Array(n).fill(0); let i = 0;
  while (i < n) {
    if (c[i] < i) { const k = i % 2 ? c[i] : 0; [a[k], a[i]] = [a[i], a[k]];
      const r = schedule(F, E, m, a); tried++; if (r.cost < best.cost - 1e-9) { best = r; bestA = a.slice(); }
      c[i]++; i = 0; } else { c[i] = 0; i++; }
  }
  return { ...best, order: bestA, tried };
}
export function mountWsjf(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "ws-wrap"), ctl = el("div", "ws-ctl"), deps = el("div", "ws-ctl"), cv = el("canvas", "ws-canvas"), tab = el("div", "ws-tab"), info = el("div", "ws-info");
  wrap.append(ctl, deps, cv, info, tab); host.append(wrap);
  const tl = el("label", "ws-lab"), ts = el("span"), ti = el("input"); ti.type = "range"; Object.assign(ti, { min: 1, max: 6, step: 1, value: 3 }); tl.append(ts, ti);
  const rs = el("select", "ws-sel"); for (const [k, v] of Object.entries(RULES)) rs.append(new Option(v, k));
  const ss = el("select", "ws-sel"); ss.append(new Option("split nothing", "")); for (let j = 1; j <= 9; j++) ss.append(new Option(`split T${j} in two`, String(j)));
  const sh = el("label", "ws-chk"), shi = el("input"); shi.type = "checkbox"; sh.append(shi, document.createTextNode(" every feature one week shorter"));
  const bBest = el("button", "ws-btn", "Best order for cost of delay"), bReset = el("button", "ws-btn", "Reset");
  const rl = el("label", "ws-lab"); rl.append(el("span", null, "Priority rule"), rs);
  ctl.append(tl, rl, ss, sh, bBest, bReset);
  const on = EDGES.map(() => true);
  deps.append(el("span", "ws-dl", "Dependencies:"));
  const boxes = EDGES.map(([a, b], i) => { const l = el("label", "ws-chk"), c = el("input"); c.type = "checkbox"; c.checked = true;
    c.onchange = () => { on[i] = c.checked; best = null; draw(); }; l.append(c, document.createTextNode(` T${a} before T${b}`)); deps.append(l); return c; });
  const cols = ["#4e79a7", "#f28e2b", "#59a14f", "#e15759", "#9c6ec9", "#9c755f", "#e57fc0", "#8f8f8f", "#b9b62c"];
  let best = null;
  const state = () => {
    const keep = EDGES.filter((_, i) => on[i]).map(([a, b]) => a + "," + b);
    const { F, E } = backlog(shi.checked, ss.value);
    const base = new Set(keep);
    const E2 = E.filter(([u, v]) => { const a = u.replace(/[ab]$/, ""), b = v.replace(/[ab]$/, ""); return a === b || base.has(a + "," + b); });
    return { F, E: E2, m: +ti.value };
  };
  function draw() {
    const { F, E, m } = state(); ts.textContent = `Teams: ${m}`;
    const r = best || byRule(F, E, m, rs.value);
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 720), row = 30, H = 34 + m * row + 26;
    cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const ctx = cv.getContext("2d"); ctx.scale(d, d); ctx.clearRect(0, 0, W, H);
    const T = Math.max(18, 2 * Math.ceil((r.makespan + 2) / 2)), L = 58, X = t => L + (W - L - 12) * t / T;
    ctx.font = "10px sans-serif"; ctx.fillStyle = "#888"; ctx.strokeStyle = "#eee";
    for (let t = 0; t <= T; t += (T > 24 ? 4 : 2)) { ctx.beginPath(); ctx.moveTo(X(t), 24); ctx.lineTo(X(t), 24 + m * row); ctx.stroke(); ctx.fillText(String(t), X(t) - 3, 36 + m * row); }
    ctx.fillText("weeks", X(T / 2) - 14, 50 + m * row);
    for (let k = 0; k < m; k++) { ctx.fillStyle = "#555"; ctx.fillText(`team ${k + 1}`, 4, 24 + k * row + 19); }
    F.forEach((f, j) => { const s = r.start[j], k = r.team[j];
      ctx.fillStyle = cols[f.c]; ctx.fillRect(X(s), 24 + k * row + 3, X(s + f.p) - X(s) - 1, row - 6);
      ctx.fillStyle = "#fff"; ctx.font = "bold 10px sans-serif"; ctx.fillText(`T${f.id}`, X(s + f.p / 2) - 7, 24 + k * row + 19); ctx.font = "10px sans-serif"; });
    ctx.strokeStyle = "#111"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X(r.makespan), 18); ctx.lineTo(X(r.makespan), 26 + m * row); ctx.stroke(); ctx.lineWidth = 1;
    ctx.fillStyle = "#111"; ctx.fillText(`finish ${r.makespan}`, X(r.makespan) + 4, 14);
    info.innerHTML = (best ? `Best priority order for cost of delay, found by trying all ${best.tried.toLocaleString()} orders. ` : `Planned by <b>${RULES[rs.value]}</b>. `) +
      `Order: <b>${r.order.map(j => "T" + F[j].id).join(" ")}</b>. Finishes in week <b>${r.makespan}</b> with total cost of delay <b>${Math.round(r.cost)}</b>.`;
    const rows = Object.entries(RULES).map(([k, v]) => { const x = byRule(F, E, m, k); return `<tr${k === rs.value && !best ? ' class="ws-on"' : ""}><td>${v}</td><td>${x.makespan}</td><td>${Math.round(x.cost)}</td></tr>`; }).join("");
    tab.innerHTML = `<table><thead><tr><th>rule, for these settings</th><th>finish week</th><th>cost of delay</th></tr></thead><tbody>${rows}</tbody></table>`;
  }
  const reset = () => { best = null; draw(); };
  ti.oninput = reset; rs.onchange = reset; ss.onchange = reset; shi.onchange = reset;
  bReset.onclick = () => { ti.value = 3; shi.checked = false; ss.value = ""; rs.value = "wsjf"; boxes.forEach((c, i) => { c.checked = true; on[i] = true; }); reset(); };
  bBest.onclick = () => { const { F, E, m } = state(); best = bestForCost(F, E, m); draw(); };
  draw();
}
