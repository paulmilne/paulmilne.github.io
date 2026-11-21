// Pendulum phase space, H = p²/2 − cos q. Click to launch a trajectory; drop a blob of states and watch it flow.
// The blob's area is computed as it moves: preserved by a symplectic integrator (Liouville), not by explicit Euler.
export function flowStep(q, p, h, method) {
  if (method === "symplectic") { const p1 = p - h * Math.sin(q); return [q + h * p1, p1]; }
  if (method === "leapfrog") { const ph = p - h / 2 * Math.sin(q), q1 = q + h * ph; return [q1, ph - h / 2 * Math.sin(q1)]; }
  return [q + h * p, p - h * Math.sin(q)];   // explicit Euler
}
export function polyArea(Q, P) { let A = 0; for (let i = 0; i < Q.length; i++) { const j = (i + 1) % Q.length; A += Q[i] * P[j] - Q[j] * P[i]; } return Math.abs(A) / 2; }
export function mountPhase(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "ph-wrap"), ctl = el("div", "ph-ctl"), cv = el("canvas", "ph-canvas"), info = el("div", "ph-info"); wrap.append(ctl, cv, info); host.append(wrap);
  const sel = el("select", "ph-sel"); [["symplectic", "symplectic Euler"], ["leapfrog", "leapfrog"], ["euler", "explicit Euler"]].forEach(([v, t]) => { const o = el("option", null, t); o.value = v; sel.append(o); }); ctl.append(sel);
  const bBlob = el("button", "ph-btn", "Drop a blob"), bClear = el("button", "ph-btn", "Clear"); ctl.append(bBlob, bClear);
  const hint = el("span", "ph-hint", "Click anywhere to launch a trajectory."); ctl.append(hint);
  const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 720), H = 380; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
  const ctx = cv.getContext("2d"); ctx.setTransform(d, 0, 0, d, 0, 0);
  const X = (q) => 30 + (W - 40) * (q + Math.PI) / (2 * Math.PI), Y = (p) => 10 + (H - 40) * (1 - (p + 3) / 6), Q = (x) => (x - 30) / (W - 40) * 2 * Math.PI - Math.PI, P = (y) => 3 - (y - 10) / (H - 40) * 6;
  // background: energy contours, drawn once
  const bg = document.createElement("canvas"); bg.width = W * d; bg.height = H * d; const b = bg.getContext("2d"); b.setTransform(d, 0, 0, d, 0, 0);
  const levels = [-0.9, -0.7, -0.45, -0.15, 0.2, 0.6, 1.0, 1.5, 2.2, 3.0];
  for (const E of levels) { b.strokeStyle = E === 1.0 ? "#b03a2e" : "#d8d8d8"; b.lineWidth = E === 1.0 ? 1.6 : 1;
    for (const sgn of [1, -1]) { b.beginPath(); let first = true; for (let i = 0; i <= 400; i++) { const q = -Math.PI + 2 * Math.PI * i / 400, v = 2 * (E + Math.cos(q)); if (v < 0) { first = true; continue; } const p = sgn * Math.sqrt(v); if (first) { b.moveTo(X(q), Y(p)); first = false; } else b.lineTo(X(q), Y(p)); } b.stroke(); } }
  b.fillStyle = "#777"; b.font = "11px sans-serif"; b.fillText("angle q", W - 60, H - 8); b.fillText("momentum p", 34, 20); b.fillText("−π", X(-Math.PI) - 4, H - 8); b.fillText("π", X(Math.PI) - 8, H - 8);
  let trajs = [], blob = null, blob0Area = 0, t = 0;
  cv.addEventListener("click", (ev) => { const r = cv.getBoundingClientRect(); trajs.push({ q: Q(ev.clientX - r.left), p: P(ev.clientY - r.top), pts: [] }); if (trajs.length > 12) trajs.shift(); });
  bBlob.onclick = () => { const n = 300, Qs = [], Ps = []; for (let i = 0; i < n; i++) { const a = 2 * Math.PI * i / n; Qs.push(1.2 + 0.35 * Math.cos(a)); Ps.push(0.35 * Math.sin(a)); } blob = { Q: Qs, P: Ps }; blob0Area = polyArea(Qs, Ps); t = 0; };
  bClear.onclick = () => { trajs = []; blob = null; };
  const wrapQ = (q) => ((q + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
  function frame() {
    const m = sel.value, h = 0.03;
    for (const tr of trajs) for (let k = 0; k < 3; k++) { [tr.q, tr.p] = flowStep(tr.q, tr.p, h, m); tr.pts.push([wrapQ(tr.q), tr.p]); if (tr.pts.length > 1500) tr.pts.shift(); }
    if (blob) { for (let k = 0; k < 2; k++) for (let i = 0; i < blob.Q.length; i++) [blob.Q[i], blob.P[i]] = flowStep(blob.Q[i], blob.P[i], h, m); t += 2 * h; }
    ctx.clearRect(0, 0, W, H); ctx.drawImage(bg, 0, 0, W, H);
    trajs.forEach((tr, k) => { ctx.fillStyle = `hsl(${(k * 47) % 360},60%,45%)`; for (const [q, p] of tr.pts) ctx.fillRect(X(q) - 0.8, Y(p) - 0.8, 1.6, 1.6); });
    if (blob) { ctx.fillStyle = "rgba(31,95,168,.35)"; ctx.strokeStyle = "#1f5fa8"; ctx.beginPath(); blob.Q.forEach((q, i) => i ? ctx.lineTo(X(q), Y(blob.P[i])) : ctx.moveTo(X(q), Y(blob.P[i]))); ctx.closePath(); ctx.fill(); ctx.stroke(); }
    const A = blob ? polyArea(blob.Q, blob.P) : null;
    info.innerHTML = `The grey curves are levels of the energy H = p²/2 − cos q; the red one is the separatrix between swinging and spinning. ` +
      (blob ? `Blob area: <b>${A.toFixed(4)}</b> (started at ${blob0Area.toFixed(4)}, ${(100 * (A / blob0Area - 1)).toFixed(2)}% change after time ${t.toFixed(1)}).` : "Drop a blob to watch a set of states move together.");
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
