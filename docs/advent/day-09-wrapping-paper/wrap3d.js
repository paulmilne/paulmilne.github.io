// Gift-wrapping in 3D. A box can be wrapped with flat paper because its curvature is concentrated at the corners;
// a bottle cannot, because its shoulder curves both ways (positive Gaussian curvature) and its neck flares like a saddle
// (negative). Paper bends but does not stretch, and by Gauss's Theorema Egregium bending cannot change Gaussian curvature.
import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js";
import { C, el, shell, bar, button, choice, loop, out, hint } from "../toylib.js";

const G = (1 + Math.sqrt(5)) / 2;
// ---------- Penrose wrapping paper as a texture ----------
// The colourway follows the one chosen on the tiling above: toy.js announces it with a "penrose-palette" event.
let paperTex = null, paperCanvas = null, paperTris = null;
const DEFAULT_PAL = ["#c0392b", "#1e7a4f", "#f4e7c5"];
function paint(pal) {
  const [c0, c1, line] = pal, N = paperCanvas.width, c = paperCanvas.getContext("2d"), half = 0.7, s = N / (2 * half);
  const X = (p) => (p[0] + half) * s, Y = (p) => (p[1] + half) * s;
  c.fillStyle = line; c.fillRect(0, 0, N, N);
  for (const [col, A, B, Cc] of paperTris) { c.fillStyle = c.strokeStyle = col ? c1 : c0; c.lineWidth = 1; c.beginPath(); c.moveTo(X(A), Y(A)); c.lineTo(X(B), Y(B)); c.lineTo(X(Cc), Y(Cc)); c.closePath(); c.fill(); c.stroke(); }
  c.strokeStyle = line; c.lineWidth = 3; c.lineJoin = "round"; for (const [, A, B, Cc] of paperTris) { c.beginPath(); c.moveTo(X(Cc), Y(Cc)); c.lineTo(X(A), Y(A)); c.lineTo(X(B), Y(B)); c.stroke(); }
  if (paperTex) paperTex.needsUpdate = true;
}
function penroseTexture() {
  if (paperTex) return paperTex;
  const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, k) => [a[0] * k, a[1] * k];
  let T = []; for (let i = 0; i < 10; i++) { let B = [Math.cos((2 * i - 1) * Math.PI / 10), Math.sin((2 * i - 1) * Math.PI / 10)], Cc = [Math.cos((2 * i + 1) * Math.PI / 10), Math.sin((2 * i + 1) * Math.PI / 10)]; if (i % 2 === 0) [B, Cc] = [Cc, B]; T.push([0, [0, 0], B, Cc]); }
  for (let k = 0; k < 7; k++) { const R = []; for (const [c, A, B, Cc] of T) {
    if (c === 0) { const P = add(A, mul(sub(B, A), 1 / G)); R.push([0, Cc, P, B], [1, P, Cc, A]); }
    else { const Q = add(B, mul(sub(A, B), 1 / G)), Rr = add(B, mul(sub(Cc, B), 1 / G)); R.push([1, Rr, Cc, A], [1, Q, Rr, B], [0, Rr, Q, A]); } } T = R; }
  paperTris = T; paperCanvas = document.createElement("canvas"); paperCanvas.width = paperCanvas.height = 2048;
  paint(window.__penrosePal || DEFAULT_PAL);
  paperTex = new THREE.CanvasTexture(paperCanvas); paperTex.colorSpace = THREE.SRGBColorSpace; paperTex.anisotropy = 8; paperTex.wrapS = paperTex.wrapT = THREE.MirroredRepeatWrapping;
  window.addEventListener("penrose-palette", (e) => paint(e.detail));
  return paperTex;
}
const PAPER = 3.6; // the texture spans 3.6 units of paper

// ---------- a small 3D stage: renderer, camera with drag-to-orbit and scroll-to-zoom ----------
function scene3d(w, aspect, camDist, target) {
  const box = el("div", "av-stage"); box.style.position = "relative"; w.append(box);
  const renderer = new THREE.WebGLRenderer({ antialias: true }); renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  box.append(renderer.domElement); renderer.domElement.style.cssText = "width:100%;display:block;border-radius:8px;touch-action:none;cursor:grab";
  const scene = new THREE.Scene(); scene.background = new THREE.Color(C.night);
  const cam = new THREE.PerspectiveCamera(35, 1 / aspect, 0.05, 100);
  scene.add(new THREE.HemisphereLight(0xdde8ff, 0x3a2a20, 1.1));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(3, 6, 4); scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffd9a0, 0.5); fill.position.set(-4, 2, -3); scene.add(fill);
  const v = { az: 0.7, el: 0.5, d: camDist, idle: 0 };
  const place = () => { cam.position.set(target.x + v.d * Math.cos(v.el) * Math.sin(v.az), target.y + v.d * Math.sin(v.el), target.z + v.d * Math.cos(v.el) * Math.cos(v.az)); cam.lookAt(target); };
  const fit = () => { const W = box.clientWidth || 700, H = Math.round(W * aspect); renderer.setSize(W, H, false); renderer.domElement.style.height = H + "px"; cam.aspect = W / H; cam.updateProjectionMatrix(); };
  fit(); if (typeof ResizeObserver !== "undefined") new ResizeObserver(fit).observe(box);
  let p0 = null; const cv = renderer.domElement;
  cv.addEventListener("pointerdown", (e) => { p0 = [e.clientX, e.clientY, v.az, v.el]; try { cv.setPointerCapture(e.pointerId); } catch (_) {} cv.style.cursor = "grabbing"; });
  cv.addEventListener("pointermove", (e) => { if (!p0) return; v.az = p0[2] - (e.clientX - p0[0]) * 0.008; v.el = Math.max(-0.2, Math.min(1.45, p0[3] + (e.clientY - p0[1]) * 0.006)); v.idle = 0; });
  cv.addEventListener("pointerup", () => { p0 = null; cv.style.cursor = "grab"; });
  cv.addEventListener("wheel", (e) => { e.preventDefault(); v.d = Math.max(camDist * 0.4, Math.min(camDist * 2.5, v.d * Math.exp(e.deltaY * 0.001))); v.idle = 0; }, { passive: false });
  const render = (dt, spin) => { v.idle += dt; if (spin && !p0 && v.idle > 2) v.az += dt * 0.25; place(); renderer.render(scene, cam); };
  return { box, scene, render, v };
}
const ease = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const seg = (t, a, b) => ease((t - a) / (b - a));

// ---------- 1. wrapping a box ----------
export function mountBox(host) {
  const w = shell(host);
  const S = scene3d(w, 0.6, 5.4, new THREE.Vector3(0, 0.3, -0.35));
  const b = bar(w);
  hint(w, "Drag to look around, scroll to zoom. The paper uses the colourway chosen on the tiling above. It is cut to the box's net: one piece for each face, joined along the fold lines, so the pattern runs unbroken round the edges.");
  const Wb = 1.6, Db = 1.1, Hb = 0.7, tex = penroseTexture();
  const front = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.55, side: THREE.BackSide });   // the patterned side faces down to start with
  const back = new THREE.MeshStandardMaterial({ color: 0xf7f4ee, roughness: 0.9, side: THREE.FrontSide });
  // a face of the net: rectangle in the group's local frame, with UVs taken from where it lies on the flat sheet
  function face(x0, x1, z0, z1, ux, uz) {
    const g = new THREE.BufferGeometry(), P = [x0, 0, z0, x1, 0, z0, x1, 0, z1, x0, 0, z1];
    const uv = [[x0, z0], [x1, z0], [x1, z1], [x0, z1]].flatMap(([x, z]) => [0.5 + (x + ux) / PAPER, 0.5 + (z + uz) / PAPER]);
    g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex([0, 2, 1, 0, 3, 2]); g.computeVertexNormals();
    const m = new THREE.Group(); m.add(new THREE.Mesh(g, front), new THREE.Mesh(g, back)); return m;
  }
  const vOff = Db / 2;    // centre the net's long axis on the texture
  const root = new THREE.Group(); S.scene.add(root);
  const sheet = new THREE.Group(); root.add(sheet);
  sheet.add(face(-Wb / 2, Wb / 2, -Db / 2, Db / 2, 0, vOff));
  const fr = new THREE.Group(); fr.position.set(0, 0, Db / 2); fr.add(face(-Wb / 2, Wb / 2, 0, Hb, 0, Db / 2 + vOff)); sheet.add(fr);
  const bk = new THREE.Group(); bk.position.set(0, 0, -Db / 2); bk.add(face(-Wb / 2, Wb / 2, -Hb, 0, 0, -Db / 2 + vOff)); sheet.add(bk);
  const lf = new THREE.Group(); lf.position.set(-Wb / 2, 0, 0); lf.add(face(-Hb, 0, -Db / 2, Db / 2, -Wb / 2, vOff)); sheet.add(lf);
  const rt = new THREE.Group(); rt.position.set(Wb / 2, 0, 0); rt.add(face(0, Hb, -Db / 2, Db / 2, Wb / 2, vOff)); sheet.add(rt);
  const tp = new THREE.Group(); tp.position.set(0, 0, -Hb); tp.add(face(-Wb / 2, Wb / 2, -Db, 0, 0, -Db / 2 - Hb + vOff)); bk.add(tp);
  const card = new THREE.Mesh(new THREE.BoxGeometry(Wb * 0.985, Hb * 0.985, Db * 0.985), new THREE.MeshStandardMaterial({ color: 0xb98a55, roughness: 0.95 }));
  root.add(card);
  const red = new THREE.MeshStandardMaterial({ color: 0xc8102e, roughness: 0.4, metalness: 0.1 });
  const ribbon = new THREE.Group(); ribbon.add(new THREE.Mesh(new THREE.BoxGeometry(Wb + 0.03, Hb + 0.03, 0.14), red), new THREE.Mesh(new THREE.BoxGeometry(0.14, Hb + 0.03, Db + 0.03), red));
  for (const s of [-1, 1]) { const loopM = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.035, 12, 32), red); loopM.scale.set(1, 0.55, 1); loopM.rotation.set(Math.PI / 2, 0, s * 0.5); loopM.position.set(s * 0.15, Hb / 2 + 0.06, 0); ribbon.add(loopM); }
  ribbon.position.y = Hb / 2; root.add(ribbon);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(3.2, 48), new THREE.MeshStandardMaterial({ color: 0x14284a, roughness: 1 })); floor.rotation.x = -Math.PI / 2; floor.position.y = -0.01; S.scene.add(floor);

  let t = 0, playing = true;
  const slider = el("input"); slider.type = "range"; slider.min = 0; slider.max = 1000; slider.value = 0; slider.style.cssText = "flex:1;min-width:140px";
  const pb = button(b, "⏸ Pause", () => { playing = !playing; pb.textContent = playing ? "⏸ Pause" : "▶ Play"; });
  button(b, "Wrap again", () => { t = 0; playing = true; pb.textContent = "⏸ Pause"; });
  b.append(slider); slider.oninput = () => { t = slider.value / 1000; playing = false; pb.textContent = "▶ Play"; };
  const o = out(w);
  function pose() {
    // 0–0.15 turn the paper over; 0.15–0.25 the box drops on; then the flaps fold up and the top folds over
    const flip = seg(t, 0.02, 0.15); sheet.rotation.z = Math.PI * (1 - flip); sheet.position.y = 1.7 * Math.sin(Math.PI * flip);
    const drop = seg(t, 0.17, 0.27); card.visible = t > 0.16; card.position.y = Hb / 2 + 1.6 * (1 - drop) + 0.004;
    const q = Math.PI / 2;
    fr.rotation.x = -q * seg(t, 0.3, 0.42); bk.rotation.x = q * seg(t, 0.36, 0.48);
    lf.rotation.z = -q * seg(t, 0.5, 0.62); rt.rotation.z = q * seg(t, 0.56, 0.68);
    tp.rotation.x = q * seg(t, 0.72, 0.88);
    const rb = seg(t, 0.92, 1); ribbon.visible = rb > 0; ribbon.scale.setScalar(0.6 + 0.4 * rb);
    o.innerHTML = t < 0.16 ? "Turn the paper patterned side down…" : t < 0.3 ? "…put the box in the middle…" : t < 0.7 ? "…fold the sides up: each flap only bends along a straight line, so the paper never stretches…" : t < 0.92 ? "…and fold the lid over. Every face is flat; all the box's curvature sits in its eight corners." : "Wrapped, with the pattern unbroken across every fold.";
  }
  loop(S.box, (dt) => { if (playing) { t = Math.min(1, t + dt / 10); slider.value = Math.round(t * 1000); if (t >= 1) { playing = false; pb.textContent = "▶ Play"; } } pose(); S.render(dt, true); });
}

// ---------- 2. why a bottle cannot be wrapped ----------
// bottle profile r(z), as a list of points from the centre of the base round to the centre of the top
function bottleProfile() {
  const P = [[0, 0]];
  for (let i = 0; i <= 12; i++) { const a = -Math.PI / 2 + (Math.PI / 2) * i / 12; P.push([0.42 + 0.08 * Math.cos(a), 0.08 + 0.08 * Math.sin(a)]); }  // rounded base edge
  for (let z = 0.12; z < 1.25; z += 0.06) P.push([0.5, z]);                                                   // body
  for (let i = 0; i <= 40; i++) { const s = i / 40, z = 1.25 + 0.5 * s; P.push([0.16 + 0.34 * (1 + Math.cos(Math.PI * s)) / 2, z]); } // shoulder, then flare into the neck
  for (let z = 1.8; z < 2.25; z += 0.05) P.push([0.16, z]);                                                  // neck
  for (let i = 0; i <= 10; i++) { const a = Math.PI * i / 10; P.push([0.16 + 0.03 * Math.sin(a), 2.25 + 0.07 * i / 10]); }  // lip
  P.push([0.1, 2.32], [0, 2.32]);
  return P;
}
const rOf = (z) => z < 0.08 ? 0.42 + Math.sqrt(Math.max(0, 0.0064 - (0.08 - z) ** 2)) : z < 1.25 ? 0.5 : z < 1.75 ? 0.16 + 0.34 * (1 + Math.cos(Math.PI * (z - 1.25) / 0.5)) / 2 : 0.16;
// Gaussian curvature of a surface of revolution with profile (r(t), z(t))
function curvatures(P) {
  return P.map((p, i) => {
    if (i === 0 || i === P.length - 1) return 0;
    const [r0, z0] = P[i - 1], [r1, z1] = p, [r2, z2] = P[i + 1];
    const h1 = Math.hypot(r1 - r0, z1 - z0) || 1e-6, h2 = Math.hypot(r2 - r1, z2 - z1) || 1e-6;
    const rp = (r2 - r0) / (h1 + h2), zp = (z2 - z0) / (h1 + h2), rpp = 2 * ((r2 - r1) / h2 - (r1 - r0) / h1) / (h1 + h2), zpp = 2 * ((z2 - z1) / h2 - (z1 - z0) / h1) / (h1 + h2);
    if (r1 < 1e-3) return 0; return zp * (rp * zpp - rpp * zp) / (r1 * (rp * rp + zp * zp) ** 2);
  });
}
function kColour(K) {
  const s = Math.sign(K) * Math.min(1, Math.sqrt(Math.abs(K) / 8)), base = [0.93, 0.93, 0.9];
  const hot = [0.95, 0.35, 0.15], cold = [0.2, 0.45, 0.95];
  return s >= 0 ? base.map((b, i) => b + (hot[i] - b) * s) : base.map((b, i) => b + (cold[i] - b) * -s);
}
export function mountBottle(host) {
  const w = shell(host);
  const S = scene3d(w, 0.68, 6.0, new THREE.Vector3(0, 1.05, 0));
  S.v.el = 0.25;
  const b = bar(w);
  hint(w, "Drag to look around, scroll to zoom. Orange: curved both ways, like a sphere (positive curvature). Blue: curved opposite ways, like a saddle (negative). White: flat in at least one direction (zero), where paper can lie smoothly.");
  const P = bottleProfile(), K = curvatures(P), segs = 96;
  const lathe = new THREE.LatheGeometry(P.map(([r, z]) => new THREE.Vector2(r, z)), segs);
  const cols = []; for (let i = 0; i <= segs; i++) for (let j = 0; j < P.length; j++) cols.push(...kColour(K[j]));
  lathe.setAttribute("color", new THREE.Float32BufferAttribute(cols, 3));
  const glass = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.35, metalness: 0.05, side: THREE.DoubleSide });
  S.scene.add(new THREE.Mesh(lathe, glass));
  const floor = new THREE.Mesh(new THREE.CircleGeometry(2.6, 48), new THREE.MeshStandardMaterial({ color: 0x14284a, roughness: 1 })); floor.rotation.x = -Math.PI / 2; floor.position.y = -0.005; S.scene.add(floor);

  // The paper: a tube cut from flat paper as wide as the body's circumference. Where the bottle is narrower, the spare
  // paper must go somewhere, so it folds into pleats; across the saddle-shaped flare it cannot follow the surface in,
  // so it is pulled taut over it in a straight line, leaving a gap.
  const Z0 = 0.0, Z1 = 2.2, NZ = 140, NT = 432, NP = 9, R0 = 0.506, C0 = 2 * Math.PI * R0;
  const pleat = (th) => { const x = (NP * th / (2 * Math.PI)) % 1; return 1 - Math.abs(2 * x - 1); };  // crisp triangular pleats, 0 at the creases' inner edge
  const zs = [], rs = [];
  for (let i = 0; i <= NZ; i++) { const z = Z0 + (Z1 - Z0) * i / NZ; zs.push(z); rs.push(rOf(z) + 0.006); }
  // least concave majorant over the shoulder and flare: paper pulled taut from the shoulder to the neck
  { const a = zs.findIndex((z) => z >= 1.25), bq = zs.findIndex((z) => z >= 1.95); let best = a;
    // find the tangent point: the shoulder point from which the straight line to the neck point stays above the profile
    for (let i = a; i < bq; i++) { const sl = (rs[bq] - rs[i]) / (zs[bq] - zs[i]); let ok = true; for (let j = i + 1; j < bq; j++) if (rs[i] + sl * (zs[j] - zs[i]) < rs[j] - 1e-9) { ok = false; break; } if (ok) { best = i; break; } }
    const sl = (rs[bq] - rs[best]) / (zs[bq] - zs[best]); for (let j = best + 1; j < bq; j++) rs[j] = Math.max(rs[j], rs[best] + sl * (zs[j] - zs[best])); }
  // pleat depth on each ring so that the ring's length matches the paper's width
  const perim = (r, A) => { let L = 0, px = r, py = 0; for (let k = 1; k <= 720; k++) { const th = 2 * Math.PI * k / 720, rr = r + A * pleat(th), x = rr * Math.cos(th), y = rr * Math.sin(th); L += Math.hypot(x - px, y - py); px = x; py = y; } return L; };
  const amp = rs.map((r) => { if (2 * Math.PI * r >= C0) return 0; let lo = 0, hi = 0.5; for (let k = 0; k < 30; k++) { const m = (lo + hi) / 2; if (perim(r, m) < C0) lo = m; else hi = m; } return lo; });
  const pos = [], uv = [], idx = []; let vacc = 0;
  for (let i = 0; i <= NZ; i++) {
    if (i) vacc += Math.hypot(zs[i] - zs[i - 1], rs[i] - rs[i - 1]);
    let L = 0, px = 0, py = 0;
    for (let k = 0; k <= NT; k++) { const th = 2 * Math.PI * k / NT, rr = rs[i] + amp[i] * pleat(th), x = rr * Math.cos(th), y = rr * Math.sin(th);
      if (k) L += Math.hypot(x - px, y - py); px = x; py = y; pos.push(x, zs[i], y); uv.push(0.5 + (L - C0 / 2) / PAPER, 0.3 + vacc / PAPER); }
  }
  // two index buffers: the whole tube, and a cut-away with a quarter of the paper removed so the gap underneath shows
  const idxCut = [], k0 = Math.round(NT * 0.125), k1 = Math.round(NT * 0.375);
  for (let i = 0; i < NZ; i++) for (let k = 0; k < NT; k++) { const a = i * (NT + 1) + k, c = a + NT + 1; idx.push(a, a + 1, c, a + 1, c + 1, c); if (k < k0 || k >= k1) idxCut.push(a, a + 1, c, a + 1, c + 1, c); }
  const perRing = NT * 6, perRingCut = (NT - (k1 - k0)) * 6;
  const sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); sg.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); sg.setIndex(idx); sg.computeVertexNormals(); const fullIdx = sg.getIndex(), cutIdx = new THREE.Uint32BufferAttribute(idxCut, 1);
  const sheath = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ map: penroseTexture(), roughness: 0.6, side: THREE.DoubleSide })); S.scene.add(sheath);
  const red = new THREE.MeshStandardMaterial({ color: 0xc8102e, roughness: 0.4 });
  const iz = zs.findIndex((z) => z >= 2.0), tie = new THREE.Mesh(new THREE.TorusGeometry(rs[iz] + amp[iz] + 0.02, 0.028, 12, 64), red); tie.rotation.x = Math.PI / 2; tie.position.y = 2.0; S.scene.add(tie);

  let mode = "curv", t = 0, cut = false;
  const o = out(w);
  const mb = choice(b, [["curv", "Curvature"], ["wrap", "Wrap it"]], "curv", (v) => { mode = v; t = 0; });
  const cb = button(b, "Cut away", () => { cut = !cut; cb.classList.toggle("on", cut); sg.setIndex(cut ? cutIdx : fullIdx); if (mode !== "wrap") mb[1].click(); });
  function update(dt) {
    if (mode === "wrap") t = Math.min(1, t + dt / 7);
    const k = Math.round(NZ * (mode === "wrap" ? t : 0)); sheath.visible = k > 0; sg.setDrawRange(0, k * (cut ? perRingCut : perRing)); tie.visible = mode === "wrap" && t >= 1;
    o.innerHTML = mode === "curv"
      ? "The body is a cylinder, curved in only one direction, so its Gaussian curvature is zero (white): paper rolls round it perfectly. The shoulder is dome-like (orange) and the flare into the neck is saddle-shaped (blue). Flat paper cannot lie on either without crumpling or stretching."
      : t < 0.55 ? "On the body the paper sits perfectly smoothly…" : t < 1 ? "…but above the shoulder the bottle gets narrower and the spare paper folds into pleats, and across the saddle it can only stretch tight in a straight line, leaving a gap." : "Pleats where the bottle narrows, a gap over the saddle, and a ribbon to hide the mess. Press <i>Cut away</i> to see the gap under the paper.";
  }
  loop(S.box, (dt) => { update(dt); S.render(dt, true); });
}
