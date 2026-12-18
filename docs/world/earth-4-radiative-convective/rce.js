// Spectral radiative–convective column for "Modelling the Earth, Part 4". Hand-written; no dependencies.
// A toy, not RRTMG: absorption spectra are simple analytic shapes (CO2 band falling off exponentially from
// 667 cm-1, after Jeevanjee et al. 2021; water rotation and 6.3 µm bands; an ozone band; a weak continuum).
// Interaction: click a region of the spectrum to cycle it normal -> opaque -> transparent; CO2 buttons;
// switches for convection and water-vapour feedback.
const SIG = 5.670374419e-8, H = 6.62607015e-34, CL = 2.99792458e8, KB = 1.380649e-23, G = 9.81, CP = 1004, RD = 287.04;
const PS = 1000;   // layer edges (hPa), surface first: 30 even layers to 100 hPa, 10 log-spaced to 0.5 hPa, and a top layer
const EDGE = [...Array.from({ length: 31 }, (_, k) => PS - k * 30), ...Array.from({ length: 10 }, (_, k) => 100 * (0.5 / 100) ** ((k + 1) / 10)), 0];
const NL = EDGE.length - 1, DPK = EDGE.slice(0, -1).map((e, k) => e - EDGE[k + 1]);
const P = EDGE.slice(0, -1).map((e, k) => EDGE[k + 1] > 0 && k >= 30 ? Math.sqrt(e * EDGE[k + 1]) : (e + EDGE[k + 1]) / 2);   // layer centres
const DIFF = 1.66, LAPSE = 6.5e-3, S_SURF = 228, S_O3 = 12, T0 = 288;     // absorbed solar: surface and ozone (W m-2)
const CS = 1.0e7, CA = DPK.map(d => CP * d * 100 / G);       // heat capacities: 2.5 m of water; each air layer
// spectral grid (cm-1): fine across the CO2 band, coarser elsewhere
const NU = []; { let v = 10; while (v < 2000) { NU.push(v); v += (v >= 500 && v < 860) ? 5 : 25; } }
const DNU = NU.map((v, i) => ((NU[i + 1] ?? v + 25) - (NU[i - 1] ?? v - 25)) / 2);
// column optical depths per gas, per bin (today's atmosphere)
const LINES_A = 3000, LINES_L = 85, CONT_A = 0.3;
const TAU = {
  co2: NU.map(v => 2100 * Math.exp(-Math.abs(v - 667) / 10.2)),
  h2o: NU.map(v => LINES_A * Math.exp(-v / LINES_L) + 60 * Math.exp(-Math.abs(v - 1595) / 50)),   // strong lines: optical depth grows as the square root of the amount
  cont: NU.map(v => CONT_A + 0.25 * Math.exp(-(v - 900) / 400)),                                 // continuum: grows in proportion
  o3: NU.map(v => 6 * Math.exp(-Math.abs(v - 1042) / 18)),
};
export const REGIONS = [
  { a: 10, b: 550, label: "H₂O rotation" }, { a: 550, b: 800, label: "CO₂ 15 µm" }, { a: 800, b: 980, label: "window" },
  { a: 980, b: 1100, label: "O₃" }, { a: 1100, b: 1250, label: "window" }, { a: 1250, b: 2000, label: "H₂O 6.3 µm" },
];
const MODES = [1, 100, 0];                                     // normal, opaque, transparent
// vertical weights: CO2 well mixed; water vapour concentrated low; ozone in the stratosphere (peak near 10 hPa)
const W = { co2: DPK.map(d => d / PS) };
{ const h = P.map((p, k) => (p / PS) ** 3.5 * DPK[k]), sh = h.reduce((a, b) => a + b); W.h2o = h.map(x => x / sh);
  const o = P.map((p, k) => Math.exp(-(((Math.log(p) - Math.log(10)) / 1.1) ** 2)) * DPK[k]), so = o.reduce((a, b) => a + b); W.o3 = o.map(x => x / so);
  // solar heating by ozone: absorbed mostly high up, where ultraviolet first meets the ozone layer (peak near 1.5 hPa)
  const u = P.map((p, k) => Math.exp(-(((Math.log(p) - Math.log(1.5)) / 1.4) ** 2)) * DPK[k]), su = u.reduce((a, b) => a + b); W.sw = u.map(x => x / su); }
// Planck: band-integrated emission pi*B over each bin, tabulated against temperature (100-400 K)
const TT0 = 100, NT = 301;
const PL = (() => { const t = new Float64Array(NT * NU.length);
  for (let j = 0; j < NT; j++) { const T = TT0 + j;
    for (let i = 0; i < NU.length; i++) { const nu = NU[i] * 100;   // m-1
      const B = 2 * H * CL * CL * nu ** 3 / Math.expm1(H * CL * nu / (KB * T));   // W m-2 sr-1 per m-1
      t[j * NU.length + i] = Math.PI * B * DNU[i] * 100; } }
  return t; })();
const planck = (T, i) => { const x = Math.min(NT - 1.001, Math.max(0, T - TT0)), j = Math.floor(x), f = x - j;
  return PL[j * NU.length + i] * (1 - f) + PL[(j + 1) * NU.length + i] * f; };

export function newConfig() { return { co2: 1, modes: REGIONS.map(() => 0), convect: true, wvfb: true, wvScale: 1 }; }
export const wvFactor = (cfg, Ts) => cfg.wvfb ? Math.exp(0.065 * (Ts - T0)) : cfg.wvScale;
function regionOf(v) { return REGIONS.findIndex(r => v >= r.a && v < r.b); }
function layerTrans(cfg, Ts) {   // transmissivity of each layer in each bin
  const wv = wvFactor(cfg, Ts), tr = new Float64Array(NL * NU.length);
  for (let i = 0; i < NU.length; i++) {
    const m = MODES[cfg.modes[regionOf(NU[i])] ?? 0];
    for (let k = 0; k < NL; k++) {
      const d = m * (TAU.co2[i] * cfg.co2 * W.co2[k] + (TAU.h2o[i] * Math.sqrt(wv) + TAU.cont[i] * wv) * W.h2o[k] + TAU.o3[i] * W.o3[k]);
      tr[k * NU.length + i] = Math.exp(-DIFF * d);
    } }
  return tr;
}
function fluxes(st, tr, spec) {   // returns net radiative heating of surface and layers (W m-2) and OLR
  const n = NU.length, heat = new Float64Array(NL), dhdT = new Float64Array(NL), up = new Float64Array(NL + 1), dn = new Float64Array(NL + 1);
  let surf = 0, olr = 0, dsdT = 0;
  for (let i = 0; i < n; i++) {
    up[0] = planck(st.Ts, i);
    for (let k = 0; k < NL; k++) { const t = tr[k * n + i]; up[k + 1] = up[k] * t + (1 - t) * planck(st.T[k], i); }
    dn[NL] = 0;
    for (let k = NL - 1; k >= 0; k--) { const t = tr[k * n + i]; dn[k] = dn[k + 1] * t + (1 - t) * planck(st.T[k], i); }
    for (let k = 0; k < NL; k++) { heat[k] += (up[k] - up[k + 1]) + (dn[k + 1] - dn[k]);
      dhdT[k] += 2 * (1 - tr[k * n + i]) * (planck(st.T[k] + 0.5, i) - planck(st.T[k] - 0.5, i)); }
    surf += dn[0] - up[0]; dsdT += planck(st.Ts + 0.5, i) - planck(st.Ts - 0.5, i); olr += up[NL]; if (spec) spec[i] = up[NL] / DNU[i];
  }
  return { heat, surf, olr, dhdT, dsdT };
}
function z(st) {   // altitude (km) of layer centres, hypsometric
  const out = []; let zz = 0, pPrev = PS, TPrev = st.T[0];
  for (let k = 0; k < NL; k++) { zz += RD * 0.5 * (st.T[k] + TPrev) / G * Math.log(pPrev / P[k]); out.push(zz / 1000); pPrev = P[k]; TPrev = st.T[k]; }
  return out;
}
function adjust(st) {   // convective adjustment to 6.5 K/km, conserving enthalpy pairwise; the surface couples to layer 0
  for (let pass = 0; pass < 60; pass++) { let changed = false;
    const dz0 = RD * st.T[0] / G * Math.log(PS / P[0]);
    if (st.Ts - st.T[0] > LAPSE * dz0 + 1e-6) { const tot = CS * st.Ts + CA[0] * st.T[0], d = LAPSE * dz0;
      st.T[0] = (tot - CS * d) / (CS + CA[0]); st.Ts = st.T[0] + d; changed = true; }
    for (let k = 1; k < NL; k++) {
      const dz = RD * 0.5 * (st.T[k] + st.T[k - 1]) / G * Math.log(P[k - 1] / P[k]), d = LAPSE * dz;
      if (st.T[k - 1] - st.T[k] > d + 1e-6) { const a = CA[k - 1], b = CA[k], m = (a * st.T[k - 1] + b * st.T[k] - a * d) / (a + b); st.T[k - 1] = m + d; st.T[k] = m; changed = true; }
    }
    if (!changed) break; }
}
export function initState() { const T = P.map(p => Math.max(210, 288 - LAPSE * 1000 * (RD * 250 / G * Math.log(PS / p)) / 1000)); return { Ts: 288, T }; }
// one block of time steps; returns the TOA imbalance
export function step(st, cfg, nsteps = 40, dt = 3 * 3600) {
  let tr = layerTrans(cfg, st.Ts), r = null;
  for (let s = 0; s < nsteps; s++) {
    if (s % 10 === 0 && cfg.wvfb) tr = layerTrans(cfg, st.Ts);
    r = fluxes(st, tr);
    st.Ts = Math.min(399, st.Ts + dt * (r.surf + S_SURF) / CS);
    // explicit below 100 hPa (energy-conserving with convection); semi-implicit in each layer's own emission above,
    // where thin layers would otherwise be unstable at this time step (no convection there, so no energy is lost)
    for (let k = 0; k < NL; k++) st.T[k] = Math.min(399, Math.max(101, st.T[k] + dt * (r.heat[k] + S_O3 * W.sw[k]) / (CA[k] + (k >= 30 ? dt * r.dhdT[k] : 0))));
    if (cfg.convect) adjust(st);
  }
  return S_SURF + S_O3 - r.olr;
}
export function diagnose(st, cfg) {
  const spec = new Float64Array(NU.length), r = fluxes(st, layerTrans(cfg, st.Ts), spec);
  return { olr: r.olr, spec, z: z(st) };
}
export function solve(cfg, st = initState(), maxBlocks = 600) {   // for testing outside the page
  for (let b = 0; b < maxBlocks; b++) { const imb = step(st, cfg); if (Math.abs(imb) < 0.01 && b > 20) break; }
  return st;
}

// ---------------------------------------------------------------- page
const NS = "http://www.w3.org/2000/svg";
const el = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); if (parent) parent.append(e); return e; };
const fmt = (x, d = 0) => (+x).toLocaleString("en-GB", { minimumFractionDigits: d, maximumFractionDigits: d });
const MODE_FILL = ["rgba(0,0,0,0)", "rgba(176,58,46,0.22)", "rgba(42,157,111,0.22)"], MODE_NAME = ["normal", "opaque", "transparent"];

export function mount(host) {
  let cfg = newConfig(), st = solve(cfg);
  const base = { st: { Ts: st.Ts, T: st.T.slice() }, d: diagnose(st, cfg) };
  let F = null, running = null;
  host.innerHTML = "";
  const wrap = document.createElement("div");
  wrap.style.cssText = "user-select:none;-webkit-user-select:none;font-family:system-ui,sans-serif;font-size:14px;border:1px solid #ddd;border-radius:8px;padding:12px;max-width:820px;";
  const css = document.createElement("style");
  css.textContent = ".rc-b button{margin:0 6px 6px 0;padding:4px 9px;border:1px solid #bbb;border-radius:6px;background:#f6f6f6;cursor:pointer;font-size:13px}.rc-b button.on{background:#1f5fa8;color:#fff;border-color:#1f5fa8}.rc-b label{display:inline-flex;gap:5px;align-items:center;margin-right:14px;font-size:13px}.rc-g{display:grid;grid-template-columns:1.55fr 1fr;gap:12px;margin-top:6px}.rc-g figure{margin:0}.rc-g figcaption{font-size:12px;color:#555;margin-top:2px}.rc-r{font-size:13px;line-height:1.5;margin-top:8px;padding:8px;background:#f8f8f8;border-radius:6px}@media(max-width:680px){.rc-g{grid-template-columns:1fr}}";
  wrap.append(css);
  const bar = document.createElement("div"); bar.className = "rc-b";
  const co2Btn = {};
  for (const [m, lab] of [[0.5, "CO₂ 140 ppm"], [1, "280 ppm (pre-industrial)"], [2, "560 ppm"], [4, "1,120 ppm"]]) {
    const b = document.createElement("button"); b.textContent = lab; co2Btn[m] = b;
    b.onclick = () => { cfg.co2 = m; changed(); }; bar.append(b);
  }
  const reset = document.createElement("button"); reset.textContent = "Reset"; reset.onclick = () => { cfg = newConfig(); cConv.checked = true; cWv.checked = true; changed(); }; bar.append(reset);
  const bar2 = document.createElement("div"); bar2.className = "rc-b";
  const mkC = (label, key) => { const l = document.createElement("label"), c = document.createElement("input"); c.type = "checkbox"; c.checked = cfg[key];
    c.onchange = () => { if (key === "wvfb" && !c.checked) cfg.wvScale = wvFactor(cfg, st.Ts); cfg[key] = c.checked; changed(); }; l.append(c, document.createTextNode(label)); bar2.append(l); return c; };
  const cConv = mkC("Convection (6.5 K km⁻¹)", "convect"), cWv = mkC("Water-vapour feedback (fixed relative humidity)", "wvfb");
  wrap.append(bar, bar2);
  const grid = document.createElement("div"); grid.className = "rc-g"; wrap.append(grid);
  // ---- spectrum
  const W1 = 470, H1 = 310, M = { l: 48, r: 10, t: 26, b: 62 }, pw = W1 - M.l - M.r, ph = H1 - M.t - M.b;
  const figS = document.createElement("figure"); grid.append(figS);
  const svgS = el("svg", { viewBox: `0 0 ${W1} ${H1}`, style: "width:100%" }); figS.append(svgS);
  const capS = document.createElement("figcaption"); figS.append(capS);
  capS.textContent = "Heat leaving the top of the atmosphere at each wavenumber (blue), with the emission of a black body at the surface temperature and at 220 K. Click a shaded region to cycle it: normal, opaque (red), transparent (green).";
  const YM = 0.5, xS = v => M.l + v / 2000 * pw, yS = f => M.t + (1 - f / YM) * ph;   // W m-2 per cm-1
  const regG = el("g", {}, svgS), curveG = el("g", {}, svgS), axS = el("g", {}, svgS);
  for (let v = 0; v <= 2000; v += 250) { el("line", { x1: xS(v), x2: xS(v), y1: M.t + ph, y2: M.t + ph + 4, stroke: "#555" }, axS); el("text", { x: xS(v), y: M.t + ph + 15, "text-anchor": "middle", "font-size": 10 }, axS).textContent = v; }
  for (const um of [50, 20, 15, 10, 8, 6]) { const v = 1e4 / um; el("text", { x: xS(v), y: M.t - 6, "text-anchor": "middle", "font-size": 10, fill: "#666" }, axS).textContent = um + " µm"; }
  for (let f = 0; f <= YM + 1e-9; f += 0.1) el("text", { x: M.l - 5, y: yS(f) + 3, "text-anchor": "end", "font-size": 10 }, axS).textContent = (1000 * f).toFixed(0);
  el("line", { x1: M.l, x2: M.l + pw, y1: M.t + ph, y2: M.t + ph, stroke: "#555" }, axS);
  el("text", { x: M.l + pw - 2, y: M.t + ph + 28, "text-anchor": "end", "font-size": 10, fill: "#555" }, axS).textContent = "wavenumber (cm⁻¹)";
  el("text", { x: 11, y: M.t + ph / 2, "text-anchor": "middle", "font-size": 11, transform: `rotate(-90 11 ${M.t + ph / 2})` }, axS).textContent = "mW m⁻² per cm⁻¹";
  const regEls = REGIONS.map((rg, j) => {
    const g = el("g", { style: "cursor:pointer" }, regG);
    const rect = el("rect", { x: xS(rg.a), y: M.t, width: xS(rg.b) - xS(rg.a), height: ph, fill: MODE_FILL[0], stroke: "#ddd" }, g);
    const lab = el("text", { x: (xS(rg.a) + xS(rg.b)) / 2, y: j % 2 ? H1 - 3 : H1 - 15, "text-anchor": "middle", "font-size": 9.5, fill: "#333" }, g); lab.textContent = rg.label;
    g.addEventListener("click", () => { cfg.modes[j] = (cfg.modes[j] + 1) % 3; changed(); });
    return { rect, lab };
  });
  const pBase = el("path", { fill: "none", stroke: "#aaa", "stroke-width": 1.2, "stroke-dasharray": "3 3" }, curveG);
  const pSurf = el("path", { fill: "none", stroke: "#d9622b", "stroke-width": 1.4 }, curveG), p220 = el("path", { fill: "none", stroke: "#7b4fa8", "stroke-width": 1.2 }, curveG);
  const pOlr = el("path", { fill: "rgba(31,95,168,0.25)", stroke: "#1f5fa8", "stroke-width": 1.6 }, curveG);
  const lSurf = el("text", { "font-size": 10, fill: "#d9622b" }, curveG), l220 = el("text", { "font-size": 10, fill: "#7b4fa8" }, curveG);
  // ---- profile
  const W2 = 300, H2 = 300, M2 = { l: 40, r: 10, t: 26, b: 52 }, pw2 = W2 - M2.l - M2.r, ph2 = H2 - M2.t - M2.b;
  const figP = document.createElement("figure"); grid.append(figP);
  const svgP = el("svg", { viewBox: `0 0 ${W2} ${H2}`, style: "width:100%" }); figP.append(svgP);
  const capP = document.createElement("figcaption"); figP.append(capP);
  capP.textContent = "Temperature against altitude: now (blue) and the reference atmosphere at 280 ppm (grey dashes).";
  const TX0 = 170, TX1 = 400, ZMAX = 40, xP = t => M2.l + (t - TX0) / (TX1 - TX0) * pw2, yP = zz => M2.t + (1 - zz / ZMAX) * ph2;
  for (let t = 180; t <= 400; t += 40) { el("text", { x: xP(t), y: M2.t + ph2 + 15, "text-anchor": "middle", "font-size": 10 }, svgP).textContent = t; el("line", { x1: xP(t), x2: xP(t), y1: M2.t, y2: M2.t + ph2, stroke: "#eee" }, svgP); }
  for (let zz = 0; zz <= ZMAX; zz += 10) { el("text", { x: M2.l - 5, y: yP(zz) + 3, "text-anchor": "end", "font-size": 10 }, svgP).textContent = zz; el("line", { x1: M2.l, x2: M2.l + pw2, y1: yP(zz), y2: yP(zz), stroke: "#eee" }, svgP); }
  el("text", { x: M2.l + pw2 / 2, y: H2 - 22, "text-anchor": "middle", "font-size": 11 }, svgP).textContent = "Temperature (K)";
  el("text", { x: 11, y: M2.t + ph2 / 2, "text-anchor": "middle", "font-size": 11, transform: `rotate(-90 11 ${M2.t + ph2 / 2})` }, svgP).textContent = "Altitude (km)";
  const prBase = el("path", { fill: "none", stroke: "#999", "stroke-width": 1.4, "stroke-dasharray": "4 3" }, svgP), prNow = el("path", { fill: "none", stroke: "#1f5fa8", "stroke-width": 2.2 }, svgP);
  const readout = document.createElement("div"); readout.className = "rc-r"; wrap.append(readout);
  const prof = (s, zz) => "M" + xP(s.Ts).toFixed(1) + "," + yP(0).toFixed(1) + s.T.map((t, k) => "L" + xP(t).toFixed(1) + "," + yP(Math.min(zz[k], ZMAX)).toFixed(1)).join("");
  prBase.setAttribute("d", prof(base.st, base.d.z));
  const line = (vals) => vals.map((f, i) => (i ? "L" : "M") + xS(NU[i]).toFixed(1) + "," + yS(Math.min(f, YM * 1.02)).toFixed(1)).join("");
  pBase.setAttribute("d", line(Array.from(base.d.spec)));
  function draw(converged) {
    const d = diagnose(st, cfg);
    pOlr.setAttribute("d", line(Array.from(d.spec)) + `L${xS(NU[NU.length - 1])},${yS(0)}L${xS(NU[0])},${yS(0)}Z`);
    const pl = T => NU.map((v, i) => planck(T, i) / DNU[i]);
    pSurf.setAttribute("d", line(pl(st.Ts))); p220.setAttribute("d", line(pl(220)));
    lSurf.setAttribute("x", xS(1150)); lSurf.setAttribute("y", yS(planck(st.Ts, NU.findIndex(v => v >= 1150)) / 25) - 5); lSurf.textContent = `surface, ${fmt(st.Ts)} K`;
    l220.setAttribute("x", xS(250)); l220.setAttribute("y", yS(planck(220, NU.findIndex(v => v >= 250)) / 25) + 12); l220.textContent = "220 K";
    prNow.setAttribute("d", prof(st, d.z));
    REGIONS.forEach((rg, j) => { regEls[j].rect.setAttribute("fill", MODE_FILL[cfg.modes[j]]); regEls[j].lab.setAttribute("font-weight", cfg.modes[j] ? 700 : 400); });
    Object.entries(co2Btn).forEach(([m, b]) => b.classList.toggle("on", +m === cfg.co2));
    const dTs = st.Ts - base.st.Ts;
    readout.innerHTML = `Surface <b>${fmt(st.Ts, 1)} K</b> (${dTs >= 0 ? "+" : ""}${fmt(dTs, 2)} K against the reference at 280 ppm) · heat to space <b>${fmt(d.olr, 1)} W m⁻²</b>` +
      (F != null ? `<br>Forcing from the change, before anything warms: <b>${F >= 0 ? "+" : ""}${fmt(F, 2)} W m⁻²</b>` : "") +
      (st.Ts > 390 ? `<br><b style="color:#b03a2e">The surface has passed 390 K and is still heating. With no convection to carry heat up, and more water vapour as it warms, this toy column runs away (compare the runaway greenhouse in Part 3). Untick water-vapour feedback to see pure radiative equilibrium.</b>` : "") +
      (converged ? "" : `<br><span style="color:#b03a2e">Settling to the new equilibrium…</span>`);
  }
  function changed() {
    const olrNew = diagnose(st, cfg).olr, olrOld = diagnose(st, prev).olr;
    F = olrOld - olrNew; prev = JSON.parse(JSON.stringify(cfg));
    if (running) cancelAnimationFrame(running);
    let blocks = 0;
    const go = () => { const imb = step(st, cfg, 30); blocks++; const done = (Math.abs(imb) < 0.02 && blocks > 10) || blocks > 900;
      draw(done); running = done ? null : requestAnimationFrame(go); };
    running = requestAnimationFrame(go);
  }
  let prev = JSON.parse(JSON.stringify(cfg));
  draw(true);
  wrap.append(document.createTextNode(""));
  host.append(wrap);
  return host;
}
