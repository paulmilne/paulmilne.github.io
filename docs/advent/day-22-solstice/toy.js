// The Sun's path across the sky and the length of the day, for any latitude. Solar declination δ for day n of the year
// (approximate): δ = −23.44° cos(2π (n + 10) / 365). Sunrise hour angle H₀: cos H₀ = (sin(−0.833°) − sin φ sin δ) / (cos φ cos δ).
import { C, el, shell, stage, bar, choice, out, hint } from "../toylib.js";
const rad = Math.PI / 180;
const PLACES = [["Lerwick", 60.15], ["Edinburgh", 55.95], ["London", 51.5], ["Rome", 41.9], ["Singapore", 1.35], ["Sydney", -33.87], ["Tromsø", 69.65], ["North Pole", 89.9]];
const decl = (n) => -23.44 * Math.cos(2 * Math.PI * (n + 10) / 365);
function dayLength(phi, d) { const c = (Math.sin(-0.833 * rad) - Math.sin(phi * rad) * Math.sin(d * rad)) / (Math.cos(phi * rad) * Math.cos(d * rad)); if (c <= -1) return 24; if (c >= 1) return 0; return 2 * Math.acos(c) / rad / 15; }
function altAz(phi, d, H) { const s = Math.sin(phi * rad) * Math.sin(d * rad) + Math.cos(phi * rad) * Math.cos(d * rad) * Math.cos(H * rad), alt = Math.asin(s);
  const az = Math.atan2(-Math.sin(H * rad), Math.tan(d * rad) * Math.cos(phi * rad) - Math.sin(phi * rad) * Math.cos(H * rad)); return [alt / rad, ((az / rad) + 360) % 360]; }
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.55, () => ready && draw()), b = bar(w), o = out(w);
  hint(w, "Drag up and down on the strip at the left to change latitude, or pick a place.");
  let phi = 51.5, drag = false;
  choice(b, PLACES.map(([n, l]) => [l, n]), 51.5, (v) => { phi = v; draw(); });
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    // latitude strip
    const sx = 14, sw = 26, sy0 = 20, sy1 = H - 20, LY = (l) => sy0 + (sy1 - sy0) * (90 - l) / 180; const g = c.createLinearGradient(0, sy0, 0, sy1); g.addColorStop(0, "#e8f2ff"); g.addColorStop(0.25, "#4f8fe8"); g.addColorStop(0.5, "#2a9d6f"); g.addColorStop(0.75, "#4f8fe8"); g.addColorStop(1, "#e8f2ff");
    c.fillStyle = g; c.fillRect(sx, sy0, sw, sy1 - sy0); c.strokeStyle = "rgba(255,255,255,.4)"; for (const l of [66.56, 23.44, 0, -23.44, -66.56]) { c.beginPath(); c.moveTo(sx, LY(l)); c.lineTo(sx + sw, LY(l)); c.stroke(); }
    c.fillStyle = C.gold; c.beginPath(); c.moveTo(sx + sw + 2, LY(phi)); c.lineTo(sx + sw + 12, LY(phi) - 6); c.lineTo(sx + sw + 12, LY(phi) + 6); c.fill();
    c.fillStyle = C.ice; c.font = "11px system-ui,sans-serif"; c.fillText(`${Math.abs(phi).toFixed(1)}°${phi >= 0 ? "N" : "S"}`, sx + sw + 14, LY(phi) + 4);
    // sky: azimuth across (east to west through south, or north in the southern hemisphere), altitude up
    const x0 = 100, x1 = W * 0.62, y0 = 26, y1 = H - 40, south = phi >= 0 ? 180 : 0, AX = (az) => x0 + (x1 - x0) * (((az - south + 540) % 360) - 90) / 180, AY = (alt) => y1 - (y1 - y0) * alt / 90;
    const sky = c.createLinearGradient(0, y0, 0, y1); sky.addColorStop(0, "#14305e"); sky.addColorStop(1, "#3a5f9a"); c.fillStyle = sky; c.fillRect(x0, y0, x1 - x0, y1 - y0);
    c.fillStyle = "#16301f"; c.fillRect(x0, y1, x1 - x0, 12);
    c.fillStyle = C.ice; [["E", 90], [phi >= 0 ? "S" : "N", south], ["W", 270]].forEach(([t, az]) => c.fillText(t, AX(az) - 4, y1 + 26));
    const days = [[355, "21 Dec", "#7fd3ff"], [80, "equinox", "#e8e2d0"], [172, "21 Jun", C.gold]];
    days.forEach(([n, lab, col]) => { const d = decl(n); c.strokeStyle = col; c.lineWidth = 2.2; c.beginPath(); let on = false;
      for (let Hh = -180; Hh <= 180; Hh += 1) { const [alt, az] = altAz(phi, d, Hh), x = AX(az), y = AY(alt); if (alt < -1 || x < x0 - 2 || x > x1 + 2) { on = false; continue; } on ? c.lineTo(x, y) : c.moveTo(x, y); on = true; } c.stroke();
      const [na] = altAz(phi, d, 0); if (na > 0) { c.fillStyle = col; c.beginPath(); c.arc(AX(south), AY(na), 5, 0, 7); c.fill(); c.fillText(`${lab}: noon ${na.toFixed(0)}°`, AX(south) + 8, AY(na) - 6); } });
    c.fillStyle = C.ice; c.fillText("the Sun's path across the sky (horizon at the bottom)", x0, y0 - 8);
    // day length through the year
    const gx = W * 0.68, gw = W * 0.3, gy = 26, gh = H - 66; c.strokeStyle = "rgba(255,255,255,.25)"; c.strokeRect(gx, gy, gw, gh); c.fillText("hours of daylight through the year", gx, gy - 8);
    const DX = (n) => gx + gw * n / 365, DY = (h) => gy + gh * (1 - h / 24);
    c.fillStyle = "rgba(127,211,255,.18)"; c.beginPath(); c.moveTo(DX(0), DY(0)); for (let n = 0; n <= 365; n += 2) c.lineTo(DX(n), DY(dayLength(phi, decl(n)))); c.lineTo(DX(365), DY(0)); c.fill();
    c.strokeStyle = C.gold; c.lineWidth = 2; c.beginPath(); for (let n = 0; n <= 365; n += 2) { const x = DX(n), y = DY(dayLength(phi, decl(n))); n ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
    c.fillStyle = C.ice;
    ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"].forEach((m, k) => c.fillText(m, DX(k * 30.4 + 12) - 3, gy + gh + 14)); [0, 12, 24].forEach((h) => c.fillText(h + "h", gx - 22, DY(h) + 4));
    c.strokeStyle = "#7fd3ff"; c.beginPath(); c.moveTo(DX(355), gy); c.lineTo(DX(355), gy + gh); c.stroke();
    const dl = dayLength(phi, decl(355)), ds = dayLength(phi, decl(172)), hm = (h) => `${Math.floor(h)} h ${Math.round((h % 1) * 60)} min`;
    st.hud.textContent = "";
    o.innerHTML = `At ${Math.abs(phi).toFixed(1)}°${phi >= 0 ? "N" : "S"} the shortest day of December has <b>${dl <= 0 ? "no sunrise at all (polar night)" : dl >= 24 ? "no sunset at all (midnight sun)" : hm(dl)}</b> of daylight; 21 June has <b>${ds >= 24 ? "24 hours" : ds <= 0 ? "none" : hm(ds)}</b>. The Sun at noon on 21 December is <b>${Math.max(0, 90 - Math.abs(phi - decl(355))).toFixed(1)}°</b> above the horizon.`;
  }
  const setLat = (e) => { const [, y] = st.pos(e); phi = Math.max(-89.9, Math.min(89.9, 90 - 180 * (y - 20) / (st.H - 40))); draw(); };
  st.cv.addEventListener("pointerdown", (e) => { const [x] = st.pos(e); if (x < 90) { drag = true; st.cv.setPointerCapture(e.pointerId); setLat(e); } });
  st.cv.addEventListener("pointermove", (e) => drag && setLat(e)); st.cv.addEventListener("pointerup", () => (drag = false));
  ready = true; draw();
}
