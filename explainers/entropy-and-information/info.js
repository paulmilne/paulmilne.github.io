// Edit a joint distribution of two variables and watch the entropies. Click a cell to add weight, shift-click
// (or long-press) to remove it. The bars show H(X|Y), I(X;Y) and H(Y|X) laid out as in an information diagram.
const log2 = (x) => Math.log(x) / Math.LN2;
export function entropies(W) {
  const tot = W.flat().reduce((a, b) => a + b, 0), P = W.map(r => r.map(v => v / tot));
  const px = P.map(r => r.reduce((a, b) => a + b, 0)), py = P[0].map((_, j) => P.reduce((a, r) => a + r[j], 0));
  const H = (q) => -q.reduce((a, v) => a + (v > 0 ? v * log2(v) : 0), 0);
  const Hx = H(px), Hy = H(py), Hxy = H(P.flat());
  return { P, px, py, Hx, Hy, Hxy, I: Hx + Hy - Hxy, HxGy: Hxy - Hy, HyGx: Hxy - Hx };
}
export function mountInfo(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "in-wrap"), left = el("div", "in-left"), right = el("div", "in-right"); wrap.append(left, right); host.append(wrap);
  const presets = {
    "Weather and umbrella": [[40, 5], [10, 15], [2, 28]],
    "Independent": [[20, 20], [10, 10], [20, 20]],
    "Y copies X": [[30, 0, 0], [0, 30, 0], [0, 0, 30]],
    "Noisy copy": [[24, 3, 3], [3, 24, 3], [3, 3, 24]],
    "Y = X mod 2": [[25, 0], [0, 25], [25, 0], [0, 25]],
  };
  const sel = el("select", "in-sel"); Object.keys(presets).forEach(k => { const o = el("option", null, k); o.value = k; sel.append(o); });
  const top = el("div", "in-top"); top.append(el("span", null, "Start from "), sel); left.append(top);
  const grid = el("div", "in-grid"); left.append(grid, el("div", "in-dim", "Click a cell to add weight; shift-click to remove."));
  let W = presets["Weather and umbrella"].map(r => r.slice());
  function render() {
    const E = entropies(W), nx = W.length, ny = W[0].length;
    grid.innerHTML = ""; grid.style.gridTemplateColumns = `3.2rem repeat(${ny}, 3.4rem) 3.2rem`;
    grid.append(el("div")); for (let j = 0; j < ny; j++) grid.append(el("div", "in-h", `y${j + 1}`)); grid.append(el("div", "in-h", "p(x)"));
    for (let i = 0; i < nx; i++) {
      grid.append(el("div", "in-h", `x${i + 1}`));
      for (let j = 0; j < ny; j++) { const c = el("button", "in-cell", E.P[i][j].toFixed(2)); c.style.background = `rgba(31,95,168,${Math.min(0.85, E.P[i][j] * 2.2)})`;
        c.style.color = E.P[i][j] > 0.22 ? "#fff" : "#222";
        c.onclick = (ev) => { W[i][j] = Math.max(0, W[i][j] + (ev.shiftKey ? -3 : 3)); if (W.flat().every(v => v === 0)) W[i][j] = 1; render(); };
        c.oncontextmenu = (ev) => { ev.preventDefault(); W[i][j] = Math.max(0, W[i][j] - 3); if (W.flat().every(v => v === 0)) W[i][j] = 1; render(); };
        grid.append(c); }
      grid.append(el("div", "in-m", E.px[i].toFixed(2)));
    }
    grid.append(el("div", "in-h", "p(y)")); E.py.forEach(v => grid.append(el("div", "in-m", v.toFixed(2)))); grid.append(el("div"));
    const scale = 100 / Math.max(E.Hxy, 0.001), w = (v) => Math.max(0, v) * scale;
    right.innerHTML = `
      <div class="in-bars">
        <div class="in-row"><span class="in-lab">H(X) = ${E.Hx.toFixed(3)}</span><div class="in-track"><div class="in-seg in-x" style="width:${w(E.Hx)}%"></div></div></div>
        <div class="in-row"><span class="in-lab">H(Y) = ${E.Hy.toFixed(3)}</span><div class="in-track"><div class="in-seg" style="width:${w(E.HxGy)}%;background:transparent"></div><div class="in-seg in-y" style="width:${w(E.Hy)}%"></div></div></div>
        <div class="in-row"><span class="in-lab">H(X,Y) = ${E.Hxy.toFixed(3)}</span><div class="in-track"><div class="in-seg in-xgy" style="width:${w(E.HxGy)}%" title="H(X|Y)"></div><div class="in-seg in-i" style="width:${w(E.I)}%" title="I(X;Y)"></div><div class="in-seg in-ygx" style="width:${w(E.HyGx)}%" title="H(Y|X)"></div></div></div>
      </div>
      <div class="in-legend"><span><i class="in-xgy"></i>H(X|Y) = ${E.HxGy.toFixed(3)}</span><span><i class="in-i"></i>I(X;Y) = ${E.I.toFixed(3)}</span><span><i class="in-ygx"></i>H(Y|X) = ${E.HyGx.toFixed(3)}</span></div>
      <div class="in-dim">All in bits. The variety of X is log₂ ${nx} = ${log2(nx).toFixed(2)} bits, the most H(X) can be.</div>`;
  }
  sel.onchange = () => { W = presets[sel.value].map(r => r.slice()); render(); };
  render();
}
