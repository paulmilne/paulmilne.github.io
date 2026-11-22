// Change ringing on six bells. A method is written in place notation: "x" swaps every adjacent pair; "16" keeps the bells
// in places 1 and 6 and swaps the rest. Each row is a permutation of the six bells; a plain course never repeats a row.
import { C, el, shell, stage, bar, button, choice, loop, out, hint } from "../toylib.js";
const METHODS = { hunt: ["Plain Hunt", "x16"], bob: ["Plain Bob Minor", "&x16x16x16,12"], cam: ["Cambridge Surprise Minor", "&x36x14x12x36x14x56,12"] };
function parse(pn) { let sym = pn.startsWith("&"); if (sym) pn = pn.slice(1); const [a, b] = pn.split(","); const tok = (s) => s.match(/x|-|\d+/g).map((t) => (t === "-" || t === "x" ? "x" : t.split("").map(Number)));
  let A = tok(a); if (sym) A = A.concat(A.slice(0, -1).reverse()); if (b) A = A.concat(tok(b)); return A; }
function apply(row, ch) { const n = row.length, r = row.slice(); let i = 0; while (i < n) { if (ch !== "x" && ch.includes(i + 1)) { i++; continue; } if (i + 1 < n && (ch === "x" || !ch.includes(i + 2))) { [r[i], r[i + 1]] = [r[i + 1], r[i]]; i += 2; } else i++; } return r; }
function course(pn) { const ch = parse(pn); let row = [1, 2, 3, 4, 5, 6]; const rows = [row]; let k = 0; do { row = apply(row, ch[k % ch.length]); rows.push(row); k++; } while (row.join("") !== "123456" && k < 1000); return rows; }
const SCALE = [493.88, 440.0, 392.0, 369.99, 329.63, 293.66]; // treble (1) B4 down to tenor (6) D4: a descending D-major scale
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.62, () => ready && draw()), b1 = bar(w), b2 = bar(w), o = out(w);
  hint(w, "Press Ring to hear the method. Click a bell number to follow its path, the 'blue line' that ringers learn.");
  let m = "bob", rows = course(METHODS[m][1]), pos = 0, playing = false, trace = 2, acc = 0, next = 0, ac = null, sound = true;
  choice(b1, Object.entries(METHODS).map(([k, v]) => [k, v[0]]), "bob", (v) => { m = v; rows = course(METHODS[m][1]); pos = 0; draw(); });
  const rb = button(b2, "Ring", () => { playing = !playing; rb.textContent = playing ? "Stand the bells" : "Ring"; if (!ac) try { ac = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) {} if (ac && ac.state === "suspended") ac.resume(); }, "go");
  b2.append(el("span", null, "&nbsp;Follow bell:&nbsp;")); choice(b2, [1, 2, 3, 4, 5, 6].map((k) => [k, String(k)]), 2, (v) => { trace = v; draw(); });
  const sb = button(b2, "Sound on", () => { sound = !sound; sb.textContent = sound ? "Sound on" : "Sound off"; });
  function strike(bell, when) { if (!ac || !sound) return; const f = SCALE[bell - 1], t0 = ac.currentTime + when, g = ac.createGain(); g.connect(ac.destination); g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.18, t0 + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 2.2);
    [[0.5, 0.35], [1, 0.6], [1.2, 0.35], [1.5, 0.25], [2, 0.45], [2.5, 0.15], [3, 0.1]].forEach(([r, a]) => { const o2 = ac.createOscillator(), g2 = ac.createGain(); o2.frequency.value = f * r; g2.gain.value = a; o2.connect(g2); g2.connect(g); o2.start(t0); o2.stop(t0 + 2.3); }); }
  const BLOW = 0.24; // seconds between blows
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const show = 21, rh = (H - 50) / show, cw = 30, x0 = 60, k0 = Math.max(0, Math.min(rows.length - show, pos - 8));
    c.font = "15px ui-monospace,Menlo,monospace";
    for (let k = k0; k < Math.min(rows.length, k0 + show); k++) { const y = 46 + (k - k0) * rh, row = rows[k];
      if (k === pos) { c.fillStyle = "rgba(255,207,90,.18)"; c.fillRect(x0 - 8, y - rh * 0.72, cw * 6 + 16, rh); }
      row.forEach((bell, i) => { c.fillStyle = bell === trace ? "#7fd3ff" : bell === 1 ? "#ff8a8a" : C.ice; c.fillText(String(bell), x0 + i * cw, y); });
      c.fillStyle = "rgba(207,230,255,.4)"; c.font = "11px system-ui"; c.fillText(String(k), 18, y); c.font = "15px ui-monospace,Menlo,monospace"; }
    c.strokeStyle = "#4f8fe8"; c.lineWidth = 2.5; c.beginPath(); let first = true; for (let k = k0; k < Math.min(rows.length, k0 + show); k++) { const i = rows[k].indexOf(trace), x = x0 + i * cw + 5, y = 46 + (k - k0) * rh - 5; first ? c.moveTo(x, y) : c.lineTo(x, y); first = false; } c.stroke();
    // the bells as circles, swinging when struck
    const bx = W * 0.55, by = H * 0.18, row = rows[pos];
    c.fillStyle = C.ice; c.font = "12px system-ui"; c.fillText("bells in the order they strike", bx, by - 18);
    row.forEach((bell, i) => { const x = bx + i * 46, glow = playing && next - 1 === i; c.fillStyle = glow ? C.gold : bell === trace ? "#4f8fe8" : "#2b3d5c"; c.beginPath(); c.arc(x + 16, by + 14, 11 + bell * 1.3, 0, 7); c.fill(); c.fillStyle = "#fff"; c.fillText(String(bell), x + 12, by + 18); });
    const n = rows.length - 1; c.fillStyle = C.ice; c.font = "13px system-ui";
    c.fillText(`${METHODS[m][0]}: ${n} changes before rounds return`, bx, by + 64);
    c.fillText(`${n} of the 720 possible rows (6! = 720), none repeated`, bx, by + 84);
    c.fillText(`place notation ${METHODS[m][1]}`, bx, by + 104);
    st.hud.textContent = `row ${pos} of ${n}`;
  }
  ready = true; draw();
  loop(st.box, (dt) => { if (!playing) return; acc += dt;
    while (next < 6 && acc >= next * BLOW) { strike(rows[pos][next], 0); next++; }
    if (acc >= BLOW * 6 + (pos % 2 ? BLOW : 0)) { acc = 0; next = 0; pos = (pos + 1) % rows.length; }
    draw(); });
}
