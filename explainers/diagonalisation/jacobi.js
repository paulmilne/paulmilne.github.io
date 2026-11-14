// Jacobi's eigenvalue method, one rotation at a time. Each step finds the largest off-diagonal
// entry of a symmetric matrix and applies the plane rotation that makes it zero: A <- R^T A R.
// Zeros made earlier can reappear, but smaller, and the matrix converges to diagonal form.
// The diagonal is then the eigenvalues, and the product of the rotations holds the eigenvectors.
const START = [[4, 1, 2, 0.5], [1, 3, 0, 1], [2, 0, 1, 1.5], [0.5, 1, 1.5, 2.5]];
export function mountJacobi(host) {
  host.innerHTML = "";
  const el = (t, cls, txt) => { const e = document.createElement(t); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const box = el("div", "jc-box"), grid = el("div", "jc-grid"), side = el("div", "jc-side");
  const btns = el("div", "dg-btns"), bStep = el("button", "dg-btn", "Next rotation"), bRun = el("button", "dg-btn", "Run to the end"), bNew = el("button", "dg-btn", "Random matrix"), bReset = el("button", "dg-btn", "Reset");
  btns.append(bStep, bRun, bNew, bReset); const out = el("div", "dg-out");
  side.append(btns, out); box.append(grid, side); host.append(box);
  let base = START.map((r) => [...r]), A, V, n, k, last;
  const off = (M) => Math.sqrt(M.reduce((s, r, i) => s + r.reduce((t, v, j) => t + (i === j ? 0 : v * v), 0), 0));
  function reset() { A = base.map((r) => [...r]); n = A.length; V = A.map((_, i) => A.map((_, j) => +(i === j))); k = 0; last = null; render(); }
  function step() {
    let p = 0, q = 1, big = -1; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) if (Math.abs(A[i][j]) > big) { big = Math.abs(A[i][j]); p = i; q = j; }
    if (off(A) < 1e-12) return false;
    const th = 0.5 * Math.atan2(2 * A[p][q], A[q][q] - A[p][p]), c = Math.cos(th), s = Math.sin(th);
    const R = A.map((_, i) => A.map((_, j) => +(i === j))); R[p][p] = c; R[q][q] = c; R[p][q] = s; R[q][p] = -s;
    const mul = (X, Y) => X.map((r, i) => Y[0].map((_, j) => r.reduce((t, v, m) => t + v * Y[m][j], 0)));
    const RT = R[0].map((_, j) => R.map((r) => r[j]));
    A = mul(mul(RT, A), R); V = mul(V, R); A[p][q] = A[q][p] = 0; k++; last = [p, q, th]; return true;
  }
  function render() {
    grid.innerHTML = ""; grid.style.gridTemplateColumns = `repeat(${n}, 1fr)`;
    const mx = Math.max(1e-12, ...A.flatMap((r, i) => r.filter((_, j) => j !== i).map(Math.abs)));
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const v = A[i][j], cell = el("div", "jc-cell", (Math.abs(v) < 5e-10 ? 0 : v).toFixed(i === j ? 4 : 3));
      if (i === j) cell.classList.add("jc-diag");
      else { const t = Math.abs(v) / 4; cell.style.background = `rgba(217,98,43,${Math.min(0.85, Math.sqrt(t))})`; }
      if (last && ((i === last[0] && j === last[1]) || (i === last[1] && j === last[0]))) cell.classList.add("jc-zeroed");
      grid.append(cell);
    }
    const o = off(A), diag = A.map((r, i) => r[i]).sort((x, y) => y - x);
    out.innerHTML = `<div><b>Rotations so far:</b> ${k}${last ? ` (last one zeroed entry (${last[0] + 1}, ${last[1] + 1}), turning by ${(last[2] * 180 / Math.PI).toFixed(2)}°)` : ""}</div>` +
      `<div><b>Size of the off-diagonal part:</b> ${o.toExponential(2)}</div>` +
      `<div><b>Diagonal, sorted:</b> ${diag.map((v) => v.toFixed(6)).join(",  ")}</div>` +
      (o < 1e-12 ? `<div class="dg-ok">Diagonal to 12 digits. These are the eigenvalues, and the columns of the accumulated rotation matrix are the eigenvectors.</div>` : `<div class="dg-dim">Orange shading shows the size of each off-diagonal entry. The outlined pair was just set to zero; watch earlier zeros return, smaller each time.</div>`);
  }
  bStep.onclick = () => { step(); render(); };
  bRun.onclick = () => { let g = 0; const tick = () => { if (step() && g++ < 200) { render(); setTimeout(tick, 120); } else render(); }; tick(); };
  bNew.onclick = () => { const m = 4, M = []; for (let i = 0; i < m; i++) { M.push([]); for (let j = 0; j < m; j++) M[i][j] = j < i ? M[j][i] : Math.round((Math.random() * 8 - 4) * 10) / 10; } base = M; reset(); };
  bReset.onclick = () => { base = START.map((r) => [...r]); reset(); };
  reset(); return host;
}
