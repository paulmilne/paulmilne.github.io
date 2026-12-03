// A slide rule and a units converter. Slide the C scale to multiply by adding lengths; set N to see the same
// logarithm in bits, nats, hartleys and decibans.
const L = Math.log10;
function scale(svg, y, offset, w, label, up) {
  const ns = "http://www.w3.org/2000/svg", g = document.createElementNS(ns, "g");
  const line = document.createElementNS(ns, "line");
  Object.entries({ x1: offset, x2: offset + w, y1: y, y2: y, stroke: "#333" }).forEach(([k, v]) => line.setAttribute(k, v));
  g.append(line);
  for (let v = 1; v <= 10.0001; v += (v < 2 ? 0.1 : v < 5 ? 0.2 : 0.5)) {
    const x = offset + w * L(v), major = Math.abs(v - Math.round(v)) < 1e-9;
    const t = document.createElementNS(ns, "line");
    const len = major ? 12 : 6;
    Object.entries({ x1: x, x2: x, y1: y, y2: up ? y - len : y + len, stroke: "#333", "stroke-width": major ? 1.3 : .7 })
      .forEach(([k, val]) => t.setAttribute(k, val));
    g.append(t);
    if (major) {
      const tx = document.createElementNS(ns, "text");
      tx.setAttribute("x", x); tx.setAttribute("y", up ? y - 16 : y + 24); tx.setAttribute("font-size", "11");
      tx.setAttribute("text-anchor", "middle"); tx.textContent = Math.round(v); g.append(tx);
    }
  }
  const lab = document.createElementNS(ns, "text");
  lab.setAttribute("x", offset - 8); lab.setAttribute("y", y + 4); lab.setAttribute("text-anchor", "end");
  lab.setAttribute("font-size", "12"); lab.setAttribute("font-weight", "600"); lab.textContent = label; g.append(lab);
  svg.append(g);
}
export function mountLogs(host) {
  host.innerHTML = `
  <div class="lg-wrap">
    <div class="lg-panel">
      <div class="lg-title">Slide rule: multiplication by adding lengths</div>
      <svg class="lg-svg" viewBox="0 0 640 120" preserveAspectRatio="xMidYMid meet"></svg>
      <label>a = <input class="lg-a" type="range" min="1" max="9.99" step="0.01" value="2"> <span class="lg-av"></span></label>
      <label>b = <input class="lg-b" type="range" min="1" max="9.99" step="0.01" value="3.5"> <span class="lg-bv"></span></label>
      <div class="lg-out"></div>
    </div>
    <div class="lg-panel">
      <div class="lg-title">One quantity, four units</div>
      <label>N equally likely outcomes = 10^<input class="lg-n" type="range" min="0" max="12" step="0.01" value="1.5"></label>
      <div class="lg-units"></div>
    </div>
  </div>`;
  const svg = host.querySelector(".lg-svg"), A = host.querySelector(".lg-a"), B = host.querySelector(".lg-b");
  const out = host.querySelector(".lg-out"), Nn = host.querySelector(".lg-n"), units = host.querySelector(".lg-units");
  const W = 520, X0 = 60;
  function draw() {
    const a = +A.value, b = +B.value;
    host.querySelector(".lg-av").textContent = a.toFixed(2); host.querySelector(".lg-bv").textContent = b.toFixed(2);
    svg.innerHTML = "";
    // D scale fixed; C scale shifted so its 1 sits over a. If a*b > 10 use the folded index (C's 10 over a).
    let shift = W * L(a), over = a * b >= 10;
    if (over) shift -= W;
    scale(svg, 70, X0, W, "D", false);
    scale(svg, 50, X0 + shift, W, "C", true);
    const ns = "http://www.w3.org/2000/svg";
    const xb = X0 + shift + W * L(b), cur = document.createElementNS(ns, "line");
    Object.entries({ x1: xb, x2: xb, y1: 18, y2: 105, stroke: "#d9622b", "stroke-width": 2 }).forEach(([k, v]) => cur.setAttribute(k, v));
    svg.append(cur);
    const read = a * b / (over ? 10 : 1);
    out.innerHTML = `log a + log b = ${L(a).toFixed(4)} + ${L(b).toFixed(4)} = ${(L(a) + L(b)).toFixed(4)}<br>
      cursor reads <b>${read.toFixed(3)}</b>${over ? " × 10" : ""} &nbsp;→&nbsp; a × b = <b>${(a * b).toFixed(3)}</b>
      ${over ? "<br><span class='lg-dim'>Product over 10: the rule wraps round, and the decimal point is tracked by hand — which is what a logarithm's integer part (the characteristic) does.</span>" : ""}`;
  }
  function drawUnits() {
    const e = +Nn.value, N = Math.pow(10, e);
    const rows = [
      ["bits (log₂ N)", e / L(2), "yes/no questions"],
      ["nats (ln N)", e * Math.LN10, "natural units, used in physics and ML"],
      ["hartleys / bans (log₁₀ N)", e, "decimal digits"],
      ["decibans (10 log₁₀ N)", 10 * e, "Turing's unit of evidence"],
    ];
    units.innerHTML = `<div class="lg-dim">N ≈ ${N < 1e6 ? N.toFixed(N < 100 ? 2 : 0) : N.toExponential(2)}</div>` +
      rows.map(([u, v, note]) => `<div class="lg-row"><span class="lg-u">${u}</span><span class="lg-v">${v.toFixed(3)}</span><span class="lg-dim">${note}</span></div>`).join("") +
      `<div class="lg-dim">Changing the base only rescales: 1 nat = 1.443 bits, 1 hartley = 3.322 bits.</div>`;
  }
  A.oninput = draw; B.oninput = draw; Nn.oninput = drawUnits; draw(); drawUnits();
}
