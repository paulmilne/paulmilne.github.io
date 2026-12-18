// Zero-dimensional energy balance model for "Modelling the Earth, Part 3". Hand-written; no dependencies.
// Interaction: planet buttons, a draggable point on the albedo–optical-depth plane, Sun ±10% buttons,
// a "kick" that animates the return to equilibrium, and a switch for the water-vapour radiation limit.
const SIG = 5.670374419e-8, LMAX = 282, PW = 30, C = 2.03e8, YR = 365.25 * 86400;
const PRESETS = {
  earth: { label: "Earth today", S: 1361.0, a: 0.294, tau: 0.836 },
  venus: { label: "Venus", S: 2601.3, a: 0.77, tau: 147.9 },
  mars: { label: "Mars", S: 586.2, a: 0.25, tau: 0.109 },
  early: { label: "Earth 3.8 billion years ago", S: 1021, a: 0.294, tau: 0.836 },
  snow: { label: "Snowball Earth", S: 1361.0, a: 0.6, tau: 0.836 },
};
const A_MIN = 0, A_MAX = 0.95, LT_MIN = -3, LT_MAX = 2.5;        // log10 tau range on the plane
const absorbed = s => s.S * (1 - s.a) / 4;
const grey = (s, T) => SIG * T ** 4 / (1 + 0.75 * s.tau);
const olr = (s, T) => s.cap ? (grey(s, T) ** -PW + LMAX ** -PW) ** (-1 / PW) : grey(s, T);
function equilibrium(s) {
  const A = absorbed(s);
  if (s.cap && A >= LMAX * 0.9995) return null;
  let lo = 10, hi = 6000;
  for (let i = 0; i < 80; i++) { const m = (lo + hi) / 2; if (olr(s, m) > A) hi = m; else lo = m; }
  return (lo + hi) / 2;
}
const Te = s => (absorbed(s) / SIG) ** 0.25;
// colour ramp for surface temperature (K)
const STOPS = [[150, [33, 46, 110]], [230, [70, 120, 200]], [273, [170, 215, 240]], [288, [120, 190, 120]], [330, [240, 200, 90]], [373, [230, 120, 50]], [800, [120, 20, 20]]];
function colour(T) {
  if (T == null) return [40, 0, 0];
  if (T <= STOPS[0][0]) return STOPS[0][1];
  for (let i = 1; i < STOPS.length; i++) if (T <= STOPS[i][0]) {
    const [t0, c0] = STOPS[i - 1], [t1, c1] = STOPS[i], f = (T - t0) / (t1 - t0);
    return c0.map((v, k) => Math.round(v + f * (c1[k] - v)));
  }
  return STOPS[STOPS.length - 1][1];
}
const NS = "http://www.w3.org/2000/svg";
const el = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); if (parent) parent.append(e); return e; };
const fmt = (x, d = 0) => x.toLocaleString("en-GB", { minimumFractionDigits: d, maximumFractionDigits: d });

export function mount(host) {
  let s = Object.assign({ cap: false }, PRESETS.earth), T = equilibrium(s), anim = null, current = "earth";
  host.innerHTML = "";
  const wrap = document.createElement("div");
  wrap.style.cssText = "user-select: none; -webkit-user-select: none; font-family: system-ui, sans-serif; font-size: 14px; border: 1px solid #ddd; border-radius: 8px; padding: 12px; max-width: 820px;";
  const css = document.createElement("style");
  css.textContent = ".eb-b button{margin:0 6px 6px 0;padding:4px 9px;border:1px solid #bbb;border-radius:6px;background:#f6f6f6;cursor:pointer;font-size:13px}.eb-b button.on{background:#1f5fa8;color:#fff;border-color:#1f5fa8}.eb-g{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:6px}.eb-g figure{margin:0}.eb-g figcaption{font-size:12px;color:#555;margin-top:2px}.eb-r{font-size:13px;line-height:1.5;margin-top:8px;padding:8px;background:#f8f8f8;border-radius:6px}@media(max-width:640px){.eb-g{grid-template-columns:1fr}}";
  wrap.append(css);
  // ---------- controls ----------
  const bar = document.createElement("div"); bar.className = "eb-b"; const btn = {};
  for (const [k, p] of Object.entries(PRESETS)) {
    const b = document.createElement("button"); b.textContent = p.label; btn[k] = b;
    b.onclick = () => { stop(); Object.assign(s, p); current = k; T = equilibrium(s); mark(); paintMap(); draw(); };
    bar.append(b);
  }
  const mark = () => Object.entries(btn).forEach(([k, b]) => b.classList.toggle("on", k === current));
  const bar2 = document.createElement("div"); bar2.className = "eb-b";
  const mk = (label, fn) => { const b = document.createElement("button"); b.textContent = label; b.onclick = fn; bar2.append(b); return b; };
  mk("Sun −10%", () => { stop(); s.S *= 0.9; current = null; mark(); T = equilibrium(s) ?? T; paintMap(); draw(); });
  mk("Sun +10%", () => { stop(); s.S *= 1.1; current = null; mark(); T = equilibrium(s) ?? T; paintMap(); draw(); });
  mk("Kick: +40 K", () => kick(40));
  mk("Kick: −40 K", () => kick(-40));
  const capL = document.createElement("label"); capL.style.cssText = "display:inline-flex;gap:5px;align-items:center;margin-left:4px;font-size:13px";
  const capC = document.createElement("input"); capC.type = "checkbox";
  capC.onchange = () => { stop(); s.cap = capC.checked; T = equilibrium(s) ?? T; paintMap(); draw(); };
  capL.append(capC, document.createTextNode("Wet atmosphere: radiation limit 282 W m⁻²")); bar2.append(capL);
  wrap.append(bar, bar2);
  // ---------- panel A: the albedo–optical depth plane ----------
  const grid = document.createElement("div"); grid.className = "eb-g"; wrap.append(grid);
  const W = 380, H = 300, M = { l: 46, r: 10, t: 10, b: 38 }, PWd = W - M.l - M.r, PH = H - M.t - M.b;
  const figA = document.createElement("figure"); grid.append(figA);
  const boxA = document.createElement("div"); boxA.style.cssText = `position:relative;width:100%;max-width:${W}px;aspect-ratio:${W}/${H}`; figA.append(boxA);
  const cv = document.createElement("canvas"); cv.width = PWd; cv.height = PH;
  cv.style.cssText = `position:absolute;left:${100 * M.l / W}%;top:${100 * M.t / H}%;width:${100 * PWd / W}%;height:${100 * PH / H}%`; boxA.append(cv);
  const svgA = el("svg", { viewBox: `0 0 ${W} ${H}`, style: "position:absolute;inset:0;width:100%;height:100%;touch-action:none;cursor:crosshair" }); boxA.append(svgA);
  const xA = a => M.l + (a - A_MIN) / (A_MAX - A_MIN) * PWd, yA = tau => M.t + (LT_MAX - Math.log10(tau)) / (LT_MAX - LT_MIN) * PH;
  const capA = document.createElement("figcaption"); figA.append(capA);
  capA.textContent = "Surface temperature for the current Sun. Drag the point (or tap anywhere) to change albedo and greenhouse strength. Lines: water freezes (273 K) and boils at one bar (373 K).";
  // axes
  for (const a of [0, 0.2, 0.4, 0.6, 0.8]) { el("line", { x1: xA(a), x2: xA(a), y1: M.t + PH, y2: M.t + PH + 4, stroke: "#555" }, svgA); el("text", { x: xA(a), y: M.t + PH + 16, "text-anchor": "middle", "font-size": 11 }, svgA).textContent = a.toFixed(1); }
  for (const lt of [-3, -2, -1, 0, 1, 2]) { el("line", { x1: M.l - 4, x2: M.l, y1: yA(10 ** lt), y2: yA(10 ** lt), stroke: "#555" }, svgA); el("text", { x: M.l - 6, y: yA(10 ** lt) + 4, "text-anchor": "end", "font-size": 11 }, svgA).textContent = lt >= 0 ? fmt(10 ** lt) : (10 ** lt).toString(); }
  el("text", { x: M.l + PWd / 2, y: H - 4, "text-anchor": "middle", "font-size": 12 }, svgA).textContent = "Albedo α";
  el("text", { x: 12, y: M.t + PH / 2, "text-anchor": "middle", "font-size": 12, transform: `rotate(-90 12 ${M.t + PH / 2})` }, svgA).textContent = "Grey optical depth τ";
  const contours = el("g", {}, svgA);
  const handle = el("circle", { r: 8, fill: "#fff", stroke: "#111", "stroke-width": 2.5, style: "cursor:grab" }, svgA);
  function paintMap() {
    const ctx = cv.getContext("2d"), img = ctx.createImageData(PWd, PH), probe = Object.assign({}, s);
    for (let j = 0; j < PH; j++) {
      probe.tau = 10 ** (LT_MAX - (j + 0.5) / PH * (LT_MAX - LT_MIN));
      for (let i = 0; i < PWd; i++) {
        probe.a = A_MIN + (i + 0.5) / PWd * (A_MAX - A_MIN);
        const c = colour(equilibrium(probe)), k = 4 * (j * PWd + i);
        img.data[k] = c[0]; img.data[k + 1] = c[1]; img.data[k + 2] = c[2]; img.data[k + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
    contours.innerHTML = "";
    for (const [Tc, lab] of [[273.15, "273 K"], [373.15, "373 K"]]) {
      let d = "", started = false; const pts = [];
      for (let i = 0; i <= 200; i++) {
        const a = A_MIN + i / 200 * (A_MAX - A_MIN), tau = 4 / 3 * (4 * SIG * Tc ** 4 / (s.S * (1 - a)) - 1);
        const runaway = s.cap && s.S * (1 - a) / 4 >= LMAX * 0.9995;
        if (runaway || !(tau > 10 ** LT_MIN && tau < 10 ** LT_MAX)) { started = false; continue; }
        const p = [xA(a), yA(tau)]; d += (started ? "L" : "M") + p[0].toFixed(1) + "," + p[1].toFixed(1); started = true; pts.push(p);
      }
      if (d) { el("path", { d, fill: "none", stroke: "#fff", "stroke-width": 1.4, "stroke-dasharray": "4 3" }, contours);
               const q = pts[Math.floor(pts.length * 0.35)];
               el("text", { x: q[0] + 4, y: q[1] - 5, "font-size": 11, fill: "#fff", "font-weight": 600 }, contours).textContent = lab; }
    }
  }
  const setFromPointer = ev => {
    const r = svgA.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width * W, y = (ev.clientY - r.top) / r.height * H;
    s.a = Math.min(A_MAX, Math.max(A_MIN, A_MIN + (x - M.l) / PWd * (A_MAX - A_MIN)));
    s.tau = 10 ** Math.min(LT_MAX, Math.max(LT_MIN, LT_MAX - (y - M.t) / PH * (LT_MAX - LT_MIN)));
    current = null; mark(); T = equilibrium(s) ?? T; draw();
  };
  let dragging = false;
  svgA.addEventListener("pointerdown", ev => { stop(); dragging = true; svgA.setPointerCapture(ev.pointerId); setFromPointer(ev); });
  svgA.addEventListener("pointermove", ev => { if (dragging) setFromPointer(ev); });
  svgA.addEventListener("pointerup", () => { dragging = false; });
  // ---------- panel B: absorbed and emitted energy ----------
  const figB = document.createElement("figure"); grid.append(figB);
  const svgB = el("svg", { viewBox: `0 0 ${W} ${H}`, style: `width:100%;max-width:${W}px` }); figB.append(svgB);
  const capB = document.createElement("figcaption"); figB.append(capB);
  capB.textContent = "Absorbed sunlight (orange) and emitted heat (blue) against surface temperature. The planet settles where they cross.";
  const T0 = 100, T1 = 900; let FMAX = 400;
  const xB = t => M.l + (t - T0) / (T1 - T0) * PWd, yB = f => M.t + (1 - f / FMAX) * PH;
  const axB = el("g", {}, svgB), lineA = el("line", { stroke: "#d9622b", "stroke-width": 2.5 }, svgB), pathO = el("path", { fill: "none", stroke: "#1f5fa8", "stroke-width": 2.5 }, svgB);
  const eqDot = el("circle", { r: 6, fill: "#1f5fa8" }, svgB), tDot = el("circle", { r: 6, fill: "#fff", stroke: "#b03a2e", "stroke-width": 2.5 }, svgB);
  const arrow = el("text", { "font-size": 12, fill: "#b03a2e", "text-anchor": "middle" }, svgB);
  function axesB() {
    axB.innerHTML = "";
    for (let t = 100; t <= 900; t += 100) { el("line", { x1: xB(t), x2: xB(t), y1: M.t + PH, y2: M.t + PH + 4, stroke: "#555" }, axB); el("text", { x: xB(t), y: M.t + PH + 16, "text-anchor": "middle", "font-size": 11 }, axB).textContent = t; }
    const step = FMAX > 600 ? 200 : 100;
    for (let f = 0; f <= FMAX; f += step) { el("line", { x1: M.l, x2: M.l + PWd, y1: yB(f), y2: yB(f), stroke: "#eee" }, axB); el("text", { x: M.l - 6, y: yB(f) + 4, "text-anchor": "end", "font-size": 11 }, axB).textContent = f; }
    el("line", { x1: M.l, x2: M.l + PWd, y1: M.t + PH, y2: M.t + PH, stroke: "#555" }, axB); el("line", { x1: M.l, x2: M.l, y1: M.t, y2: M.t + PH, stroke: "#555" }, axB);
    el("text", { x: M.l + PWd / 2, y: H - 4, "text-anchor": "middle", "font-size": 12 }, axB).textContent = "Surface temperature (K)";
    el("text", { x: 12, y: M.t + PH / 2, "text-anchor": "middle", "font-size": 12, transform: `rotate(-90 12 ${M.t + PH / 2})` }, axB).textContent = "Flux (W m⁻²)";
    if (s.cap) { el("line", { x1: M.l, x2: M.l + PWd, y1: yB(LMAX), y2: yB(LMAX), stroke: "#1f5fa8", "stroke-dasharray": "3 3" }, axB); }
  }
  const readout = document.createElement("div"); readout.className = "eb-r"; wrap.append(readout);
  function draw() {
    const A = absorbed(s), Teq = equilibrium(s);
    FMAX = Math.max(400, Math.ceil(A * 1.5 / 100) * 100); axesB();
    lineA.setAttribute("x1", xB(T0)); lineA.setAttribute("x2", xB(T1)); lineA.setAttribute("y1", yB(A)); lineA.setAttribute("y2", yB(A));
    let d = ""; for (let t = T0; t <= T1; t += 4) { const f = Math.min(olr(s, t), FMAX * 1.05); d += (t === T0 ? "M" : "L") + xB(t).toFixed(1) + "," + yB(f).toFixed(1); }
    pathO.setAttribute("d", d);
    if (Teq != null && Teq <= T1) { eqDot.setAttribute("cx", xB(Teq)); eqDot.setAttribute("cy", yB(A)); eqDot.style.display = ""; } else eqDot.style.display = "none";
    const Tshow = Math.min(T ?? T1, T1);
    tDot.setAttribute("cx", xB(Tshow)); tDot.setAttribute("cy", yB(Math.min(olr(s, Tshow), FMAX))); tDot.style.display = anim ? "" : "none";
    arrow.textContent = "";
    handle.setAttribute("cx", xA(s.a)); handle.setAttribute("cy", yA(s.tau));
    const te = Te(s), slope = Teq != null ? (olr(s, Teq + 0.05) - olr(s, Teq - 0.05)) / 0.1 : null;
    readout.innerHTML =
      `Sun <b>${fmt(s.S)}</b> W m⁻² · albedo <b>${s.a.toFixed(2)}</b> · optical depth <b>${s.tau < 1 ? s.tau.toPrecision(2) : fmt(s.tau, s.tau < 10 ? 1 : 0)}</b> · absorbed <b>${fmt(A)}</b> W m⁻²<br>` +
      `Temperature with no greenhouse <b>${fmt(te)} K</b> · surface temperature ` +
      (Teq == null ? `<b style="color:#b03a2e">none: absorbed sunlight exceeds the 282 W m⁻² limit, so the oceans boil away (runaway greenhouse)</b>`
                   : `<b>${fmt(Teq)} K</b> (${fmt(Teq - 273.15)} °C) · greenhouse warming <b>${fmt(Teq - te)} K</b><br>` +
                     `Restoring feedback ${slope.toFixed(2)} W m⁻² K⁻¹ · with a 70 m ocean mixed layer, a disturbance decays with an e-folding time of <b>${(C / slope / YR).toFixed(1)} years</b>`) +
      (anim ? `<br><span style="color:#b03a2e">Model time ${anim.t.toFixed(1)} years: surface at ${fmt(T)} K</span>` : "");
  }
  function stop() { if (anim) { cancelAnimationFrame(anim.id); anim = null; } }
  function kick(dT) {
    stop(); const Teq = equilibrium(s); T = Math.max(60, (Teq ?? T) + dT);
    anim = { t: 0, id: 0 };
    const step = () => {
      const h = 0.02;                                  // years per sub-step
      for (let i = 0; i < 10; i++) { T += h * YR * (absorbed(s) - olr(s, T)) / C; anim.t += h; }
      draw();
      const done = Teq != null ? Math.abs(T - Teq) < 0.05 || anim.t > 200 : T > T1 || anim.t > 400;
      if (done) {
        const t = anim.t; anim = null; if (Teq != null) T = Teq; draw();
        readout.innerHTML += Teq != null ? `<br>Back to equilibrium after about ${t.toFixed(0)} model years.`
                                         : `<br>No way back: the surface passed ${T1} K after ${t.toFixed(0)} model years and is still warming.`;
      }
      else anim.id = requestAnimationFrame(step);
    };
    anim.id = requestAnimationFrame(step);
  }
  mark(); paintMap(); draw();
  host.append(wrap);
  return host;
}
