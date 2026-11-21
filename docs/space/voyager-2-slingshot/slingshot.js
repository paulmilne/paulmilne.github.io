// Gravity assist explorer. Left: the flyby in the planet's frame, a hyperbola whose speed is the same going out as
// coming in. Right: the velocity diagram in the Sun's frame, where adding the planet's own orbital velocity turns a
// change of direction into a change of speed.
const PLANETS = {
  jupiter: { name: "Jupiter", mu: 1.26686534e8, R: 71492, Vp: 12.74 },
  saturn:  { name: "Saturn",  mu: 3.7931187e7,  R: 60268, Vp: 9.59 },
  uranus:  { name: "Uranus",  mu: 5.793939e6,   R: 25559, Vp: 6.83 },
  neptune: { name: "Neptune", mu: 6.836529e6,   R: 24764, Vp: 5.43 },
};
const PRESETS = {
  "Voyager 2 at Jupiter": { p: "jupiter", vinf: 7.88, th: -131.0, rp: 9.7, side: 1 },
  "Voyager 2 at Saturn":  { p: "saturn",  vinf: 10.8, th: -81.9, rp: 2.62, side: 1 },
  "Voyager 2 at Uranus":  { p: "uranus",  vinf: 14.75, th: -74.2, rp: 4.19, side: 1 },
  "Same, other side of Jupiter": { p: "jupiter", vinf: 7.88, th: -131.0, rp: 9.7, side: -1 },
};
export function flyby(P, vinf, thDeg, rpR, side) {
  const rp = rpR * P.R, e = 1 + rp * vinf * vinf / P.mu, delta = 2 * Math.asin(1 / e), th = thDeg * Math.PI / 180, th2 = th + side * delta;
  const vin = [vinf * Math.cos(th), vinf * Math.sin(th)], vout = [vinf * Math.cos(th2), vinf * Math.sin(th2)];
  const hin = [P.Vp + vin[0], vin[1]], hout = [P.Vp + vout[0], vout[1]], n = (v) => Math.hypot(v[0], v[1]);
  return { e, delta, vin, vout, hin, hout, sin: n(hin), sout: n(hout), rp };
}
export function mountSlingshot(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "gs-wrap"), pre = el("div", "gs-pre"), ctl = el("div", "gs-ctl"), row = el("div", "gs-row"), cA = el("canvas", "gs-canvas"), cB = el("canvas", "gs-canvas"), info = el("div", "gs-info");
  row.append(cA, cB); wrap.append(pre, ctl, row, info); host.append(wrap);
  const sel = el("select", "gs-sel"); Object.entries(PLANETS).forEach(([k, v]) => { const o = el("option", null, v.name); o.value = k; sel.append(o); });
  const mk = (min, max, step, val) => { const l = el("label", "gs-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  ctl.append(sel);
  const [sv, lv] = mk(1, 20, 0.05, 7.88), [st, lt] = mk(-180, 180, 0.5, -131), [sr, lr] = mk(1.05, 40, 0.05, 9.7);
  const sideL = el("label", "gs-chk"), sideI = el("input"); sideI.type = "checkbox"; sideI.checked = false; sideL.append(sideI, document.createTextNode(" pass on the other side")); ctl.append(sideL);
  Object.entries(PRESETS).forEach(([name, q]) => { const b = el("button", "gs-btn", name); b.onclick = () => { sel.value = q.p; sv.value = q.vinf; st.value = q.th; sr.value = q.rp; sideI.checked = q.side < 0; draw(); }; pre.append(b); });
  const arrow = (ctx, x0, y0, x1, y1, col, w = 2, dash = []) => { ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = w; ctx.setLineDash(dash); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); ctx.setLineDash([]);
    const a = Math.atan2(y1 - y0, x1 - x0), h = 8; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x1 - h * Math.cos(a - 0.4), y1 - h * Math.sin(a - 0.4)); ctx.lineTo(x1 - h * Math.cos(a + 0.4), y1 - h * Math.sin(a + 0.4)); ctx.fill(); };
  function size(cv) { const d = window.devicePixelRatio || 1, W = Math.min(360, Math.max(260, ((host.clientWidth || 720) - 16) / 2)), H = 300; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d; const c = cv.getContext("2d"); c.setTransform(d, 0, 0, d, 0, 0); return [c, W, H]; }
  function draw() {
    const P = PLANETS[sel.value], vinf = +sv.value, th = +st.value, rpR = +sr.value, side = sideI.checked ? -1 : 1, F = flyby(P, vinf, th, rpR, side);
    lv.textContent = `Approach speed v∞ = ${vinf.toFixed(2)} km/s`; lt.textContent = `Approach direction θ = ${th.toFixed(1)}° from the planet's motion`; lr.textContent = `Closest approach r_p = ${rpR.toFixed(2)} planet radii`;
    // ---- left: planet frame ----
    let [c, W, H] = size(cA); c.clearRect(0, 0, W, H);
    const e = F.e, nu = Math.acos(-1 / e), uin = [Math.cos(th * Math.PI / 180), Math.sin(th * Math.PI / 180)], uout = [F.vout[0] / vinf, F.vout[1] / vinf];
    let p = [uin[0] - uout[0], uin[1] - uout[1]]; const pn = Math.hypot(p[0], p[1]); p = [p[0] / pn, p[1] / pn];   // towards periapsis
    let q = [-p[1], p[0]]; if (q[0] * uin[0] + q[1] * uin[1] < 0) q = [-q[0], -q[1]];
    const l = F.rp * (1 + e), view = Math.max(5 * P.R, F.rp * 2.6), sc = Math.min(W, H) / (2 * view), cx = W / 2, cy = H / 2;
    const X = (x) => cx + x * sc, Y = (y) => cy - y * sc;
    c.fillStyle = "#e9eef5"; c.beginPath(); c.arc(cx, cy, P.R * sc, 0, 2 * Math.PI); c.fill(); c.strokeStyle = "#9ab"; c.stroke();
    c.strokeStyle = "#1f5fa8"; c.lineWidth = 2; c.beginPath(); let first = true;
    for (let i = 0; i <= 400; i++) { const v = -nu * 0.999 + 2 * nu * 0.999 * i / 400, r = l / (1 + e * Math.cos(v)), d = [Math.cos(v) * p[0] + Math.sin(v) * q[0], Math.cos(v) * p[1] + Math.sin(v) * q[1]];
      if (r > view * 3) continue; const x = X(r * d[0]), y = Y(r * d[1]); if (first) { c.moveTo(x, y); first = false; } else c.lineTo(x, y); }
    c.stroke();
    const at = (sgn) => { const R0 = view * 0.85, cv_ = Math.min(1, Math.max(-1, (l / R0 - 1) / e)), v = sgn * Math.acos(cv_), pt = (vv) => { const r = l / (1 + e * Math.cos(vv)); return [r * (Math.cos(vv) * p[0] + Math.sin(vv) * q[0]), r * (Math.cos(vv) * p[1] + Math.sin(vv) * q[1])]; };
      const a1 = pt(v), a2 = pt(v + 0.02); return [a1, a2]; };
    { const [a1, a2] = at(-1), d = [a2[0] - a1[0], a2[1] - a1[1]], n = Math.hypot(d[0], d[1]); arrow(c, X(a1[0]), Y(a1[1]), X(a1[0] + d[0] / n * view * 0.25), Y(a1[1] + d[1] / n * view * 0.25), "#1f5fa8", 2.5); }
    { const [a1, a2] = at(1), d = [a2[0] - a1[0], a2[1] - a1[1]], n = Math.hypot(d[0], d[1]); arrow(c, X(a1[0] - d[0] / n * view * 0.25), Y(a1[1] - d[1] / n * view * 0.25), X(a1[0]), Y(a1[1]), "#d9622b", 2.5); }
    arrow(c, 14, H - 14, 60, H - 14, "#777", 1.5); c.fillStyle = "#555"; c.font = "11px sans-serif"; c.fillText("planet's motion", 66, H - 10);
    c.fillText(`${P.name}'s frame: speed in = speed out`, 8, 16); c.fillText(`turned through ${(F.delta * 180 / Math.PI).toFixed(1)}°`, 8, 30);
    // ---- right: Sun frame velocity diagram ----
    [c, W, H] = size(cB); c.clearRect(0, 0, W, H);
    const m = Math.max(F.sin, F.sout, P.Vp + vinf) * 1.15, s2 = Math.min(W, H) / (2 * m), ox = W * 0.32, oy = H * 0.55, U = (v) => [ox + v[0] * s2, oy - v[1] * s2];
    c.setLineDash([3, 3]); c.strokeStyle = "#ccc"; c.beginPath(); c.arc(ox + P.Vp * s2, oy, vinf * s2, 0, 2 * Math.PI); c.stroke(); c.setLineDash([]);
    let [x1, y1] = U([P.Vp, 0]); arrow(c, ox, oy, x1, y1, "#777", 2);
    let [x2, y2] = U(F.hin); arrow(c, x1, y1, x2, y2, "#1f5fa8", 1.6); arrow(c, ox, oy, x2, y2, "#1f5fa8", 2.5, [6, 3]);
    let [x3, y3] = U(F.hout); arrow(c, x1, y1, x3, y3, "#d9622b", 1.6); arrow(c, ox, oy, x3, y3, "#d9622b", 2.5, [6, 3]);
    c.fillStyle = "#555"; c.font = "11px sans-serif"; c.fillText("Sun's frame", 8, 16); c.fillText(`planet ${P.Vp.toFixed(1)} km/s`, (ox + x1) / 2 - 30, oy + 16);
    c.fillStyle = "#1f5fa8"; c.fillText(`before ${F.sin.toFixed(2)} km/s`, 8, H - 26); c.fillStyle = "#d9622b"; c.fillText(`after ${F.sout.toFixed(2)} km/s`, 8, H - 10);
    const dv = F.sout - F.sin, gain = 0.5 * (F.sout ** 2 - F.sin ** 2);
    info.innerHTML = `In ${P.name}'s frame the spacecraft leaves exactly as fast as it arrived (${vinf.toFixed(2)} km/s), only turned by <b>${(F.delta * 180 / Math.PI).toFixed(1)}°</b>. ` +
      `In the Sun's frame its speed goes from <b style="color:#1f5fa8">${F.sin.toFixed(2)}</b> to <b style="color:#d9622b">${F.sout.toFixed(2)}</b> km/s: a change of <b>${dv >= 0 ? "+" : ""}${dv.toFixed(2)} km/s</b>, ` +
      `${gain >= 0 ? "gaining" : "losing"} ${Math.abs(gain).toFixed(1)} MJ per kg of spacecraft, which ${P.name} ${gain >= 0 ? "loses" : "gains"} (it slows by an immeasurably small amount).`;
  }
  [sv, st, sr].forEach(i => i.oninput = draw); sel.onchange = draw; sideI.onchange = draw;
  draw();
}
