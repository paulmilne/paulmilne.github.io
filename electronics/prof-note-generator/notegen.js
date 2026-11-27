// notegen.js — interactive player for "The Prof's Musical Note Generator".
// The circuit is simulated in a Web Worker (notegen-worker.js → notegen-core.js),
// and the earpiece voltage is played through Web Audio as a seamless loop.

const CSS = `
.ng { font-size: .9rem; }
.ng-panel { border: 1px solid var(--bs-border-color, #ddd); border-radius: 8px; padding: .6rem .8rem; margin: .75rem 0; background: var(--bs-body-bg, #fff); }
.ng-row { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; margin: .3rem 0 .5rem; }
.ng button { font-size: .82rem; padding: .25rem .75rem; border: 1px solid #999; border-radius: 5px; background: #fff; color: #222; cursor: pointer; }
.ng button.on { background: #2a7a2a; color: #fff; border-color: #2a7a2a; }
.ng-controls { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: .2rem 1.2rem; }
.ng-controls label { display: grid; grid-template-columns: 6.8rem minmax(80px, 1fr) 4.6rem; align-items: center; gap: .4rem; }
.ng-controls output { font-variant-numeric: tabular-nums; text-align: right; }
.ng-controls input[type=range] { width: 100%; min-width: 0; margin: 0; }
.ng-kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: .4rem 1rem; font-variant-numeric: tabular-nums; margin: .5rem 0; }
.ng-kpis .k { font-size: .72rem; text-transform: uppercase; letter-spacing: .05em; opacity: .65; }
.ng-kpis .v { font-size: 1.1rem; font-weight: 650; }
.ng-kpis .s { font-size: .76rem; opacity: .7; }
.ng-bad { color: #c1121f; } .ng-good { color: #2a7a2a; }
.ng-scope { width: 100%; height: 230px; border-radius: 6px; background: #fbfbf8; border: 1px solid var(--bs-border-color, #ddd); display: block; }
.ng-legend { font-size: .78rem; opacity: .8; margin-top: .25rem; display: flex; gap: 1rem; flex-wrap: wrap; }
.ng-legend i { display: inline-block; width: 18px; height: 3px; vertical-align: middle; margin-right: 4px; }
.ng-keys { display: grid; grid-template-columns: repeat(8, 1fr); gap: 4px; margin: .4rem 0 .2rem; touch-action: none; user-select: none; -webkit-user-select: none; }
.ng-key { border: 1px solid #888; border-radius: 4px; background: linear-gradient(#fdfdfb, #ecebe6); padding: .5rem .2rem .4rem; text-align: center; cursor: pointer; }
.ng-key .bar { height: 46px; margin: 0 auto .35rem; border-radius: 2px; background: repeating-linear-gradient(90deg, #444 0 2px, #6a6a6a 2px 4px); }
.ng-key b { display: block; font-size: .95rem; }
.ng-key span { font-size: .7rem; opacity: .7; font-variant-numeric: tabular-nums; }
.ng-key.down { background: linear-gradient(#e7f2e7, #cfe5cf); border-color: #2a7a2a; }
.ng-status { font-size: .76rem; opacity: .6; }
`;

const NOTES = ["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B"];
// VR1 values that give a C major scale with R2 = 4.7 kΩ, R3 = 2.2 kΩ, C1 = 0.1 µF (found by bisection on this model)
const KEYS = [["C4", 15298], ["D4", 12684], ["E4", 10429], ["F4", 9424], ["G4", 7635], ["A4", 6111], ["B4", 4821], ["C5", 4253]];
const WORKING = { R2: 4.7e3, R3: 2.2e3, C1: 0.1e-6 };
const PRINTED = { R2: 47e3, R3: 2.2e3, C1: 0.1e-6, RV: 47e3 };

const SLIDERS = [
  { key: "RV", label: "VR1", min: 1e3, max: 1e6, unit: "Ω" },
  { key: "R2", label: "R2", min: 2.2e3, max: 100e3, unit: "Ω" },
  { key: "R3", label: "R3", min: 1e3, max: 22e3, unit: "Ω" },
  { key: "C1", label: "C1", min: 10e-9, max: 1e-6, unit: "F" },
];

function eng(x, unit) {
  const p = [[1e6, "M"], [1e3, "k"], [1, ""], [1e-3, "m"], [1e-6, "µ"], [1e-9, "n"]];
  const a = Math.abs(x);
  for (const [s, n] of p) if (a >= s * 0.9995) {
    const y = x / s, d = Math.abs(y) < 10 ? 2 : Math.abs(y) < 100 ? 1 : 0;
    return `${+y.toFixed(d)} ${n}${unit}`;
  }
  return `${x.toPrecision(3)} ${unit}`;
}
function noteName(f) {
  const n = 12 * Math.log2(f / 440) + 69, r = Math.round(n), cents = Math.round(100 * (n - r));
  return { name: `${NOTES[((r % 12) + 12) % 12]}${Math.floor(r / 12) - 1}`, cents };
}
const h = (tag, attrs = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) k === "class" ? (e.className = v) : e.setAttribute(k, v);
  for (const c of kids) e.append(c);
  return e;
};

export function mount(root, { base = document.baseURI } = {}) {
  if (!document.getElementById("ng-style")) document.head.append(h("style", { id: "ng-style" }, CSS));
  const params = { ...PRINTED };
  const worker = new Worker(new URL("notegen-worker.js", base), { type: "module" });
  const cache = new Map(), waiting = new Map();
  let nextId = 1;

  const keyOf = (p, sr) => [p.R2, p.R3, p.RV, p.C1, sr].map((x) => +x.toPrecision(4)).join("|");
  worker.onmessage = (e) => { const cb = waiting.get(e.data.id); waiting.delete(e.data.id); cb && cb(e.data); };
  function render(p, sr) {
    const k = keyOf(p, sr);
    if (cache.has(k)) return cache.get(k);
    const pr = new Promise((res, rej) => {
      const id = nextId++;
      waiting.set(id, (r) => (r.error ? rej(new Error(r.error)) : res(r)));
      worker.postMessage({ id, p: { ...p }, sr });
    });
    cache.set(k, pr);
    if (cache.size > 60) cache.delete(cache.keys().next().value);
    return pr;
  }

  // ---------- layout ----------
  const s1 = h("button", { title: "Close or open the on/off switch S1" }, "S1: off — switch on");
  const bPrinted = h("button", {}, "As printed (R2 = 47 kΩ)");
  const bFixed = h("button", {}, "R2 = 4.7 kΩ");
  const controls = h("div", { class: "ng-controls" });
  const inputs = {};
  for (const s of SLIDERS) {
    const inp = h("input", { type: "range", min: 0, max: 1000, step: 1 });
    const out = h("output");
    const toPos = (v) => Math.round(1000 * Math.log(v / s.min) / Math.log(s.max / s.min));
    const fromPos = (x) => s.min * Math.pow(s.max / s.min, x / 1000);
    inputs[s.key] = { inp, out, set: (v) => { inp.value = toPos(v); out.value = eng(v, s.unit); } };
    inp.addEventListener("input", () => {
      let v = fromPos(+inp.value);
      v = +v.toPrecision(2);
      params[s.key] = v; out.value = eng(v, s.unit); update();
    });
    controls.append(h("label", {}, s.label, inp, out));
  }
  const kpis = h("div", { class: "ng-kpis" });
  const keys = h("div", { class: "ng-keys", title: "Press and slide across the strips, like a stylus" });
  const keyEls = KEYS.map(([n, R]) => {
    const k = h("div", { class: "ng-key", "data-rv": R }, h("div", { class: "bar" }), h("b", {}, n), h("span", {}, eng(R, "Ω")));
    keys.append(k); return k;
  });
  const canvas = h("canvas", { class: "ng-scope" });
  const scopeTitle = h("div", { class: "ng-status" });
  const legend = h("div", { class: "ng-legend" });
  const TRACES = [["b1", "TR1 base", "#c1121f"], ["c1", "TR1 collector = TR2 base", "#1d4e89"], ["c2", "TR2 collector", "#2a7a2a"], ["e2", "TR2 emitter", "#b07d00"]];
  for (const [, n, c] of TRACES) legend.append(h("span", {}, h("i", { style: `background:${c}` }), n));
  const status = h("div", { class: "ng-status" });

  root.append(h("div", { class: "ng" },
    h("div", { class: "ng-panel" },
      h("div", { class: "ng-row" }, s1, bPrinted, bFixed),
      controls, kpis),
    h("div", { class: "ng-panel" },
      h("div", { style: "font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;opacity:.7" }, "Graphite keyboard (R2 = 4.7 kΩ)"),
      keys,
      h("div", { class: "ng-status" }, "Press and hold a strip to sound it; slide across the strips like a stylus. Each strip is the VR1 value for that note.")),
    h("div", { class: "ng-panel" }, scopeTitle, canvas, legend, status)));

  // ---------- audio ----------
  let ctx = null, master = null, voice = null, s1On = false, held = null;
  function ensureAudio() {
    if (ctx) return ctx;
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    master = ctx.createGain(); master.gain.value = 0.9; master.connect(ctx.destination);
    // warm the keyboard in the background once audio exists
    (async () => { for (const [, R] of KEYS) await render({ ...params, ...WORKING, RV: R }, ctx.sampleRate); })();
    return ctx;
  }
  function stopVoice(fade = 0.02) {
    if (!voice) return;
    const v = voice; voice = null;
    const t = ctx.currentTime;
    v.g.gain.cancelScheduledValues(t); v.g.gain.setValueAtTime(v.g.gain.value, t); v.g.gain.linearRampToValueAtTime(0, t + fade);
    v.src.stop(t + fade + 0.01);
  }
  function playResult(r, { switchOn }) {
    if (!ctx) return;
    const sr = ctx.sampleRate;
    const buf = ctx.createBuffer(1, r.audio.length, sr);
    buf.copyToChannel(r.audio, 0);
    const src = ctx.createBufferSource(); src.buffer = buf;
    const g = ctx.createGain(); src.connect(g).connect(master);
    const t = ctx.currentTime + 0.005;
    let offset = 0;
    if (r.loopStart >= 0) { src.loop = true; src.loopStart = r.loopStart / sr; src.loopEnd = r.loopEnd / sr; if (!switchOn) offset = r.loopStart / sr; }
    const fade = switchOn ? 0.002 : 0.015;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + fade);
    stopVoice(0.015);
    src.start(t, offset);
    voice = { src, g };
  }

  // ---------- drawing ----------
  function draw(r) {
    const dpr = window.devicePixelRatio || 1, W = canvas.clientWidth, H = canvas.clientHeight;
    canvas.width = W * dpr; canvas.height = H * dpr;
    const c = canvas.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
    const L = 34, R = 28, T = 8, B = 22, vmin = -8, vmax = 10;
    const tmax = r.scope.t[r.scope.t.length - 1] || 1;
    const X = (t) => L + (W - L - R) * t / tmax, Y = (v) => T + (H - T - B) * (vmax - v) / (vmax - vmin);
    c.font = "11px system-ui, sans-serif"; c.fillStyle = "#666"; c.strokeStyle = "#e2e2dc"; c.lineWidth = 1;
    for (let v = -8; v <= 10; v += 2) { c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(W - R, Y(v)); c.stroke(); c.fillText(`${v}`, 6, Y(v) + 4); }
    c.strokeStyle = "#bbb"; c.beginPath(); c.moveTo(L, Y(0)); c.lineTo(W - R, Y(0)); c.stroke();
    const tick = tmax > 0.2 ? 0.05 : tmax > 0.05 ? 0.01 : 0.005;
    for (let t = 0; t <= tmax + 1e-9; t += tick) c.fillText(`${Math.round(t * 1000)} ms`, X(t) - 12, H - 6);
    c.lineWidth = 1.6;
    for (const [k, , col] of TRACES) {
      const y = r.scope[k]; c.strokeStyle = col; c.beginPath();
      y.forEach((v, i) => (i ? c.lineTo(X(r.scope.t[i]), Y(v)) : c.moveTo(X(r.scope.t[i]), Y(v))));
      c.stroke();
    }
  }
  function kpi(k, v, s = "", cls = "") { return h("div", {}, h("div", { class: "k" }, k), h("div", { class: `v ${cls}` }, v), h("div", { class: "s" }, s)); }
  function show(r) {
    kpis.replaceChildren();
    if (r.latched) {
      const [b1, c1, c2, e2] = r.dc;
      kpis.append(kpi("State", "Latched", "no oscillation", "ng-bad"),
        kpi("TR2 V_CE", `${(c2 - e2).toFixed(2)} V`, "saturated", "ng-bad"),
        kpi("TR2 emitter", `${e2.toFixed(2)} V`, `TR1 base ${b1.toFixed(2)} V`),
        kpi("R2 / R3", (params.R2 / params.R3).toFixed(1), "oscillates below ≈ 13"));
      scopeTitle.textContent = "First 60 ms after switch-on: a single kick, then it settles";
    } else {
      const { name, cents } = noteName(r.f);
      kpis.append(kpi("State", "Oscillating", "", "ng-good"),
        kpi("Frequency", `${r.f.toFixed(1)} Hz`, `period ${(1000 / r.f).toFixed(2)} ms`),
        kpi("Nearest note", name, `${cents >= 0 ? "+" : ""}${cents} cents`),
        kpi("R2 / R3", (params.R2 / params.R3).toFixed(1), "oscillates below ≈ 13"));
      scopeTitle.textContent = "Settled waveforms (volts)";
    }
    draw(r);
    status.textContent = `Simulated ${(r.audio.length / (ctx ? ctx.sampleRate : 48000)).toFixed(2)} s of circuit time in ${Math.round(r.ms)} ms (backward Euler, ${4 * (ctx ? ctx.sampleRate : 48000) / 1000} kHz).`;
  }

  // ---------- control flow ----------
  let gen = 0;
  async function update({ switchOn = false } = {}) {
    const my = ++gen;
    const sr = ctx ? ctx.sampleRate : 48000;
    const p = held ? { ...params, ...WORKING, RV: held } : params;
    const r = await render(p, sr);
    if (my !== gen) return;
    show(r);
    if (ctx && (s1On || held)) playResult(r, { switchOn });
  }
  function setAll(p) { Object.assign(params, p); for (const s of SLIDERS) inputs[s.key].set(params[s.key]); }
  function setS1(on) {
    s1On = on;
    s1.classList.toggle("on", on);
    s1.textContent = on ? "S1: on — switch off" : "S1: off — switch on";
    if (on) { ensureAudio(); ctx.resume(); update({ switchOn: true }); } else if (!held) stopVoice(0.02);
  }
  s1.addEventListener("click", () => setS1(!s1On));
  bPrinted.addEventListener("click", () => { setAll(PRINTED); update({ switchOn: s1On }); });
  bFixed.addEventListener("click", () => { setAll({ ...WORKING }); update({ switchOn: s1On }); });

  // keyboard: press and slide, like a stylus
  let down = false;
  const keyAt = (e) => { const el = document.elementFromPoint(e.clientX, e.clientY); return el && el.closest(".ng-key"); };
  function press(k) {
    keyEls.forEach((x) => x.classList.toggle("down", x === k));
    if (!k) return release();
    const R = +k.dataset.rv;
    if (held === R) return;
    held = R;
    setAll({ ...WORKING, RV: R });
    update();
  }
  function release() {
    keyEls.forEach((x) => x.classList.remove("down"));
    held = null;
    if (!s1On && ctx) stopVoice(0.03);
  }
  keys.addEventListener("pointerdown", (e) => { e.preventDefault(); ensureAudio(); ctx.resume(); down = true; keys.setPointerCapture(e.pointerId); press(keyAt(e)); });
  keys.addEventListener("pointermove", (e) => { if (down) press(keyAt(e)); });
  const up = () => { if (!down) return; down = false; release(); };
  keys.addEventListener("pointerup", up); keys.addEventListener("pointercancel", up); keys.addEventListener("lostpointercapture", up);

  setAll(PRINTED);
  update();
  new ResizeObserver(() => { const k = keyOf(held ? { ...params, ...WORKING, RV: held } : params, ctx ? ctx.sampleRate : 48000); cache.get(k)?.then(draw); }).observe(canvas);
  return root;
}
