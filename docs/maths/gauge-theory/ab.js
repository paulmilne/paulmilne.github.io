// The Aharonov–Bohm effect: electrons pass either side of a thin solenoid. Outside it the magnetic field is zero,
// but the two paths enclose the flux, and the interference pattern shifts by the holonomy e^{ieΦ/ħ}.
export function mount(host, {htl}) {
  const FL = [[0, "0"], [0.25, "¼"], [0.5, "½"], [0.75, "¾"], [1, "1"]];
  let flux = 0, shown = 0, raf, seen = false;
  const root = htl.html`<div class="gt-panel"><div class="gt-btns"><span class="gt-lab">Flux through the solenoid, in flux quanta h/e:</span></div><canvas class="gt-cv"></canvas><div class="gt-note"></div></div>`;
  const btns = root.querySelector(".gt-btns"), cv = root.querySelector("canvas"), note = root.querySelector(".gt-note");
  const bs = FL.map(([f, lab]) => { const b = htl.html`<button class="gt-b">${lab}</button>`; b.onclick = () => { flux = f; upd(); }; btns.append(b); return b; });
  function upd() {
    bs.forEach((b, i) => b.classList.toggle("on", FL[i][0] === flux));
    const deg = Math.round(flux * 360);
    note.innerHTML = `Phase difference between the two paths: <b>${deg}°</b>${flux === 1 ? " = 360°, the same as none" : ""}. The field is zero everywhere the electrons go; what they detect is the holonomy round the loop, the group element e<sup>iθ</sup> with θ = 2π × flux. ${flux === 1 ? "One whole flux quantum gives back the original pattern: the phase lives in the circle group U(1), so only θ mod 360° is visible." : ""}`;
  }
  function draw() {
    if (!root.isConnected) { if (seen) return; raf = requestAnimationFrame(draw); return; } seen = true;
    shown += (flux - shown) * 0.12;
    const W = cv.clientWidth || 600, H = Math.round(Math.min(300, W * 0.5)), dpr = window.devicePixelRatio || 1;
    if (cv.width !== W * dpr || cv.height !== H * dpr) { cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + "px"; }
    const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
    const sx = 30, cy = H / 2, slitX = W * 0.32, screenX = W * 0.68;
    // source, barrier with two slits, solenoid between them, screen
    c.fillStyle = "#264653"; c.beginPath(); c.arc(sx, cy, 7, 0, 7); c.fill();
    c.fillStyle = "#888"; c.fillRect(slitX - 3, 10, 6, cy - 40); c.fillRect(slitX - 3, cy - 28, 6, 56); c.fillRect(slitX - 3, cy + 40, 6, H - cy - 50);
    const sol = slitX + 48; c.fillStyle = "#e9c46a"; c.beginPath(); c.arc(sol, cy, 9, 0, 7); c.fill(); c.strokeStyle = "#c9a227"; c.stroke();
    c.fillStyle = "#555"; c.font = "11px system-ui"; c.textAlign = "left"; c.fillText("solenoid", sol + 14, cy - 2); c.fillText("(B = 0 outside)", sol + 14, cy + 12); c.textAlign = "center";
    c.strokeStyle = "#2a9d8f"; c.lineWidth = 2; c.setLineDash([5, 4]);
    [[cy - 34, -1], [cy + 34, 1]].forEach(([y]) => { c.beginPath(); c.moveTo(sx, cy); c.lineTo(slitX, y); c.quadraticCurveTo(sol + 20, y, screenX, cy); c.stroke(); });
    c.setLineDash([]);
    // fringes on the screen
    const sw = 18; for (let y = 8; y < H - 8; y++) { const u = (y - cy) / (H / 2), I = Math.cos(Math.PI * (u * 5) + Math.PI * shown) ** 2 * Math.exp(-u * u * 1.2);
      c.fillStyle = `rgba(231,111,81,${I.toFixed(3)})`; c.fillRect(screenX, y, sw, 1); }
    c.strokeStyle = "#999"; c.lineWidth = 1; c.strokeRect(screenX, 8, sw, H - 16);
    // intensity curve
    const gx = screenX + sw + 14, gw = W - gx - 10; c.strokeStyle = "#e76f51"; c.lineWidth = 2; c.beginPath();
    for (let y = 8; y < H - 16; y++) { const u = (y - cy) / (H / 2), I = Math.cos(Math.PI * (u * 5) + Math.PI * shown) ** 2 * Math.exp(-u * u * 1.2); const X = gx + I * gw; y === 8 ? c.moveTo(X, y) : c.lineTo(X, y); } c.stroke();
    c.strokeStyle = "#bbb"; c.setLineDash([3, 3]); c.beginPath();
    for (let y = 8; y < H - 16; y++) { const u = (y - cy) / (H / 2), I = Math.cos(Math.PI * (u * 5)) ** 2 * Math.exp(-u * u * 1.2); const X = gx + I * gw; y === 8 ? c.moveTo(X, y) : c.lineTo(X, y); } c.stroke(); c.setLineDash([]);
    c.fillStyle = "#555"; c.textAlign = "right"; c.fillText("screen", screenX - 4, 20); c.textAlign = "left"; c.fillText("intensity (grey dashed: no flux)", gx, H - 2);
    raf = requestAnimationFrame(draw);
  }
  host.append(root); upd(); draw();
}
