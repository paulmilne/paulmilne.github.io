// Cohort-component projection of the UK population, ages 0 to 105+, from the ONS mid-2024 base.
// Mirrors project() in scenario mode in src/population/model.py; DATA is written by src/population/part5.py.
const A = 106, SEXES = ["Males", "Females"];
export function spa(y) { return y <= 2026 ? 66 : y === 2027 ? 66.5 : y <= 2044 ? 67 : y === 2045 ? 67.5 : 68; }
function taper(r) { const f = new Array(A); for (let a = 0; a < A; a++) { const w = a <= 90 ? 1 : Math.min(1, Math.max(0, (105 - a) / 15)); f[a] = 1 - r * w; } return f; }
export function lifeExp(q) {
  let l = 1, e = 0;
  for (let a = 0; a < A; a++) { const d = l * q[a]; e += a < 105 ? l - 0.5 * d : l / Math.max(1e-9, -Math.log(1 - q[a])); l -= d; }
  return e;
}
export function project(sc, end = 2100) {
  const D = DATA; let P = { Males: D.base.Males.slice(), Females: D.base.Females.slice() };
  const tp = taper(sc.improve / 100), res = { years: [2024], pyr: [clone(P)], births: [NaN], deaths: [NaN] };
  for (let y = 2024; y < end; y++) {
    const t = Math.min(1, (y - 2024) / 10), tfr = D.tfr0 + (sc.tfr - D.tfr0) * t, k = y - 2024;
    const lvl = y === 2024 ? 204000 : y === 2025 ? 138000 : sc.net;
    const neu = {}, Q = {}; let deaths = 0;
    for (const s of SEXES) {
      const q = D.q[s].map((v, a) => v * Math.pow(tp[a], k)); Q[s] = { q, qb: D.qb[s] * Math.pow(tp[0], k) };
      const v = new Array(A).fill(0);
      for (let a = 0; a < 104; a++) v[a + 1] = P[s][a] * (1 - q[a]);
      v[105] = P[s][104] * (1 - q[104]) + P[s][105] * (1 - q[105]);
      for (let a = 0; a < A; a++) deaths += P[s][a] * q[a];
      neu[s] = v;
    }
    let B = 0; for (let a = 15; a <= 46; a++) B += D.shape[a] * tfr * (P.Females[a] + neu.Females[a]) / 2;
    for (const [s, sh] of [["Males", D.srb / (1 + D.srb)], ["Females", 1 / (1 + D.srb)]]) {
      neu[s][0] = B * sh * (1 - Q[s].qb); deaths += B * sh * Q[s].qb;
      for (let a = 0; a < A; a++) neu[s][a] = Math.max(neu[s][a] + D.netp[s][a] * lvl, 0);
    }
    P = neu; res.years.push(y + 1); res.pyr.push(clone(P)); res.births.push(B); res.deaths.push(deaths);
  }
  res.stats = res.pyr.map((p, i) => stats(p, res.years[i]));
  res.le2050 = SEXES.map(s => lifeExp(DATA.q[s].map((v, a) => v * Math.pow(tp[a], 26))));
  return res;
}
function clone(P) { return { Males: P.Males.slice(), Females: P.Females.slice() }; }
export function stats(P, y) {
  const t = P.Males.map((v, a) => v + P.Females[a]), sum = (lo, hi) => t.slice(lo, hi).reduce((x, z) => x + z, 0);
  const sp = Math.ceil(spa(y)), pop = sum(0, A);
  return { pop, oadr: 1000 * sum(65, A) / sum(16, 65), spaRatio: 1000 * sum(sp, A) / sum(16, sp), a85: sum(85, A), share65: 100 * sum(65, A) / pop };
}
export function mount(host) {
  const st = { ...DATA.defaults, year: 2050 };
  host.innerHTML = "";
  const wrap = document.createElement("div");
  wrap.style.cssText = "font-family: system-ui, sans-serif; font-size: 14px; border: 1px solid #ddd; border-radius: 8px; padding: 12px; max-width: 780px;";
  const controls = document.createElement("div");
  controls.style.cssText = "display: grid; grid-template-columns: 1fr 1fr; gap: 8px 18px; margin-bottom: 8px;";
  const slider = (key, label, min, max, step, fmt) => {
    const box = document.createElement("label"); box.style.cssText = "display: flex; flex-direction: column;";
    const t = document.createElement("span"); const inp = document.createElement("input");
    inp.type = "range"; inp.min = min; inp.max = max; inp.step = step; inp.value = st[key];
    const upd = () => { t.textContent = `${label}: ${fmt(+inp.value)}`; };
    inp.addEventListener("input", () => { st[key] = +inp.value; upd(); if (key !== "year") run(); draw(); }); upd();
    box.append(t, inp); controls.append(box);
  };
  slider("tfr", "Fertility (children per woman, from 2035)", 1.0, 2.2, 0.01, v => v.toFixed(2));
  slider("net", "Net migration a year, from mid-2026", -100000, 1200000, 10000, v => `${(v / 1000).toFixed(0)},000`);
  slider("improve", "Fall in death rates, % a year", 0, 2.5, 0.1, v => `${v.toFixed(1)}%`);
  slider("year", "Show the population in", 2025, 2100, 1, v => `${v}`);
  const reset = document.createElement("button"); reset.textContent = "Reset to ONS principal assumptions"; reset.style.cssText = "justify-self: start; padding: 2px 8px;";
  reset.addEventListener("click", () => { Object.assign(st, DATA.defaults); mount(host); });
  controls.append(reset);
  const out = document.createElement("div"); out.style.cssText = "margin: 6px 0 10px; line-height: 1.6;";
  const NS = "http://www.w3.org/2000/svg";
  const mk = (W, H) => { const s = document.createElementNS(NS, "svg"); s.setAttribute("viewBox", `0 0 ${W} ${H}`); s.style.width = "100%"; return s; };
  const svgP = mk(760, 300), svgL = mk(760, 220);
  wrap.append(controls, out, svgP, svgL); host.append(wrap);
  const el = (svg, tag, attrs, text) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (text !== undefined) e.textContent = text; svg.append(e); return e; };
  let R;
  function run() { R = project(st); }
  function draw() {
    const i = R.years.indexOf(st.year), S = R.stats[i], P = R.pyr[i];
    const at = y => R.stats[R.years.indexOf(y)];
    let pk = 0; R.stats.forEach((s, j) => { if (s.pop > R.stats[pk].pop) pk = j; });
    const m = v => (v / 1e6).toFixed(1) + " million";
    const j50 = R.years.indexOf(2050);
    out.innerHTML = `<b>In ${st.year}:</b> population ${m(S.pop)}; ${S.share65.toFixed(1)}% aged 65 or over; ${m(S.a85)} aged 85 or over; ` +
      `<b>${S.oadr.toFixed(0)}</b> people aged 65+ per 1,000 aged 16–64 (${DATA.hist.oadr[DATA.hist.oadr.length - 1].toFixed(0)} in 2025).<br>` +
      `Population peaks at ${m(R.stats[pk].pop)} in ${R.years[pk]}${R.years[pk] === 2100 ? " (still growing)" : ""}; ${m(at(2100).pop)} in 2100. ` +
      `In 2050: ${(R.births[j50] / 1e3).toFixed(0)},000 births and ${(R.deaths[j50] / 1e3).toFixed(0)},000 deaths; ` +
      `period life expectancy at birth ${R.le2050[0].toFixed(1)} (men) and ${R.le2050[1].toFixed(1)} (women).`;
    // pyramid
    while (svgP.firstChild) svgP.removeChild(svgP.firstChild);
    const W = 760, H = 300, cx = W / 2, top = 18, bot = H - 22, bh = (bot - top) / A, xmax = 600000, sx = (W / 2 - 40) / xmax;
    const ref = R.pyr[R.years.indexOf(2025)];
    for (const [s, sign, c] of [["Males", -1, "#1f5fa8"], ["Females", 1, "#d9622b"]]) {
      for (let a = 0; a < A; a++) {
        const w = P[s][a] * sx, y = bot - (a + 1) * bh;
        el(svgP, "rect", { x: sign < 0 ? cx - w : cx, y, width: w, height: bh + 0.3, fill: c, "fill-opacity": 0.8 });
      }
      let d = ""; for (let a = 0; a < A; a++) { const x = cx + sign * ref[s][a] * sx, y = bot - (a + 1) * bh; d += (a ? "L" : "M") + x + "," + y + "L" + x + "," + (y + bh); }
      el(svgP, "path", { d, fill: "none", stroke: "#222", "stroke-width": 0.7 });
    }
    for (const a of [0, 20, 40, 60, 80, 100]) el(svgP, "text", { x: 4, y: bot - a * bh, "font-size": 10 }, a);
    for (const v of [-500000, -250000, 250000, 500000]) el(svgP, "text", { x: cx + v * sx - 12, y: H - 6, "font-size": 10 }, Math.abs(v / 1000) + "k");
    el(svgP, "line", { x1: cx - 280, x2: cx + 280, y1: bot - 65 * bh, y2: bot - 65 * bh, stroke: "#888", "stroke-dasharray": "3,3" });
    el(svgP, "text", { x: 30, y: 12, "font-size": 11 }, `Population by single year of age, ${st.year}: men left, women right; black outline: 2025; dashed: age 65`);
    // lines: population and dependency ratio
    while (svgL.firstChild) svgL.removeChild(svgL.firstChild);
    const panel = (x0, w, title, hy, hv, oy, ov, my, mv) => {
      const all = hv.concat(ov, mv), lo = Math.min(...all) * 0.95, hi = Math.max(...all) * 1.03, X = y => x0 + 30 + (y - 1971) / (2100 - 1971) * (w - 40), Y = v => 190 - (v - lo) / (hi - lo) * 160;
      const path = (ys, vs, c, wd, dash) => el(svgL, "path", { d: ys.map((y, k) => (k ? "L" : "M") + X(y) + "," + Y(vs[k])).join(""), fill: "none", stroke: c, "stroke-width": wd, "stroke-dasharray": dash || "" });
      path(hy, hv, "#000", 2); path(oy, ov, "#888", 1.5, "4,3"); path(my, mv, "#1f5fa8", 2);
      el(svgL, "line", { x1: X(st.year), x2: X(st.year), y1: 30, y2: 190, stroke: "#bbb" });
      el(svgL, "text", { x: x0 + 30, y: 16, "font-size": 11 }, title);
      for (const v of [lo, (lo + hi) / 2, hi]) el(svgL, "text", { x: x0, y: Y(v) + 4, "font-size": 9 }, title.startsWith("Pop") ? (v / 1e6).toFixed(0) + "m" : v.toFixed(0));
      for (const y of [2000, 2050, 2100]) el(svgL, "text", { x: X(y) - 12, y: 206, "font-size": 9 }, y);
    };
    panel(0, 380, "Population (blue: this scenario; grey: ONS principal)", DATA.hist.years, DATA.hist.pop, DATA.ons.years, DATA.ons.pop, R.years, R.stats.map(s => s.pop));
    panel(385, 375, "65+ per 1,000 aged 16–64", DATA.hist.years, DATA.hist.oadr, DATA.ons.years, DATA.ons.oadr, R.years, R.stats.map(s => s.oadr));
  }
  run(); draw();
}
