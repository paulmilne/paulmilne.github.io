// splane.js — linked s-plane, step response and Bode plot for the series RLC low-pass
// H(s) = w0^2 / (s^2 + 2 zeta w0 s + w0^2), from "Circuit Fundamentals, Part 3".
// Drag the upper pole, or use the sliders. Everything is computed in closed form.

const CSS = `
.sp { font-size: .9rem; }
.sp-panel { border: 1px solid var(--bs-border-color, #ddd); border-radius: 8px; padding: .6rem .8rem; margin: .75rem 0; background: var(--bs-body-bg, #fff); }
.sp-grid { display: grid; grid-template-columns: minmax(240px, 330px) minmax(280px, 1fr); gap: .8rem; align-items: start; }
@media (max-width: 720px) { .sp-grid { grid-template-columns: 1fr; } }
.sp svg { width: 100%; height: auto; display: block; touch-action: none; user-select: none; -webkit-user-select: none; }
.sp svg text { font: 11px system-ui, sans-serif; fill: currentColor; }
.sp .ax { stroke: #999; stroke-width: 1; }
.sp .grid { stroke: #e3e3e3; stroke-width: 1; }
.sp .curve { fill: none; stroke: #1d4e89; stroke-width: 2; }
.sp .curve2 { fill: none; stroke: #c1121f; stroke-width: 2; }
.sp .guide { fill: none; stroke: #b07d00; stroke-width: 1.2; stroke-dasharray: 4 3; }
.sp .pole { fill: none; stroke: #c1121f; stroke-width: 2.4; cursor: grab; }
.sp .pole-hit { fill: transparent; cursor: grab; }
.sp-controls { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: .2rem 1.2rem; margin-top: .4rem; }
.sp-controls label { display: grid; grid-template-columns: 4.2rem minmax(80px, 1fr) 5.2rem; align-items: center; gap: .4rem; }
.sp-controls output { font-variant-numeric: tabular-nums; text-align: right; }
.sp-controls input[type=range] { width: 100%; min-width: 0; margin: 0; }
.sp-row { display: flex; flex-wrap: wrap; gap: .4rem; margin: .4rem 0; }
.sp button { font-size: .8rem; padding: .2rem .65rem; border: 1px solid #999; border-radius: 5px; background: #fff; color: #222; cursor: pointer; }
.sp-kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(128px, 1fr)); gap: .4rem 1rem; font-variant-numeric: tabular-nums; margin: .5rem 0 .2rem; }
.sp-kpis .k { font-size: .76rem; opacity: .7; }
.sp-kpis .v { font-size: 1.05rem; font-weight: 650; }
.sp-kpis .s { font-size: .74rem; opacity: .7; }
`;

const L_REF = 10e-3; // the post's 10 mH inductor; R and C are shown for this L

function eng(x, unit, digits = 3) {
  if (!isFinite(x)) return "—";
  const p = [[1e9, "G"], [1e6, "M"], [1e3, "k"], [1, ""], [1e-3, "m"], [1e-6, "µ"], [1e-9, "n"], [1e-12, "p"]];
  const a = Math.abs(x);
  for (const [s, n] of p) if (a >= s * 0.9995) return `${(x / s).toPrecision(digits)} ${n}${unit}`;
  return `${x.toPrecision(digits)} ${unit}`;
}

function el(tag, attrs = {}, ...kids) {
  const ns = ["svg", "path", "line", "circle", "text", "g", "rect"].includes(tag);
  const e = ns ? document.createElementNS("http://www.w3.org/2000/svg", tag) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") e.setAttribute("class", v);
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v);
  }
  for (const c of kids) e.append(c);
  return e;
}

// ---------------------------------------------------------------- the system
export function poles(w0, z) {
  if (z < 1) { const wd = w0 * Math.sqrt(1 - z * z); return [[-z * w0, wd], [-z * w0, -wd]]; }
  const r = Math.sqrt(z * z - 1);
  return [[-w0 * (z - r), 0], [-w0 * (z + r), 0]];
}

export function step(t, w0, z) {
  if (t <= 0) return 0;
  if (Math.abs(z - 1) < 1e-6) return 1 - Math.exp(-w0 * t) * (1 + w0 * t);
  if (z < 1) {
    const wd = w0 * Math.sqrt(1 - z * z);
    return 1 - Math.exp(-z * w0 * t) * (Math.cos(wd * t) + z / Math.sqrt(1 - z * z) * Math.sin(wd * t));
  }
  const r = Math.sqrt(z * z - 1), s1 = -w0 * (z - r), s2 = -w0 * (z + r);
  return 1 + (s2 * Math.exp(s1 * t) - s1 * Math.exp(s2 * t)) / (s1 - s2);
}

export function freq(w, w0, z) {
  const re = w0 * w0 - w * w, im = 2 * z * w0 * w, d = re * re + im * im;
  const hr = w0 * w0 * re / d, hi = -w0 * w0 * im / d;
  return { db: 10 * Math.log10(hr * hr + hi * hi), deg: Math.atan2(hi, hr) * 180 / Math.PI };
}

function metrics(w0, z) {
  const f0 = w0 / (2 * Math.PI);
  const wc = w0 * Math.sqrt(1 - 2 * z * z + Math.sqrt((1 - 2 * z * z) ** 2 + 1));
  const peak = z < Math.SQRT1_2 ? 1 / (2 * z * Math.sqrt(1 - z * z)) : 1;
  const over = z < 1 ? Math.exp(-Math.PI * z / Math.sqrt(1 - z * z)) : 0;
  // 10-90 % rise time and 2 % settling time, found on the closed-form step response
  const T = 40 / w0 * Math.max(1, z * 2) + 20 / (z * w0);
  const n = 20000, dt = T / n;
  let t10 = NaN, t90 = NaN, ts = 0;
  for (let i = 0; i <= n; i++) {
    const t = i * dt, y = step(t, w0, z);
    if (isNaN(t10) && y >= 0.1) t10 = t;
    if (isNaN(t90) && y >= 0.9) t90 = t;
    if (Math.abs(y - 1) > 0.02) ts = t;
  }
  return {
    f0, Q: 1 / (2 * z), fc: wc / (2 * Math.PI), peak, over, tr: t90 - t10, ts,
    R: 2 * z * w0 * L_REF, C: 1 / (w0 * w0 * L_REF), tauA: 1 / (z * w0)
  };
}

// ---------------------------------------------------------------- plotting helpers
function frame(svg, W, H, m, xr, yr, opts = {}) {
  const X = x => m.l + (x - xr[0]) / (xr[1] - xr[0]) * (W - m.l - m.r);
  const Y = y => H - m.b - (y - yr[0]) / (yr[1] - yr[0]) * (H - m.t - m.b);
  const g = el("g");
  for (const x of opts.xt || []) {
    g.append(el("line", { class: "grid", x1: X(x[0]), x2: X(x[0]), y1: m.t, y2: H - m.b }));
    g.append(el("text", { x: X(x[0]), y: H - m.b + 14, "text-anchor": X(x[0]) <= m.l + 1 ? "start" : X(x[0]) >= W - m.r - 1 ? "end" : "middle" }, x[1]));
  }
  for (const y of opts.yt || []) {
    g.append(el("line", { class: "grid", x1: m.l, x2: W - m.r, y1: Y(y[0]), y2: Y(y[0]) }));
    g.append(el("text", { x: m.l - 4, y: Y(y[0]) + 4, "text-anchor": "end" }, y[1]));
  }
  g.append(el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, fill: "none", stroke: "#bbb" }));
  if (opts.xl) g.append(el("text", { x: (m.l + W - m.r) / 2, y: H - 3, "text-anchor": "middle" }, opts.xl));
  if (opts.yl) g.append(el("text", { x: 11, y: (m.t + H - m.b) / 2, transform: `rotate(-90 11 ${(m.t + H - m.b) / 2})`, "text-anchor": "middle" }, opts.yl));
  svg.append(g);
  return { X, Y };
}
const pathOf = pts => pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join("");

// ---------------------------------------------------------------- the widget
export function mount(root, init = {}) {
  root.append(el("style", {}, CSS));
  const state = { w0: init.w0 ?? 1 / Math.sqrt(10e-3 * 100e-9), z: init.zeta ?? 0.2 };

  const splaneBox = el("div"), stepBox = el("div"), bodeBox = el("div");
  const kpis = el("div", { class: "sp-kpis" });
  const mkSlider = (label, min, max, get, set, fmt) => {
    const inp = el("input", { type: "range", min: Math.log(min), max: Math.log(max), step: "any" });
    const out = el("output");
    inp.addEventListener("input", () => { set(Math.exp(+inp.value)); draw(); });
    return { node: el("label", {}, label, inp, out), sync: () => { inp.value = Math.log(get()); out.textContent = fmt(get()); } };
  };
  const sZ = mkSlider("ζ", 0.03, 3, () => state.z, v => state.z = v, v => v.toFixed(3));
  const sF = mkSlider("f₀", 500, 10000, () => state.w0 / (2 * Math.PI), v => state.w0 = 2 * Math.PI * v, v => eng(v, "Hz"));
  const preset = (txt, z) => el("button", { onclick: () => { state.z = z; draw(); } }, txt);

  root.append(el("div", { class: "sp sp-panel" },
    el("div", { class: "sp-grid" },
      el("div", {}, splaneBox, el("div", { style: "font-size:.76rem;opacity:.7" }, "Drag the red × (the upper pole). Its mirror image follows. On the real axis the poles split: use the ζ slider for ζ > 1.")),
      el("div", {}, stepBox, bodeBox)),
    el("div", { class: "sp-controls" }, sZ.node, sF.node),
    el("div", { class: "sp-row" }, preset("ζ = 0.05 (Q = 10)", 0.05), preset("ζ = 0.2", 0.2), preset("ζ = 0.707 (Butterworth)", Math.SQRT1_2), preset("ζ = 1 (critical)", 1), preset("ζ = 2", 2)),
    kpis));

  // s-plane geometry, in krad/s
  const SP = { W: 330, H: 300, m: { l: 40, r: 12, t: 10, b: 30 }, xr: [-140, 10], yr: [-70, 70] };
  let dragging = false;

  // the s-plane SVG is created once, so pointer capture survives redraws while dragging
  const svgSP = el("svg", { viewBox: `0 0 ${SP.W} ${SP.H}` });
  splaneBox.append(svgSP);
  const toModel = ev => {
    const pt = svgSP.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
    const q = pt.matrixTransform(svgSP.getScreenCTM().inverse());
    const s = SP.xr[0] + (q.x - SP.m.l) / (SP.W - SP.m.l - SP.m.r) * (SP.xr[1] - SP.xr[0]);
    const w = SP.yr[0] + (SP.H - SP.m.b - q.y) / (SP.H - SP.m.t - SP.m.b) * (SP.yr[1] - SP.yr[0]);
    return [Math.min(s, -0.5), Math.abs(w)];
  };
  function move(ev) {
    const [s, w] = toModel(ev);
    const w0 = Math.hypot(s, w) * 1e3;
    state.w0 = Math.min(Math.max(w0, 2 * Math.PI * 500), 2 * Math.PI * 10000);
    state.z = Math.min(Math.max(-s * 1e3 / w0, 0.03), 1);
    draw();
  }
  svgSP.addEventListener("pointerdown", ev => { dragging = true; svgSP.setPointerCapture(ev.pointerId); move(ev); ev.preventDefault(); });
  svgSP.addEventListener("pointermove", ev => { if (dragging) move(ev); });
  svgSP.addEventListener("pointerup", () => { dragging = false; });
  svgSP.addEventListener("pointercancel", () => { dragging = false; });

  function drawSplane() {
    const svg = svgSP;
    svg.replaceChildren();
    const { X, Y } = frame(svg, SP.W, SP.H, SP.m, SP.xr, SP.yr, {
      xt: [[-125, "−125"], [-100, "−100"], [-75, "−75"], [-50, "−50"], [-25, "−25"], [0, "0"]],
      yt: [[-50, "−50"], [-25, "−25"], [0, "0"], [25, "25"], [50, "50"]],
      xl: "σ (krad/s)", yl: "jω (krad/s)"
    });
    svg.append(el("line", { class: "ax", x1: X(0), x2: X(0), y1: SP.m.t, y2: SP.H - SP.m.b }));
    svg.append(el("line", { class: "ax", x1: SP.m.l, x2: SP.W - SP.m.r, y1: Y(0), y2: Y(0) }));
    const w0k = state.w0 / 1e3;
    const circ = [];
    for (let a = Math.PI / 2; a <= 3 * Math.PI / 2 + 1e-9; a += Math.PI / 90) circ.push([X(w0k * Math.cos(a)), Y(w0k * Math.sin(a))]);
    svg.append(el("path", { class: "guide", d: pathOf(circ) }));
    const P = poles(state.w0, state.z).map(([s, w]) => [s / 1e3, w / 1e3]);
    if (state.z < 1) svg.append(el("path", { class: "guide", d: pathOf([[X(0), Y(0)], [X(P[0][0]), Y(P[0][1])]]) }));
    svg.append(el("text", { x: X(-w0k) - 3, y: Y(0) - 5, "text-anchor": "end", fill: "#b07d00" }, "ω₀"));
    P.forEach(([s, w], k) => {
      const x = X(Math.max(s, SP.xr[0])), y = Y(w), d = 6;
      const g = el("g", {}, el("path", { class: "pole", d: `M${x - d},${y - d}L${x + d},${y + d}M${x - d},${y + d}L${x + d},${y - d}` }));
      if (k === 0) g.append(el("circle", { class: "pole-hit", cx: x, cy: y, r: 16 }));
      svg.append(g);
    });
  }

  function drawStep() {
    stepBox.replaceChildren();
    const W = 460, H = 190, m = { l: 42, r: 10, t: 8, b: 30 };
    const Tms = 1.6;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}` });
    const { X, Y } = frame(svg, W, H, m, [0, Tms], [0, 2], {
      xt: [0, 0.4, 0.8, 1.2, 1.6].map(t => [t, t.toString()]),
      yt: [[0, "0"], [0.5, "0.5"], [1, "1"], [1.5, "1.5"], [2, "2"]],
      xl: "time (ms)", yl: "v_C / V₀"
    });
    svg.append(el("line", { class: "guide", x1: X(0), x2: X(Tms), y1: Y(1), y2: Y(1) }));
    const pts = [];
    for (let i = 0; i <= 600; i++) { const t = i / 600 * Tms; pts.push([X(t), Y(Math.min(step(t * 1e-3, state.w0, state.z), 2))]); }
    svg.append(el("path", { class: "curve", d: pathOf(pts) }));
    if (state.z < 1) {
      const env = [], env2 = [];
      for (let i = 0; i <= 300; i++) {
        const t = i / 300 * Tms, a = Math.exp(-state.z * state.w0 * t * 1e-3) / Math.sqrt(1 - state.z ** 2);
        env.push([X(t), Y(Math.min(1 + a, 2))]); env2.push([X(t), Y(Math.max(1 - a, 0))]);
      }
      svg.append(el("path", { class: "guide", d: pathOf(env) }), el("path", { class: "guide", d: pathOf(env2) }));
    }
    stepBox.append(svg);
  }

  function drawBode() {
    bodeBox.replaceChildren();
    const W = 460, H = 250, m = { l: 42, r: 10, t: 8, b: 30 };
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}` });
    const lf = [2, 5], mid = H * 0.56;
    const top = frame(svg, W, mid, { ...m, b: 6 }, lf, [-60, 30], {
      yt: [[-60, "−60"], [-40, "−40"], [-20, "−20"], [0, "0 dB"], [20, "20"]], yl: "|H|"
    });
    const decs = [[2, "100 Hz"], [3, "1 kHz"], [4, "10 kHz"], [5, "100 kHz"]];
    const sub = el("g", { transform: `translate(0 ${mid})` });
    svg.append(sub);
    const bot = frame(sub, W, H - mid, { ...m, t: 6 }, lf, [-180, 0], {
      xt: decs, yt: [[-180, "−180°"], [-90, "−90°"], [0, "0°"]], xl: "frequency", yl: "phase"
    });
    const mag = [], ph = [];
    for (let i = 0; i <= 500; i++) {
      const lg = lf[0] + i / 500 * (lf[1] - lf[0]), w = 2 * Math.PI * 10 ** lg, r = freq(w, state.w0, state.z);
      mag.push([top.X(lg), top.Y(Math.max(r.db, -60))]); ph.push([bot.X(lg), bot.Y(r.deg)]);
    }
    // asymptotes: 0 dB, then -40 dB/decade from f0
    const lg0 = Math.log10(state.w0 / (2 * Math.PI));
    svg.append(el("path", { class: "guide", d: pathOf([[top.X(lf[0]), top.Y(0)], [top.X(lg0), top.Y(0)], [top.X(lf[1]), top.Y(Math.max(-40 * (lf[1] - lg0), -60))]]) }));
    svg.append(el("path", { class: "curve", d: pathOf(mag) }));
    sub.append(el("path", { class: "curve2", d: pathOf(ph) }));
    bodeBox.append(svg);
  }

  function drawKpis() {
    const k = metrics(state.w0, state.z);
    const card = (t, v, s = "") => el("div", {}, el("div", { class: "k" }, t), el("div", { class: "v" }, v), el("div", { class: "s" }, s));
    kpis.replaceChildren(
      card("f₀", eng(k.f0, "Hz"), `ζ = ${state.z.toFixed(3)}, Q = ${k.Q.toPrecision(3)}`),
      card("Circuit", `R = ${eng(k.R, "Ω")}`, `C = ${eng(k.C, "F")}, L = 10 mH`),
      card("Overshoot", `${(100 * k.over).toFixed(1)} %`, k.peak > 1.0001 ? `peaking ${(20 * Math.log10(k.peak)).toFixed(1)} dB` : "no peaking"),
      card("Rise time", eng(k.tr, "s"), `10–90 %`),
      card("−3 dB bandwidth", eng(k.fc, "Hz"), `t_r × f_c = ${(k.tr * k.fc).toFixed(3)}`),
      card("Settling (2 %)", eng(k.ts, "s"), state.z < 1 ? `envelope τ = ${eng(k.tauA, "s")}` : "")
    );
  }

  function draw() {
    sZ.sync(); sF.sync();
    drawSplane(); drawStep(); drawBode(); drawKpis();
  }
  draw();
  return root;
}
