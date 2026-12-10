// Lion and man in a circular arena, equal top speeds. Choose the lion's strategy and how the man moves; steer him yourself
// with the pointer, or let him run round the edge or follow Besicovitch's straight legs.
export function stepLion(L, M, rho, lion, dt) {
  if (lion === "pursuit") { const dx = M[0] - L[0], dy = M[1] - L[1], d = Math.hypot(dx, dy), s = Math.min(dt, d); return { L: [L[0] + dx / d * s, L[1] + dy / d * s], rho }; }
  const rm = Math.hypot(M[0], M[1]); if (rm < 1e-9) return { L, rho };
  const phiL = Math.atan2(L[1], L[0]), phiM = Math.atan2(M[1], M[0]); let dphi = ((phiM - phiL + 3 * Math.PI) % (2 * Math.PI)) - Math.PI;
  if (rho < 1e-9) dphi = 0;
  const tang = rho * Math.abs(dphi);
  if (tang > dt) { const ang = phiL + Math.sign(dphi) * dt / rho; return { L: [rho * Math.cos(ang), rho * Math.sin(ang)], rho }; }   // still catching up with the man's radius
  const r2 = Math.min(rm, rho + Math.sqrt(dt * dt - tang * tang)); return { L: [r2 * M[0] / rm, r2 * M[1] / rm], rho: r2 };
}
export function mountLionMan(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const box = el("div", "lm-box"), cv = el("canvas", "lm-canvas"), side = el("div", "lm-side"); box.append(cv, side); host.append(box);
  const sel = (label, opts) => { const l = el("label", "lm-lab"), s = el("select"); for (const [k, v] of opts) s.append(new Option(v, k)); l.append(el("span", null, label), s); side.append(l); return s; };
  const ls = sel("Lion", [["radius", "keeps to the man's radius"], ["pursuit", "runs straight at the man"]]);
  const ms = sel("Man", [["steer", "you steer (follows the pointer)"], ["edge", "runs round the edge"], ["besicovitch", "Besicovitch's legs"]]);
  const btns = el("div", "lm-btns"), bGo = el("button", "lm-btn", "Start"), bReset = el("button", "lm-btn", "Reset"); btns.append(bGo, bReset); side.append(btns);
  const info = el("div", "lm-info"); side.append(info);
  let L, M, rho, t, i, left, u, run, caught, dmin, trailL, trailM, ptr = null, raf = null;
  const reset = () => { L = [0, 0]; M = [0.3, 0]; rho = 0; t = 0; i = 1; left = 0.7; u = null; run = false; caught = false; dmin = 1; trailL = []; trailM = []; bGo.textContent = "Start"; draw(); };
  function stepMan(dt) {
    const m = ms.value;
    if (m === "edge") { const r = Math.hypot(M[0], M[1]); let v = r > 0.999 ? [-M[1] / r, M[0] / r] : [M[0] / r, M[1] / r]; M = [M[0] + v[0] * dt, M[1] + v[1] * dt]; }
    else if (m === "besicovitch") {
      if (!u) { const dx = M[0] - L[0], dy = M[1] - L[1], d = Math.hypot(dx, dy); u = [-dy / d, dx / d]; if (u[0] * M[0] + u[1] * M[1] > 0) u = [-u[0], -u[1]]; }
      M = [M[0] + u[0] * dt, M[1] + u[1] * dt]; left -= dt; if (left <= 0) { i++; left = 0.7 / i; u = null; }
    } else if (ptr) { const dx = ptr[0] - M[0], dy = ptr[1] - M[1], d = Math.hypot(dx, dy); if (d > 1e-6) { const s = Math.min(dt, d); M = [M[0] + dx / d * s, M[1] + dy / d * s]; } }
    const r = Math.hypot(M[0], M[1]); if (r > 1) M = [M[0] / r, M[1] / r];
  }
  function tick() {
    if (!run) return;
    for (let k = 0; k < 40 && !caught; k++) {
      const dt = 0.0004; stepMan(dt); const s = stepLion(L, M, rho, ls.value, dt); L = s.L; rho = s.rho; t += dt;
      const d = Math.hypot(M[0] - L[0], M[1] - L[1]); dmin = Math.min(dmin, d); if (d < 0.004) caught = true;
    }
    trailL.push(L.slice()); trailM.push(M.slice()); if (trailL.length > 1500) { trailL.shift(); trailM.shift(); }
    draw(); if (caught) { run = false; bGo.textContent = "Start"; } else raf = requestAnimationFrame(tick);
  }
  function draw() {
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth ? host.clientWidth - 260 : 400, 400);
    cv.style.width = W + "px"; cv.style.height = W + "px"; cv.width = W * d; cv.height = W * d;
    const ctx = cv.getContext("2d"); ctx.scale(d, d); const X = (p) => [W / 2 + p[0] * (W / 2 - 8), W / 2 - p[1] * (W / 2 - 8)];
    ctx.fillStyle = "#fbfaf7"; ctx.beginPath(); ctx.arc(W / 2, W / 2, W / 2 - 8, 0, 2 * Math.PI); ctx.fill(); ctx.strokeStyle = "#999"; ctx.stroke();
    const trail = (tr, col) => { if (tr.length < 2) return; ctx.strokeStyle = col; ctx.lineWidth = 1.5; ctx.beginPath(); tr.forEach((p, k) => { const [x, y] = X(p); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); ctx.stroke(); };
    trail(trailM, "rgba(31,95,168,.6)"); trail(trailL, "rgba(217,98,43,.6)");
    const dot = (p, col) => { const [x, y] = X(p); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, 6, 0, 2 * Math.PI); ctx.fill(); };
    dot(M, "#1f5fa8"); dot(L, "#d9622b");
    const dist = Math.hypot(M[0] - L[0], M[1] - L[1]);
    info.innerHTML = `Time <b>${t.toFixed(2)}</b> (the arena has radius 1, top speed 1). Distance <b>${dist.toFixed(4)}</b>.` +
      (ms.value === "besicovitch" ? ` Besicovitch leg <b>${i}</b>.` : "") + (caught ? ` <b style="color:#d9622b">Caught.</b>` : "") +
      `<br><span style="color:#1f5fa8">●</span> man &nbsp;<span style="color:#d9622b">●</span> lion. The simulation calls it a catch within 0.004; in Besicovitch's case that is rounding, not the lion's skill.`;
  }
  cv.onpointermove = (e) => { const r = cv.getBoundingClientRect(), W = r.width; ptr = [(e.clientX - r.left - W / 2) / (W / 2 - 8), -(e.clientY - r.top - W / 2) / (W / 2 - 8)]; };
  bGo.onclick = () => { if (caught) reset(); run = !run; bGo.textContent = run ? "Pause" : "Start"; if (run) raf = requestAnimationFrame(tick); };
  bReset.onclick = () => { if (raf) cancelAnimationFrame(raf); reset(); }; ls.onchange = bReset.onclick; ms.onchange = bReset.onclick;
  reset();
}
