// Kittiwake 14 sail plan: switch sails on and off and watch the total area and the centre of effort move.
// Geometry is an estimate (see the post): only the 135 sq ft working total is published.
// x (m) aft from the stem head, y (m) up from the waterline.

const FT2 = 0.09290304;
const SAILS = [
  { id: "flying jib", poly: [[-1.0, 0.68], [1.4, 4.3], [0.363, 1.807]], on: false, fill: "#e6cf9f" },
  { id: "jib", poly: [[-0.55, 0.66], [1.4, 3.75], [0.893, 1.136]], on: true, fill: "#ecd6ab" },
  { id: "staysail", poly: [[0.0, 0.72], [1.4, 3.35], [1.493, 0.871]], on: true, fill: "#efdcb6" },
  { id: "main", poly: [[1.5, 0.95], [1.497, 3.667], [3.295, 5.05], [4.0, 1.0]], on: true, fill: "#f3e3c3" },
  { id: "topsail", poly: [[1.52, 3.72], [1.52, 5.2], [2.75, 4.63]], on: false, fill: "#f6ead4" },
  { id: "mizzen", poly: [[4.22, 0.85], [4.216, 3.43], [5.3, 1.0]], on: true, fill: "#f3e3c3" },
];
const HULL = [[0, 0.66], [0.08, 0.2], [0.4, -0.17], [1.2, -0.24], [2.6, -0.24], [3.7, -0.17], [4.2, 0.0],
  [4.34, 0.1], [4.34, 0.52], [2.6, 0.5], [1.2, 0.55]];
const BOARD_DOWN = [[1.6, -0.2], [2.25, -0.2], [2.15, -0.92], [1.7, -0.85]];
const RUDDER = [[4.34, 0.3], [4.64, 0.3], [4.6, -0.72], [4.36, -0.62]];
const LWL = 4.27;

function polyArea(p) { let a = 0; for (let i = 0; i < p.length; i++) { const [x0, y0] = p[i], [x1, y1] = p[(i + 1) % p.length]; a += x0 * y1 - x1 * y0; } return a / 2; }
function polyCentroid(p) {
  let a = 0, cx = 0, cy = 0;
  for (let i = 0; i < p.length; i++) { const [x0, y0] = p[i], [x1, y1] = p[(i + 1) % p.length]; const c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c; }
  a /= 2; return [cx / (6 * a), cy / (6 * a)];
}
function below(p) { // clip polygon to y <= 0 (Sutherland-Hodgman, one edge)
  const out = [];
  for (let i = 0; i < p.length; i++) {
    const a = p[i], b = p[(i + 1) % p.length], ina = a[1] <= 0, inb = b[1] <= 0;
    if (ina) out.push(a);
    if (ina !== inb) { const t = a[1] / (a[1] - b[1]); out.push([a[0] + t * (b[0] - a[0]), 0]); }
  }
  return out;
}
function combine(list) { // [[area, [x,y]], ...]
  let A = 0, X = 0, Y = 0; for (const [a, [x, y]] of list) { A += a; X += a * x; Y += a * y; }
  return A > 0 ? [A, [X / A, Y / A]] : [0, [NaN, NaN]];
}

export function mount(host) {
  const NS = "http://www.w3.org/2000/svg";
  host.innerHTML = "";
  const wrap = document.createElement("div");
  wrap.style.cssText = "font-size:.9rem;";
  host.appendChild(wrap);

  const chips = document.createElement("div");
  chips.style.cssText = "display:flex;gap:.35rem;flex-wrap:wrap;margin:.2rem 0 .5rem;align-items:center;";
  wrap.appendChild(chips);
  const chipCss = (on) => `font:inherit;font-size:.84rem;padding:.22rem .7rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? "#b5452b" : "var(--bs-border-color,#ccc)"};background:${on ? "rgba(231,111,81,.12)" : "var(--bs-body-bg,#fff)"};color:${on ? "#b5452b" : "inherit"};`;

  let boardDown = true;
  const btns = SAILS.map((s) => {
    const b = document.createElement("button"); b.type = "button"; b.textContent = s.id;
    b.onclick = () => { s.on = !s.on; draw(); }; chips.appendChild(b); return b;
  });
  const sep = document.createElement("span"); sep.style.cssText = "width:1px;height:1.3rem;background:var(--bs-border-color,#ccc);margin:0 .3rem;"; chips.appendChild(sep);
  const bb = document.createElement("button"); bb.type = "button"; bb.onclick = () => { boardDown = !boardDown; draw(); }; chips.appendChild(bb);
  const presets = [["Working rig", ["main", "mizzen", "staysail", "jib"]], ["Everything", SAILS.map((s) => s.id)],
    ["Jib and mizzen", ["jib", "mizzen"]], ["Main only", ["main"]]];
  const pre = document.createElement("div"); pre.style.cssText = "display:flex;gap:.35rem;flex-wrap:wrap;margin:-.15rem 0 .5rem;font-size:.8rem;opacity:.85;align-items:center;";
  pre.append("Presets:");
  for (const [name, ids] of presets) {
    const b = document.createElement("button"); b.type = "button"; b.textContent = name;
    b.style.cssText = "font:inherit;font-size:.78rem;padding:.12rem .55rem;border-radius:6px;border:1px solid var(--bs-border-color,#ccc);background:transparent;color:inherit;cursor:pointer;";
    b.onclick = () => { SAILS.forEach((s) => (s.on = ids.includes(s.id))); draw(); }; pre.appendChild(b);
  }
  wrap.appendChild(pre);

  const svg = document.createElementNS(NS, "svg");
  const X0 = -1.4, X1 = 5.75, Y0 = -1.15, Y1 = 5.5, S = 100;
  svg.setAttribute("viewBox", `${X0 * S} ${-Y1 * S} ${(X1 - X0) * S} ${(Y1 - Y0) * S}`);
  svg.style.cssText = "width:100%;max-width:640px;display:block;margin:0 auto;touch-action:manipulation;";
  wrap.appendChild(svg);
  const hud = document.createElement("div");
  hud.style.cssText = "display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.4rem .9rem;margin:.5rem 0 .2rem;font-variant-numeric:tabular-nums;";
  wrap.appendChild(hud);
  const note = document.createElement("div"); note.style.cssText = "font-size:.8rem;opacity:.72;margin-top:.3rem;"; wrap.appendChild(note);

  const P = (p) => p.map(([x, y]) => `${(x * S).toFixed(1)},${(-y * S).toFixed(1)}`).join(" ");
  const el = (tag, attrs, parent = svg) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };
  const line = (x0, y0, x1, y1, w, c = "#8a5a2b") => el("line", { x1: x0 * S, y1: -y0 * S, x2: x1 * S, y2: -y1 * S, stroke: c, "stroke-width": w, "stroke-linecap": "round" });
  const tip = (e, text) => { const t = document.createElementNS(NS, "title"); t.textContent = text; e.appendChild(t); };

  function draw() {
    svg.innerHTML = "";
    el("rect", { x: X0 * S, y: 0, width: (X1 - X0) * S, height: -Y0 * S, fill: "#d6e6f3" });
    el("line", { x1: X0 * S, y1: 0, x2: X1 * S, y2: 0, stroke: "#5b8db8", "stroke-width": 1.5 });
    // underwater appendages first so the hull sits over them
    if (boardDown) el("polygon", { points: P(BOARD_DOWN), fill: "#8d8d8d", stroke: "#333", "stroke-width": 1.2 });
    el("polygon", { points: P(RUDDER), fill: "#a0703a", stroke: "#333", "stroke-width": 1.2 });
    el("polygon", { points: P(HULL), fill: "#f4efe4", stroke: "#3b3b3b", "stroke-width": 1.8 });
    for (const y of [0.1, 0.24, 0.38]) line(0.15, y + 0.08, 4.3, y, 0.7, "rgba(60,60,60,.45)");
    line(-1.06, 0.66, 0.1, 0.66, 4); line(4.34, 0.5, 5.34, 0.55, 3.5);          // bowsprit, bumkin
    line(1.45, 0.25, 1.45, 5.22, 5); line(4.18, 0.3, 4.18, 3.55, 4);             // masts
    const on = SAILS.filter((s) => s.on);
    for (const s of SAILS) {
      const g = el("polygon", { points: P(s.poly), fill: s.on ? s.fill : "none", stroke: s.on ? "#7a5a30" : "rgba(120,90,48,.35)",
        "stroke-width": s.on ? 1.6 : 1.2, "stroke-dasharray": s.on ? "" : "6 5", "fill-opacity": .93, style: "cursor:pointer" });
      g.onclick = () => { s.on = !s.on; draw(); };
      const a = Math.abs(polyArea(s.poly)) / FT2;
      tip(g, `${s.id}: about ${a.toFixed(0)} sq ft (${(a * FT2).toFixed(2)} m²), estimated`);
    }
    const m = SAILS[3].poly, z = SAILS[5].poly;
    line(m[1][0], m[1][1], m[2][0], m[2][1], 4); line(m[0][0], m[0][1], m[3][0], m[3][1], 4);  // gaff and boom
    line(z[0][0], z[0][1], z[2][0], z[2][1], 3);                                            // mizzen boom
    for (const s of on) { const [cx, cy] = polyCentroid(s.poly); el("circle", { cx: cx * S, cy: -cy * S, r: 4, fill: "#7a5a30" }); }

    // centre of effort (area-weighted centroid of the sails that are set)
    const [A, ce] = combine(on.map((s) => [Math.abs(polyArea(s.poly)), polyCentroid(s.poly)]));
    // centre of lateral resistance: centroid of the underwater profile
    const parts = [below(HULL), below(RUDDER)]; if (boardDown) parts.push(BOARD_DOWN);
    const [, clr] = combine(parts.map((p) => [Math.abs(polyArea(p)), polyCentroid(p)]));
    el("line", { x1: clr[0] * S, y1: 1.15 * S, x2: clr[0] * S, y2: -5.4 * S, stroke: "#1f5fa8", "stroke-width": 1.2, "stroke-dasharray": "5 5" });
    mark(clr, "#1f5fa8", "CLR");
    if (A > 0) {
      el("line", { x1: ce[0] * S, y1: 1.15 * S, x2: ce[0] * S, y2: -5.4 * S, stroke: "#b03a2e", "stroke-width": 1.2, "stroke-dasharray": "2 4" });
      mark(ce, "#b03a2e", "CE");
    }

    btns.forEach((b, i) => (b.style.cssText = chipCss(SAILS[i].on)));
    bb.textContent = boardDown ? "Centreboard: down" : "Centreboard: up";
    bb.style.cssText = chipCss(boardDown).replaceAll("#b5452b", "#1f5fa8").replace("rgba(231,111,81,.12)", "rgba(31,95,168,.1)");

    const ft2 = A / FT2, lead = clr[0] - ce[0];
    const cell = (k, v, s) => `<div><div style="font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;opacity:.65">${k}</div><div style="font-size:1.08rem;font-weight:600">${v}</div><div style="font-size:.78rem;opacity:.7">${s}</div></div>`;
    hud.innerHTML = A > 0
      ? cell("Sail set", `${ft2.toFixed(0)} sq ft`, `${A.toFixed(2)} m², ${on.length} sail${on.length > 1 ? "s" : ""}`) +
        cell("Centre of effort", `${ce[1].toFixed(2)} m up`, `${ce[0].toFixed(2)} m aft of the stem`) +
        cell("CE relative to CLR", `${Math.abs(lead).toFixed(2)} m ${lead >= 0 ? "ahead" : "behind"}`, `${(100 * Math.abs(lead) / LWL).toFixed(0)}% of the waterline length`) +
        cell("Heeling arm", `${(ce[1] - clr[1]).toFixed(2)} m`, "CE height above the CLR")
      : cell("Sail set", "none", "bare poles") + cell("CLR", `${clr[0].toFixed(2)} m aft`, boardDown ? "board down" : "board up");
    note.textContent = "Click a sail or a chip to set or drop it. Dashed outlines are sails not set. The sail shapes and the split of area between them are estimates; only the 135 sq ft total is published.";
  }
  function mark([x, y], c, label) {
    el("circle", { cx: x * S, cy: -y * S, r: 10, fill: "#fff", stroke: c, "stroke-width": 2.5 });
    el("path", { d: `M${x * S - 10},${-y * S} h20 M${x * S},${-y * S - 10} v20`, stroke: c, "stroke-width": 2 });
    const t = el("text", { x: x * S + 14, y: -y * S - 12, fill: c, "font-size": 24, "font-weight": 700, "font-family": "inherit" }); t.textContent = label;
  }
  draw();
}
