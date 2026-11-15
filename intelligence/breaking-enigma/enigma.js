// An Enigma I (Wehrmacht) with rotors I, II, III, reflector B, rings at A, and a plugboard. Shows the path of the
// current through the machine for each key pressed. Same machine as src/intelligence/enigma.py.
const A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const ROT = { I: "EKMFLGDQVZNTOWYHXUSPAIBRCJ", II: "AJDKSIRUXBLHWTMCQGZNPYFVOE", III: "BDFHJLCPRTXVZNYEIWGAKMUSQO" };
const NOTCH = { I: "Q", II: "E", III: "V" }, REFB = "YRUHQSLDPXNGOKMIEBFZCWVJAT";
const idx = (s) => [...s].map(c => c.charCodeAt(0) - 65);
const W = {}, WI = {}; for (const k in ROT) { W[k] = idx(ROT[k]); WI[k] = []; W[k].forEach((v, i) => WI[k][v] = i); }
const RB = idx(REFB), mod = (x) => ((x % 26) + 26) % 26;
export function step(order, pos) {
  let [l, m, r] = pos; const tm = A[m] === NOTCH[order[1]], tr = A[r] === NOTCH[order[2]];
  if (tm) { l = mod(l + 1); m = mod(m + 1); } else if (tr) m = mod(m + 1);
  return [l, m, mod(r + 1)];
}
export function path(order, pos, plug, c) {   // contacts after each stage
  const e = [c, plug[c]]; let x = plug[c];
  for (const j of [2, 1, 0]) { x = mod(W[order[j]][mod(x + pos[j])] - pos[j]); e.push(x); }
  x = RB[x]; e.push(x);
  for (const j of [0, 1, 2]) { x = mod(WI[order[j]][mod(x + pos[j])] - pos[j]); e.push(x); }
  e.push(plug[x]); return e;   // [key, plug, R, M, L, refl, L, M, R, lamp]
}
export function parsePlug(s) {
  const p = [...Array(26).keys()], used = new Set(); const pairs = (s.toUpperCase().match(/[A-Z]{2}/g) || []);
  for (const pr of pairs) { const a = pr.charCodeAt(0) - 65, b = pr.charCodeAt(1) - 65; if (a === b || used.has(a) || used.has(b)) continue; p[a] = b; p[b] = a; used.add(a); used.add(b); }
  return p;
}
export function encipher(text, order, pos, plugStr = "") {
  const plug = parsePlug(plugStr); let p = pos.slice(), out = "";
  for (const ch of text) { p = step(order, p); out += A[path(order, p, plug, ch.charCodeAt(0) - 65)[9]]; }
  return out;
}
export function mountEnigma(host) {
  host.innerHTML = "";
  const el = (t, cls, txt) => { const e = document.createElement(t); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const wrap = el("div", "en-wrap"); host.append(wrap);
  // controls
  const ctl = el("div", "en-ctl"); wrap.append(ctl);
  const ordSel = el("select", "en-sel"); ["I II III", "I III II", "II I III", "II III I", "III I II", "III II I"].forEach(o => { const op = el("option", null, o); ordSel.append(op); });
  const ordLab = el("label", "en-lab", "Rotors (left to right) "); ordLab.append(ordSel); ctl.append(ordLab);
  const winBox = el("div", "en-wins"); ctl.append(winBox); const wins = [];
  for (let j = 0; j < 3; j++) { const w = el("div", "en-win"), up = el("button", "en-mini", "▲"), lt = el("div", "en-letter", "A"), dn = el("button", "en-mini", "▼");
    up.onclick = () => { pos[j] = mod(pos[j] + 1); refresh(); }; dn.onclick = () => { pos[j] = mod(pos[j] - 1); refresh(); };
    w.append(up, lt, dn); winBox.append(w); wins.push(lt); }
  const plugIn = el("input", "en-plug"); plugIn.value = "AQ BJ CS EL GW HP KY MU NZ OT"; plugIn.spellcheck = false;
  const plugLab = el("label", "en-lab", "Plugboard pairs "); plugLab.append(plugIn); ctl.append(plugLab);
  const reset = el("button", "en-btn", "Reset text"); ctl.append(reset);
  const cv = el("canvas", "en-canvas"); wrap.append(cv);
  const lamps = el("div", "en-board"), keys = el("div", "en-board"); wrap.append(lamps, keys);
  const rows = ["QWERTZUIO", "ASDFGHJK", "PYXCVBNML"], lampEl = {};
  for (const [board, isKey] of [[lamps, false], [keys, true]]) for (const r of rows) { const row = el("div", "en-row");
    for (const ch of r) { const b = el(isKey ? "button" : "div", isKey ? "en-key" : "en-lamp", ch); row.append(b);
      if (isKey) b.onclick = () => press(ch.charCodeAt(0) - 65); else lampEl[ch] = b; }
    board.append(row); }
  const txt = el("div", "en-text"); wrap.append(txt);
  const ctx = cv.getContext("2d"); let pos = [0, 0, 0], plain = "", cipher = "", last = null;
  const order = () => ordSel.value.split(" ");
  function refresh() { wins.forEach((w, j) => w.textContent = A[pos[j]]); draw(); }
  function press(c) {
    pos = step(order(), pos); last = path(order(), pos, parsePlug(plugIn.value), c);
    plain += A[c]; cipher += A[last[9]]; Object.values(lampEl).forEach(l => l.classList.remove("on")); lampEl[A[last[9]]].classList.add("on");
    txt.innerHTML = `<div><span class="en-dim">typed&nbsp;&nbsp;</span>${grp(plain)}</div><div><span class="en-dim">lamps&nbsp;&nbsp;</span><b>${grp(cipher)}</b></div>`;
    refresh();
  }
  const grp = (s) => s.replace(/(.{5})/g, "$1 ").slice(-72);
  function size() { const w = Math.min(host.clientWidth || 640, 720), d = window.devicePixelRatio || 1, h = Math.round(w * 0.5);
    cv.style.width = w + "px"; cv.style.height = h + "px"; cv.width = w * d; cv.height = h * d; draw(); }
  function draw() {
    const Wd = cv.width, H = cv.height, d = window.devicePixelRatio || 1; ctx.clearRect(0, 0, Wd, H);
    const top = 22 * d, bot = H - 8 * d, Y = (i) => top + (bot - top) * (i + 0.5) / 26;
    const names = ["keys / lamps", "plugboard", `rotor ${order()[2]}`, `rotor ${order()[1]}`, `rotor ${order()[0]}`, "reflector B"];
    const bx = [0.07, 0.2, 0.38, 0.56, 0.74, 0.9, 0.96].map(f => f * Wd);
    ctx.font = `${9 * d}px sans-serif`; ctx.textAlign = "center";
    for (let k = 1; k < 6; k++) { ctx.fillStyle = k === 1 ? "#f6f2e8" : k === 5 ? "#eee" : "#eef3fa"; ctx.fillRect(bx[k - 1] + 3 * d, top - 2 * d, bx[k] - bx[k - 1] - 6 * d, bot - top + 4 * d);
      ctx.fillStyle = "#555"; ctx.fillText(names[k], (bx[k - 1] + bx[k]) / 2, top - 7 * d); }
    ctx.fillText(names[0], bx[0], top - 7 * d);
    ctx.fillStyle = "#999"; ctx.font = `${7.5 * d}px monospace`;
    for (let i = 0; i < 26; i++) { ctx.fillText(A[i], bx[0] - 12 * d, Y(i) + 3 * d); for (let k = 0; k < 5; k++) { ctx.beginPath(); ctx.arc(bx[k], Y(i), 1.3 * d, 0, 7); ctx.fill(); } }
    if (!last) { ctx.fillStyle = "#777"; ctx.font = `${11 * d}px sans-serif`; ctx.fillText("Press a key to send current through the machine", Wd / 2, H / 2); return; }
    const e = last, fwd = [[bx[0], e[0]], [bx[1], e[1]], [bx[2], e[2]], [bx[3], e[3]], [bx[4], e[4]], [bx[5], e[4]], [bx[5], e[5]]];
    const back = [[bx[5], e[5]], [bx[4], e[5]], [bx[3], e[6]], [bx[2], e[7]], [bx[1], e[8]], [bx[0], e[9]]];
    for (const [pts, col] of [[fwd, "#1f5fa8"], [back, "#d9622b"]]) { ctx.strokeStyle = col; ctx.lineWidth = 2.2 * d; ctx.beginPath();
      pts.forEach(([x, i], k) => k ? ctx.lineTo(x, Y(i)) : ctx.moveTo(x, Y(i))); ctx.stroke(); }
    ctx.font = `bold ${11 * d}px monospace`; ctx.fillStyle = "#1f5fa8"; ctx.textAlign = "right"; ctx.fillText(A[e[0]] + " →", bx[0] - 20 * d, Y(e[0]) + 4 * d);
    ctx.fillStyle = "#d9622b"; ctx.fillText(A[e[9]] + " ←", bx[0] - 20 * d, Y(e[9]) + 4 * d); ctx.textAlign = "center";
  }
  ordSel.onchange = refresh; plugIn.oninput = () => { last = null; draw(); };
  reset.onclick = () => { plain = cipher = ""; last = null; txt.innerHTML = ""; Object.values(lampEl).forEach(l => l.classList.remove("on")); draw(); };
  wrap.tabIndex = 0; wrap.addEventListener("keydown", (ev) => { const k = ev.key.toUpperCase(); if (ev.target === plugIn) return; if (/^[A-Z]$/.test(k)) { press(k.charCodeAt(0) - 65); ev.preventDefault(); } });
  size(); refresh(); window.addEventListener("resize", size);
}
