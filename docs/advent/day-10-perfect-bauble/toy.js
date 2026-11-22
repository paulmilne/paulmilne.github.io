// A ray-traced bauble in a procedural room. For each pixel a ray from the eye hits the sphere and is reflected:
// r = d − 2 (d·n) n. The colour is the room seen along r. Drag to turn the room; pick a finish.
import { C, el, shell, stage, bar, choice, out, hint } from "../toylib.js";
const FIN = { silver: [[0.95, 0.95, 0.98], 0.0, 0.9], gold: [[1.0, 0.78, 0.35], 0.0, 0.85], red: [[0.85, 0.12, 0.15], 0.0, 0.55], frost: [[0.9, 0.95, 1.0], 0.28, 0.75] };
export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.62, () => ready && (dirty = true)), b = bar(w), o = out(w);
  hint(w, "Drag left and right to turn the room around the bauble, up and down to tilt it.");
  let az = 0.6, el2 = 0.15, fin = "silver", dirty = true, x0 = null, a0 = 0, e0 = 0;
  choice(b, [["silver", "Mirror silver"], ["gold", "Gold"], ["red", "Red glass"], ["frost", "Frosted"]], "silver", (v) => { fin = v; dirty = true; });
  const LW = 260, LH = 160, off = document.createElement("canvas"); off.width = LW; off.height = LH; const oc = off.getContext("2d"), img = oc.createImageData(LW, LH);
  const lights = []; for (let i = 0; i < 26; i++) lights.push([i / 26 * 2 * Math.PI, 0.55 + 0.08 * Math.sin(i * 1.7), ["#ffcf5a", "#ff6b6b", "#7fd3ff", "#b6ff8a"][i % 4]]);
  const LC = lights.map((l) => [l[0], l[1], parseInt(l[2].slice(1, 3), 16) / 255, parseInt(l[2].slice(3, 5), 16) / 255, parseInt(l[2].slice(5, 7), 16) / 255]);
  // the room, as a function of viewing direction (x, y, z), y up
  function env(x, y, z) {
    const a = Math.atan2(x, z) + az, h = y; const A = ((a % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
    if (h < -0.08) { const t = -1.2 / h, fx = x * t, fz = z * t, ca = Math.cos(az), sa = Math.sin(az), u = fx * ca + fz * sa, v = -fx * sa + fz * ca; // floor: wooden boards and a rug
      const rug = u * u + v * v < 6; if (rug) { const k = (Math.floor(u * 1.5) + Math.floor(v * 1.5)) & 1; return k ? [0.65, 0.1, 0.12] : [0.95, 0.9, 0.82]; }
      const board = Math.floor(v * 2) & 1, g = 0.35 + 0.05 * Math.sin(u * 9 + board * 3); return [g + 0.12, g * 0.62, g * 0.32]; }
    if (h > 0.75) return [0.92, 0.9, 0.86]; // ceiling
    if (A > 0.3 && A < 1.25 && h > -0.05 && h < 0.55) { if (Math.abs(A - 0.775) < 0.015 || Math.abs(h - 0.25) < 0.012) return [0.95, 0.95, 0.95]; const snow = h < 0.05 ? 0.95 : 0.55 + 0.4 * h; return [snow * 0.75, snow * 0.85, snow]; } // window
    if (A > 2.6 && A < 3.5) { const cx = 3.05, half = (0.62 - h) * 0.55; if (h < 0.62 && Math.abs(A - cx) < half) { for (const [la, lh, r, g, bb] of LC) { const da = (A - (2.65 + la / 7)), dh = h - (lh - 0.25 * (la % 1)); if (da * da + dh * dh < 0.0006) return [r * 1.4, g * 1.4, bb * 1.4]; } return [0.06, 0.32 + 0.1 * Math.sin(A * 40 + h * 30), 0.14]; } } // tree
    if (A > 4.3 && A < 5.3 && h > -0.05 && h < 0.3) { const f = 0.5 + 0.5 * Math.sin(A * 30 + h * 20); return h < 0.05 ? [0.25, 0.2, 0.2] : [1.0, 0.45 + 0.3 * f, 0.1]; } // fireplace
    for (const [la, lh, r, g, bb] of LC) { const da = A - la, dh = h - lh; if (Math.abs(da) < 0.05 && Math.abs(dh) < 0.05 && da * da + dh * dh < 0.0012) return [r * 1.5, g * 1.5, bb * 1.5]; } // fairy lights on the walls
    const stripe = (Math.floor(A * 20) & 1) ? 0.86 : 0.8; return [0.55 * stripe, 0.18 * stripe, 0.2 * stripe]; // wallpaper
  }
  function render() {
    const d = img.data, [tint, rough, refl] = FIN[fin], ce = Math.cos(el2), se = Math.sin(el2), R = 0.62, cx = LW / 2, cy = LH / 2, sc = LH * 0.8;
    const rnd = (k) => (Math.sin(k * 12.9898) * 43758.5453) % 1;
    for (let j = 0; j < LH; j++) for (let i = 0; i < LW; i++) {
      let dx = (i - cx) / sc, dy = -(j - cy) / sc, dz = 1; const L = Math.hypot(dx, dy, dz); dx /= L; dy /= L; dz /= L;
      let ry = dy * ce + dz * se, rz = -dy * se + dz * ce; // tilt the camera
      const ox = 0, oy = 0, oz = -2.0, oyT = oy * ce + oz * se, ozT = -oy * se + oz * ce;
      const bq = ox * dx + oyT * ry + ozT * rz, cq = ox * ox + oyT * oyT + ozT * ozT - R * R, disc = bq * bq - cq; let col;
      if (disc > 0) { const t = -bq - Math.sqrt(disc), px = ox + t * dx, py = oyT + t * ry, pz = ozT + t * rz; let acc = [0, 0, 0]; const S = rough ? 6 : 1;
        for (let s = 0; s < S; s++) { let nx = px / R, ny = py / R, nz = pz / R; if (rough) { nx += rough * (rnd(i * 7.1 + j * 3.3 + s) - 0.5); ny += rough * (rnd(i * 1.7 + j * 9.1 + s * 2) - 0.5); nz += rough * (rnd(i * 4.3 + j * 5.7 + s * 3) - 0.5); const n = Math.hypot(nx, ny, nz); nx /= n; ny /= n; nz /= n; }
          const dn = dx * nx + ry * ny + rz * nz, qx = dx - 2 * dn * nx, qy = ry - 2 * dn * ny, qz = rz - 2 * dn * nz, e = env(qx, qy, qz), fres = refl + (1 - refl) * Math.pow(1 + dn, 5);
          acc[0] += e[0] * tint[0] * fres; acc[1] += e[1] * tint[1] * fres; acc[2] += e[2] * tint[2] * fres; }
        col = acc.map((v) => v / S);
        const ndl = Math.max(0, (px * 0.4 + py * 0.7 - pz * 0.6) / R); col = col.map((v) => v + 0.6 * Math.pow(ndl, 60)); // highlight from the ceiling light
      } else { const e = env(dx, ry, rz); col = e.map((v) => v * 0.55); }
      const k = (j * LW + i) * 4; d[k] = Math.min(255, col[0] * 255); d[k + 1] = Math.min(255, col[1] * 255); d[k + 2] = Math.min(255, col[2] * 255); d[k + 3] = 255; }
    oc.putImageData(img, 0, 0); const c = st.ctx; c.imageSmoothingEnabled = true; c.drawImage(off, 0, 0, st.W, st.H);
    const top = (LH / 2 - sc * R / Math.sqrt(4 - R * R)) * st.H / LH; c.fillStyle = "rgba(200,200,210,0.9)"; c.fillRect(st.W / 2 - 2, 0, 4, Math.max(0, top + 3));
    st.hud.textContent = "";
  }
  st.cv.addEventListener("pointerdown", (e) => { x0 = [e.clientX, e.clientY]; a0 = az; e0 = el2; st.cv.setPointerCapture(e.pointerId); });
  st.cv.addEventListener("pointermove", (e) => { if (!x0) return; az = a0 + (e.clientX - x0[0]) * 0.01; el2 = Math.max(-0.4, Math.min(0.6, e0 + (e.clientY - x0[1]) * 0.005)); dirty = true; });
  st.cv.addEventListener("pointerup", () => (x0 = null));
  ready = true;
  const tick = () => { if (dirty) { dirty = false; render(); } requestAnimationFrame(tick); }; requestAnimationFrame(tick);
}
