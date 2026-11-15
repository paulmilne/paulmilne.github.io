// Products of two involutions. X and Y each swap letters in pairs; the product XY (Y first, then X) is shown as
// cycles. When neither X nor Y fixes a letter, the cycles of XY come in pairs of equal length, and X maps each
// cycle onto its partner. "Rename the letters" conjugates both by a random permutation: the letters move, the
// cycle lengths do not. Allowing Y to fix letters breaks the pairing.
const LET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const COLS = ["#1f5fa8", "#d9622b", "#2a9d6f", "#7b4fa3", "#b08d3c", "#c2185b", "#00838f", "#5d4037", "#689f38", "#455a64", "#f57c00", "#3949ab", "#8e24aa"];
function shuffle(a, r = Math.random) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
export function involution(n, fixed = 0) {
  const p = [...Array(n).keys()], s = shuffle([...Array(n).keys()]);
  for (let k = fixed; k + 1 < n; k += 2) { p[s[k]] = s[k + 1]; p[s[k + 1]] = s[k]; }
  return p;
}
export function cycles(p) {
  const seen = new Array(p.length).fill(false), out = [];
  for (let i = 0; i < p.length; i++) if (!seen[i]) { const c = []; let j = i; while (!seen[j]) { seen[j] = true; c.push(j); j = p[j]; } out.push(c); }
  return out.sort((a, b) => b.length - a.length);
}
export function mountPerm(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "pm-wrap"), cv = el("canvas", "pm-canvas"), side = el("div", "pm-side"); wrap.append(cv, side); host.append(wrap);
  const nSel = el("select"); [6, 8, 10, 12, 16, 20, 26].forEach(v => { const o = el("option", null, String(v)); o.value = v; if (v === 12) o.selected = true; nSel.append(o); });
  const nl = el("label", "pm-lab", "Letters "); nl.append(nSel);
  const fx = el("input"); fx.type = "checkbox"; const fl = el("label", "pm-lab"); fl.append(fx, document.createTextNode(" let Y fix two letters"));
  const btns = el("div", "pm-btns"), bX = el("button", "pm-btn", "New X"), bY = el("button", "pm-btn", "New Y"), bR = el("button", "pm-btn", "Rename the letters");
  btns.append(bX, bY, bR); side.append(nl, fl, btns);
  const out = el("div", "pm-out"); side.append(out);
  const ctx = cv.getContext("2d"); let n = 12, X, Y, sel = -1;
  function draw() {
    const d = window.devicePixelRatio || 1, W = cv.width, H = cv.height, cx = W / 2, cy = H / 2, R = Math.min(W, H) * 0.4;
    const P = X.map((_, i) => X[Y[i]]), cyc = cycles(P), pt = (i) => { const a = -Math.PI / 2 + 2 * Math.PI * i / n; return [cx + R * Math.cos(a), cy + R * Math.sin(a)]; };
    ctx.clearRect(0, 0, W, H);
    const hi = new Set(); let partner = -1;
    if (sel >= 0 && sel < cyc.length) { cyc[sel].forEach(v => hi.add(v)); const img = new Set(cyc[sel].map(v => X[v]));
      partner = cyc.findIndex(c => c.length === img.size && c.every(v => img.has(v))); if (partner >= 0) cyc[partner].forEach(v => hi.add(v)); }
    for (const [p, col, dash] of [[X, "#1f5fa8", []], [Y, "#d9622b", [6 * d, 4 * d]]]) {
      ctx.strokeStyle = col; ctx.lineWidth = 1.8 * d; ctx.setLineDash(dash);
      for (let i = 0; i < n; i++) if (p[i] > i) { const [a, b] = [pt(i), pt(p[i])]; ctx.globalAlpha = hi.size && !(hi.has(i) && hi.has(p[i])) ? 0.18 : 1; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.stroke(); }
    }
    ctx.setLineDash([]); ctx.globalAlpha = 1;
    const colOf = {}; cyc.forEach((c, k) => c.forEach(v => colOf[v] = COLS[k % COLS.length]));
    ctx.font = `bold ${11 * d}px sans-serif`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    for (let i = 0; i < n; i++) { const [x, y] = pt(i); ctx.globalAlpha = hi.size && !hi.has(i) ? 0.3 : 1; ctx.beginPath(); ctx.arc(x, y, 11 * d, 0, 7); ctx.fillStyle = hi.size && !hi.has(i) ? "#f4f4f4" : "#fff"; ctx.fill();
      ctx.lineWidth = 2.2 * d; ctx.strokeStyle = colOf[i]; ctx.stroke(); ctx.fillStyle = "#222"; ctx.fillText(LET[i], x, y + 0.5 * d);
      if (Y[i] === i) { ctx.fillStyle = "#d9622b"; ctx.font = `${9 * d}px sans-serif`; ctx.fillText("Y fixes", x, y + 20 * d); ctx.font = `bold ${11 * d}px sans-serif`; } }
    ctx.globalAlpha = 1;
    // the cycle list
    const lens = cyc.map(c => c.length), cnt = {}; lens.forEach(l => cnt[l] = (cnt[l] || 0) + 1);
    const paired = Object.values(cnt).every(v => v % 2 === 0);
    out.innerHTML = `<div><b>Cycles of XY</b> (click one):</div><div class="pm-chips">` + cyc.map((c, k) =>
      `<button class="pm-cyc${k === sel ? " on" : ""}" data-k="${k}" style="border-color:${COLS[k % COLS.length]};color:${COLS[k % COLS.length]}">(${c.map(v => LET[v]).join(" ")})</button>`).join("") + `</div>` +
      `<div>Lengths: ${lens.join(", ")}</div><div class="${paired ? "pm-ok" : "pm-bad"}">${paired ? "Every length occurs an even number of times." : "Some length occurs an odd number of times: the pairing has failed."}</div>` +
      (sel >= 0 ? `<div class="pm-dim">${partner >= 0 && partner !== sel ? `X maps this cycle onto (${cyc[partner].map(v => LET[v]).join(" ")}).` : `X maps this cycle onto itself.`}</div>` : `<div class="pm-dim">Blue lines: X. Orange dashed: Y.</div>`);
    out.querySelectorAll(".pm-cyc").forEach(b => b.onclick = () => { sel = +b.dataset.k === sel ? -1 : +b.dataset.k; draw(); });
  }
  function size() { const w = Math.min(Math.max((host.clientWidth || 640) - 300, 280), 420), d = window.devicePixelRatio || 1;
    cv.style.width = w + "px"; cv.style.height = w + "px"; cv.width = w * d; cv.height = w * d; draw(); }
  const newX = () => { X = involution(n); }, newY = () => { Y = involution(n, fx.checked ? 2 : 0); };
  bX.onclick = () => { newX(); sel = -1; draw(); }; bY.onclick = () => { newY(); sel = -1; draw(); };
  bR.onclick = () => { const t = shuffle([...Array(n).keys()]), conj = (p) => { const q = new Array(n); p.forEach((v, i) => q[t[i]] = t[v]); return q; }; X = conj(X); Y = conj(Y); sel = -1; draw(); };
  nSel.onchange = () => { n = +nSel.value; newX(); newY(); sel = -1; draw(); }; fx.onchange = () => { newY(); sel = -1; draw(); };
  newX(); newY(); size(); window.addEventListener("resize", size);
}
