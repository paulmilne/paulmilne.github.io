// Field economics calculator for "UK Energy, Part 4". Mirrors src/energy/field_model.py.
// A stylised new North Sea oil field calibrated to Rosebank phase 1, taxed under four regimes.
const Y0 = 2023, Y1 = 2065;
const YEARS = Array.from({length: Y1 - Y0 + 1}, (_, i) => Y0 + i);
export const BASE = {reserves: 245, capex: 3800, capexProfile: {2023: .15, 2024: .25, 2025: .30, 2026: .25, 2027: .05},
  firstYear: 2027, plateau: 69, plateauYears: 3, opex: 23.6, decomShare: 0.10, price: 75, rate: 0.10, ogrlThreshold: 90, group: true};
export const REGIMES = {current: "Current law: EPL to March 2030, then OGRL", none: "No windfall tax (40% only)", epl: "EPL made permanent (78%)", ogrl: "OGRL instead of EPL from 2023"};

export function production(p) {
  const q0 = p.plateau * 365 / 1000, early = 0.5 * q0 + p.plateauYears * q0, rest = p.reserves - early;
  const nDec = Y1 - (p.firstYear + p.plateauYears);
  let lo = 1e-4, hi = 2.0, r = 0;
  for (let it = 0; it < 200; it++) {
    r = 0.5 * (lo + hi); let s = 0;
    for (let k = 1; k <= nDec; k++) s += q0 * Math.exp(-r * k);
    if (s > rest) lo = r; else hi = r;
  }
  const q = YEARS.map(y => y === p.firstYear ? 0.5 * q0 : (y > p.firstYear && y <= p.firstYear + p.plateauYears) ? q0 : (y > p.firstYear + p.plateauYears ? q0 * Math.exp(-r * (y - p.firstYear - p.plateauYears)) : 0));
  return {q, r};
}

export function model(p, regime) {
  const {q, r} = production(p);
  let last = Y0; q.forEach((v, i) => { if (v > 1.0) last = YEARS[i]; });
  const qq = q.map((v, i) => YEARS[i] > last ? 0 : v);
  const n = YEARS.length, pre = [], tax = [], post = [];
  const eplW = YEARS.map(y => y <= 2029 ? 1 : (y === 2030 ? 0.25 : 0));
  const eplOn = regime === "epl" ? YEARS.map(() => 1) : (regime === "current" ? eplW : YEARS.map(() => 0));
  for (let i = 0; i < n; i++) {
    const y = YEARS[i], capex = p.capex * (p.capexProfile[y] || 0), decom = y === last + 1 ? p.decomShare * p.capex : 0;
    pre.push(qq[i] * p.price - qq[i] * p.opex - capex - decom);
  }
  let base = new Array(n).fill(0), epl = new Array(n).fill(0);
  if (p.group) { for (let i = 0; i < n; i++) { base[i] = 0.40 * pre[i]; epl[i] = 0.38 * pre[i] * eplOn[i]; } }
  else {
    let pool = 0, epool = 0;
    for (let i = 0; i < n; i++) {
      const x = pre[i] - pool; if (x > 0) { base[i] = 0.40 * x; pool = 0; } else pool = -x;
      if (eplOn[i] > 0) { const e = pre[i] - epool; if (e > 0) { epl[i] = 0.38 * e * eplOn[i]; epool = 0; } else epool = -e; }
    }
  }
  let npvPre = 0, npvPost = 0, pvTax = 0;
  for (let i = 0; i < n; i++) {
    const ogrl = 0.35 * Math.max(p.price - p.ogrlThreshold, 0) * qq[i];
    const wind = regime === "none" ? 0 : regime === "epl" ? epl[i] : regime === "ogrl" ? ogrl : epl[i] + ogrl * (1 - eplW[i]);
    tax.push(base[i] + wind); post.push(pre[i] - tax[i]);
    const df = Math.pow(1 + p.rate, -(YEARS[i] - Y0));
    npvPre += pre[i] * df; npvPost += post[i] * df; pvTax += tax[i] * df;
  }
  return {years: YEARS, q: qq, r, pre, tax, post, npvPre, npvPost, pvTax, last};
}

export function mount(host) {
  const st = {...BASE, regime: "current"};
  host.innerHTML = "";
  const wrap = document.createElement("div");
  wrap.style.cssText = "font-family: system-ui, sans-serif; font-size: 14px; border: 1px solid #ddd; border-radius: 8px; padding: 12px; max-width: 760px;";
  const controls = document.createElement("div");
  controls.style.cssText = "display: grid; grid-template-columns: 1fr 1fr; gap: 8px 18px; margin-bottom: 8px;";
  const slider = (key, label, min, max, step, fmt) => {
    const box = document.createElement("label"); box.style.cssText = "display: flex; flex-direction: column;";
    const t = document.createElement("span"); const inp = document.createElement("input");
    inp.type = "range"; inp.min = min; inp.max = max; inp.step = step; inp.value = st[key];
    const upd = () => { t.textContent = `${label}: ${fmt(+inp.value)}`; };
    inp.addEventListener("input", () => { st[key] = +inp.value; upd(); draw(); }); upd();
    box.append(t, inp); controls.append(box);
  };
  slider("price", "Brent price", 40, 150, 1, v => `$${v} a barrel`);
  slider("opex", "Operating cost", 10, 40, 0.1, v => `$${v.toFixed(1)} a barrel`);
  slider("capex", "Development cost", 2000, 6000, 100, v => `$${(v / 1000).toFixed(1)} billion`);
  slider("rate", "Discount rate", 0.05, 0.15, 0.005, v => `${(100 * v).toFixed(1)}%`);
  const sel = document.createElement("select");
  for (const [k, v] of Object.entries(REGIMES)) { const o = document.createElement("option"); o.value = k; o.textContent = v; sel.append(o); }
  sel.addEventListener("change", () => { st.regime = sel.value; draw(); });
  const grp = document.createElement("label"); const cb = document.createElement("input"); cb.type = "checkbox"; cb.checked = true;
  cb.addEventListener("change", () => { st.group = cb.checked; draw(); });
  grp.append(cb, document.createTextNode(" owner has other UK profits to offset losses against"));
  const selBox = document.createElement("label"); selBox.style.cssText = "display: flex; flex-direction: column;"; selBox.append(document.createTextNode("Tax regime"), sel);
  controls.append(selBox, grp);
  const out = document.createElement("div"); out.style.cssText = "margin: 6px 0 10px; line-height: 1.6;";
  const NS = "http://www.w3.org/2000/svg", W = 720, H = 240, pad = 36;
  const svg = document.createElementNS(NS, "svg"); svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.style.width = "100%";
  wrap.append(controls, out, svg); host.append(wrap);
  function draw() {
    const m = model(st, st.regime), pre = model(st, "none");
    const take = m.npvPre > 0 ? 100 * m.pvTax / m.npvPre : NaN;
    const bn = v => (v < 0 ? "−$" : "$") + Math.abs(v / 1000).toFixed(2) + " billion";
    out.innerHTML = `<b>Value to owners</b> (net present value at ${(100 * st.rate).toFixed(1)}%, in 2023): <b>${bn(m.npvPost)}</b> after tax, ` +
      `${bn(m.npvPre)} before tax.<br><b>Government share</b> of pre-tax value: ${isNaN(take) ? "n/a (the field loses money before tax)" : take.toFixed(0) + "%"}. ` +
      `Output ${m.q.reduce((a, b) => a + b, 0).toFixed(0)} million barrels to ${m.last}; decline after the plateau: ${(100 * (1 - Math.exp(-m.r))).toFixed(1)}% a year.`;
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    const nShow = m.years.indexOf(m.last) + 3;
    const vals = m.pre.slice(0, nShow).concat(m.post.slice(0, nShow)), lo = Math.min(0, ...vals), hi = Math.max(...vals);
    const x = i => pad + i * (W - 2 * pad) / nShow, y = v => H - pad - (v - lo) / (hi - lo || 1) * (H - 2 * pad);
    const bw = (W - 2 * pad) / nShow;
    const line = (x1, y1, x2, y2, c) => { const l = document.createElementNS(NS, "line"); l.setAttribute("x1", x1); l.setAttribute("y1", y1); l.setAttribute("x2", x2); l.setAttribute("y2", y2); l.setAttribute("stroke", c); svg.append(l); };
    m.years.slice(0, nShow).forEach((yr, i) => {
      for (const [v, c, w, off] of [[m.pre[i], "#bbbbbb", bw * 0.9, 0], [m.post[i], "#1f5fa8", bw * 0.5, bw * 0.2]]) {
        const r = document.createElementNS(NS, "rect"); r.setAttribute("x", x(i) + off); r.setAttribute("width", w);
        r.setAttribute("y", Math.min(y(v), y(0))); r.setAttribute("height", Math.abs(y(v) - y(0))); r.setAttribute("fill", c); svg.append(r);
      }
      if (yr % 5 === 0) { const t = document.createElementNS(NS, "text"); t.setAttribute("x", x(i)); t.setAttribute("y", H - 12); t.setAttribute("font-size", "11"); t.textContent = yr; svg.append(t); }
    });
    line(pad, y(0), W - pad, y(0), "#333");
    const lab = document.createElementNS(NS, "text"); lab.setAttribute("x", pad); lab.setAttribute("y", 14); lab.setAttribute("font-size", "11");
    lab.textContent = "Annual cash flow, $ million: grey before tax, blue after tax"; svg.append(lab);
    for (const v of [lo, hi]) { const t = document.createElementNS(NS, "text"); t.setAttribute("x", 2); t.setAttribute("y", y(v) + 4); t.setAttribute("font-size", "10"); t.textContent = Math.round(v); svg.append(t); }
  }
  draw();
}
