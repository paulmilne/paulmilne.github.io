// Kittiwake 14 helm balance: which sails are set, how far the boat heels and how much rudder it needs to sail straight.
// A deliberately simple model (see the post): sail forces from fixed coefficients at an apparent wind angle of 40 degrees,
// the water's side force at a point a chosen distance ahead of the geometric CLR, and the yaw moment balanced by the rudder.
// x (m) aft from the stem head, y (m) up from the waterline (side view); in plan view y is to leeward.

const FT2 = 0.09290304;
const MAIN = [[1.5, 0.95], [1.497, 3.667], [3.295, 5.05], [4.0, 1.0]];
const MAIN_SCAND = [[1.5, 0.95], [1.497, 3.667], [3.0, 2.35], [4.0, 1.0]];   // peak halyard let go: gaff drops, sail folds
const SAILS = [
  { id: "flying jib", poly: [[-1.0, 0.68], [1.4, 4.3], [0.363, 1.807]], on: false, fill: "#e6cf9f" },
  { id: "jib", poly: [[-0.55, 0.66], [1.4, 3.75], [0.893, 1.136]], on: true, fill: "#ecd6ab" },
  { id: "staysail", poly: [[0.0, 0.72], [1.4, 3.35], [1.493, 0.871]], on: true, fill: "#efdcb6" },
  { id: "main", poly: MAIN, on: true, fill: "#f3e3c3" },
  { id: "topsail", poly: [[1.52, 3.72], [1.52, 5.2], [2.75, 4.63]], on: false, fill: "#f6ead4" },
  { id: "mizzen", poly: [[4.22, 0.85], [4.216, 3.43], [5.3, 1.0]], on: true, fill: "#f3e3c3" },
];
const HULL = [[0, 0.66], [0.08, 0.2], [0.4, -0.17], [1.2, -0.24], [2.6, -0.24], [3.7, -0.17], [4.2, 0.0],
  [4.34, 0.1], [4.34, 0.52], [2.6, 0.5], [1.2, 0.55]];
const BOARD = [[1.6, -0.2], [2.25, -0.2], [2.15, -0.92], [1.7, -0.85]];
const RUDDER = [[4.34, 0.3], [4.64, 0.3], [4.6, -0.72], [4.36, -0.62]];
const LWL = 4.27, RHO_A = 1.225, RHO_W = 1025, KN = 0.514444;
const CL = 1.1, CD = 0.2, AWA = 40, BOAT_KN = 3.5;        // close-hauled sail coefficients and speed (assumed)
const RUD_SLOPE = 2 * Math.PI * 3 / 5;                    // lift slope per radian for effective aspect ratio 3

const area = (p) => { let a = 0; for (let i = 0; i < p.length; i++) { const [x0, y0] = p[i], [x1, y1] = p[(i + 1) % p.length]; a += x0 * y1 - x1 * y0; } return Math.abs(a / 2); };
function centroid(p) {
  let a = 0, cx = 0, cy = 0;
  for (let i = 0; i < p.length; i++) { const [x0, y0] = p[i], [x1, y1] = p[(i + 1) % p.length]; const c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c; }
  a /= 2; return [cx / (6 * a), cy / (6 * a)];
}
function below(p) {
  const out = [];
  for (let i = 0; i < p.length; i++) {
    const a = p[i], b = p[(i + 1) % p.length], ina = a[1] <= 0, inb = b[1] <= 0;
    if (ina) out.push(a);
    if (ina !== inb) { const t = a[1] / (a[1] - b[1]); out.push([a[0] + t * (b[0] - a[0]), 0]); }
  }
  return out;
}
function combine(list) { let A = 0, X = 0, Y = 0; for (const [a, [x, y]] of list) { A += a; X += a * x; Y += a * y; } return A > 0 ? [A, [X / A, Y / A]] : [0, [NaN, NaN]]; }

export function solve(st) {
  const set = SAILS.filter((s) => s.on).map((s) => (s.id === "main" && st.scand ? { ...s, poly: MAIN_SCAND } : s));
  const [A, ce] = combine(set.map((s) => [area(s.poly), centroid(s.poly)]));
  const parts = [below(HULL), below(RUDDER)]; if (st.board) parts.push(BOARD);
  const [, clr] = combine(parts.map((p) => [area(p), centroid(p)]));
  const va = st.aws * KN, q = 0.5 * RHO_A * va * va, b = AWA * Math.PI / 180;
  const L = q * A * CL, D = q * A * CD;
  const Fd = L * Math.sin(b) - D * Math.cos(b), Fs = L * Math.cos(b) + D * Math.sin(b);
  const xh = clr[0] - st.shift / 100 * LWL;                       // where the water's side force really acts
  const arm = (ce[1] - clr[1]) * Math.sin(st.heel * Math.PI / 180); // drive pushed out to leeward by heel
  const Mside = Fs * (ce[0] - xh), Mdrive = Fd * arm, M = Mside + Mdrive;  // + turns the bow to windward
  const ru = below(RUDDER), Ar = area(ru), xr = centroid(ru)[0];
  const v = BOAT_KN * KN, qw = 0.5 * RHO_W * v * v;
  const Fr = M / (xr - xh);
  const delta = Fr / (qw * Ar * RUD_SLOPE) * 180 / Math.PI;
  return { set, A, ce, clr, xh, Fd, Fs, arm, Mside, Mdrive, M, Fr, delta, xr, lead: clr[0] - ce[0] };
}

export function mount(host) {
  const NS = "http://www.w3.org/2000/svg";
  host.innerHTML = "";
  const st = { heel: 15, aws: 12, shift: 5, board: true, scand: false };
  const wrap = document.createElement("div"); wrap.style.cssText = "font-size:.9rem;"; host.appendChild(wrap);

  const chipCss = (on, c = "#b5452b", bg = "rgba(231,111,81,.12)") => `font:inherit;font-size:.84rem;padding:.22rem .7rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? c : "var(--bs-border-color,#ccc)"};background:${on ? bg : "var(--bs-body-bg,#fff)"};color:${on ? c : "inherit"};`;
  const chips = document.createElement("div"); chips.style.cssText = "display:flex;gap:.35rem;flex-wrap:wrap;margin:.2rem 0 .45rem;align-items:center;"; wrap.appendChild(chips);
  const sbtn = SAILS.map((s) => { const b = document.createElement("button"); b.type = "button"; b.textContent = s.id; b.onclick = () => { s.on = !s.on; draw(); }; chips.appendChild(b); return b; });
  const sep = document.createElement("span"); sep.style.cssText = "width:1px;height:1.3rem;background:var(--bs-border-color,#ccc);margin:0 .25rem;"; chips.appendChild(sep);
  const scBtn = document.createElement("button"); scBtn.type = "button"; scBtn.onclick = () => { st.scand = !st.scand; draw(); }; chips.appendChild(scBtn);
  const bdBtn = document.createElement("button"); bdBtn.type = "button"; bdBtn.onclick = () => { st.board = !st.board; draw(); }; chips.appendChild(bdBtn);

  const sliders = document.createElement("div");
  sliders.style.cssText = "display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:.3rem 1.2rem;margin:.1rem 0 .5rem;";
  wrap.appendChild(sliders);
  const mk = (key, label, min, max, step, fmt) => {
    const d = document.createElement("label"); d.style.cssText = "display:flex;flex-direction:column;font-size:.82rem;gap:.1rem;";
    const t = document.createElement("span"); const r = document.createElement("input");
    Object.assign(r, { type: "range", min, max, step, value: st[key] }); r.style.width = "100%";
    r.oninput = () => { st[key] = +r.value; draw(); };
    d.append(t, r); sliders.appendChild(d); return () => (t.innerHTML = `${label}: <b>${fmt(st[key])}</b>`);
  };
  const labels = [
    mk("heel", "Heel", 0, 30, 1, (v) => `${v}°`),
    mk("aws", "Apparent wind", 4, 20, 1, (v) => `${v} knots`),
    mk("shift", "Water's side force ahead of geometric CLR", 0, 12, 1, (v) => `${v}% of waterline`),
  ];

  const views = document.createElement("div");
  views.style.cssText = "display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:.6rem;align-items:start;";
  wrap.appendChild(views);
  const svgSide = document.createElementNS(NS, "svg"), svgPlan = document.createElementNS(NS, "svg");
  svgSide.setAttribute("viewBox", "-140 -550 715 665"); svgPlan.setAttribute("viewBox", "-140 -230 715 460");
  for (const s of [svgSide, svgPlan]) s.style.cssText = "width:100%;display:block;";
  const box = (title, svg) => { const d = document.createElement("div"); d.style.cssText = "border:1px solid var(--bs-border-color,#ddd);border-radius:8px;padding:.4rem;min-width:0;"; const h = document.createElement("div"); h.textContent = title; h.style.cssText = "font-size:.75rem;text-transform:uppercase;letter-spacing:.06em;opacity:.65;margin:0 .2rem .2rem;"; d.append(h, svg); views.appendChild(d); };
  box("From the side", svgSide); box("From above, sailing to the left with the wind from the top", svgPlan);
  const hud = document.createElement("div");
  hud.style.cssText = "display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.4rem .9rem;margin:.55rem 0 .2rem;font-variant-numeric:tabular-nums;";
  wrap.appendChild(hud);
  const verdict = document.createElement("div"); verdict.style.cssText = "margin:.35rem 0 0;font-weight:600;"; wrap.appendChild(verdict);

  const S = 100;
  const el = (svg, tag, attrs) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); svg.appendChild(e); return e; };
  const P = (p) => p.map(([x, y]) => `${(x * S).toFixed(1)},${(-y * S).toFixed(1)}`).join(" ");
  const line = (svg, x0, y0, x1, y1, w, c = "#8a5a2b", extra = {}) => el(svg, "line", { x1: x0 * S, y1: -y0 * S, x2: x1 * S, y2: -y1 * S, stroke: c, "stroke-width": w, "stroke-linecap": "round", ...extra });
  const text = (svg, x, y, s, c, size = 22, anchor = "start") => { const t = el(svg, "text", { x, y, fill: c, "font-size": size, "font-weight": 700, "text-anchor": anchor, "font-family": "inherit" }); t.textContent = s; };
  function arrow(svg, x0, y0, dx, dy, c, label, la = "start") {   // plan-view coordinates in px
    const L = Math.hypot(dx, dy); if (L < 2) return;
    const ux = dx / L, uy = dy / L, x1 = x0 + dx, y1 = y0 + dy;
    el(svg, "line", { x1: x0, y1: y0, x2: x1 - ux * 10, y2: y1 - uy * 10, stroke: c, "stroke-width": 5, "stroke-linecap": "round" });
    el(svg, "polygon", { points: `${x1},${y1} ${x1 - ux * 18 - uy * 9},${y1 - uy * 18 + ux * 9} ${x1 - ux * 18 + uy * 9},${y1 - uy * 18 - ux * 9}`, fill: c });
    if (label) text(svg, x1 + (la === "end" ? -6 : 6) + ux * 6, y1 + uy * 6 + 7, label, c, 20, la);
  }
  function mark(svg, x, y, c, label) {
    el(svg, "circle", { cx: x, cy: y, r: 9, fill: "#fff", stroke: c, "stroke-width": 2.5 });
    el(svg, "path", { d: `M${x - 9},${y} h18 M${x},${y - 9} v18`, stroke: c, "stroke-width": 2 });
    if (label) text(svg, x + 13, y - 11, label, c, 21);
  }

  function draw() {
    const r = solve(st);
    // ---- side view
    const s = svgSide; s.innerHTML = "";
    el(s, "rect", { x: -140, y: 0, width: 715, height: 115, fill: "#d6e6f3" });
    if (st.board) el(s, "polygon", { points: P(BOARD), fill: "#8d8d8d", stroke: "#333", "stroke-width": 1.2 });
    el(s, "polygon", { points: P(RUDDER), fill: "#a0703a", stroke: "#333", "stroke-width": 1.2 });
    el(s, "polygon", { points: P(HULL), fill: "#f4efe4", stroke: "#3b3b3b", "stroke-width": 1.8 });
    line(s, -1.06, 0.66, 0.1, 0.66, 4); line(s, 4.34, 0.5, 5.34, 0.55, 3.5);
    line(s, 1.45, 0.25, 1.45, 5.22, 5); line(s, 4.18, 0.3, 4.18, 3.55, 4);
    for (const sl of SAILS) {
      const poly = sl.id === "main" && st.scand ? MAIN_SCAND : sl.poly;
      const g = el(s, "polygon", { points: P(poly), fill: sl.on ? sl.fill : "none", stroke: sl.on ? "#7a5a30" : "rgba(120,90,48,.35)", "stroke-width": sl.on ? 1.6 : 1.2, "stroke-dasharray": sl.on ? "" : "6 5", "fill-opacity": .93, style: "cursor:pointer" });
      g.onclick = () => { sl.on = !sl.on; draw(); };
    }
    const m = st.scand ? MAIN_SCAND : MAIN;
    if (SAILS[3].on) { line(s, m[1][0], m[1][1], m[2][0], m[2][1], 4); line(s, m[0][0], m[0][1], m[3][0], m[3][1], 4); }
    el(s, "line", { x1: r.xh * S, y1: 110, x2: r.xh * S, y2: -540, stroke: "#2a9d6f", "stroke-width": 1.4, "stroke-dasharray": "3 5" });
    mark(s, r.clr[0] * S, -r.clr[1] * S, "#1f5fa8", "CLR");
    if (r.A > 0) mark(s, r.ce[0] * S, -r.ce[1] * S, "#b03a2e", "CE");

    // ---- plan view: x to the left is forward, so draw with bow at the left; leeward is down the screen
    const p = svgPlan; p.innerHTML = "";
    el(p, "rect", { x: -140, y: -230, width: 715, height: 460, fill: "#e6f0f8" });
    const beam = 0.75;
    const outline = [[0.08, 0], [0.6, -0.55], [1.6, -beam], [3.0, -0.72], [4.34, -0.58], [4.34, 0.58], [3.0, 0.72], [1.6, beam], [0.6, 0.55]];
    el(p, "polygon", { points: outline.map(([x, y]) => `${x * S},${y * S}`).join(" "), fill: "#f4efe4", stroke: "#3b3b3b", "stroke-width": 2 });
    line(p, -1.06, 0, 0.1, 0, 4); line(p, 4.34, 0, 5.34, 0, 3.5);
    el(p, "line", { x1: -130, y1: 0, x2: 565, y2: 0, stroke: "rgba(0,0,0,.18)", "stroke-dasharray": "4 6" });
    // rudder, turned by delta: positive delta = tiller to windward (bow pushed to leeward)
    const dl = Math.max(-25, Math.min(25, r.delta)) * Math.PI / 180, rx = 4.34 * S;
    el(p, "line", { x1: rx, y1: 0, x2: rx + 55 * Math.cos(dl), y2: 55 * Math.sin(dl), stroke: "#a0703a", "stroke-width": 7, "stroke-linecap": "round" });
    const F = 0.45;                                   // px per newton for the arrows
    const yce = r.arm * S;
    if (r.A > 0) {
      mark(p, r.ce[0] * S, yce, "#b03a2e", "");
      arrow(p, r.ce[0] * S, yce, 0, r.Fs * F, "#b03a2e", "sail side force");
      arrow(p, r.ce[0] * S, yce, -r.Fd * F, 0, "#d9622b", "drive", "end");
      arrow(p, r.xh * S, 0, 0, -r.Fs * F, "#2a9d6f", "water", "start");
      arrow(p, r.xr * S, 0, 0, -r.Fr * F, "#7b4fa8", "rudder", "start");
    }
    mark(p, r.clr[0] * S, 0, "#1f5fa8", "");
    text(p, 540, -200, "wind ↓", "#555", 22, "end");

    // ---- read-outs
    sbtn.forEach((b, i) => (b.style.cssText = chipCss(SAILS[i].on)));
    scBtn.textContent = st.scand ? "Main: scandalised" : "Main: peak up"; scBtn.style.cssText = chipCss(st.scand, "#7b4fa8", "rgba(123,79,168,.1)");
    bdBtn.textContent = st.board ? "Centreboard: down" : "Centreboard: up"; bdBtn.style.cssText = chipCss(st.board, "#1f5fa8", "rgba(31,95,168,.1)");
    labels.forEach((f) => f());
    const cell = (k, v, sub) => `<div><div style="font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;opacity:.65">${k}</div><div style="font-size:1.08rem;font-weight:600">${v}</div><div style="font-size:.78rem;opacity:.7">${sub}</div></div>`;
    if (r.A === 0) { hud.innerHTML = cell("Sail set", "none", "bare poles"); verdict.textContent = ""; return; }
    const sgn = (v) => (v >= 0 ? "+" : "−") + Math.abs(v).toFixed(0);
    hud.innerHTML =
      cell("Sail set", `${(r.A / FT2).toFixed(0)} sq ft`, `drive ${r.Fd.toFixed(0)} N, side force ${r.Fs.toFixed(0)} N`) +
      cell("Geometric lead", `${(100 * r.lead / LWL).toFixed(0)}% LWL`, `CE ${Math.abs(r.lead).toFixed(2)} m ${r.lead >= 0 ? "ahead of" : "behind"} the CLR`) +
      cell("Turning moment", `${sgn(r.M)} N·m`, `side force ${sgn(r.Mside)}, drive offset ${sgn(r.Mdrive)}`) +
      cell("Rudder to hold course", `${Math.abs(r.delta).toFixed(1)}°`, r.delta >= 0 ? "tiller to windward" : "tiller to leeward");
    const d = r.delta;
    verdict.style.color = d < 0 ? "#b03a2e" : d <= 4 ? "#2a9d6f" : d <= 7 ? "#c9a227" : "#b03a2e";
    verdict.textContent = d < -0.5 ? "Lee helm: let go of the tiller and the boat bears away. Unpleasant and slow to windward."
      : d <= 0.5 ? "Neutral helm: the boat holds its course with the tiller central, but gives no feel."
      : d <= 4 ? "Slight weather helm: the usual aim. The rudder adds a little lift and the boat rounds up gently if let go."
      : d <= 7 ? "Firm weather helm: the rudder is adding drag. Time to flatten the boat, ease the mizzen or reef."
      : "Heavy weather helm: the rudder is near stalling and the boat wants to round up into the wind.";
  }
  draw();
}
