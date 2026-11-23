// A ray-traced bauble in a procedural room. For each pixel a ray from the eye hits the sphere and is reflected:
// r = d − 2 (d·n) n. The colour is the room seen along r. Drag to turn the room; pick a finish.
// A quick low-resolution pass is drawn while dragging; full screen resolution is filled in over a few frames when you stop.
import { C, el, shell, stage, bar, choice, out, hint } from "../toylib.js";
const FIN = { silver: [[0.97, 0.97, 1.0], 0.0, 0.9], gold: [[1.0, 0.8, 0.38], 0.0, 0.85], red: [[0.95, 0.16, 0.2], 0.0, 0.6], frost: [[0.92, 0.96, 1.0], 0.28, 0.75] };
const fract = (x) => x - Math.floor(x), hash = (n) => fract(Math.sin(n * 127.1 + 311.7) * 43758.5453);
const LIGHTS = [[1.0, 0.8, 0.3], [1.0, 0.3, 0.3], [0.45, 0.8, 1.0], [0.6, 1.0, 0.45]];
const TAU = 2 * Math.PI;

export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.62, () => ready && (dirty = true)), b = bar(w), o = out(w);
  hint(w, "Drag left and right to turn the room around the bauble, up and down to tilt it.");
  let az = 0.6, el2 = 0.15, fin = "silver", dirty = true, x0 = null, a0 = 0, e0 = 0, dragging = false;
  choice(b, [["silver", "Mirror silver"], ["gold", "Gold"], ["red", "Red glass"], ["frost", "Frosted"]], "silver", (v) => { fin = v; dirty = true; });

  // ---------- the room, as a function of viewing direction (x, y, z), y up ----------
  function env(x, y, z) {
    const h = y, A = ((Math.atan2(x, z) + az) % TAU + TAU) % TAU;
    if (h < -0.08) { // floor: honey oak boards and a tartan rug
      const t = -1.2 / h, fx = x * t, fz = z * t, ca = Math.cos(az), sa = Math.sin(az), u = fx * ca + fz * sa, v = -fx * sa + fz * ca, fade = 1 / (1 + 0.012 * t * t);
      if (u * u + v * v < 6) { const p = fract(u * 1.2), q = fract(v * 1.2), a = p < 0.5, bq = q < 0.5;
        if (Math.abs(p - 0.25) < 0.03 || Math.abs(q - 0.25) < 0.03) return [0.95 * fade, 0.8 * fade, 0.35 * fade];      // gold thread
        const c = a && bq ? [0.07, 0.4, 0.2] : a || bq ? [0.62, 0.08, 0.12] : [0.82, 0.14, 0.16]; return c.map((k) => k * fade); }
      const pl = Math.floor(v * 1.5), seam = fract(v * 1.5) < 0.05 || fract(u * 0.35 + hash(pl) ) < 0.01;
      const tone = 0.8 + 0.25 * hash(pl), grain = 0.05 * Math.sin(u * 7 + 3 * hash(pl + 9) + Math.sin(u * 2 + pl));
      const k = (seam ? 0.45 : tone + grain) * fade; return [0.86 * k, 0.6 * k, 0.34 * k];
    }
    if (h > 0.75) { const lamp = h > 0.97 ? 1.6 : 1; return [1.0 * lamp, 0.97 * lamp, 0.9 * lamp]; } // ceiling and its light
    // window: night sky, stars and falling snow above a snowy garden
    if (A > 0.3 && A < 1.25 && h > -0.05 && h < 0.55) {
      if (Math.abs(A - 0.775) < 0.012 || Math.abs(h - 0.25) < 0.01 || A < 0.32 || A > 1.23 || h > 0.53 || h < -0.03) return [0.97, 0.97, 0.95];
      if (h < 0.06) return [0.88, 0.93, 1.0];
      const sx = Math.floor(A * 160), sy = Math.floor(h * 160), r = hash(sx * 7.3 + sy * 13.1);
      if (r > 0.985) return [1, 1, 1];
      return [0.04 + 0.12 * (0.55 - h), 0.1 + 0.2 * (0.55 - h), 0.32 + 0.3 * (0.55 - h)];
    }
    // tree, with lights and a gold star, behind the viewer
    if (A > 2.6 && A < 3.5) {
      const cx = 3.05, half = (0.62 - h) * 0.55;
      if (Math.abs(A - cx) < 0.035 && Math.abs(h - 0.66) < 0.035 && Math.abs(A - cx) + Math.abs(h - 0.66) < 0.045) return [1.6, 1.25, 0.4];
      if (h < 0.62 && h > 0.02 && Math.abs(A - cx) < half) {
        const li = Math.floor((A - cx) * 30 + 100) * 31 + Math.floor(h * 22); const lx = fract((A - cx) * 30), ly = fract(h * 22);
        if (hash(li) > 0.72 && (lx - 0.5) ** 2 + (ly - 0.5) ** 2 < 0.06) { const c = LIGHTS[Math.floor(hash(li + 5) * 4)]; return c.map((k) => k * 1.5); }
        const n = 0.75 + 0.25 * Math.sin(A * 90 + h * 60) * Math.sin(h * 140); return [0.04 * n, 0.42 * n, 0.17 * n];
      }
      if (h <= 0.02 && h > -0.08 && Math.abs(A - cx) < 0.04) return [0.35, 0.2, 0.1];
    }
    // fireplace: brick surround, white mantel, flames
    if (A > 4.3 && A < 5.3 && h > -0.08 && h < 0.36) {
      if (h > 0.31) return [0.95, 0.93, 0.88];
      const inner = A > 4.5 && A < 5.1 && h < 0.2;
      if (inner) { const f = Math.max(0, 1 - h / (0.16 + 0.06 * Math.sin(A * 40) * Math.sin(A * 17 + 1))); return [0.1 + 1.3 * f, 0.03 + 0.8 * f * f, 0.02 + 0.2 * f * f * f]; }
      const row = Math.floor(h * 40), mortar = fract(h * 40) < 0.12 || fract(A * 18 + (row & 1) * 0.5) < 0.06;
      return mortar ? [0.75, 0.7, 0.62] : [0.62 + 0.1 * hash(row * 9 + Math.floor(A * 18)), 0.22, 0.15];
    }
    // a string of fairy lights along the top of the walls
    const ga = A * 24, gi = Math.floor(ga), gh = 0.58 + 0.025 * Math.cos(fract(ga) * TAU), dx = fract(ga) - 0.5, dh = (h - 0.555) * 24;
    if (dx * dx + dh * dh < 0.04) { const c = LIGHTS[gi % 4]; return c.map((k) => k * 1.6); }
    if (Math.abs(h - gh) < 0.003) return [0.15, 0.15, 0.12];
    // walls: deep green with gold pinstripes, a cream dado rail and panelling below
    if (h < 0.0) return Math.abs(h + 0.01) < 0.006 ? [0.98, 0.95, 0.85] : [0.88, 0.84, 0.72];
    if (Math.abs(h - 0.0) < 0.012) return [0.95, 0.92, 0.82];
    const ps = fract(A * 12) < 0.05; return ps ? [0.78, 0.62, 0.28] : [0.05, 0.28, 0.2];
  }

  // ---------- rendering ----------
  const off = document.createElement("canvas"), oc = off.getContext("2d"); let img = null, job = null;
  function startJob(q) {
    const dpr = Math.min(2, window.devicePixelRatio || 1); let RW = Math.round(st.W * dpr * q), RH = Math.round(st.H * dpr * q);
    const cap = 900000; if (RW * RH > cap) { const f = Math.sqrt(cap / (RW * RH)); RW = Math.round(RW * f); RH = Math.round(RH * f); }
    off.width = RW; off.height = RH; img = oc.createImageData(RW, RH); job = { RW, RH, row: 0, fin, az, el2, aa: q >= 1 };
  }
  function renderRows(budgetMs) {
    const { RW, RH } = job, d = img.data, [tint, rough, refl] = FIN[job.fin], ce = Math.cos(job.el2), se = Math.sin(job.el2), R = 0.62, cx = RW / 2, cy = RH / 2, sc = RH * 0.8;
    const oz = -2.0, oyT = oz * se, ozT = oz * ce, t0 = performance.now(), S = rough ? 4 : 1;
    while (job.row < RH && performance.now() - t0 < budgetMs) {
      const j = job.row++;
      for (let i = 0; i < RW; i++) {
        // trace one ray through the sub-pixel offset (ox, oy); returns its colour
        const trace = (ox, oy, sIdx) => {
          let dx = (i + ox - cx) / sc, dy = -(j + oy - cy) / sc, dz = 1; const L = Math.hypot(dx, dy, dz); dx /= L; dy /= L; dz /= L;
          const ry = dy * ce + dz * se, rz = -dy * se + dz * ce;
          const bq = oyT * ry + ozT * rz, cq = oyT * oyT + ozT * ozT - R * R, disc = bq * bq - cq;
          if (disc <= 0) { const e = env(dx, ry, rz), vg = 0.85 - 0.25 * ((i - cx) ** 2 + (j - cy) ** 2) / (cx * cx + cy * cy); return [e[0] * vg, e[1] * vg, e[2] * vg, false]; }
          const t = -bq - Math.sqrt(disc), px = t * dx, py = oyT + t * ry, pz = ozT + t * rz; let c0 = 0, c1 = 0, c2 = 0;
          const n0 = rough ? S : 1;
          for (let s = 0; s < n0; s++) {
            let nx = px / R, ny = py / R, nz = pz / R;
            if (rough) { const k = i * 7.1 + j * 3.3 + (s + sIdx * 7) * 1.37; nx += rough * (hash(k) - 0.5); ny += rough * (hash(k + 17.7) - 0.5); nz += rough * (hash(k + 41.3) - 0.5); const n = Math.hypot(nx, ny, nz); nx /= n; ny /= n; nz /= n; }
            const dn = dx * nx + ry * ny + rz * nz, e = env(dx - 2 * dn * nx, ry - 2 * dn * ny, rz - 2 * dn * nz), fres = refl + (1 - refl) * Math.pow(1 + dn, 5);
            c0 += e[0] * tint[0] * fres; c1 += e[1] * tint[1] * fres; c2 += e[2] * tint[2] * fres;
          }
          const ndl = Math.max(0, (px * 0.4 + py * 0.7 - pz * 0.6) / R), spec = 0.7 * Math.pow(ndl, 80);
          return [c0 / n0 + spec, c1 / n0 + spec, c2 / n0 + spec, true];
        };
        let [c0, c1, c2, hit] = trace(0.5, 0.5, 0);
        // on the bauble, and near its rim, average four sub-pixel rays so fine reflections do not shimmer
        if (job.aa) { const ex = (i + 0.5 - cx) / sc, ey = (j + 0.5 - cy) / sc, rr = Math.hypot(ex, ey), rim = 0.8 * R / Math.sqrt(4 - R * R) / 0.8;
          if (hit || Math.abs(rr - R / Math.sqrt(4 - R * R)) < 3 / sc) { c0 = c1 = c2 = 0;
            for (const [ox, oy, q] of [[0.25, 0.25, 1], [0.75, 0.25, 2], [0.25, 0.75, 3], [0.75, 0.75, 4]]) { const r = trace(ox, oy, q); c0 += r[0] / 4; c1 += r[1] / 4; c2 += r[2] / 4; } } }
        const k = (j * RW + i) * 4; d[k] = Math.min(255, c0 * 255); d[k + 1] = Math.min(255, c1 * 255); d[k + 2] = Math.min(255, c2 * 255); d[k + 3] = 255;
      }
    }
    return job.row >= RH;
  }
  function blit() {
    oc.putImageData(img, 0, 0); const c = st.ctx; c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high"; c.drawImage(off, 0, 0, st.W, st.H);
    const R = 0.62, top = (0.5 - 0.8 * R / Math.sqrt(4 - R * R)) * st.H; c.fillStyle = "rgba(210,210,220,0.9)"; c.fillRect(st.W / 2 - 1.5, 0, 3, Math.max(0, top + 3));
    st.hud.textContent = "";
  }
  st.cv.addEventListener("pointerdown", (e) => { x0 = [e.clientX, e.clientY]; a0 = az; e0 = el2; dragging = true; st.cv.setPointerCapture(e.pointerId); });
  st.cv.addEventListener("pointermove", (e) => { if (!x0) return; az = a0 + (e.clientX - x0[0]) * 0.01; el2 = Math.max(-0.4, Math.min(0.6, e0 + (e.clientY - x0[1]) * 0.005)); dirty = true; });
  st.cv.addEventListener("pointerup", () => { x0 = null; dragging = false; dirty = true; });
  ready = true;
  let full = false;
  const tick = () => {
    if (dirty) { dirty = false; startJob(0.4); renderRows(1e9); blit(); full = !dragging; if (full) startJob(1); }  // quick preview first
    else if (full && job) { if (renderRows(12)) { blit(); full = false; } }                                          // then full resolution, a few rows per frame
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
