// Bead on a spinning hoop, solved Newton's way in the rotating frame. The equation of motion along the hoop is
//   R θ'' = −g sin θ + ω² R sin θ cos θ − c R θ'   (gravity, centrifugal force, optional friction)
// The normal force does no work and drops out of the tangential equation, but Newton needs it to keep the bead on the
// hoop; it is computed and shown. Units: g = R = 1.
export function step(s, w, c, h) {
  const f = (th, om) => -Math.sin(th) + w * w * Math.sin(th) * Math.cos(th) - c * om;
  const [th, om] = s, k1 = [om, f(th, om)], k2 = [om + h / 2 * k1[1], f(th + h / 2 * k1[0], om + h / 2 * k1[1])],
    k3 = [om + h / 2 * k2[1], f(th + h / 2 * k2[0], om + h / 2 * k2[1])], k4 = [om + h * k3[1], f(th + h * k3[0], om + h * k3[1])];
  return [th + h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]), om + h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])];
}
export function normalForce(th, om, w) {
  // radial (towards centre) components in the rotating frame: N_in-plane + gravity + centrifugal = m * centripetal (R θ'^2)
  // N_in-plane (towards centre) = θ'^2 − cos θ·(−1)... computed: N = θ'^2 + cos θ + ω² sin² θ   (units of m g); out-of-plane part = 2 ω θ' cos θ (Coriolis)
  return { inPlane: om * om + Math.cos(th) + w * w * Math.sin(th) ** 2, outOfPlane: 2 * w * om * Math.cos(th) };
}
export function mountHoop(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "hp-wrap"), ctl = el("div", "hp-ctl"), row = el("div", "hp-row"), cA = el("canvas", "hp-canvas"), cB = el("canvas", "hp-canvas"), info = el("div", "hp-info");
  row.append(cA, cB); wrap.append(ctl, row, info); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "hp-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sw, lw] = mk(0, 3, 0.01, 1.5), [sc, lc] = mk(0, 0.5, 0.01, 0.08);
  const bK = el("button", "hp-btn", "Nudge the bead"); ctl.append(bK);
  let s = [0.05, 0];
  bK.onclick = () => { s = [s[0] + 0.3, s[1] + 0.5]; };
  const d = window.devicePixelRatio || 1;
  const size = (cv, W, H) => { cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d; const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); return c; };
  const arrow = (c, x0, y0, x1, y1, col) => { c.strokeStyle = col; c.fillStyle = col; c.lineWidth = 2; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); const a = Math.atan2(y1 - y0, x1 - x0); c.beginPath(); c.moveTo(x1, y1); c.lineTo(x1 - 8 * Math.cos(a - .4), y1 - 8 * Math.sin(a - .4)); c.lineTo(x1 - 8 * Math.cos(a + .4), y1 - 8 * Math.sin(a + .4)); c.fill(); };
  let phi = 0, last = performance.now();
  function frame(now) {
    const dt = Math.min(0.04, (now - last) / 1000); last = now; const w = +sw.value, cc = +sc.value;
    lw.textContent = `Spin rate ω = ${w.toFixed(2)} √(g/R)${w > 1 ? "  (above critical)" : ""}`; lc.textContent = `Friction c = ${cc.toFixed(2)}`;
    for (let k = 0; k < 10; k++) s = step(s, w, cc, dt / 10 * 2.5);
    phi += w * dt * 2.5;
    const W = Math.min(330, Math.max(240, ((host.clientWidth || 700) - 20) / 2)), H = 300;
    let c = size(cA, W, H); c.clearRect(0, 0, W, H); const R = 105, cx = W / 2, cy = H / 2 + 5;
    // hoop seen side-on, foreshortened by its rotation
    const sx = Math.cos(phi); c.strokeStyle = "#999"; c.lineWidth = 1.5; c.beginPath(); c.ellipse(cx, cy, Math.max(2, Math.abs(sx) * R), R, 0, 0, 2 * Math.PI); c.stroke();
    c.setLineDash([4, 4]); c.beginPath(); c.moveTo(cx, cy - R - 20); c.lineTo(cx, cy + R + 20); c.stroke(); c.setLineDash([]);
    const bx = cx + R * Math.sin(s[0]) * sx, by = cy + R * Math.cos(s[0]);
    c.fillStyle = "#1f5fa8"; c.beginPath(); c.arc(bx, by, 8, 0, 2 * Math.PI); c.fill();
    c.fillStyle = "#555"; c.font = "11px sans-serif"; c.fillText("lab view", 8, 16);
    // right: rotating frame with forces, and effective potential
    c = size(cB, W, H); c.clearRect(0, 0, W, H); const r2 = 70, cx2 = W / 2, cy2 = 95;
    c.strokeStyle = "#999"; c.beginPath(); c.arc(cx2, cy2, r2, 0, 2 * Math.PI); c.stroke();
    const px = cx2 + r2 * Math.sin(s[0]), py = cy2 + r2 * Math.cos(s[0]), F = 26, N = normalForce(s[0], s[1], w);
    arrow(c, px, py, px, py + F, "#b03a2e"); arrow(c, px, py, px + F * w * w * Math.sin(s[0]), py, "#7b4fa8");
    arrow(c, px, py, px + (cx2 - px) / r2 * F * N.inPlane, py + (cy2 - py) / r2 * F * N.inPlane, "#d9622b");
    c.fillStyle = "#1f5fa8"; c.beginPath(); c.arc(px, py, 6, 0, 2 * Math.PI); c.fill();
    c.fillStyle = "#555"; c.fillText("rotating frame", 8, 16);
    c.fillStyle = "#b03a2e"; c.fillText("gravity", 8, 32); c.fillStyle = "#7b4fa8"; c.fillText("centrifugal", 8, 46); c.fillStyle = "#d9622b"; c.fillText("normal (in plane)", 8, 60);
    // effective potential U(θ) = −cos θ − ½ ω² sin² θ
    const top = 185, hh = 100, X = (th) => 20 + (W - 40) * (th + Math.PI) / (2 * Math.PI), Us = []; for (let i = 0; i <= 200; i++) { const th = -Math.PI + 2 * Math.PI * i / 200; Us.push(-Math.cos(th) - 0.5 * w * w * Math.sin(th) ** 2); }
    const mn = Math.min(...Us), mx = Math.max(...Us), Y = (u) => top + hh * (1 - (u - mn) / (mx - mn + 1e-9));
    c.strokeStyle = "#2a9d6f"; c.lineWidth = 1.8; c.beginPath(); Us.forEach((u, i) => { const x = X(-Math.PI + 2 * Math.PI * i / 200); i ? c.lineTo(x, Y(u)) : c.moveTo(x, Y(u)); }); c.stroke(); c.lineWidth = 1;
    const thw = ((s[0] + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; c.fillStyle = "#1f5fa8"; c.beginPath(); c.arc(X(thw), Y(-Math.cos(thw) - 0.5 * w * w * Math.sin(thw) ** 2), 5, 0, 2 * Math.PI); c.fill();
    c.fillStyle = "#555"; c.fillText("effective potential along the hoop", 20, top - 6);
    const eq = w > 1 ? Math.acos(1 / (w * w)) * 180 / Math.PI : 0;
    info.innerHTML = `Bead at θ = <b>${(thw * 180 / Math.PI).toFixed(1)}°</b>. Stable equilibrium: ${w > 1 ? `<b>±${eq.toFixed(1)}°</b> (cos θ* = g/(Rω²)); the bottom is now unstable` : "<b>the bottom</b>"}. ` +
      `Normal force needed to hold the bead on the hoop: ${N.inPlane.toFixed(2)} mg in the hoop's plane and ${Math.abs(N.outOfPlane).toFixed(2)} mg sideways (the Coriolis part). Newton must find these; Lagrange never needs them.`;
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
