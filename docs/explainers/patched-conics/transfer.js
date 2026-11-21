// Hohmann transfer planner using patched conics. Planets on circular, coplanar orbits. Departure from a circular
// parking orbit, a heliocentric transfer ellipse, and capture into a circular orbit at the destination.
const MU_SUN = 1.32712440018e11, AU = 1.495978707e8;
export const PLANETS = {
  Mercury: { a: 0.387, mu: 2.2032e4, R: 2440 }, Venus: { a: 0.723, mu: 3.24859e5, R: 6052 }, Earth: { a: 1.0, mu: 3.986004e5, R: 6378 },
  Mars: { a: 1.524, mu: 4.282837e4, R: 3396 }, Jupiter: { a: 5.203, mu: 1.26686534e8, R: 71492 }, Saturn: { a: 9.537, mu: 3.7931187e7, R: 60268 },
  Uranus: { a: 19.19, mu: 5.793939e6, R: 25559 }, Neptune: { a: 30.07, mu: 6.836529e6, R: 24764 } };
export function hohmann(from, to, hDep, hArr) {
  const A = PLANETS[from], B = PLANETS[to], r1 = A.a * AU, r2 = B.a * AU, at = (r1 + r2) / 2;
  const V1 = Math.sqrt(MU_SUN / r1), V2 = Math.sqrt(MU_SUN / r2), vt1 = Math.sqrt(MU_SUN * (2 / r1 - 1 / at)), vt2 = Math.sqrt(MU_SUN * (2 / r2 - 1 / at));
  const vinf1 = Math.abs(vt1 - V1), vinf2 = Math.abs(V2 - vt2);
  const rp1 = A.R + hDep, rp2 = B.R + hArr, vc1 = Math.sqrt(A.mu / rp1), vc2 = Math.sqrt(B.mu / rp2);
  const dv1 = Math.sqrt(vinf1 ** 2 + 2 * A.mu / rp1) - vc1, dv2 = Math.sqrt(vinf2 ** 2 + 2 * B.mu / rp2) - vc2;
  const tof = Math.PI * Math.sqrt(at ** 3 / MU_SUN), T1 = 2 * Math.PI * Math.sqrt(r1 ** 3 / MU_SUN), T2 = 2 * Math.PI * Math.sqrt(r2 ** 3 / MU_SUN);
  const syn = 1 / Math.abs(1 / T1 - 1 / T2), phase = Math.PI - 2 * Math.PI * tof / T2;   // target's lead angle at departure
  const soi1 = r1 * (A.mu / MU_SUN) ** 0.4, soi2 = r2 * (B.mu / MU_SUN) ** 0.4;
  return { r1, r2, at, vinf1, vinf2, dv1, dv2, tof, syn, phase, soi1, soi2, c3: vinf1 ** 2, vc1, T1, T2, direct: Math.abs(vt1 - V1) };
}
export function mountTransfer(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "tr-wrap"), ctl = el("div", "tr-ctl"), row = el("div", "tr-row"), cv = el("canvas", "tr-canvas"), tbl = el("div", "tr-tbl"); row.append(cv, tbl); wrap.append(ctl, row); host.append(wrap);
  const sel = (label, val) => { const l = el("label", "tr-lab"), s = el("span", null, label), i = el("select", "tr-sel"); Object.keys(PLANETS).forEach(k => { const o = el("option", null, k); o.value = k; i.append(o); }); i.value = val; l.append(s, i); ctl.append(l); return i; };
  const sld = (label, min, max, step, val) => { const l = el("label", "tr-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); i.lab = s; i.name_ = label; return i; };
  const iF = sel("From", "Earth"), iT = sel("To", "Mars"), hD = sld("Parking orbit altitude", 150, 2000, 10, 200), hA = sld("Capture orbit altitude", 150, 20000, 50, 500);
  const bPlay = el("button", "tr-btn", "Fly it"); ctl.append(bPlay);
  let anim = null;
  const d = window.devicePixelRatio || 1; let W = 340, H = 340;
  function size() { W = Math.min(360, Math.max(260, (host.clientWidth || 700) / 2 - 10)); H = W; cv.style.width = W + "px"; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d; }
  function picture(R, frac) {
    const ctx = cv.getContext("2d"); ctx.setTransform(d, 0, 0, d, 0, 0); ctx.clearRect(0, 0, W, H);
    const rmax = Math.max(R.r1, R.r2) * 1.1, sc = (W / 2 - 8) / rmax, cx = W / 2, cy = H / 2, X = (x) => cx + x * sc, Y = (y) => cy - y * sc, outward = R.r2 > R.r1;
    ctx.strokeStyle = "#ccc"; [R.r1, R.r2].forEach(r => { ctx.beginPath(); ctx.arc(cx, cy, r * sc, 0, 2 * Math.PI); ctx.stroke(); });
    const e = Math.abs(R.r2 - R.r1) / (R.r1 + R.r2), p = R.at * (1 - e * e), sgn = outward ? 1 : -1;
    ctx.strokeStyle = "#1f5fa8"; ctx.lineWidth = 2; ctx.beginPath();
    for (let i = 0; i <= 200; i++) { const nu = Math.PI * i / 200, r = p / (1 + e * Math.cos(outward ? nu : nu + Math.PI)); const x = r * Math.cos(nu), y = r * Math.sin(nu); i ? ctx.lineTo(X(x), Y(y)) : ctx.moveTo(X(x), Y(y)); }
    ctx.stroke(); ctx.lineWidth = 1;
    ctx.fillStyle = "#f4b400"; ctx.beginPath(); ctx.arc(cx, cy, 6, 0, 2 * Math.PI); ctx.fill();
    // planets at time frac of the transfer: origin starts at angle 0, target leads by the phase angle
    const t = frac * R.tof, th1 = 2 * Math.PI * t / R.T1, th2 = R.phase + 2 * Math.PI * t / R.T2;
    ctx.fillStyle = "#3a86ff"; ctx.beginPath(); ctx.arc(X(R.r1 * Math.cos(th1)), Y(R.r1 * Math.sin(th1)), 5, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = "#c1440e"; ctx.beginPath(); ctx.arc(X(R.r2 * Math.cos(th2)), Y(R.r2 * Math.sin(th2)), 5, 0, 2 * Math.PI); ctx.fill();
    // spacecraft: solve Kepler on the transfer ellipse for time t from periapsis (outward) or apoapsis (inward)
    const n = Math.sqrt(MU_SUN / R.at ** 3), M = (outward ? 0 : Math.PI) + n * t; let E = M; for (let k = 0; k < 30; k++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
    let nu = 2 * Math.atan2(Math.sqrt(1 + e) * Math.sin(E / 2), Math.sqrt(1 - e) * Math.cos(E / 2)); if (!outward) nu -= Math.PI;
    const rr = R.at * (1 - e * Math.cos(E)); ctx.fillStyle = "#111"; ctx.beginPath(); ctx.arc(X(rr * Math.cos(nu)), Y(rr * Math.sin(nu)), 3.5, 0, 2 * Math.PI); ctx.fill();
    ctx.fillStyle = "#555"; ctx.font = "11px sans-serif"; ctx.fillText(`day ${(t / 86400).toFixed(0)}`, 8, 16);
  }
  function update() {
    hD.lab.textContent = `${hD.name_}: ${(+hD.value).toLocaleString()} km`; hA.lab.textContent = `${hA.name_}: ${(+hA.value).toLocaleString()} km`;
    if (iF.value === iT.value) { tbl.innerHTML = "<p>Choose two different planets.</p>"; return null; }
    const R = hohmann(iF.value, iT.value, +hD.value, +hA.value), yr = (s) => s / 86400 / 365.25, days = (s) => s / 86400;
    const fmtT = (s) => yr(s) > 2 ? `${yr(s).toFixed(1)} years` : `${days(s).toFixed(0)} days`, deg = (r) => (((r * 180 / Math.PI) % 360) + 540) % 360 - 180;
    const row = (k, v, cls = "") => `<tr class="${cls}"><td>${k}</td><td>${v}</td></tr>`;
    tbl.innerHTML = `<table>${row("Transfer time (half the ellipse)", fmtT(R.tof))}${row("Launch windows recur every (synodic period)", fmtT(R.syn))}` +
      `${row(`${iT.value}'s lead angle at departure`, `${deg(R.phase).toFixed(1)}°`)}${row("Speed relative to departure planet, v∞", `${R.vinf1.toFixed(2)} km/s (C3 = ${R.c3.toFixed(1)} km²/s²)`)}` +
      `${row("Burn from parking orbit (uses the Oberth effect)", `${R.dv1.toFixed(2)} km/s`, "hi")}${row("Arrival v∞", `${R.vinf2.toFixed(2)} km/s`)}` +
      `${row("Burn to capture into circular orbit", `${R.dv2.toFixed(2)} km/s`, "hi")}${row("Total", `${(R.dv1 + R.dv2).toFixed(2)} km/s`, "hi")}` +
      `${row(`Sphere of influence of ${iF.value} / ${iT.value}`, `${(R.soi1 / 1e6).toFixed(2)} / ${(R.soi2 / 1e6).toFixed(2)} million km`)}</table>`;
    return R;
  }
  function draw() { size(); const R = update(); if (R) picture(R, 0); }
  bPlay.onclick = () => { const R = update(); if (!R) return; if (anim) cancelAnimationFrame(anim); const t0 = performance.now(), dur = 6000;
    const step = (now) => { const f = Math.min(1, (now - t0) / dur); picture(R, f); if (f < 1) anim = requestAnimationFrame(step); }; anim = requestAnimationFrame(step); };
  [iF, iT].forEach(i => i.onchange = draw); [hD, hA].forEach(i => i.oninput = () => { update(); });
  draw();
}
