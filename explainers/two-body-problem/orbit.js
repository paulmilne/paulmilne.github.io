// Two-body orbit explorer. Two masses attract by Newtonian gravity (G = 1, total mass M = 1, so mu = 1). Drag the
// velocity arrow to set the relative velocity at the start; the mass ratio sets how the two bodies share the motion
// about their centre of mass. The orbit is solved analytically with Kepler's equation, not integrated.
export function elements(r0, v0, mu = 1) {
  const r = Math.hypot(r0[0], r0[1]), v2 = v0[0] ** 2 + v0[1] ** 2, h = r0[0] * v0[1] - r0[1] * v0[0], eps = v2 / 2 - mu / r;
  const rv = r0[0] * v0[0] + r0[1] * v0[1], ev = [((v2 - mu / r) * r0[0] - rv * v0[0]) / mu, ((v2 - mu / r) * r0[1] - rv * v0[1]) / mu];
  const e = Math.hypot(ev[0], ev[1]), w = Math.atan2(ev[1], ev[0]), p = h * h / mu, a = Math.abs(eps) > 1e-12 ? -mu / (2 * eps) : Infinity;
  return { h, eps, e, w, p, a, ev };
}
export function propagate(el, r0, t, mu = 1) {
  // returns the relative position at time t after the start, for elliptic and hyperbolic orbits
  const { e, w, p, a, h } = el, s = Math.sign(h) || 1, nu0 = Math.atan2(r0[1], r0[0]) - w;
  if (e < 1) {
    const n = Math.sqrt(mu / a ** 3), E0 = 2 * Math.atan(Math.sqrt((1 - e) / (1 + e)) * Math.tan(s * nu0 / 2)), M = E0 - e * Math.sin(E0) + n * t;
    let E = M; for (let k = 0; k < 40; k++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
    const nu = 2 * Math.atan2(Math.sqrt(1 + e) * Math.sin(E / 2), Math.sqrt(1 - e) * Math.cos(E / 2)), r = a * (1 - e * Math.cos(E)), th = w + s * nu;
    return [r * Math.cos(th), r * Math.sin(th)];
  }
  const ah = -a, n = Math.sqrt(mu / ah ** 3), F0 = 2 * Math.atanh(Math.sqrt((e - 1) / (e + 1)) * Math.tan(s * nu0 / 2)), M = e * Math.sinh(F0) - F0 + n * t;
  let F = Math.asinh(M / e); for (let k = 0; k < 60; k++) F -= (e * Math.sinh(F) - F - M) / (e * Math.cosh(F) - 1);
  const nu = 2 * Math.atan(Math.sqrt((e + 1) / (e - 1)) * Math.tanh(F / 2)), r = p / (1 + e * Math.cos(nu)), th = w + s * nu;
  return [r * Math.cos(th), r * Math.sin(th)];
}
export function mountOrbit(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "ob-wrap"), ctl = el("div", "ob-ctl"), cv = el("canvas", "ob-canvas"), info = el("div", "ob-info"); wrap.append(ctl, cv, info); host.append(wrap);
  const lq = el("label", "ob-lab"), sq = el("span"), iq = el("input"); iq.type = "range"; Object.assign(iq, { min: 0, max: 1, step: 0.01, value: 0.1 }); lq.append(sq, iq); ctl.append(lq);
  const la = el("label", "ob-chk"), ia = el("input"); ia.type = "checkbox"; ia.checked = true; la.append(ia, document.createTextNode(" show equal-time areas")); ctl.append(la);
  const bp = el("button", "ob-btn", "Pause"); ctl.append(bp);
  [["circle", [0, 1]], ["ellipse", [0, 0.75]], ["escape (parabola)", [0, 1.4143]], ["hyperbola", [0.3, 1.6]]].forEach(([n, v]) => { const b = el("button", "ob-btn", n); b.onclick = () => { vel = v.slice(); t = 0; trail = []; }; ctl.append(b); });
  const r0 = [1, 0]; let vel = [0, 0.75], t = 0, running = true, trail = [], drag = false, last = performance.now();
  const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth || 700, 720), H = 420; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d;
  const ctx = cv.getContext("2d"); ctx.setTransform(d, 0, 0, d, 0, 0);
  const sc = 125, ox = W * 0.62, oy = H / 2, X = (x) => ox + x * sc, Y = (y) => oy - y * sc, VS = 1.0;   // velocity arrow: 1 unit of speed = 1 unit of length
  const tip = () => [X(r0[0] + vel[0] * VS), Y(r0[1] + vel[1] * VS)];
  const pos = (ev) => { const b = cv.getBoundingClientRect(); return [(ev.clientX - b.left), (ev.clientY - b.top)]; };
  cv.addEventListener("pointerdown", (ev) => { const [x, y] = pos(ev), [tx, ty] = tip(); if (Math.hypot(x - tx, y - ty) < 18) { drag = true; cv.setPointerCapture(ev.pointerId); } });
  cv.addEventListener("pointermove", (ev) => { if (!drag) return; const [x, y] = pos(ev); vel = [((x - ox) / sc - r0[0]) / VS, (-(y - oy) / sc - r0[1]) / VS]; t = 0; trail = []; });
  cv.addEventListener("pointerup", () => { drag = false; });
  bp.onclick = () => { running = !running; bp.textContent = running ? "Pause" : "Play"; };
  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now; if (running && !drag) t += dt * 1.2;
    const q = +iq.value; sq.textContent = `Mass ratio m₂ / (m₁ + m₂) = ${q.toFixed(2)}`;
    const E = elements(r0, vel), sp = Math.hypot(vel[0], vel[1]);
    ctx.clearRect(0, 0, W, H);
    // orbit of the relative coordinate, drawn about body 1's share
    const draw = (scale, col, lw) => { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath(); let first = true;
      const lim = E.e < 1 ? Math.PI : Math.acos(-1 / E.e) - 1e-3;
      for (let i = 0; i <= 600; i++) { const nu = -lim + 2 * lim * i / 600, r = E.p / (1 + E.e * Math.cos(nu)); if (r < 0 || r > 12) { first = true; continue; }
        const x = scale * r * Math.cos(nu + E.w), y = scale * r * Math.sin(nu + E.w); if (first) { ctx.moveTo(X(x), Y(y)); first = false; } else ctx.lineTo(X(x), Y(y)); }
      ctx.stroke(); };
    const T = E.e < 1 ? 2 * Math.PI * Math.sqrt(E.a ** 3) : null;
    if (ia.checked && E.e < 1) { for (let k = 0; k < 2; k++) { const t0 = k * T / 2, pts = []; for (let i = 0; i <= 30; i++) pts.push(propagate(E, r0, t0 + i * T / 12 / 30));
        ctx.fillStyle = k ? "rgba(217,98,43,.22)" : "rgba(31,95,168,.22)"; ctx.beginPath(); ctx.moveTo(X(0), Y(0)); pts.forEach(p => ctx.lineTo(X((1 - q) * p[0]), Y((1 - q) * p[1]))); ctx.closePath(); ctx.fill(); } }
    draw(1 - q, "#1f5fa8", 1.6); if (q > 0.01) draw(-q, "#d9622b", 1.6);
    const rel = propagate(E, r0, t), b2 = [(1 - q) * rel[0], (1 - q) * rel[1]], b1 = [-q * rel[0], -q * rel[1]];
    ctx.strokeStyle = "#999"; ctx.beginPath(); ctx.moveTo(X(-6), Y(0)); ctx.stroke();
    ctx.fillStyle = "#333"; ctx.font = "16px sans-serif"; ctx.fillText("+", X(0) - 5, Y(0) + 5);
    const R1 = 6 + 10 * Math.cbrt(1 - q), R2 = 4 + 10 * Math.cbrt(q);
    ctx.fillStyle = "#f4b400"; ctx.beginPath(); ctx.arc(X(b1[0]), Y(b1[1]), R1, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = "#1f5fa8"; ctx.beginPath(); ctx.arc(X(b2[0]), Y(b2[1]), R2, 0, 2 * Math.PI); ctx.fill();
    // start point and draggable velocity arrow (relative velocity)
    const sx = X((1 - q) * r0[0]), sy = Y(0), [tx, ty] = tip();
    ctx.strokeStyle = "#2a9d6f"; ctx.fillStyle = "#2a9d6f"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X(r0[0]), Y(r0[1])); ctx.lineTo(tx, ty); ctx.stroke(); ctx.beginPath(); ctx.arc(tx, ty, 7, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = "#555"; ctx.font = "11px sans-serif"; ctx.fillText("drag the green handle to set the starting velocity", 8, 16); ctx.fillText("+ centre of mass", 8, 32);
    const kind = E.e < 1e-3 ? "circle" : E.e < 0.999 ? "ellipse" : E.e < 1.001 ? "parabola" : "hyperbola";
    info.innerHTML = `Starting speed <b>${sp.toFixed(3)}</b> (circular 1, escape ${Math.SQRT2.toFixed(3)}). Orbit: <b>${kind}</b>, eccentricity <b>${E.e.toFixed(3)}</b>, energy per unit reduced mass <b>${E.eps.toFixed(3)}</b>` +
      (E.e < 1 ? `, semi-major axis ${E.a.toFixed(3)}, period ${T.toFixed(2)} (Kepler's third law, 2π a<sup>3/2</sup>)` : `, speed at infinity ${Math.sqrt(Math.max(0, 2 * E.eps)).toFixed(3)}`) +
      `. Angular momentum ${E.h.toFixed(3)} stays constant, which is why ${E.e < 1 ? "the two shaded areas, each swept in a twelfth of an orbit, are equal" : "the motion stays in one plane"}.`;
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
