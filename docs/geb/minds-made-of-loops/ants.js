// GEB Part 9: Aunt Hillary at two levels. Ants follow simple local rules; trails, and a colony-level
// "decision" about which food source to work, appear only when you look at the whole.

const NS = "http://www.w3.org/2000/svg";
const W = 120, H = 80;                      // pheromone grid
const C1 = "#1f5fa8", C2 = "#d9622b", C3 = "#2a9d5b";

export function mount(host) {
  host.innerHTML = "";
  const box = el("div", "border:1px solid #d6dbe2;border-radius:8px;padding:.7rem .9rem;margin:.6rem 0;font-size:.9rem");
  host.appendChild(box);
  box.appendChild(el("div", "font-weight:600;margin-bottom:.4rem", "Aunt Hillary: one colony, two levels of description"));

  const ctl = el("div", "display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:.35rem 1rem;font-size:.82rem;margin-bottom:.45rem");
  box.appendChild(ctl);
  const P = { n: 300, evap: 0.985, follow: 0.8, speed: 30 };
  const sN = slider(50, 600, 10, P.n), sE = slider(0.95, 0.998, 0.001, P.evap), sF = slider(0, 1, 0.05, P.follow), sS = slider(5, 200, 5, P.speed);
  const lN = lab(ctl, "", sN), lE = lab(ctl, "", sE), lF = lab(ctl, "", sF), lS = lab(ctl, "", sS);
  const row = el("div", "display:flex;gap:.35rem;flex-wrap:wrap;align-items:center;margin-bottom:.4rem"); box.appendChild(row);
  let view = "both";
  const views = [["ants", "Ant level"], ["both", "Both"], ["trails", "Colony level"]].map(([k, t]) => {
    const b = btn(t, () => { view = k; views.forEach(([kk, bb]) => (bb.style.cssText = chip(kk === view))); }); row.appendChild(b); return [k, b];
  });
  views.forEach(([k, b]) => (b.style.cssText = chip(k === view)));
  const pause = btn("Pause", () => { running = !running; pause.textContent = running ? "Pause" : "Run"; if (running) loop(); });
  const reset = btn("Reset", () => init());
  const moveFood = btn("Move the near food", () => { foods[0].x = foods[0].x < 60 ? 92 : 28; foods[0].y = foods[0].y < 40 ? 62 : 16; foods[0].left = 400; });
  row.append(el("span", "width:.6rem"), pause, reset, moveFood);

  // colour key
  const key = el("div", "display:flex;flex-wrap:wrap;gap:.25rem 1rem;font-size:.78rem;color:#444;margin-bottom:.35rem;align-items:center");
  const sw = (css, t) => { const w = el("span", "display:inline-flex;align-items:center;gap:.3rem"); w.append(el("span", css), document.createTextNode(t)); return w; };
  key.append(
    sw("width:12px;height:12px;border-radius:50%;background:#5a4632", "nest"),
    sw(`width:12px;height:12px;border-radius:50%;background:${C2}`, "food source A"),
    sw(`width:12px;height:12px;border-radius:50%;background:${C3}`, "food source B (size = food left)"),
    sw("width:5px;height:5px;background:#222", "ant searching"),
    sw(`width:5px;height:5px;background:${C2};box-shadow:7px 0 0 ${C3};margin-right:7px`, "ant carrying food home (colour of its source)"),
    sw("width:22px;height:10px;border-radius:2px;background:linear-gradient(90deg,#fbfaf6,rgb(51,130,186))", "scent leading to food"),
    sw("width:22px;height:10px;border-radius:2px;background:linear-gradient(90deg,#fbfaf6,rgb(231,210,126))", "scent leading home"));
  box.appendChild(key);
  const cv = document.createElement("canvas"); cv.width = W * 6; cv.height = H * 6;
  cv.style.cssText = "width:100%;display:block;border-radius:6px;background:#fbfaf6";
  box.appendChild(cv);
  const g = cv.getContext("2d");
  const stats = el("div", "font-size:.8rem;color:#555;margin-top:.35rem"); box.appendChild(stats);
  const hist = document.createElementNS(NS, "svg"); hist.setAttribute("viewBox", "0 0 680 90"); hist.style.cssText = "width:100%;display:block;margin-top:.2rem"; box.appendChild(hist);

  let ants, ph1, ph2, foods, nest, carried, t, running = true, rate;
  function init() {
    nest = { x: 60, y: 40 };
    foods = [{ x: 30, y: 18, left: 400, c: C2 }, { x: 100, y: 66, left: 400, c: C3 }];
    ph1 = new Float32Array(W * H); ph2 = new Float32Array(W * H);    // to-food and to-nest scents
    ants = []; carried = [0, 0]; t = 0; rate = [];
    for (let i = 0; i < 600; i++) ants.push({ x: nest.x, y: nest.y, a: Math.random() * 6.283, has: -1, str: 1 });
  }
  const idx = (x, y) => (Math.min(H - 1, Math.max(0, y | 0))) * W + Math.min(W - 1, Math.max(0, x | 0));
  function sense(field, a) {
    let best = 0, bv = -1;
    for (const d of [-0.6, 0, 0.6]) { const v = field[idx(a.x + 3 * Math.cos(a.a + d), a.y + 3 * Math.sin(a.a + d))]; if (v > bv) { bv = v; best = d; } }
    return bv > 0.02 ? best : null;
  }
  function step() {
    t++;
    const n = P.n;
    for (let i = 0; i < n; i++) {
      const a = ants[i];
      const field = a.has < 0 ? ph1 : ph2;
      const s = Math.random() < P.follow ? sense(field, a) : null;
      a.a += s !== null ? s * 0.5 : (Math.random() - 0.5) * 0.9;
      if (a.has >= 0) { const dx = nest.x - a.x, dy = nest.y - a.y; if (dx * dx + dy * dy < 400) a.a = Math.atan2(dy, dx) + (Math.random() - .5) * .3; }
      a.x += Math.cos(a.a) * 0.9; a.y += Math.sin(a.a) * 0.9;
      if (a.x < 1 || a.x > W - 2) { a.a = Math.PI - a.a; a.x = Math.min(W - 2, Math.max(1, a.x)); }
      if (a.y < 1 || a.y > H - 2) { a.a = -a.a; a.y = Math.min(H - 2, Math.max(1, a.y)); }
      // lay scent: searching ants mark the way home, laden ants mark the way to food
      if (a.has < 0) ph2[idx(a.x, a.y)] = Math.min(1, ph2[idx(a.x, a.y)] + 0.05 * a.str);
      else ph1[idx(a.x, a.y)] = Math.min(1, ph1[idx(a.x, a.y)] + 0.12 * a.str);
      a.str *= 0.995;
      if (a.has < 0) {
        foods.forEach((f, k) => { if (f.left > 0 && (a.x - f.x) ** 2 + (a.y - f.y) ** 2 < 9) { a.has = k; f.left--; a.a += Math.PI; a.str = 1; } });
      } else if ((a.x - nest.x) ** 2 + (a.y - nest.y) ** 2 < 9) { carried[a.has]++; a.has = -1; a.a += Math.PI; a.str = 1; }
    }
    for (let i = 0; i < W * H; i++) { ph1[i] *= P.evap; ph2[i] *= P.evap; }
    if (t % 20 === 0) { rate.push([...carried]); if (rate.length > 120) rate.shift(); }
    foods.forEach((f) => { if (f.left <= 0 && Math.random() < 0.002) { f.left = 400; f.x = 10 + Math.random() * 100; f.y = 8 + Math.random() * 64; } });
  }
  function draw() {
    const img = g.createImageData(W, H);
    for (let i = 0; i < W * H; i++) {
      const a = view === "ants" ? 0 : Math.min(1, ph1[i] * 2.5), b = view === "ants" ? 0 : Math.min(1, ph2[i] * 1.2);
      img.data[4 * i] = 251 - 200 * a - 20 * b; img.data[4 * i + 1] = 250 - 120 * a - 40 * b; img.data[4 * i + 2] = 246 - 60 * a - 120 * b; img.data[4 * i + 3] = 255;
    }
    const off = document.createElement("canvas"); off.width = W; off.height = H; off.getContext("2d").putImageData(img, 0, 0);
    g.imageSmoothingEnabled = true; g.drawImage(off, 0, 0, cv.width, cv.height);
    const S = 6;
    g.fillStyle = "#5a4632"; g.beginPath(); g.arc(nest.x * S, nest.y * S, 14, 0, 6.283); g.fill();
    foods.forEach((f) => { if (f.left > 0) { g.fillStyle = f.c; g.beginPath(); g.arc(f.x * S, f.y * S, 6 + 8 * f.left / 400, 0, 6.283); g.fill(); } });
    if (view !== "trails") {
      for (let i = 0; i < P.n; i++) { const a = ants[i]; g.fillStyle = a.has < 0 ? "#222" : foods[a.has].c; g.fillRect(a.x * S - 1.5, a.y * S - 1.5, 3, 3); }
    }
    stats.innerHTML = `${P.n} ants · food brought home: <b style="color:${C2}">${carried[0]}</b> from source A, <b style="color:${C3}">${carried[1]}</b> from source B · time ${t}`;
    // colony-level rates
    hist.innerHTML = "";
    if (rate.length > 2) {
      const r = rate.slice(1).map((v, i) => [v[0] - rate[i][0], v[1] - rate[i][1]]);
      const m = Math.max(4, ...r.flat());
      [0, 1].forEach((k) => {
        let d = ""; r.forEach((v, i) => { d += (i ? "L" : "M") + (10 + i * 5.5) + "," + (80 - 70 * v[k] / m); });
        const p = document.createElementNS(NS, "path"); p.setAttribute("d", d); p.setAttribute("fill", "none"); p.setAttribute("stroke", k ? C3 : C2); p.setAttribute("stroke-width", 2); hist.appendChild(p);
      });
      const tx = document.createElementNS(NS, "text"); tx.setAttribute("x", 12); tx.setAttribute("y", 10); tx.setAttribute("font-size", 10); tx.setAttribute("fill", "#777"); tx.textContent = "colony level: food brought in per 20 steps, orange = source A, green = source B"; hist.appendChild(tx);
    }
  }
  // time-based, so the speed is the same on 60 Hz and 120 Hz screens
  let last = 0, debt = 0;
  function loop(now) {
    if (!running) { last = 0; return; }
    if (now !== undefined) {
      if (last) debt += Math.min(0.25, (now - last) / 1000) * P.speed;
      last = now;
      let k = 0; while (debt >= 1 && k < 20) { step(); debt -= 1; k++; }
      draw();
    }
    requestAnimationFrame(loop);
  }
  function sync() { lN.textContent = `Ants: ${P.n}`; lE.textContent = `Scent kept each step: ${(P.evap * 100).toFixed(1)}%`; lF.textContent = `Chance an ant follows scent: ${Math.round(P.follow * 100)}%`; lS.textContent = `Speed: ${P.speed} steps a second`; }
  sN.oninput = () => { P.n = +sN.value; sync(); }; sE.oninput = () => { P.evap = +sE.value; sync(); }; sF.oninput = () => { P.follow = +sF.value; sync(); }; sS.oninput = () => { P.speed = +sS.value; sync(); };
  sync(); init();
  host.__step = (k) => { for (let i = 0; i < k; i++) step(); draw(); return carried; };
  loop();
}

function slider(min, max, step, v) { const r = document.createElement("input"); Object.assign(r, { type: "range", min, max, step, value: v }); r.style.width = "100%"; return r; }
function lab(parent, t, input) { const l = el("label", "display:flex;flex-direction:column;gap:.1rem"); const s = el("span", "", t); l.append(s, input); parent.appendChild(l); return s; }
function el(tag, css = "", t) { const e = document.createElement(tag); if (css) e.style.cssText = css; if (t !== undefined) e.textContent = t; return e; }
function btn(t, f) { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = f; b.style.cssText = chip(false); return b; }
function chip(on) { return `font:inherit;font-size:.8rem;padding:.18rem .6rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? C1 : "#ccc"};background:${on ? C1 : "#fff"};color:${on ? "#fff" : "inherit"}`; }
