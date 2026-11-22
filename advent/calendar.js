// The advent calendar: a snowflake that grows one branch for every door that is open, and 24 doors.
// Hovering an open door lights up its branch; clicking it opens the day's post.
import { DAYS, BONUS, isOpen } from "./days.js";
import { C, el, rng } from "./toylib.js";
const ORDER = [7, 15, 2, 21, 11, 18, 4, 24, 13, 9, 1, 20, 16, 6, 23, 10, 3, 17, 22, 14, 8, 19, 5, 12]; // doors are shuffled, as on a real calendar
export function mountCalendar(host) {
  host.innerHTML = "";
  const css = el("style", null, `.ac{font:14px system-ui,-apple-system,sans-serif;background:radial-gradient(ellipse at 50% 30%,#163362 0%,${C.night} 55%,${C.deep} 100%);border-radius:16px;padding:14px 14px 18px;color:${C.snow}}
  .ac canvas{display:block;width:100%}.ac-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:9px;margin-top:6px}
  @media(max-width:640px){.ac-grid{grid-template-columns:repeat(4,1fr)}}
  .ac-door{perspective:600px;height:86px;cursor:default}.ac-in{position:relative;height:100%;border-radius:9px;transition:transform .5s;transform-style:preserve-3d}
  .ac-door.open{cursor:pointer}.ac-door.open:hover .ac-in{transform:rotateY(-24deg)}
  .ac-face{position:absolute;inset:0;border-radius:9px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:4px;backface-visibility:hidden}
  .ac-door.shut .ac-face{background:rgba(255,255,255,.05);border:1px dashed rgba(207,230,255,.28);color:rgba(207,230,255,.55)}
  .ac-door.open .ac-face{background:linear-gradient(160deg,#b8323a,#8e1f2a);border:1px solid #f1b44c;color:#fff;box-shadow:0 3px 10px rgba(0,0,0,.35)}
  .ac-door.seen .ac-face{background:linear-gradient(160deg,#1f6f55,#155440)}
  .ac-bonus{grid-column:3/5}.ac-door.bonus.open .ac-face{background:linear-gradient(160deg,#c9a227,#8a6a12);border-color:#fff3c4}.ac-door.bonus.shut .ac-face{border-color:rgba(255,207,90,.45);color:rgba(255,223,150,.75)}
  @media(max-width:640px){.ac-bonus{grid-column:2/4}}
  .ac-n{font:700 26px/1 Georgia,serif}.ac-t{font-size:11px;line-height:1.2;margin-top:4px}.ac-s{font-size:10.5px;opacity:.85}
  .ac-head{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:6px;margin:2px 4px 0}.ac-head b{font:600 15px Georgia,serif;color:#ffe3a3}.ac-head span{font-size:12px;color:${C.ice}}`);
  const wrap = el("div", "ac"), head = el("div", "ac-head"), cv = el("canvas"), grid = el("div", "ac-grid");
  wrap.append(css, head, cv, grid); host.append(wrap);
  const open = DAYS.map(([d]) => isOpen(d)), nOpen = open.filter(Boolean).length;
  let seen = {}; try { seen = JSON.parse(localStorage.getItem("advent-seen") || "{}"); } catch (e) {}
  head.innerHTML = `<b>${nOpen === 0 ? "The first door opens on 1 December" : nOpen === 24 ? "Every door is open. Happy Christmas!" : `${nOpen} of 24 doors open`}</b><span>${nOpen ? "Each open door adds a branch to the snowflake. Hover a door to find its branch." : "The snowflake grows a branch for every door."}</span>`;
  if (Object.keys(seen).length) { const r = el("a", null, "forget which doors I've opened"); r.href = "#"; r.style.cssText = `font-size:11.5px;color:${C.ice};opacity:.75;margin-left:8px`; r.onclick = (e) => { e.preventDefault(); try { localStorage.removeItem("advent-seen"); } catch (x) {} grid.querySelectorAll(".ac-door.seen").forEach((d) => d.classList.remove("seen")); r.remove(); }; head.querySelector("span").append(r); }
  // Geometry of the snowflake: day d adds a pair of side branches at radius r(d) on each of the six arms.
  const R = rng(2026), spec = DAYS.map(([d]) => { const f = (d - 1) / 23, env = Math.sin(Math.PI * (0.18 + 0.78 * f));
    const r = 0.1 + 0.86 * f; return { r, len: Math.min(0.42 * r, (0.05 + 0.2 * env) * (0.75 + 0.5 * R())), ang: 60 * Math.PI / 180, twig: d % 3 === 0 || d === 24, tw: 0.4 + 0.25 * R() }; });
  let hover = 0, W = 0, H = 0, ctx = cv.getContext("2d"), flakes = [];
  const fit = () => { const w = Math.max(240, (wrap.clientWidth || 728) - 28), h = Math.round(Math.min(460, w * 0.62)), d = Math.min(2, devicePixelRatio || 1);
    if (w === W && h === H) return; W = w; H = h; cv.style.height = h + "px"; cv.width = w * d; cv.height = h * d; ctx.setTransform(d, 0, 0, d, 0, 0);
    const r2 = rng(7); flakes = Array.from({ length: 90 }, () => ({ x: r2() * W, y: r2() * H, s: 0.6 + 2 * r2(), v: 8 + 22 * r2(), p: r2() * 6 })); };
  fit(); if (typeof ResizeObserver !== "undefined") new ResizeObserver(fit).observe(wrap);
  function arm(cx, cy, L, k, alpha, colourFor) {
    const ca = Math.cos(k), sa = Math.sin(k), P = (x, y) => [cx + x * ca - y * sa, cy + x * sa + y * ca];
    const reach = Math.max(0.06, ...spec.map((s, i) => (open[i] ? s.r + 0.04 : 0)));
    const line = (x1, y1, x2, y2, col, w) => { const [a, b] = P(x1, y1), [c, d] = P(x2, y2); ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(a, b); ctx.lineTo(c, d); ctx.stroke(); };
    line(0, 0, L * Math.min(1, reach), 0, `rgba(244,248,255,${alpha})`, 3);
    line(L * reach, 0, L, 0, "rgba(207,230,255,0.08)", 2);
    spec.forEach((s, i) => { const col = colourFor(i); if (!col) return; const x = L * s.r, l = L * s.len, w = col.w;
      for (const sg of [1, -1]) { const ex = x + l * Math.cos(s.ang), ey = sg * l * Math.sin(s.ang); line(x, 0, ex, ey, col.c, w);
        if ((i + 1) % 6 === 0 && sg === 1) { const hr = L * 0.04; ctx.strokeStyle = col.c; ctx.lineWidth = w * 0.8; ctx.beginPath(); for (let j = 0; j <= 6; j++) { const [px, py] = P(x + hr * Math.cos(j * Math.PI / 3), hr * Math.sin(j * Math.PI / 3)); ctx[j ? 'lineTo' : 'moveTo'](px, py); } ctx.stroke(); }
        if (s.twig) { const tx = x + l * s.tw * Math.cos(s.ang), ty = sg * l * s.tw * Math.sin(s.ang), tl = l * 0.4; line(tx, ty, tx + tl, ty, col.c, w * 0.7); line(tx, ty, tx + tl * Math.cos(2 * s.ang), ty + sg * tl * Math.sin(2 * s.ang), col.c, w * 0.7); } } });
  }
  let t = 0;
  function draw(dt) {
    t += dt; ctx.clearRect(0, 0, W, H);
    flakes.forEach((f) => { f.y += f.v * dt; f.x += Math.sin(t + f.p) * 6 * dt; if (f.y > H + 4) { f.y = -4; f.x = Math.random() * W; } ctx.fillStyle = "rgba(244,248,255,0.55)"; ctx.beginPath(); ctx.arc(f.x, f.y, f.s, 0, 7); ctx.fill(); });
    const cx = W / 2, cy = H / 2, L = H * 0.46, rot = t * 0.03;
    if (open[23]) { const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, L * 1.2); g.addColorStop(0, "rgba(255,214,120,0.35)"); g.addColorStop(1, "rgba(255,214,120,0)"); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
    ctx.lineCap = "round";
    for (let k = 0; k < 6; k++) arm(cx, cy, L, rot + k * Math.PI / 3, 0.95, (i) => hover === i + 1 ? { c: C.gold, w: 3.4 } : open[i] ? { c: "rgba(244,248,255,0.92)", w: 1.6 } : { c: "rgba(207,230,255,0.07)", w: 1.4 });
    ctx.fillStyle = open[23] ? C.gold : C.snow; ctx.beginPath(); for (let k = 0; k < 6; k++) { const a = rot + k * Math.PI / 3, r = 9 + (open[23] ? 6 : 0); ctx[k ? "lineTo" : "moveTo"](cx + r * Math.cos(a), cy + r * Math.sin(a)); } ctx.closePath(); ctx.fill();
    if (hover) { const [d, , title] = DAYS[hover - 1]; ctx.fillStyle = C.gold; ctx.font = "600 14px Georgia,serif"; ctx.textAlign = "center"; ctx.fillText(`Day ${d}: ${title}`, cx, H - 14); ctx.textAlign = "left"; }
  }
  ORDER.forEach((d) => { const [, slug, title] = DAYS[d - 1], o = open[d - 1];
    const door = el("div", "ac-door " + (o ? "open" : "shut") + (seen[d] ? " seen" : "")), inn = el("div", "ac-in"), face = el("div", "ac-face");
    face.innerHTML = o ? `<div class="ac-n">${d}</div><div class="ac-t">${title}</div>` : `<div class="ac-n">${d}</div><div class="ac-s">opens ${d} Dec</div>`;
    inn.append(face); door.append(inn); grid.append(door);
    if (o) { door.onmouseenter = () => (hover = d); door.onmouseleave = () => (hover = 0); door.onfocus = () => (hover = d); door.tabIndex = 0;
      const go = () => { try { seen[d] = 1; localStorage.setItem("advent-seen", JSON.stringify(seen)); } catch (e) {} location.href = `${slug}/index.html${location.search.includes("preview") ? "?preview" : ""}`; };
      door.onclick = go; door.onkeydown = (e) => { if (e.key === "Enter") go(); }; } });
  { const [d, slug, title] = BONUS, o = isOpen(d), door = el("div", "ac-door bonus ac-bonus " + (o ? "open" : "shut") + (seen[d] ? " seen" : "")), inn = el("div", "ac-in"), face = el("div", "ac-face");
    face.innerHTML = o ? `<div class="ac-n">★ ${d}</div><div class="ac-t">${title}</div>` : `<div class="ac-n">★</div><div class="ac-s">Boxing Day bonus · opens ${d} Dec</div>`; inn.append(face); door.append(inn); grid.append(door);
    if (o) { door.tabIndex = 0; const go = () => { try { seen[d] = 1; localStorage.setItem("advent-seen", JSON.stringify(seen)); } catch (e) {} location.href = `${slug}/index.html${location.search.includes("preview") ? "?preview" : ""}`; }; door.onclick = go; door.onkeydown = (e) => { if (e.key === "Enter") go(); }; } }
  let last = performance.now(); const tick = (tt) => { draw(Math.max(0, Math.min(0.05, (tt - last) / 1000))); last = tt; requestAnimationFrame(tick); }; requestAnimationFrame(tick);
}
