// Moonshine decomposer. Pick a coefficient c(n) of j and choose how many copies of each of the first seven irreducible
// representations of the Monster to use. The panel checks two things: that the dimensions add up to c(n) (McKay's
// observation), and that the traces of elements of classes 2A, 2B, 3A and 3B add up to the coefficients of their
// McKay–Thompson series (Thompson's refinement). Dimension alone is ambiguous at n = 4; the traces are not.
import { MOON } from "./moon_data.js";
const B = (s) => BigInt(s), commas = (x) => x.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
export function check(n, m) {                    // m: multiplicities of chi_1..chi_7
  return MOON.classes.map((cl, ci) => { const tr = m.reduce((a, k, i) => a + BigInt(k) * B(MOON.chi[i][ci]), 0n); const target = ci === 0 ? B(MOON.j[n]) : B(MOON.T[cl][n]); return { cl, tr, target, ok: tr === target }; });
}
export function mountMoonshine(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "mo-wrap"), top = el("div", "mo-top"), grid = el("div", "mo-grid"), res = el("div", "mo-res"); wrap.append(top, grid, res); host.append(wrap);
  const sel = el("select", "mo-sel"); [1, 2, 3, 4, 5].forEach((n) => { const o = el("option", null, `c(${n}) = ${commas(MOON.j[n])}`); o.value = n; sel.append(o); });
  const bReset = el("button", "mo-btn", "clear"), bAns = el("button", "mo-btn", "show the answer"), bTrap = el("button", "mo-btn", "the trap at n = 4");
  top.append(sel, bReset, bAns, bTrap);
  let m = [0, 0, 0, 0, 0, 0, 0];
  const cells = MOON.chi.map((row, i) => { const c = el("div", "mo-cell"); const minus = el("button", "mo-pm", "−"), plus = el("button", "mo-pm", "+"), v = el("span", "mo-m");
    c.append(el("div", "mo-chi", `χ<sub>${i + 1}</sub>`), el("div", "mo-dim", commas(row[0])), minus, v, plus); grid.append(c);
    minus.onclick = () => { m[i] = Math.max(0, m[i] - 1); draw(); }; plus.onclick = () => { m[i] += 1; draw(); }; return v; });
  function draw() {
    const n = +sel.value; cells.forEach((v, i) => (v.textContent = m[i]));
    const r = check(n, m), dim = r[0], allOk = r.every((x) => x.ok);
    const rows = r.map((x, i) => `<tr class="${x.ok ? "ok" : "no"}"><td>${i === 0 ? "dimension (trace of the identity, class 1A)" : `trace of an element of class ${x.cl}`}</td><td>${commas(x.tr)}</td><td>${commas(x.target)}</td><td>${x.ok ? "✓" : "✗"}</td></tr>`).join("");
    res.innerHTML = `<table><tr><th></th><th>your sum</th><th>target</th><th></th></tr>${rows}</table>` +
      `<p>${allOk ? `<b>All five match.</b> The degree-${n} piece of the moonshine module is ${m.map((k, i) => (k ? (k > 1 ? k : "") + "χ" + (i + 1) : "")).filter(Boolean).join(" + ")}.` :
        dim.ok ? "The dimensions add up (McKay's observation), but some traces do not: this is not how the Monster really acts here." : `Dimension ${dim.tr > dim.target ? "too large" : "short"} by ${commas(dim.tr > dim.target ? dim.tr - dim.target : dim.target - dim.tr)}.`}</p>`;
  }
  sel.onchange = () => { m = [0, 0, 0, 0, 0, 0, 0]; draw(); };
  bReset.onclick = () => { m = [0, 0, 0, 0, 0, 0, 0]; draw(); };
  bAns.onclick = () => { m = MOON.decomp[sel.value].slice(); draw(); };
  bTrap.onclick = () => { sel.value = 4; m = [3, 3, 1, 2, 1, 0, 0]; draw(); };
  draw();
}
