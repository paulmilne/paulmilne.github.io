// Back-of-the-envelope sleigh physics with draggable numbers, and the result on a logarithmic speed scale.
import { C, el, shell, stage, scrub, out, hint } from "../toylib.js";
const REF = [["Walking", 1.4], ["Motorway car", 31], ["Cheetah", 30], ["Airliner", 250], ["Concorde", 600], ["Rifle bullet", 1000], ["ISS in orbit", 7660], ["Voyager 1", 17000], ["Earth round the Sun", 29800], ["Parker Solar Probe (2024)", 191700], ["Light", 299792458]];
export function mount(host) {
  let ready = false;
  const w = shell(host), p = el("p"); p.style.cssText = "font-size:15px;line-height:1.9"; w.append(p);
  const st = stage(w, 0.5, () => ready && draw()), o = out(w); hint(w, "Drag any blue number left or right.");
  p.innerHTML = `There are <span id="k"></span> children, living <span id="h"></span> to a home. Thanks to time zones Santa has <span id="t"></span>, and homes are on average <span id="d"></span> apart. Each child gets a present weighing <span id="m"></span>.<br><span id="r"></span>`;
  const V = {
    k: scrub(p.querySelector("#k"), { value: 2.0, min: 0.1, max: 2.5, step: 0.1, px: 8, fmt: (v) => v.toFixed(1) + " billion", onchange: () => draw() }),
    h: scrub(p.querySelector("#h"), { value: 2.5, min: 1, max: 6, step: 0.1, px: 8, fmt: (v) => v.toFixed(1), onchange: () => draw() }),
    t: scrub(p.querySelector("#t"), { value: 32, min: 12, max: 48, step: 1, px: 8, fmt: (v) => v + " hours", onchange: () => draw() }),
    d: scrub(p.querySelector("#d"), { value: 0.5, min: 0.05, max: 5, step: 0.05, px: 6, fmt: (v) => v.toFixed(2) + " km", onchange: () => draw() }),
    m: scrub(p.querySelector("#m"), { value: 1, min: 0.1, max: 5, step: 0.1, px: 8, fmt: (v) => v.toFixed(1) + " kg", onchange: () => draw() }) };
  const fmt = (x) => x >= 1e9 ? (x / 1e9).toFixed(2) + " billion" : x >= 1e6 ? (x / 1e6).toFixed(1) + " million" : Math.round(x).toLocaleString();
  function draw() {
    const kids = V.k.value * 1e9, homes = kids / V.h.value, secs = V.t.value * 3600, rate = homes / secs, dist = homes * V.d.value * 1000, v = dist / secs, mass = kids * V.m.value, E = 0.5 * mass * v * v;
    p.querySelector("#r").innerHTML = `That is <b>${fmt(homes)}</b> homes, <b>${fmt(rate)}</b> visits a second (${(1e3 / rate).toFixed(3)} ms per home), a journey of <b>${fmt(dist / 1000)} km</b> and an average speed of <b>${fmt(v / 1000)} km/s</b>, ${(100 * v / 299792458).toFixed(2)}% of the speed of light. The presents weigh <b>${fmt(mass / 1000)} tonnes</b>, and their kinetic energy is about <b>${(E / 6.2e20).toFixed(0)} times</b> the world's annual energy use.`;
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const L = 168, R = 20, lg = (x) => Math.log10(x), x0 = 0, x1 = 9, X = (s) => L + (W - L - R) * (lg(s) - x0) / (x1 - x0);
    c.font = "10px system-ui,sans-serif"; c.fillStyle = C.grey; for (let e = 0; e <= 9; e++) { c.fillRect(X(10 ** e), 10, 1, H - 30); const sup = "⁰¹²³⁴⁵⁶⁷⁸⁹"; c.fillText(e <= 3 ? (10 ** e).toLocaleString() + (e === 0 ? " m/s" : "") : "10" + sup[e], X(10 ** e) - 8, H - 6); }
    const items = [...REF.map(([t, s]) => [t, s, false]), ["Santa's sleigh", v, true]].sort((a, b) => a[1] - b[1]), bh = (H - 40) / items.length;
    items.forEach(([t, s, me], i) => { const y = 12 + i * bh; c.fillStyle = me ? C.gold : "rgba(150,190,255,0.55)"; c.fillRect(L, y + 2, Math.max(2, X(s) - L), bh - 5);
      c.fillStyle = me ? C.gold : C.ice; c.font = (me ? "600 " : "") + "11.5px system-ui,sans-serif"; c.textAlign = "right"; c.fillText(t, L - 8, y + bh / 2 + 3); c.textAlign = "left"; });
    st.hud.textContent = "";
  }
  ready = true; draw();
}
