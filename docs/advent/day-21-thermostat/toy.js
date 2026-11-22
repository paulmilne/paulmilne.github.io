// A house with a heating system that responds slowly. Room temperature T and radiator temperature Q:
//   dQ/dt = (P·u − Q) / τ_r       (the radiator warms up and cools down with lag τ_r)
//   dT/dt = (Q − k (T − T_out)) / C
// You can be the thermostat (hold the button), or hand over to an on/off, proportional or PID controller.
import { C, el, shell, stage, bar, button, choice, loop, out, hint } from "../toylib.js";
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.5, () => ready && draw()), b1 = bar(w), b2 = bar(w), o = out(w);
  hint(w, "In 'You' mode, hold the big button (or the space bar) to run the boiler. Keep the room in the green band. The front door opens now and then.");
  const P = 16, TAU = 0.35, K = 0.55, CAP = 1.0, SET = 20; // hours and degrees, roughly a small house
  let lag = 0, mode = "you", T = 17, Q = 2, u = 0, t = 0, hist = [], hold = false, I = 0, comfy = 0, total = 0, energy = 0, door = 0, prevE = 0;
  const outside = (h) => 3 - 4 * Math.cos(2 * Math.PI * (h - 15) / 24) * 0.5; // coldest before dawn
  choice(b1, [["you", "You are the thermostat"], ["onoff", "On/off thermostat"], ["p", "Proportional"], ["pid", "PID controller"]], "you", (v) => { mode = v; reset(); });
  const big = button(b2, "Heat!", () => {}, "go"); big.style.cssText += ";font-size:16px;padding:8px 26px";
  big.addEventListener("pointerdown", () => (hold = true)); big.addEventListener("pointerup", () => (hold = false)); big.addEventListener("pointerleave", () => (hold = false));
  window.addEventListener("keydown", (e) => { if (e.code === "Space" && document.activeElement === big) { hold = true; e.preventDefault(); } }); window.addEventListener("keyup", (e) => { if (e.code === "Space") hold = false; });
  button(b2, "Restart", () => reset());
  const b3 = bar(w); b3.append(el("span", null, "The thermostat's reading is:&nbsp;"));
  choice(b3, [[0, "Up to date"], [1 / 3, "20 minutes old"], [1, "1 hour old"]], 0, (v) => { lag = v; reset(); });
  w.insertBefore(b3, o);
  // what the controller sees: the room temperature lag hours ago (a slow sensor, or an agent acting on stale observations)
  const observed = () => { if (!lag) return T; const tt = t - lag; for (let k = hist.length - 1; k >= 0; k--) if (hist[k][0] <= tt) return hist[k][1]; return hist.length ? hist[0][1] : T; };
  function reset() { T = 17; Q = 2; t = 0; hist = []; I = 0; comfy = 0; total = 0; energy = 0; door = 0; prevE = 0; big.style.display = mode === "you" ? "" : "none"; }
  function control(dt) {
    const To = observed(), e = SET - To;
    if (mode === "you") return hold ? 1 : 0;
    if (mode === "onoff") return To < SET - 0.5 ? 1 : To > SET + 0.5 ? 0 : u;
    if (mode === "p") return Math.max(0, Math.min(1, 0.35 * e + 0.45));
    I = Math.max(-3, Math.min(6, I + e * dt)); const D = (e - prevE) / dt; prevE = e; return Math.max(0, Math.min(1, 0.45 * e + 0.25 * I + 0.08 * D + 0.2));
  }
  function step(dt) { // dt in hours
    u = control(dt); if (Math.random() < dt * 0.2) door = 0.25; const leak = K * (1 + (door > 0 ? 1.5 : 0)); door = Math.max(0, door - dt);
    Q += (P * u - Q) / TAU * dt; T += (Q - leak * (T - outside(t % 24))) / CAP * dt / 2; t += dt; energy += P * u * dt; total += dt; if (Math.abs(T - SET) <= 1) comfy += dt;
    hist.push([t, T, u, door > 0]); while (hist.length && hist[0][0] < t - 12) hist.shift();
  }
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const x0 = 40, x1 = W - 12, y0 = 16, y1 = H - 50, lo = 14, hi = 26, X = (s) => x1 - (x1 - x0) * (t - s) / 12, Y = (v) => y1 - (y1 - y0) * (v - lo) / (hi - lo);
    c.fillStyle = "rgba(42,157,111,0.22)"; c.fillRect(x0, Y(SET + 1), x1 - x0, Y(SET - 1) - Y(SET + 1));
    c.strokeStyle = "rgba(255,255,255,.2)"; c.strokeRect(x0, y0, x1 - x0, y1 - y0); c.fillStyle = C.ice; c.font = "11px system-ui,sans-serif";
    for (let v = lo; v <= hi; v += 2) c.fillText(v + "°", 8, Y(v) + 4);
    hist.forEach(([s, , uu, d]) => { if (uu > 0.01) { c.fillStyle = `rgba(255,120,60,${0.25 + 0.6 * uu})`; c.fillRect(X(s), y1 + 6, 2.5, 10); } if (d) { c.fillStyle = "rgba(127,211,255,.5)"; c.fillRect(X(s), y1 + 20, 2.5, 6); } });
    c.fillText("boiler", x0 - 36, y1 + 15); c.fillText("door", x0 - 30, y1 + 26);
    c.strokeStyle = C.gold; c.lineWidth = 2.2; c.beginPath(); hist.forEach(([s, v], k) => (k ? c.lineTo(X(s), Y(v)) : c.moveTo(X(s), Y(v)))); c.stroke();
    if (lag) { c.strokeStyle = "#7fd3ff"; c.setLineDash([5, 4]); c.lineWidth = 1.6; c.beginPath(); hist.forEach(([s, v], k) => (k ? c.lineTo(X(s + lag), Y(v)) : c.moveTo(X(s + lag), Y(v)))); c.stroke(); c.setLineDash([]); c.fillStyle = "#7fd3ff"; c.fillText("what the thermostat sees", x0 + 6, y0 + 14); }
    c.fillStyle = C.ice; c.fillText("last 12 hours →  now", x1 - 116, y1 + 42);
    const hh = Math.floor(t % 24), mm = Math.floor((t % 1) * 60);
    st.hud.textContent = `${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")} · room ${T.toFixed(1)} °C${lag ? ` (thermostat reads ${observed().toFixed(1)} °C)` : ""} · outside ${outside(t % 24).toFixed(1)} °C`;
    o.innerHTML = `Comfortable (19–21 °C) <b>${total ? (100 * comfy / total).toFixed(0) : 0}%</b> of the time · boiler energy <b>${energy.toFixed(0)}</b> kWh${mode === "you" ? "" : ` · controller: ${{ onoff: "on below 19.5 °C, off above 20.5 °C", p: "heat in proportion to the shortfall", pid: "proportional + integral + derivative" }[mode]}`}`;
  }
  reset(); ready = true;
  loop(st.box, (dt) => { const H = dt * 0.4; for (let k = 0; k < 10; k++) step(H / 10); draw(); });
}
