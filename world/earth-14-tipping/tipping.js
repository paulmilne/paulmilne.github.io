// Modelling the Earth, Part 14: a ball in a landscape. Tilt it, shake it, or slide it, and see what makes it tip.
const DATA = {"mu_c":0.3849001794597505};

export function mount(host) {
  const css = `
  .tp{font:14px/1.4 system-ui,sans-serif;max-width:760px;user-select:none;-webkit-user-select:none}
  .tp .bar{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
  .tp button{font:13px system-ui,sans-serif;padding:5px 10px;border:1px solid #bbb;border-radius:6px;background:#f7f7f7;cursor:pointer;touch-action:none}
  .tp button.on,.tp button:active{background:#1f5f8b;color:#fff;border-color:#1f5f8b}
  .tp .lab{align-self:center;color:#555;font-size:12px;margin-left:4px}
  .tp .row{display:grid;grid-template-columns:1.2fr 1fr;gap:6px}
  .tp canvas{display:block;width:100%;border:1px solid #ddd;border-radius:6px;background:#fff}
  .tp .read{font-size:13px;margin:6px 0;color:#222;min-height:2.8em}
  .tp .read b{font-variant-numeric:tabular-nums}`;
  host.innerHTML = `<style>${css}</style><div class="tp">
   <div class="bar"><span class="lab">tilt:</span><button data-h="-1">Hold: tilt left</button><button data-h="1">Hold: tilt right</button>
    <span class="lab">shake:</span><button data-n="0" class="on">none</button><button data-n="0.25">gentle</button><button data-n="0.5">strong</button></div>
   <div class="bar"><span class="lab">or slide the valley:</span><button data-r="0.8">slowly</button><button data-r="1.6">quickly</button><button data-a="reset">Reset</button></div>
   <div class="row"><canvas class="land" width="420" height="300"></canvas><canvas class="hist" width="340" height="300"></canvas></div>
   <div class="read"></div>
  </div>`;
  const root = host.querySelector('.tp'), cl = root.querySelector('.land'), ch = root.querySelector('.hist'), rd = root.querySelector('.read');
  const gl = cl.getContext('2d'), gh = ch.getContext('2d'), MUC = DATA.mu_c;
  let mode = 'tilt', mu = -0.2, x = -1.1, hold = 0, sig = 0, lam = 0, lamT = 0, rate = 0, t = 0, hist = [], prev = [];
  const randn = () => { let u = 0; while (!u) u = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * Math.random()); };
  const LMAX = 3;
  // potentials: tilt mode V = x^4/4 - x^2/2 - mu x; slide mode V = -(x+lam)^3/3 + (x+lam), valley at x = -lam-1
  const Vt = (x) => x ** 4 / 4 - x * x / 2 - mu * x;
  const Vs = (x) => -((x + lam) ** 3) / 3 + (x + lam);
  function step(dt) {
    if (mode === 'tilt') {
      mu = Math.max(-0.7, Math.min(0.7, mu + hold * 0.004));
      for (let k = 0; k < 10; k++) x += dt / 10 * (-(x ** 3) + x + mu) + sig * Math.sqrt(dt / 10) * randn();
    } else {
      for (let k = 0; k < 10; k++) {
        lamT += dt / 10; lam = LMAX / 2 * (Math.tanh(LMAX * rate * lamT / 2) + 1);
        x += dt / 10 * ((x + lam) ** 2 - 1); if (x + lam > 4) x = 4 - lam;
      }
    }
    t += dt; hist.push(mode === 'tilt' ? [mu, x] : [lam, x + lam + 1]); if (hist.length > (mode === 'tilt' ? 1500 : 6000)) hist.shift();
  }
  function drawLand() {
    const W = cl.width, H = cl.height; gl.clearRect(0, 0, W, H);
    const X0 = mode === 'tilt' ? -1.9 : -5.2, X1 = mode === 'tilt' ? 1.9 : 2.2, V = mode === 'tilt' ? Vt : Vs;
    const ys = []; for (let i = 0; i <= 200; i++) { const xx = X0 + (X1 - X0) * i / 200; ys.push(V(xx)); }
    const ref = mode === 'tilt' ? [-1.2, 1.0] : [-1.8, 1.5], sx = xx => 20 + (W - 40) * (xx - X0) / (X1 - X0), sy = v => H - 40 - (H - 80) * (v - ref[0]) / (ref[1] - ref[0]);
    gl.fillStyle = '#e8eef4'; gl.beginPath(); gl.moveTo(sx(X0), H);
    ys.forEach((v, i) => gl.lineTo(sx(X0 + (X1 - X0) * i / 200), sy(Math.min(ref[1] + 1, v)))); gl.lineTo(sx(X1), H); gl.fill();
    gl.strokeStyle = '#1f5f8b'; gl.lineWidth = 2.5; gl.beginPath();
    ys.forEach((v, i) => { const px = sx(X0 + (X1 - X0) * i / 200), py = sy(Math.min(ref[1] + 1, v)); i ? gl.lineTo(px, py) : gl.moveTo(px, py); }); gl.stroke(); gl.lineWidth = 1;
    const bx = Math.max(X0, Math.min(X1, x)), by = Math.min(H - 12, sy(V(bx)) - 9); gl.fillStyle = '#c0392b'; gl.beginPath(); gl.arc(sx(bx), by, 9, 0, 7); gl.fill();
    gl.fillStyle = '#666'; gl.font = '11px system-ui';
    gl.fillText(mode === 'tilt' ? 'the landscape tilts with the forcing; the ball is the state of the system' : 'the valley slides left; can the ball keep up?', 10, 16);
    if (mode === 'tilt' && Math.abs(mu) > MUC) gl.fillText('one valley has vanished: the fold has been passed', 10, 32);
  }
  function drawHist() {
    const W = ch.width, H = ch.height, L = 36, R = W - 10, T = 20, B = H - 30; gh.clearRect(0, 0, W, H); gh.font = '11px system-ui'; gh.fillStyle = '#666';
    if (mode === 'tilt') {
      const xs = m => L + (R - L) * (m + 0.7) / 1.4, yv = v => B - (B - T) * (v + 1.8) / 3.6;
      for (const sgn of [-1, 1]) { gh.strokeStyle = sgn < 0 ? '#1f5f8b' : '#c0392b'; gh.lineWidth = 2; gh.beginPath(); let first = true;
        for (let m = -0.7; m <= 0.7; m += 0.005) { const rr = cubic(m).filter(v => sgn < 0 ? v < -0.57 : v > 0.57); if (!rr.length) { first = true; continue; } const v = sgn < 0 ? Math.min(...rr) : Math.max(...rr); first ? gh.moveTo(xs(m), yv(v)) : gh.lineTo(xs(m), yv(v)); first = false; } gh.stroke(); }
      gh.strokeStyle = '#999'; gh.setLineDash([4, 4]); gh.beginPath(); let f2 = true;
      for (let m = -MUC + 0.001; m <= MUC; m += 0.005) { const mid = cubic(m).filter(v => Math.abs(v) < 0.578)[0]; if (mid === undefined) continue; f2 ? gh.moveTo(xs(m), yv(mid)) : gh.lineTo(xs(m), yv(mid)); f2 = false; } gh.stroke(); gh.setLineDash([]);
      gh.lineWidth = 1; gh.strokeStyle = 'rgba(212,160,23,0.7)'; gh.beginPath(); hist.forEach(([m, v], i) => i ? gh.lineTo(xs(m), yv(v)) : gh.moveTo(xs(m), yv(v))); gh.stroke();
      gh.fillStyle = '#d4a017'; gh.beginPath(); gh.arc(xs(mu), yv(x), 4, 0, 7); gh.fill();
      gh.fillStyle = '#666'; gh.fillText('state against forcing (dashed: the ridge between valleys)', L, 12); gh.fillText('forcing →', R - 56, B + 22);
      for (const m of [-MUC, MUC]) { gh.strokeStyle = '#ccc'; gh.setLineDash([3, 3]); gh.beginPath(); gh.moveTo(xs(m), T); gh.lineTo(xs(m), B); gh.stroke(); gh.setLineDash([]); }
    } else {
      const xs = l => L + (R - L) * l / LMAX, yv = v => B - (B - T) * v / 3;
      gh.strokeStyle = '#ccc'; gh.setLineDash([3, 3]); gh.beginPath(); gh.moveTo(L, yv(2)); gh.lineTo(R, yv(2)); gh.stroke(); gh.setLineDash([]);
      gh.fillText('point of no return (the ridge)', L + 6, yv(2) - 4); gh.fillText('lag behind the valley floor', L, 12); gh.fillText('how far the valley has moved →', R - 170, B + 22);
      const line = (h, c, w) => { gh.strokeStyle = c; gh.lineWidth = w; gh.beginPath(); h.forEach(([l, y], i) => i ? gh.lineTo(xs(l), yv(Math.min(3, y))) : gh.moveTo(xs(l), yv(y))); gh.stroke(); gh.lineWidth = 1; };
      if (prev.length) line(prev, 'rgba(120,120,120,0.45)', 1.5);
      line(hist, '#c0392b', 2);
      gh.strokeStyle = '#999'; gh.beginPath(); gh.moveTo(L, B); gh.lineTo(R, B); gh.moveTo(L, T); gh.lineTo(L, B); gh.stroke();
    }
  }
  function cubic(m) {   // roots of v^3 - v - m = 0, i.e. the equilibria of dx/dt = -x^3 + x + m
    if (Math.abs(m) < MUC) { const a = 2 / Math.sqrt(3), th = Math.acos(3 * Math.sqrt(3) * m / 2) / 3; return [0, 1, 2].map(k => a * Math.cos(th - 2 * Math.PI * k / 3)); }
    return [realRoot(m)];
  }
  function realRoot(m) { let v = m > 0 ? 1.5 : -1.5; for (let i = 0; i < 30; i++) v -= (-(v ** 3) + v + m) / (-3 * v * v + 1); return v; }
  function read() {
    if (mode === 'tilt') {
      const side = x < 0 ? 'left' : 'right';
      rd.innerHTML = `Forcing <b>${mu.toFixed(3)}</b> (folds at ±${MUC.toFixed(3)}); the ball is in the <b>${side}</b> valley.${sig ? ` Shaking: ${sig === 0.25 ? 'gentle' : 'strong'}.` : ''}`;
    } else {
      const y = x + lam, tipped = y > 1;
      rd.innerHTML = `Valley moved <b>${lam.toFixed(2)}</b> of ${LMAX}; rate ${rate} (the threshold for this valley is 4/${LMAX} = ${(4 / LMAX).toFixed(2)}). ${tipped ? '<b>The ball has gone over the edge.</b>' : 'The ball is keeping up.'}`;
    }
  }
  root.querySelectorAll('[data-h]').forEach(b => {
    const on = e => { e.preventDefault(); if (mode !== 'tilt') { mode = 'tilt'; hist = []; mu = -0.2; x = -1.1; } hold = +b.dataset.h; b.classList.add('on'); };
    const off = () => { hold = 0; b.classList.remove('on'); };
    b.addEventListener('pointerdown', on); b.addEventListener('pointerup', off); b.addEventListener('pointerleave', off); b.addEventListener('pointercancel', off);
  });
  root.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b || b.dataset.h) return;
    if (b.dataset.n !== undefined) { sig = +b.dataset.n; if (mode !== 'tilt') { mode = 'tilt'; hist = []; mu = -0.2; x = -1.1; } }
    if (b.dataset.r) { if (mode === 'slide' && hist.length) prev = hist; mode = 'slide'; rate = +b.dataset.r; lamT = -5 / (LMAX * rate); lam = LMAX / 2 * (Math.tanh(LMAX * rate * lamT / 2) + 1); x = -1 - lam; hist = []; }
    if (b.dataset.a === 'reset') { mode = 'tilt'; mu = -0.2; x = -1.1; sig = 0; hist = []; prev = []; }
    root.querySelectorAll('[data-n]').forEach(z => z.classList.toggle('on', mode === 'tilt' && +z.dataset.n === sig));
    root.querySelectorAll('[data-r]').forEach(z => z.classList.toggle('on', mode === 'slide' && +z.dataset.r === rate));
  });
  function tick() {
    if (!host.isConnected) return;
    step(mode === 'tilt' ? 0.05 : 0.01); drawLand(); drawHist(); read(); requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}
