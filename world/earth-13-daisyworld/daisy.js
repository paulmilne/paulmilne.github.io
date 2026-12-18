// Modelling the Earth, Part 13: Daisyworld. Brighten or dim the sun and watch the daisies hold the temperature.
const DATA = {"flux":917.0,"q":2060000000.0,"gamma":0.3,"ag":0.5,"topt":22.5,"k":0.003265};

export function mount(host) {
  const css = `
  .dw{font:14px/1.4 system-ui,sans-serif;max-width:760px;user-select:none;-webkit-user-select:none}
  .dw .bar{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
  .dw button{font:13px system-ui,sans-serif;padding:5px 10px;border:1px solid #bbb;border-radius:6px;background:#f7f7f7;cursor:pointer}
  .dw button.on{background:#1f5f8b;color:#fff;border-color:#1f5f8b}
  .dw .lab{align-self:center;color:#555;font-size:12px;margin-left:4px}
  .dw .row{display:grid;grid-template-columns:1fr 1.25fr;gap:6px}
  .dw canvas{display:block;width:100%;border:1px solid #ddd;border-radius:6px;background:#fff}
  .dw .read{font-size:13px;margin:6px 0;color:#222;min-height:2.8em}
  .dw .read b{font-variant-numeric:tabular-nums}`;
  host.innerHTML = `<style>${css}</style><div class="dw">
   <div class="bar"><span class="lab">sun:</span><button data-s="1">Brighten</button><button data-s="-1">Dim</button><button data-s="0" class="on">Hold</button>
    <span class="lab">daisies:</span><button data-n="0">none</button><button data-n="2" class="on">black & white</button><button data-n="10">10 shades</button><button data-n="20">20, very dark to very light</button></div>
   <div class="bar"><button data-a="plague">Plague: off</button><button data-a="reset">Reset</button></div>
   <div class="row"><canvas class="pl" width="320" height="320"></canvas><canvas class="gr" width="400" height="320"></canvas></div>
   <div class="read"></div>
  </div>`;
  const root = host.querySelector('.dw'), cp = root.querySelector('.pl'), cg = root.querySelector('.gr'), rd = root.querySelector('.read');
  const gp = cp.getContext('2d'), gg = cg.getContext('2d');
  const { flux, q, gamma, ag, topt, k } = DATA, SIG = 5.67e-8, SEED = 1e-4;
  let L = 1.0, dir = 0, n = 2, albs, a, plague = false, trail = [];
  const setSpecies = m => {
    n = m;
    albs = m === 0 ? [] : m === 2 ? [0.25, 0.75] : m === 10 ? Array.from({ length: 10 }, (_, i) => 0.25 + 0.5 * i / 9) : Array.from({ length: 20 }, (_, i) => 0.05 + 0.9 * i / 19);
    a = albs.map(() => 0.2 / albs.length);
  };
  const beta = T => Math.max(0, 1 - k * (topt - T) ** 2);
  function state() {
    let cover = 0, A = 0; a.forEach((ai, i) => { cover += ai; A += ai * albs[i]; });
    A += ag * (1 - cover); const Te4 = flux * L * (1 - A) / SIG;
    return { cover, A, Tp: Math.pow(Te4, 0.25) - 273.15, Ti: albs.map(al => Math.pow(q * (A - al) + Te4, 0.25) - 273.15) };
  }
  function step(dt) {
    const s = state(), x = 1 - s.cover, g = plague ? 0.6 : gamma;
    a = a.map((ai, i) => Math.max(SEED, ai + dt * ai * (x * beta(s.Ti[i]) - g)));
  }
  const bareT = L => Math.pow(flux * L * (1 - ag) / SIG, 0.25) - 273.15;

  // fixed random order of cells on the disc
  const cells = []; const NC = 46;
  for (let i = 0; i < NC; i++) for (let j = 0; j < NC; j++) { const x = (i + 0.5) / NC * 2 - 1, y = (j + 0.5) / NC * 2 - 1; if (x * x + y * y < 1) cells.push([i, j]); }
  let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  for (let i = cells.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [cells[i], cells[j]] = [cells[j], cells[i]]; }
  function drawPlanet(s) {
    const W = cp.width, cx = W / 2, cy = cp.height / 2 - 4, R = 130, cs = 2 * R / NC;
    gp.clearRect(0, 0, W, cp.height);
    // sun glow
    gp.fillStyle = `rgba(255,190,60,${Math.min(0.9, 0.25 * L)})`; gp.beginPath(); gp.arc(W - 22, 22, 10 + 8 * L, 0, 7); gp.fill();
    const t = Math.max(0, Math.min(1, (s.Tp + 10) / 60)), bareCol = `rgb(${Math.round(150 + 90 * t)},${Math.round(130 + 40 * t)},${Math.round(110 - 30 * t)})`;
    let idx = 0; const counts = a.map(ai => Math.round((ai - SEED) * cells.length));
    const owner = new Array(cells.length).fill(-1);
    counts.forEach((c, sp) => { for (let m = 0; m < c && idx < cells.length; m++) owner[idx++] = sp; });
    cells.forEach(([i, j], m) => {
      const sp = owner[m]; let col = bareCol;
      if (sp >= 0) { const v = Math.round(255 * albs[sp]); col = `rgb(${v},${v},${v})`; }
      gp.fillStyle = col; gp.fillRect(cx - R + i * cs, cy - R + j * cs, cs + 0.5, cs + 0.5);
    });
    gp.strokeStyle = '#777'; gp.beginPath(); gp.arc(cx, cy, R, 0, 7); gp.stroke();
    gp.fillStyle = '#666'; gp.font = '11px system-ui'; gp.fillText('daisies by albedo; bare ground coloured by temperature', 8, cp.height - 6);
  }
  // temperature against luminosity
  const GL = 44, GR = cg.width - 12, GT = 16, GB = cg.height - 34, L0 = 0.5, L1 = 1.8, T0 = -20, T1 = 70;
  const gx = v => GL + (GR - GL) * (v - L0) / (L1 - L0), gy = v => GB - (GB - GT) * (v - T0) / (T1 - T0);
  function drawGraph(s) {
    gg.clearRect(0, 0, cg.width, cg.height); gg.font = '11px system-ui'; gg.fillStyle = '#666';
    for (let v = 0.6; v <= 1.81; v += 0.2) { gg.fillText(v.toFixed(1), gx(v) - 8, GB + 14); }
    for (const v of [0, 20, 40, 60]) { gg.strokeStyle = '#eee'; gg.beginPath(); gg.moveTo(GL, gy(v)); gg.lineTo(GR, gy(v)); gg.stroke(); gg.fillText(v + '°', 14, gy(v) + 4); }
    gg.fillText('brightness of the sun', GR - 120, GB + 28); gg.fillText('planetary temperature', GL, 12);
    gg.strokeStyle = '#d4a017'; gg.beginPath(); gg.moveTo(GL, gy(topt)); gg.lineTo(GR, gy(topt)); gg.stroke();
    gg.strokeStyle = '#999'; gg.setLineDash([4, 4]); gg.beginPath(); for (let v = L0; v <= L1; v += 0.02) { const y = gy(bareT(v)); v === L0 ? gg.moveTo(gx(v), y) : gg.lineTo(gx(v), y); } gg.stroke(); gg.setLineDash([]);
    gg.fillStyle = '#999'; gg.fillText('no life', gx(1.62), gy(bareT(1.62)) - 6);
    gg.strokeStyle = 'rgba(31,95,139,0.6)'; gg.lineWidth = 1.5; gg.beginPath(); trail.forEach(([l, T], i) => i ? gg.lineTo(gx(l), gy(T)) : gg.moveTo(gx(l), gy(T))); gg.stroke(); gg.lineWidth = 1;
    gg.fillStyle = '#c0392b'; gg.beginPath(); gg.arc(gx(L), gy(s.Tp), 5, 0, 7); gg.fill();
  }
  function read(s) {
    rd.innerHTML = `Sun at <b>${L.toFixed(2)}</b>× its reference brightness; planetary temperature <b>${s.Tp.toFixed(1)} °C</b> (a bare planet would be ${bareT(L).toFixed(1)} °C). ` +
      `Daisies cover <b>${Math.round(100 * Math.max(0, s.cover - a.length * SEED))}%</b>; planetary albedo ${s.A.toFixed(2)}.${plague ? ' <b>Plague: death rate doubled.</b>' : ''}`;
  }
  root.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.s !== undefined) dir = +b.dataset.s;
    if (b.dataset.n !== undefined) { setSpecies(+b.dataset.n); trail = []; }
    if (b.dataset.a === 'plague') { plague = !plague; b.textContent = 'Plague: ' + (plague ? 'on' : 'off'); b.classList.toggle('on', plague); }
    if (b.dataset.a === 'reset') { L = 1; setSpecies(n); trail = []; dir = 0; }
    root.querySelectorAll('[data-s]').forEach(x => x.classList.toggle('on', +x.dataset.s === dir));
    root.querySelectorAll('[data-n]').forEach(x => x.classList.toggle('on', +x.dataset.n === n));
  });
  function tick() {
    if (!host.isConnected) return;
    L = Math.max(L0, Math.min(L1, L + dir * 0.0015));
    for (let m = 0; m < 20; m++) step(0.05);
    const s = state(); trail.push([L, s.Tp]); if (trail.length > 3000) trail.shift();
    drawPlanet(s); drawGraph(s); read(s); requestAnimationFrame(tick);
  }
  setSpecies(2); requestAnimationFrame(tick);
}
