// Shared helpers for the advent toys: elements, a crisp resizable canvas, buttons, draggable numbers,
// and an animation loop that pauses when the toy is off screen.
export const C = { night: "#0b1d3a", deep: "#06122a", ice: "#cfe6ff", snow: "#f4f8ff", gold: "#ffcf5a", red: "#d64045", green: "#2a9d6f", blue: "#4f8fe8", grey: "#8a97ad" };
let styled = false;
function style() {
  if (styled) return; styled = true;
  const s = document.createElement("style");
  s.textContent = `.av{font:14px/1.5 system-ui,-apple-system,sans-serif;max-width:780px;margin:1rem 0 1.4rem}
  .av-stage{position:relative;border-radius:12px;overflow:hidden;background:${C.night};box-shadow:0 4px 18px rgba(6,18,42,.25)}
  .av-stage canvas{display:block;width:100%;touch-action:none}
  .av-bar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}
  .av-btn{font:13px system-ui,sans-serif;color:#0b1d3a;background:#fff;border:1px solid #b9c6dc;border-radius:16px;padding:4px 12px;cursor:pointer}
  .av-btn:hover{background:#eef4ff}.av-btn.on{background:${C.night};color:#fff;border-color:${C.night}}
  .av-btn.go{background:${C.red};color:#fff;border-color:${C.red}}
  .av-out{font-size:13.5px;color:#223;min-height:1.5em}
  .av-num{color:#1f5fa8;border-bottom:1px dashed #1f5fa8;cursor:ew-resize;font-weight:600;user-select:none;touch-action:none;padding:0 2px}
  .av-num:hover{background:#eef3fb}
  .av-hint{font-size:12.5px;color:#667}
  .av-hud{position:absolute;left:8px;top:6px;color:${C.ice};font:12.5px system-ui,sans-serif;pointer-events:none;text-shadow:0 1px 2px #000;background:rgba(6,18,42,.55);border-radius:6px;padding:1px 6px}
  .av-hud:empty{display:none}`;
  document.head.append(s);
}
export function el(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
export function shell(host) { style(); host.innerHTML = ""; const w = el("div", "av"); host.append(w); return w; }
// A canvas that keeps its drawing buffer matched to its CSS size. draw(ctx, W, H) is called after each resize.
export function stage(parent, aspect = 0.62, onResize) {
  const box = el("div", "av-stage"), cv = el("canvas"), hud = el("div", "av-hud"); box.append(cv, hud); parent.append(box);
  const st = { cv, hud, box, W: 0, H: 0, dpr: 1, ctx: cv.getContext("2d") };
  const fit = () => { const W = Math.round(box.clientWidth || 720), H = Math.round(W * aspect), d = Math.min(2, window.devicePixelRatio || 1);
    if (W === st.W && H === st.H) return; st.W = W; st.H = H; st.dpr = d; cv.style.height = H + "px"; cv.width = W * d; cv.height = H * d; st.ctx.setTransform(d, 0, 0, d, 0, 0); onResize && onResize(st); };
  fit(); if (typeof ResizeObserver !== "undefined") new ResizeObserver(fit).observe(box);
  st.pos = (e) => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) * st.W / r.width, (e.clientY - r.top) * st.H / r.height]; };
  return st;
}
export function bar(parent) { const b = el("div", "av-bar"); parent.append(b); return b; }
export function button(parent, text, fn, cls = "") { const b = el("button", "av-btn " + cls, text); b.onclick = fn; parent.append(b); return b; }
// A group of buttons of which one is selected.
export function choice(parent, items, value, fn) {
  const bs = items.map(([v, t]) => { const b = button(parent, t, () => { bs.forEach((x) => x.classList.remove("on")); b.classList.add("on"); fn(v); }); if (v === value) b.classList.add("on"); return b; });
  return bs;
}
// A number in a sentence that you drag left or right. spec = {value, min, max, step, fmt, onchange}.
export function scrub(span, spec) {
  span.className = "av-num"; const show = () => (span.textContent = spec.fmt ? spec.fmt(spec.value) : String(spec.value)); show();
  let x0 = null, v0 = 0;
  span.addEventListener("pointerdown", (e) => { x0 = e.clientX; v0 = spec.value; span.setPointerCapture(e.pointerId); e.preventDefault(); });
  span.addEventListener("pointermove", (e) => { if (x0 == null) return; const n = Math.round((v0 + (e.clientX - x0) / (spec.px || 5) * spec.step) / spec.step) * spec.step;
    const v = Math.max(spec.min, Math.min(spec.max, +n.toFixed(6))); if (v !== spec.value) { spec.value = v; show(); spec.onchange && spec.onchange(v); } });
  span.addEventListener("pointerup", () => (x0 = null));
  spec.set = (v) => { spec.value = v; show(); }; return spec;
}
// requestAnimationFrame loop that only runs while the element is visible. step(dt) returns false to stop.
export function loop(elm, step) {
  let on = true, vis = true, last = performance.now(), raf = 0;
  const tick = (t) => { const dt = Math.max(0, Math.min(0.05, (t - last) / 1000)); last = t; if (step(dt) === false) { on = false; return; } if (vis && on) raf = requestAnimationFrame(tick); };
  if (typeof IntersectionObserver !== "undefined") new IntersectionObserver(([e]) => { vis = e.isIntersecting; if (vis && on) { last = performance.now(); cancelAnimationFrame(raf); raf = requestAnimationFrame(tick); } }).observe(elm);
  raf = requestAnimationFrame(tick);
  return { stop() { on = false; }, start() { if (!on) { on = true; last = performance.now(); raf = requestAnimationFrame(tick); } }, get running() { return on; } };
}
// Seeded random numbers, so a toy can be replayed exactly.
export function rng(seed = 1) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return (s >>> 0) / 4294967296; }; }
export function out(parent, html = "") { const o = el("div", "av-out", html); parent.append(o); return o; }
export function hint(parent, html) { const o = el("div", "av-hint", html); parent.append(o); return o; }
