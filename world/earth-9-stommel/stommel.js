// Modelling the Earth, Part 9: pour fresh water into the northern box of Stommel's ocean and watch the overturning.
// Press and hold the buttons to change the freshwater input; the state moves on the bifurcation diagram.
const DATA = {"noise":0.05,"time_unit_years":79.0,"q0":20.0,"F_per_mu":2.143};

export function mount(host) {
  const css = `
  .st{font:14px/1.4 system-ui,sans-serif;max-width:760px;user-select:none;-webkit-user-select:none}
  .st .bar{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
  .st button{font:13px system-ui,sans-serif;padding:6px 12px;border:1px solid #bbb;border-radius:6px;background:#f7f7f7;cursor:pointer;touch-action:none}
  .st button.on,.st button:active{background:#1f5f8b;color:#fff;border-color:#1f5f8b}
  .st .row{display:grid;grid-template-columns:1fr 1fr;gap:6px}
  .st canvas{display:block;width:100%;border:1px solid #ddd;border-radius:6px;background:#fff}
  .st .read{font-size:13px;margin:6px 0;color:#222;min-height:2.8em}
  .st .read b{font-variant-numeric:tabular-nums}`;
  host.innerHTML = `<style>${css}</style><div class="st">
   <div class="bar">
    <button data-h="1">Hold: add fresh water</button><button data-h="-1">Hold: take it away</button>
    <button data-a="noise">Weather noise: off</button><button data-a="reset">Reset</button>
   </div>
   <div class="row"><canvas class="box" width="380" height="320"></canvas><canvas class="bif" width="380" height="320"></canvas></div>
   <div class="read"></div>
  </div>`;
  const root = host.querySelector('.st'), cb = root.querySelector('.box'), cf = root.querySelector('.bif'), rd = root.querySelector('.read');
  const gb = cb.getContext('2d'), gf = cf.getContext('2d');
  let mu = 0.1, y = (1 - Math.sqrt(1 - 0.4)) / 2, t = 0, hold = 0, noise = false, trail = [], flowPhase = 0;
  const randn = () => { let u = 0; while (!u) u = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * Math.random()); };
  const f = (y, mu) => mu - y * Math.abs(1 - y);

  // ---- bifurcation diagram ----
  const L = 46, R = 366, T = 20, B = 286, M1 = 0.4, xq = m => L + (R - L) * m / M1, yq = q => T + (B - T) * (1.1 - q) / 1.5;
  const bg = document.createElement('canvas'); bg.width = cf.width; bg.height = cf.height; const g = bg.getContext('2d');
  g.strokeStyle = '#ddd'; g.beginPath(); g.moveTo(L, yq(0)); g.lineTo(R, yq(0)); g.stroke();
  const branch = (fn, m0, m1, col, dash) => { g.strokeStyle = col; g.lineWidth = 2.4; g.setLineDash(dash); g.beginPath(); for (let m = m0, k = 0; m <= m1 + 1e-9; m += 0.002, k++) { const q = fn(m); k ? g.lineTo(xq(m), yq(q)) : g.moveTo(xq(m), yq(q)); } g.stroke(); g.setLineDash([]); };
  branch(m => (1 + Math.sqrt(1 - 4 * m)) / 2, 0, 0.25, '#1f5f8b', []);
  branch(m => (1 - Math.sqrt(1 - 4 * m)) / 2, 0, 0.25, '#999', [5, 4]);
  branch(m => 1 - (1 + Math.sqrt(1 + 4 * m)) / 2, 0, M1, '#c0392b', []);
  g.fillStyle = '#666'; g.font = '11px system-ui';
  for (const m of [0, 0.1, 0.2, 0.3, 0.4]) g.fillText(m.toFixed(1), xq(m) - 8, B + 16);
  for (const q of [-0.4, 0, 0.5, 1]) g.fillText(q, 14, yq(q) + 4);
  g.fillText('fresh water added μ →', R - 130, B + 30); g.fillText('overturning q/q₀', L, 12);
  g.fillText('strong (thermal)', xq(0.02), yq(1.06)); g.fillStyle = '#c0392b'; g.fillText('weak, reversed (haline)', xq(0.13), yq(-0.33));

  function drawBif() {
    gf.clearRect(0, 0, cf.width, cf.height); gf.drawImage(bg, 0, 0);
    gf.strokeStyle = 'rgba(212,160,23,0.7)'; gf.lineWidth = 1.2; gf.beginPath();
    trail.forEach(([m, q], i) => i ? gf.lineTo(xq(m), yq(q)) : gf.moveTo(xq(m), yq(q))); gf.stroke();
    gf.fillStyle = '#d4a017'; gf.beginPath(); gf.arc(xq(mu), yq(1 - y), 6, 0, 7); gf.fill();
  }

  // ---- the two boxes ----
  function drawBoxes() {
    const W = cb.width, H = cb.height, q = 1 - y, bx = [40, 210], by = 110, bw = 130, bh = 140;
    gb.clearRect(0, 0, W, H);
    // salinity contrast colours the polar box: fresher = lighter blue
    const sal = Math.max(0, Math.min(1, y / 1.6));
    gb.fillStyle = '#f6c48b'; gb.fillRect(bx[0], by, bw, bh);
    gb.fillStyle = `rgb(${Math.round(60 + 170 * sal)},${Math.round(120 + 110 * sal)},${Math.round(200 + 45 * sal)})`; gb.fillRect(bx[1], by, bw, bh);
    gb.fillStyle = '#333'; gb.font = '12px system-ui';
    gb.fillText('low latitudes', bx[0] + 22, by - 8); gb.fillText('high latitudes', bx[1] + 20, by - 8);
    gb.font = '11px system-ui'; gb.fillText('warm, salty', bx[0] + 30, by + bh / 2); gb.fillText(y > 0.8 ? 'cold, fresh' : 'cold', bx[1] + 40, by + bh / 2);
    // rain of fresh water
    const drops = Math.round(60 * mu); gb.strokeStyle = '#4a90d9'; gb.lineWidth = 1.5;
    for (let k = 0; k < drops; k++) { const x = bx[1] + 10 + ((k * 37 + Math.floor(t * 40)) % (bw - 20)), yy = 30 + ((k * 53 + t * 900) % 60); gb.beginPath(); gb.moveTo(x, yy); gb.lineTo(x - 2, yy + 8); gb.stroke(); }
    gb.fillStyle = '#4a90d9'; gb.fillText(`fresh water in: ${(mu * DATA.F_per_mu).toFixed(2)} Sv`, bx[1], 22);
    // overturning: surface flow at top, deep return at bottom; arrows and moving dots
    const w = Math.max(1, Math.abs(q) * 12), dir = Math.sign(q) || 1;
    gb.strokeStyle = q >= 0 ? '#1f5f8b' : '#c0392b'; gb.lineWidth = w;
    gb.beginPath(); gb.moveTo(bx[0] + bw - 6, by + 22); gb.lineTo(bx[1] + 6, by + 22); gb.stroke();
    gb.beginPath(); gb.moveTo(bx[1] + 6, by + bh - 22); gb.lineTo(bx[0] + bw - 6, by + bh - 22); gb.stroke();
    const head = (x, y, d) => { gb.fillStyle = gb.strokeStyle; gb.beginPath(); gb.moveTo(x, y); gb.lineTo(x - d * 12, y - 9); gb.lineTo(x - d * 12, y + 9); gb.fill(); };
    head(dir > 0 ? bx[1] + 10 : bx[0] + bw - 10, by + 22, dir); head(dir > 0 ? bx[0] + bw - 10 : bx[1] + 10, by + bh - 22, -dir);
    gb.fillStyle = '#333'; gb.font = '12px system-ui';
    gb.fillText(`overturning ${(q * DATA.q0).toFixed(1)} Sv`, 120, by + bh + 34);
    gb.font = '11px system-ui'; gb.fillStyle = '#666'; gb.fillText(q >= 0 ? 'sinking at high latitudes' : 'reversed: sinking at low latitudes', 110, by + bh + 52);
  }

  function step() {
    const dtm = 0.05;                                     // model time per frame (about 4 years)
    mu = Math.max(0, Math.min(M1, mu + hold * 0.0012));
    for (let k = 0; k < 5; k++) y += dtm / 5 * f(y, mu) + (noise ? DATA.noise * Math.sqrt(dtm / 5) * randn() : 0);
    t += dtm; trail.push([mu, 1 - y]); if (trail.length > 1500) trail.shift();
  }
  function read() {
    const q = 1 - y, stable = mu < 0.25 ? 'two stable states exist' : 'only the reversed state exists';
    rd.innerHTML = `Freshwater forcing μ = <b>${mu.toFixed(3)}</b> (${(mu * DATA.F_per_mu).toFixed(2)} Sv); overturning <b>${(q * DATA.q0).toFixed(1)} Sv</b>; ${stable}. ` +
      `Elapsed: ${Math.round(t * DATA.time_unit_years).toLocaleString()} years.`;
  }
  root.querySelectorAll('[data-h]').forEach(b => {
    const on = e => { e.preventDefault(); hold = +b.dataset.h; b.classList.add('on'); }, off = () => { hold = 0; b.classList.remove('on'); };
    b.addEventListener('pointerdown', on); b.addEventListener('pointerup', off); b.addEventListener('pointerleave', off); b.addEventListener('pointercancel', off);
  });
  root.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b || b.dataset.h) return;
    if (b.dataset.a === 'noise') { noise = !noise; b.textContent = 'Weather noise: ' + (noise ? 'on' : 'off'); b.classList.toggle('on', noise); }
    if (b.dataset.a === 'reset') { mu = 0.1; y = (1 - Math.sqrt(1 - 0.4)) / 2; t = 0; trail = []; }
  });
  function tick() {
    if (!host.isConnected) return;
    step(); drawBoxes(); drawBif(); read(); requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}
