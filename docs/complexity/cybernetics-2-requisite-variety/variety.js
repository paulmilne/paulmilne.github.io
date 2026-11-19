// The regulation game. A disturbance S takes one of N values, equally likely. The regulator sees it through a sensor
// that reports the truth with probability 1 - eps and a random value otherwise, and answers with one of K responses.
// The outcome is Z = (S - R) mod N: the regulator "cancels" the disturbance when its response matches it.
// The law of requisite variety bounds what any regulator can do: H(Z) >= H(S) - min(log2 K, I(S;X)).
// Same model as src/cybernetics/regulator.py.
const log2 = (x) => Math.log(x) / Math.LN2, H = (q) => -q.reduce((a, v) => a + (v > 1e-15 ? v * log2(v) : 0), 0);
export function game(N, K, eps) {
  const blk = Array.from({ length: N }, (_, x) => Math.floor(x * K / N)), rep = [];
  for (let b = 0; b < K; b++) rep.push(blk.indexOf(b));
  const pZ = new Array(N).fill(0), pSX = [];
  for (let s = 0; s < N; s++) { const row = [];
    for (let x = 0; x < N; x++) { const p = (1 / N) * ((1 - eps) * (x === s ? 1 : 0) + eps / N); row.push(p);
      const r = blk[x]; pZ[(((s - rep[r]) % N) + N) % N] += p; }
    pSX.push(row); }
  const pX = pSX[0].map((_, x) => pSX.reduce((a, r) => a + r[x], 0)), I = log2(N) + H(pX) - H(pSX.flat());
  return { pZ, HZ: H(pZ), bound: Math.max(0, log2(N) - Math.min(log2(K), I)), HS: log2(N), I, VR: log2(K) };
}
export function mountVariety(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "rv-wrap"), ctl = el("div", "rv-ctl"), cv = el("canvas", "rv-canvas"), out = el("div", "rv-out");
  const right = el("div", "rv-right"); right.append(ctl, out); wrap.append(cv, right); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "rv-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [sN, lN] = mk(2, 16, 1, 8), [sK, lK] = mk(1, 16, 1, 4), [sE, lE] = mk(0, 1, 0.01, 0);
  function draw() {
    const N = +sN.value; sK.max = N; if (+sK.value > N) sK.value = N; const K = +sK.value, eps = +sE.value;
    lN.textContent = `Disturbances: ${N}  (variety ${log2(N).toFixed(2)} bits)`; lK.textContent = `Regulator's responses: ${K}  (variety ${log2(K).toFixed(2)} bits)`;
    lE.textContent = `Sensor noise: ${eps.toFixed(2)}`;
    const g = game(N, K, eps), d = window.devicePixelRatio || 1, W = Math.min(Math.max((host.clientWidth || 640) - 300, 280), 420), Hh = 270;
    cv.style.width = W + "px"; cv.style.height = Hh + "px"; cv.width = W * d; cv.height = Hh * d;
    const ctx = cv.getContext("2d"), bw = (cv.width - 40 * d) / N, top = 40 * d, bot = cv.height - 34 * d, Y = (p) => bot - (bot - top) * p;
    ctx.fillStyle = "#555"; ctx.font = `${10 * d}px sans-serif`; ctx.fillText("probability of each outcome Z", 30 * d, 12 * d);
    // legend
    const leg = [["#2a9d6f", "Z = 0: disturbance cancelled"], ["#1f5fa8", "Z ≠ 0: disturbance gets through"]];
    let lx = 30 * d; leg.forEach(([c, t]) => { ctx.fillStyle = c; ctx.fillRect(lx, 20 * d, 10 * d, 10 * d); ctx.fillStyle = "#333"; ctx.fillText(t, lx + 14 * d, 29 * d); lx += ctx.measureText(t).width + 30 * d; });
    ctx.strokeStyle = "#eee"; [0, 0.25, 0.5, 0.75, 1].forEach(p => { ctx.beginPath(); ctx.moveTo(30 * d, Y(p)); ctx.lineTo(cv.width, Y(p)); ctx.stroke(); ctx.fillText(p.toFixed(2), 2 * d, Y(p) + 3 * d); });
    g.pZ.forEach((p, z) => { ctx.fillStyle = z === 0 ? "#2a9d6f" : "#1f5fa8"; ctx.fillRect(34 * d + z * bw, Y(p), bw * 0.8, bot - Y(p)); });
    ctx.fillStyle = "#666"; ctx.textAlign = "center"; ctx.font = `${9 * d}px sans-serif`;
    for (let z = 0; z < N; z++) if (N <= 10 || z % 2 === 0) ctx.fillText(String(z), 34 * d + z * bw + bw * 0.4, bot + 12 * d);
    ctx.font = `${10 * d}px sans-serif`; ctx.fillStyle = "#555"; ctx.fillText("outcome Z = (S − R) mod N", (cv.width + 30 * d) / 2, cv.height - 6 * d); ctx.textAlign = "left";
    out.innerHTML = `<div class="rv-big">H(Z) = <b>${g.HZ.toFixed(3)}</b> bits</div>
      <div>Ashby's bound: H(Z) ≥ H(S) − min(log₂ K, I(S;X)) = ${g.HS.toFixed(2)} − min(${g.VR.toFixed(2)}, ${g.I.toFixed(2)}) = <b>${g.bound.toFixed(3)}</b></div>
      <div class="rv-dim">${g.HZ - g.bound < 0.005 ? "The regulator reaches the bound." : "The regulator does not reach the bound here: with a noisy sensor and few responses, this simple strategy (respond to the block containing what it sees) is not optimal, but no strategy can beat the bound."}</div>
      <div class="rv-dim">${K === N && eps === 0 ? "Full variety and perfect information: every disturbance is cancelled." : K < N && eps === 0 ? `Only ${K} responses for ${N} disturbances: at least ${Math.ceil(N / K)} outcomes (${N}/${K}) must remain.` : ""}</div>`;
  }
  [sN, sK, sE].forEach(s => s.oninput = draw); draw();
}
