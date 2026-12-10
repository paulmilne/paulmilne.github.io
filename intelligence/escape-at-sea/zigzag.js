// Zigzag against torpedo aim. A ship at 12 knots zigzags by +-alpha about its base course at irregular intervals; a
// submarine estimates the ship's course and speed from the last two minutes and fires a 35-knot torpedo at the predicted
// position. The shot hits if the ship is within half a ship length (65 yards) of the aim point when the torpedo arrives.
const KN = 2025.4 / 3600;
export function makeTrack(alphaDeg, legMin, legMax, rand) {
  const a = alphaDeg * Math.PI / 180, legs = []; let t = 0;
  while (t < 3 * 3600) { const L = 60 * (legMin + (legMax - legMin) * rand()); legs.push([t, t + L, a * (rand() < 0.5 ? 1 : -1)]); t += L; }
  return legs;
}
export function pos(legs, tt, v = 12) { let x = 0, y = 0; for (const [s, e, h] of legs) { if (tt <= s) break; const dt = Math.min(tt, e) - s; x += v * KN * dt * Math.cos(h); y += v * KN * dt * Math.sin(h); } return [x, y]; }
export function shot(legs, tf, rangeYd, v = 12, vt = 35, obs = 120, half = 65) {
  const p = pos(legs, tf, v), q = pos(legs, tf - obs, v), vel = [(p[0] - q[0]) / obs, (p[1] - q[1]) / obs], run = rangeYd / (vt * KN);
  const aim = [p[0] + vel[0] * run, p[1] + vel[1] * run], act = pos(legs, tf + run, v);
  return { p, aim, act, run, hit: Math.hypot(act[0] - aim[0], act[1] - aim[1]) <= half };
}
export function mountZigzag(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const box = el("div", "zz-box"), cv = el("canvas", "zz-canvas"), side = el("div", "zz-side"); box.append(cv, side); host.append(box);
  const slider = (min, max, step, val) => { const l = el("label", "zz-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); side.append(l); return { i, s }; };
  const al = slider(0, 60, 5, 30), rg = slider(400, 3000, 100, 1000), lg = slider(2, 20, 1, 10);
  const btns = el("div", "zz-btns"), b1 = el("button", "zz-btn", "Fire one torpedo"), b200 = el("button", "zz-btn", "Fire 500"), bNew = el("button", "zz-btn", "New zigzag"); btns.append(b1, b200, bNew); side.append(btns);
  const info = el("div", "zz-info"); side.append(info);
  let rand = Math.random, legs, last = null, shots = 0, hits = 0;
  const reset = () => { legs = makeTrack(+al.i.value, +lg.i.value, 2 * +lg.i.value, rand); last = null; shots = 0; hits = 0; draw(); };
  const fire = (k) => { for (let j = 0; j < k; j++) { const tf = 3600 + 3600 * rand(); last = shot(legs, tf, +rg.i.value); shots++; hits += last.hit; } draw(); };
  function draw() {
    al.s.textContent = `Zigzag: ${al.i.value}° either side of the base course`; rg.s.textContent = `Firing range: ${rg.i.value} yards`; lg.s.textContent = `Legs last ${lg.i.value} to ${2 * lg.i.value} minutes`;
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth ? host.clientWidth - 260 : 440, 440), H = W * 0.62;
    cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
    const ctx = cv.getContext("2d"); ctx.scale(d, d); ctx.fillStyle = "#f4f8fc"; ctx.fillRect(0, 0, W, H);
    const t0 = last ? 3600 + 0 : 3600, centre = last ? last.p : pos(legs, 5400), span = 6000, sc = W / span;
    const X = p => [W / 2 + (p[0] - centre[0]) * sc, H / 2 - (p[1] - centre[1]) * sc];
    ctx.strokeStyle = "#1f5fa8"; ctx.lineWidth = 1.5; ctx.beginPath();
    for (let tt = 0; tt <= 3 * 3600; tt += 20) { const [x, y] = X(pos(legs, tt)); tt ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke();
    if (last) {
      const [ax, ay] = X(last.aim), [px, py] = X(last.act), [sx, sy] = X(last.p);
      ctx.fillStyle = "#1f5fa8"; ctx.beginPath(); ctx.arc(sx, sy, 4, 0, 2 * Math.PI); ctx.fill();
      ctx.strokeStyle = "#d9622b"; ctx.setLineDash([5, 4]); ctx.beginPath(); ctx.moveTo(ax, ay + (+rg.i.value) * sc); ctx.lineTo(ax, ay); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = "#d9622b"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(ax, ay, Math.max(3, 65 * sc), 0, 2 * Math.PI); ctx.stroke();
      ctx.fillStyle = last.hit ? "#b03a2e" : "#2a9d6f"; ctx.beginPath(); ctx.arc(px, py, 5, 0, 2 * Math.PI); ctx.fill();
    }
    info.innerHTML = (last ? `Last shot: <b style="color:${last.hit ? '#b03a2e' : '#2a9d6f'}">${last.hit ? "hit" : "miss"}</b> (torpedo run ${Math.round(last.run)} s). ` : "") +
      `Shots <b>${shots}</b>, hits <b>${hits}</b>${shots ? ` (${Math.round(100 * hits / shots)}%)` : ""}. Speed of advance along the base course: <b>${Math.round(100 * Math.cos(al.i.value * Math.PI / 180))}%</b>.` +
      `<br>Blue: the ship's track. Orange circle: where the torpedo was aimed. Dot: where the ship actually was.`;
  }
  al.i.oninput = reset; lg.i.oninput = reset; rg.i.oninput = () => { shots = 0; hits = 0; last = null; draw(); };
  b1.onclick = () => fire(1); b200.onclick = () => fire(500); bNew.onclick = reset;
  reset();
}
