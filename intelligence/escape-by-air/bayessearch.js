// Bayesian search on a grid. A wreck is hidden according to a prior built from three scenarios (anywhere in the circle,
// near the last known position, where reverse drift points). Each look at a cell finds the wreck with probability q if it
// is there. After a failed look the cell's probability is multiplied by (1 - q_assumed) and the map renormalised.
const N = 30;
function makePrior() {
  const c = 15, R = 13.5, p = new Float64Array(N * N); let s1 = 0, s2 = 0, s3 = 0; const d1 = [], d2 = [], d3 = [];
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const r2 = (x + .5 - c) ** 2 + (y + .5 - c) ** 2, inside = r2 <= R * R ? 1 : 0;
    const a = inside, b = inside * Math.exp(-r2 / (2 * 3 * 3)), e = inside * Math.exp(-((x + .5 - 22) ** 2 + (y + .5 - 10) ** 2) / (2 * 2.3 * 2.3));
    d1.push(a); d2.push(b); d3.push(e); s1 += a; s2 += b; s3 += e;
  }
  for (let i = 0; i < N * N; i++) p[i] = 0.35 * d1[i] / s1 + 0.35 * d2[i] / s2 + 0.30 * d3[i] / s3;
  return p;
}
export const PRIOR = makePrior();
export function sample(p, u) { let a = 0; for (let i = 0; i < p.length; i++) { a += p[i]; if (u < a) return i; } return p.length - 1; }
export function update(post, i, qa) { post[i] *= (1 - qa); let s = 0; for (const v of post) s += v; for (let j = 0; j < post.length; j++) post[j] /= s; }
export function argmax(p) { let b = 0; for (let i = 1; i < p.length; i++) if (p[i] > p[b]) b = i; return b; }
export function mountSearch(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const box = el("div", "bs-box"), cv = el("canvas", "bs-canvas"), side = el("div", "bs-side"); box.append(cv, side); host.append(box);
  const slider = (label, min, max, step, val) => { const l = el("label", "bs-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); side.append(l); return { i, s, label }; };
  const qt = slider("true detection probability per look", 0.1, 1, 0.05, 0.7), qa = slider("detection probability the searchers assume", 0.1, 0.99, 0.01, 0.7);
  const btns = el("div", "bs-btns"), bBest = el("button", "bs-btn", "Look at the most probable cell"), b10 = el("button", "bs-btn", "10 best looks"),
        bNew = el("button", "bs-btn", "New wreck"), bShow = el("button", "bs-btn", "Reveal");
  btns.append(bBest, b10, bNew, bShow); side.append(btns);
  const info = el("div", "bs-info"); side.append(info);
  let post, target, looks, found, reveal, searched, unfound;
  const reset = () => { post = Float64Array.from(PRIOR); target = sample(PRIOR, Math.random()); looks = 0; found = false; reveal = false; searched = new Uint16Array(N * N); unfound = 1; draw(); };
  const look = (i) => {
    if (found) return; looks++; searched[i]++;
    if (i === target && Math.random() < +qt.i.value) { found = true; draw(); return; }
    unfound -= post[i] * +qa.i.value * unfound; update(post, i, +qa.i.value);
  };
  function draw() {
    qt.s.textContent = `True detection probability per look: ${(+qt.i.value).toFixed(2)}`; qa.s.textContent = `Detection probability the searchers assume: ${(+qa.i.value).toFixed(2)}`;
    const d = window.devicePixelRatio || 1, W = Math.min(host.clientWidth ? host.clientWidth - 270 : 420, 420), cs = W / N;
    cv.style.width = W + "px"; cv.style.height = W + "px"; cv.width = W * d; cv.height = W * d;
    const ctx = cv.getContext("2d"); ctx.scale(d, d); let mx = 0; for (const v of post) mx = Math.max(mx, v);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = y * N + x, v = post[i] / mx, r = Math.round(255 - 38 * v), g = Math.round(245 - 160 * v), b = Math.round(235 - 200 * v);
      ctx.fillStyle = PRIOR[i] > 0 ? `rgb(${r},${g},${b})` : "#f4f4f4"; ctx.fillRect(x * cs, (N - 1 - y) * cs, cs, cs);
      if (searched[i]) { ctx.fillStyle = "rgba(31,95,168,.35)"; ctx.fillRect(x * cs + cs * .35, (N - 1 - y) * cs + cs * .35, cs * .3, cs * .3); }
    }
    if (found || reveal) { const x = target % N, y = Math.floor(target / N); ctx.strokeStyle = found ? "#2a9d6f" : "#1f5fa8"; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(x * cs + 3, (N - 1 - y) * cs + 3); ctx.lineTo(x * cs + cs - 3, (N - y) * cs - 3); ctx.moveTo(x * cs + cs - 3, (N - 1 - y) * cs + 3); ctx.lineTo(x * cs + 3, (N - y) * cs - 3); ctx.stroke(); }
    info.innerHTML = `Looks so far: <b>${looks}</b>.` + (found ? ` <b style="color:#2a9d6f">Found.</b>` :
      ` If the assumed detection probability is right, a search like this one would have found the wreck by now with probability <b>${(100 * (1 - unfound)).toFixed(0)}%</b>.`) +
      `<br>Click a cell to look there, or let Bayes choose. Blue dots mark cells already searched.`;
  }
  cv.onclick = (e) => { const r = cv.getBoundingClientRect(), cs = r.width / N, x = Math.floor((e.clientX - r.left) / cs), y = N - 1 - Math.floor((e.clientY - r.top) / cs);
    if (x >= 0 && x < N && y >= 0 && y < N && PRIOR[y * N + x] > 0) { look(y * N + x); draw(); } };
  bBest.onclick = () => { look(argmax(post)); draw(); };
  b10.onclick = () => { for (let k = 0; k < 10 && !found; k++) look(argmax(post)); draw(); };
  bNew.onclick = reset; bShow.onclick = () => { reveal = true; draw(); };
  qt.i.oninput = draw; qa.i.oninput = draw;
  reset();
}
