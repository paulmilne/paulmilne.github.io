export const DATA = {"years":[2025,2026,2027,2028,2029,2030,2031,2032,2033,2034,2035,2036,2037,2038,2039,2040,2041,2042,2043,2044,2045,2046,2047,2048,2049,2050],"stock0":30904796,"pop0":69483939,"net_add0":236000.0,"demol_rate0":0.016,"scotland_density":496,"uk_density":445,"paths":{"ppp":{"label":"Principal projection","pop":[69502341,69627595,69836073,70035138,70223783,70402014,70570169,70728035,70875765,71013837,71143153,71264846,71379937,71489413,71594113,71694769,71791876,71885674,71976128,72062914,72145028,72221484,72291646,72354744,72409925,72455719]},"hhh":{"label":"High population","pop":[69502339,69777899,70239875,70706881,71178216,71653429,72132093,72613599,73097721,73584438,74074049,74567512,75065568,75568825,76077718,76592287,77111875,77635644,78162800,78692228,79222550,79752449,80280945,80807053,81329627,81846850]},"lll":{"label":"Low population","pop":[69502339,69537431,69594122,69629186,69642311,69633717,69604123,69554285,69484149,69395071,69289696,69170410,69038811,68896158,68743561,68581722,68411132,68232388,68046033,67852360,67650907,67440890,67221835,66993148,66754111,66503580]},"ppz":{"label":"Zero net migration","pop":[69298350,69280529,69250408,69206473,69147619,69073765,68985125,68881465,68762863,68629681,68482791,68323281,68152259,67970903,67780317,67581637,67375769,67163262,66944472,66719301,66487105,66247174,65999109,65742307,65476068,65199172]}}};
// Two small models for "Bricks, Mortar and Money, Part 4". DATA is written by src/property/part4.py.
// 1. Stock and flow: S(t+1) = S(t)(1 - d) + N, against an ONS population path; output is dwellings per 1,000 people.
// 2. User cost: price-to-rent multiple = 1 / (r + m - g).
const NS = "http://www.w3.org/2000/svg";
const mk = (W, H) => { const s = document.createElementNS(NS, "svg"); s.setAttribute("viewBox", `0 0 ${W} ${H}`); s.style.width = "100%"; return s; };
const el = (svg, tag, attrs, text) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (text !== undefined) e.textContent = text; svg.append(e); return e; };
function box(title) {
  const wrap = document.createElement("div");
  wrap.style.cssText = "font-family: system-ui, sans-serif; font-size: 14px; border: 1px solid #ddd; border-radius: 8px; padding: 12px; max-width: 780px; margin-bottom: 16px;";
  const h = document.createElement("div"); h.style.cssText = "font-weight: 600; margin-bottom: 6px;"; h.textContent = title; wrap.append(h);
  const controls = document.createElement("div"); controls.style.cssText = "display: grid; grid-template-columns: 1fr 1fr; gap: 8px 18px; margin-bottom: 8px;";
  wrap.append(controls); return { wrap, controls };
}
function slider(controls, st, key, label, min, max, step, fmt, onchange) {
  const b = document.createElement("label"); b.style.cssText = "display: flex; flex-direction: column;";
  const t = document.createElement("span"); const inp = document.createElement("input");
  inp.type = "range"; inp.min = min; inp.max = max; inp.step = step; inp.value = st[key];
  const upd = () => { t.textContent = `${label}: ${fmt(+inp.value)}`; };
  inp.addEventListener("input", () => { st[key] = +inp.value; upd(); onchange(); }); upd();
  b.append(t, inp); controls.append(b);
}
function axes(svg, W, H, m, x0, x1, y0, y1, xt, yt, ylab) {
  const X = v => m.l + (v - x0) / (x1 - x0) * (W - m.l - m.r), Y = v => H - m.b - (v - y0) / (y1 - y0) * (H - m.t - m.b);
  for (const v of yt) { el(svg, "line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), stroke: "#eee" }); el(svg, "text", { x: m.l - 6, y: Y(v) + 4, "text-anchor": "end", "font-size": 11, fill: "#555" }, v); }
  for (const v of xt) el(svg, "text", { x: X(v), y: H - m.b + 16, "text-anchor": "middle", "font-size": 11, fill: "#555" }, v);
  el(svg, "text", { x: 12, y: m.t + (H - m.t - m.b) / 2, transform: `rotate(-90 12 ${m.t + (H - m.t - m.b) / 2})`, "text-anchor": "middle", "font-size": 11, fill: "#555" }, ylab);
  return { X, Y };
}
const path = (pts, X, Y) => pts.map((p, i) => `${i ? "L" : "M"}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join("");

export function project(st) {
  const P = DATA.paths[st.path].pop, d = st.demol / 100; let S = DATA.stock0; const out = [];
  for (let i = 0; i < DATA.years.length; i++) { out.push([DATA.years[i], 1000 * S / P[i], S]); S = S * (1 - d) + st.net * 1000; }
  return out;
}
export const pr = (r, m, g) => 1 / ((r + m - g) / 100);

export function mount(host) {
  host.innerHTML = "";
  // ---- model 1: stock and flow
  const st = { net: DATA.net_add0 / 1000, demol: DATA.demol_rate0, path: "ppp" };
  const A = box("1. How many homes per person? A stock-flow model of the UK, 2025–2050");
  const sel = document.createElement("label"); sel.style.cssText = "display: flex; flex-direction: column;";
  const sp = document.createElement("span"); sp.textContent = "Population (ONS 2024-based projections)"; const s = document.createElement("select");
  for (const k in DATA.paths) { const o = document.createElement("option"); o.value = k; o.textContent = DATA.paths[k].label; s.append(o); }
  s.addEventListener("change", () => { st.path = s.value; draw1(); }); sel.append(sp, s);
  slider(A.controls, st, "net", "Net additions a year (thousands)", 50, 500, 5, v => `${v.toFixed(0)},000`, () => draw1());
  slider(A.controls, st, "demol", "Demolitions, % of stock a year", 0, 1, 0.01, v => `${v.toFixed(2)}%`, () => draw1());
  A.controls.append(sel);
  const out1 = document.createElement("div"); out1.style.cssText = "margin: 4px 0 8px; line-height: 1.6;";
  const svg1 = mk(760, 280); A.wrap.append(out1, svg1); host.append(A.wrap);
  function draw1() {
    const r = project(st); svg1.innerHTML = "";
    const lo = 380, hi = 540, m = { l: 50, r: 150, t: 10, b: 26 };
    const { X, Y } = axes(svg1, 760, 280, m, 2025, 2050, lo, hi, [2025, 2030, 2035, 2040, 2045, 2050], [380, 420, 460, 500, 540], "Dwellings per 1,000 people");
    for (const [v, lab, c] of [[DATA.uk_density, `UK 2025 (${DATA.uk_density})`, "#888"], [DATA.scotland_density, `Scotland 2025 (${DATA.scotland_density})`, "#2a9d6f"]]) {
      el(svg1, "line", { x1: X(2025), x2: X(2050), y1: Y(v), y2: Y(v), stroke: c, "stroke-dasharray": "4 3" });
      el(svg1, "text", { x: X(2050) + 6, y: Y(v) + 4, "font-size": 11, fill: c }, lab);
    }
    const pts = r.map(p => [p[0], Math.max(lo, Math.min(hi, p[1]))]);
    el(svg1, "path", { d: path(pts, X, Y), fill: "none", stroke: "#1f5fa8", "stroke-width": 2.5 });
    const end = r[r.length - 1];
    el(svg1, "text", { x: X(2050) + 6, y: Y(Math.max(lo, Math.min(hi, end[1]))) + 4, "font-size": 11, fill: "#1f5fa8", "font-weight": 600 }, `2050: ${end[1].toFixed(0)}`);
    out1.innerHTML = `Stock in 2050: <b>${(end[2] / 1e6).toFixed(1)} million</b> dwellings for <b>${(DATA.paths[st.path].pop[25] / 1e6).toFixed(1)} million</b> people, ` +
      `or <b>${end[1].toFixed(0)}</b> per 1,000 (2025: ${DATA.uk_density}). At these settings, ${((st.demol / 100) * DATA.stock0 / 1000).toFixed(0)},000 homes a year are demolished, ` +
      `so replacing the whole stock would take about ${st.demol > 0 ? (100 / st.demol).toFixed(0) : "∞"} years.`;
  }
  draw1();
  // ---- model 2: user cost
  const u = { r: 2, m: 3, g: 1 };
  const B = box("2. What should a house cost relative to its rent? The user-cost model");
  slider(B.controls, u, "r", "Real interest rate, %", -1, 6, 0.1, v => `${v.toFixed(1)}%`, () => draw2());
  slider(B.controls, u, "m", "Running costs, depreciation, tax and risk, %", 1, 6, 0.1, v => `${v.toFixed(1)}%`, () => draw2());
  slider(B.controls, u, "g", "Expected real growth in rents, %", -1, 3, 0.1, v => `${v.toFixed(1)}%`, () => draw2());
  const out2 = document.createElement("div"); out2.style.cssText = "margin: 4px 0 8px; line-height: 1.6;";
  const svg2 = mk(760, 260); B.wrap.append(out2, svg2); host.append(B.wrap);
  function draw2() {
    svg2.innerHTML = ""; const m = { l: 50, r: 30, t: 10, b: 30 };
    const { X, Y } = axes(svg2, 760, 260, m, -1, 6, 0, 60, [-1, 0, 1, 2, 3, 4, 5, 6], [0, 15, 30, 45, 60], "Price ÷ annual rent");
    const pts = []; for (let r = -1; r <= 6.001; r += 0.05) { const c = u.m + r - u.g; if (c > 0.5) pts.push([r, Math.min(60, 100 / c)]); }
    el(svg2, "path", { d: path(pts, X, Y), fill: "none", stroke: "#7b4fa8", "stroke-width": 2.5 });
    const c = u.r + u.m - u.g, v = c > 0 ? 100 / c : Infinity;
    if (isFinite(v) && v <= 60) el(svg2, "circle", { cx: X(u.r), cy: Y(v), r: 6, fill: "#d9622b" });
    el(svg2, "text", { x: 760 - m.r, y: 260 - 6, "text-anchor": "end", "font-size": 11, fill: "#555" }, "Real interest rate, %");
    const v4 = 100 / Math.max(0.01, 4 + u.m - u.g);
    out2.innerHTML = c <= 0 ? `With these settings the cost of owning is zero or negative, so in this model there is no finite price: owning beats renting at any price.` :
      `Price-to-rent multiple: <b>${v.toFixed(1)}</b> years of rent (a rental yield of ${c.toFixed(1)}%). ` +
      `Relative to a 4% real rate, the same house is worth <b>${(100 * (v / v4 - 1)).toFixed(0)}%</b> ${v >= v4 ? "more" : "less"}, with rents unchanged.`;
  }
  draw2();
}
