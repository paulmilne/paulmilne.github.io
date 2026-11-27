// receiver.js: the listening players for "From Crystal Set to Superhet".
//   mount(el, {R, urls, names, variant: "crystal" | "trf"})
// Two stations go through radio.js's receiver model (makeReceiver) and play with the Web Audio
// API. Audio is rendered in short chunks just ahead of playback, so playback starts at once and
// control changes are heard within a fraction of a second. Audio never leaves the browser.

const FS = 48000;          // processing and playback rate
const MAXLEN = 40;         // seconds
const CHUNK = 0.2;         // seconds per rendered chunk
const AHEAD = 0.45;        // seconds of audio kept scheduled ahead of the playhead
const SCOPE = 0.025;       // seconds shown on the scope

async function decode(arrayBuffer) {
  const ctx = new OfflineAudioContext(1, 1, FS);
  const buf = await ctx.decodeAudioData(arrayBuffer);
  const n = Math.min(buf.length, FS * MAXLEN);
  const x = new Float32Array(n);
  for (let c = 0; c < buf.numberOfChannels; c++) {
    const d = buf.getChannelData(c);
    for (let i = 0; i < n; i++) x[i] += d[i] / buf.numberOfChannels;
  }
  return x;
}

// band-limit to an AM channel (two one-pole sections at 4.5 kHz) and normalise to the
// 99.9th percentile so a single click does not set the modulation depth
function prepare(x, filter = true) {
  const y = new Float32Array(x.length);
  if (filter) {
    const k = Math.exp(-2 * Math.PI * 4500 / FS);
    let s1 = 0, s2 = 0, mean = 0;
    for (let i = 0; i < x.length; i++) mean += x[i];
    mean /= x.length;
    for (let i = 0; i < x.length; i++) {
      s1 = k * s1 + (1 - k) * (x[i] - mean);
      s2 = k * s2 + (1 - k) * s1;
      y[i] = s2;
    }
  } else y.set(x);
  const abs = Float32Array.from(y, Math.abs).sort();
  const p = abs[Math.floor(0.999 * (abs.length - 1))] || 1;
  for (let i = 0; i < y.length; i++) y[i] /= p;
  return y;
}

const fmt = (x, d = 0) => (Math.abs(x) < 0.5 * 10 ** -d ? 0 : x).toLocaleString("en-GB", {maximumFractionDigits: d, minimumFractionDigits: d});
function eng(x, unit) {
  const p = [[1, ""], [1e-3, "m"], [1e-6, "µ"], [1e-9, "n"], [1e-12, "p"]];
  for (const [s, n] of p) if (Math.abs(x) >= s) return `${fmt(x / s, x / s < 10 ? 2 : x / s < 100 ? 1 : 0)} ${n}${unit}`;
  return `${x.toExponential(1)} ${unit}`;
}
const range = (name, label, min, max, step, value) =>
  `<label>${label} <input type="range" name="${name}" min="${min}" max="${max}" step="${step}" value="${value}"><output data-for="${name}"></output></label>`;

const fA = 909e3, fB = 918e3;

// ------------------------------------------------------------------ the two receivers
const VARIANTS = {
  crystal: {
    title: "Listen to the crystal set",
    play: "▶ Crystal set",
    baseGain: 0.45,
    controls: [
      range("tune", "Tuning", 895, 932, 0.5, 909),
      range("la", "Signal, station A", -1.5, 0.7, 0.02, 0.3),
      range("lb", "Station B vs A", -40, 10, 1, 0),
      range("q", "Loaded Q", 10, 200, 1, 28),
      range("m", "Modulation depth", 0.3, 1, 0.05, 0.8),
      range("cd", "Reservoir Cd", 1.3, 4, 0.05, 2.342),
      range("vol", "Volume", 0, 1, 0.01, 0.6),
    ],
    params: $ => ({
      fTune: +$("tune").value * 1e3,
      levelA: 10 ** +$("la").value,
      levelB: 10 ** +$("la").value * 10 ** (+$("lb").value / 20),
      Q: +$("q").value, m: +$("m").value, C: 1e-12 * 10 ** +$("cd").value,
    }),
    labels: (q, $, R, names) => ({
      out: {
        tune: `${fmt(q.fTune / 1e3, 1)} kHz`, la: eng(q.levelA, "V"),
        lb: `${+$("lb").value > 0 ? "+" : ""}${$("lb").value} dB`, q: fmt(q.Q), m: fmt(q.m, 2), cd: eng(q.C, "F"),
      },
      kpis: (() => {
        const hA = R.tankDb(fA - q.fTune, q.fTune, q.Q), hB = R.tankDb(fB - q.fTune, q.fTune, q.Q);
        const rc = 100e3 * q.C, rcMax = R.rcMax(q.m, 4500);
        return `
          <div><div class="k">${names[0]}, 909 kHz</div><div class="v">${fmt(hA, 1)} dB</div><div class="s">through the tuned circuit</div></div>
          <div><div class="k">${names[1]}, 918 kHz</div><div class="v">${fmt(hB, 1)} dB</div><div class="s">through the tuned circuit</div></div>
          <div><div class="k">Bandwidth</div><div class="v">${fmt(q.fTune / q.Q / 1e3, 1)} kHz</div><div class="s">f₀/Q</div></div>
          <div><div class="k">R·Cd (R = 100 kΩ)</div><div class="v ${rc > rcMax ? "cr-warn" : ""}">${eng(rc, "s")}</div>
            <div class="s">${rc > rcMax ? "clips 4.5 kHz audio" : `clipping limit ${eng(rcMax, "s")}`}</div></div>`;
      })(),
    }),
  },
  trf: {
    title: "Listen to the TRF receiver",
    play: "▶ TRF receiver",
    baseGain: 0.12,
    controls: [
      range("tune", "Tuning", 895, 932, 0.5, 909),
      range("la", "Antenna, station A", -3, -0.5, 0.02, -1.3),
      range("lb", "Station B vs A", -40, 10, 1, 0),
      range("ns", "RF stages", 0, 3, 1, 1),
      range("g", "Gain per stage", 5, 40, 1, 25),
      range("q", "Q of each circuit", 20, 150, 1, 60),
      range("tr", "Tracking error", 0, 2, 0.05, 0.3),
      range("k", "Feedback K", 0, 1.3, 0.01, 0.3),
      range("m", "Modulation depth", 0.3, 1, 0.05, 0.8),
      range("vol", "Volume", 0, 1, 0.01, 0.6),
    ],
    params: $ => {
      const ns = +$("ns").value;
      return {
        fTune: +$("tune").value * 1e3,
        levelA: 10 ** +$("la").value,
        levelB: 10 ** +$("la").value * 10 ** (+$("lb").value / 20),
        ns, n: ns + 1, G: (+$("g").value) ** ns,
        Q: +$("q").value, track: +$("tr").value / 100, K: ns > 0 ? +$("k").value : 0,
        m: +$("m").value, C: 220e-12,
      };
    },
    labels: (q, $, R, names) => {
      const det = R.trackPattern(q.track);
      const hA = R.cascadeDb(fA, q.fTune, q.Q, q.n, det), hB = R.cascadeDb(fB, q.fTune, q.Q, q.n, det);
      const atDet = q.G * q.levelA * 10 ** (hA / 20);
      return {
        out: {
          tune: `${fmt(q.fTune / 1e3, 1)} kHz`, la: eng(q.levelA, "V"),
          lb: `${+$("lb").value > 0 ? "+" : ""}${$("lb").value} dB`,
          ns: q.ns === 0 ? "none" : `${q.ns}`, g: `×${$("g").value}`, q: fmt(q.Q),
          tr: `±${fmt(q.track * 100, 2)} %`, k: q.ns === 0 ? "n/a" : fmt(q.K, 2), m: fmt(q.m, 2),
        },
        kpis: `
          <div><div class="k">Tuned circuits</div><div class="v">${q.n}</div><div class="s">bandwidth ${fmt(R.bwCascade(q.fTune, q.Q, q.n) / 1e3, 1)} kHz</div></div>
          <div><div class="k">${names[0]}, 909 kHz</div><div class="v">${fmt(hA, 1)} dB</div><div class="s">${eng(atDet, "V")} at the detector</div></div>
          <div><div class="k">${names[1]}, 918 kHz</div><div class="v">${fmt(hB, 1)} dB</div><div class="s">through the tuned circuits</div></div>
          <div><div class="k">RF gain</div><div class="v ${q.K >= 1 ? "cr-warn" : ""}">${q.K >= 1 ? "oscillating" : `×${fmt(q.G)}`}</div>
            <div class="s">${q.K >= 1 ? "K ≥ 1: the first stage has become an oscillator" : atDet < 0.6 ? "detector below its knee" : atDet > 5 ? "amplifier overloading" : "detector above its knee"}</div></div>`,
      };
    },
  },
  regen: {
    title: "Listen to the regenerative receiver",
    play: "▶ Regenerative receiver",
    baseGain: 0.15,
    controls: [
      range("tune", "Tuning", 895, 932, 0.1, 909),
      range("la", "Signal, station A", -2.5, -0.3, 0.02, -1),
      range("lb", "Station B vs A", -40, 10, 1, 0),
      range("q", "Coil Q", 20, 150, 1, 60),
      range("k", "Reaction k", 0, 1.3, 0.005, 0.85),
      range("m", "Modulation depth", 0.3, 1, 0.05, 0.8),
      range("vol", "Volume", 0, 1, 0.01, 0.6),
    ],
    params: $ => ({
      fTune: +$("tune").value * 1e3,
      levelA: 10 ** +$("la").value,
      levelB: 10 ** +$("la").value * 10 ** (+$("lb").value / 20),
      Q: +$("q").value, k: +$("k").value, m: +$("m").value, Vs: 5,
    }),
    labels: (q, $, R, names) => {
      const out = {
        tune: `${fmt(q.fTune / 1e3, 1)} kHz`, la: eng(q.levelA, "V"),
        lb: `${+$("lb").value > 0 ? "+" : ""}${$("lb").value} dB`, q: fmt(q.Q), k: fmt(q.k, 3), m: fmt(q.m, 2),
      };
      if (q.k < 1) {
        const qe = R.qEff(q.Q, q.k), bw = q.fTune / qe;
        return { out, kpis: `
          <div><div class="k">Effective Q</div><div class="v">${fmt(qe)}</div><div class="s">Q/(1 − k)</div></div>
          <div><div class="k">Gain at resonance</div><div class="v">×${fmt(1 / (1 - q.k), 1)}</div><div class="s">1/(1 − k)</div></div>
          <div><div class="k">Bandwidth</div><div class="v ${bw < 9e3 ? "cr-warn" : ""}">${fmt(bw / 1e3, 2)} kHz</div>
            <div class="s">${bw < 9e3 ? `audio above ${fmt(bw / 2e3, 2)} kHz cut` : "passes 4.5 kHz audio"}</div></div>
          <div><div class="k">${names[1]}, 918 kHz</div><div class="v">${fmt(R.regenDb(fB, q.fTune, q.Q, q.k) - R.regenDb(q.fTune, q.fTune, q.Q, q.k), 1)} dB</div><div class="s">relative to the tuned frequency</div></div>` };
      }
      const Vo = R.oscAmplitude(q.k, 5), fL = R.lockHalfWidth(q.fTune, q.Q, q.levelA, Vo);
      const beat = Math.abs(R.adlerBeat(q.fTune - fA, fL));
      return { out, kpis: `
        <div><div class="k">State</div><div class="v cr-warn">oscillating</div><div class="s">amplitude ${eng(Vo, "V")}</div></div>
        <div><div class="k">Lock range, ${names[0]}</div><div class="v">±${fmt(fL)} Hz</div><div class="s">Adler: (f₀/2Q)(Vᵢ/Vₒ)</div></div>
        <div><div class="k">Beat with ${names[0]}</div><div class="v">${beat === 0 ? "locked" : `${fmt(beat)} Hz`}</div><div class="s">${beat === 0 ? "oscillator follows the carrier" : `detuned ${fmt(Math.abs(q.fTune - fA))} Hz`}</div></div>` };
    },
  },
  superhet: {
    title: "Listen to the superheterodyne",
    envLabel: "IF envelope",
    play: "▶ Superhet",
    baseGain: 0.12,
    controls: [
      range("tune", "Tuning", 895, 932, 0.5, 909),
      range("la", "Antenna, station A", -3, -0.5, 0.02, -1),
      range("lb", "Station B vs A", -40, 10, 1, 0),
      range("lc", "Station C vs A", -40, 10, 1, 0),
      `<label>Intermediate frequency <select name="if"><option value="455">455 kHz</option><option value="200">200 kHz</option><option value="100">100 kHz</option></select><output data-for="if"></output></label>`,
      range("qrf", "Front-end Q", 3, 60, 1, 30),
      range("nif", "IF transformers", 1, 3, 1, 2),
      range("qif", "IF circuit Q", 30, 150, 1, 100),
      range("eta", "IF coupling kQ", 0.3, 3, 0.05, 1),
      range("m", "Modulation depth", 0.3, 1, 0.05, 0.8),
      range("vol", "Volume", 0, 1, 0.01, 0.6),
    ],
    params: $ => ({
      fTune: +$("tune").value * 1e3,
      levelA: 10 ** +$("la").value,
      levelB: 10 ** +$("la").value * 10 ** (+$("lb").value / 20),
      levelC: 10 ** +$("la").value * 10 ** (+$("lc").value / 20),
      fIF: +$("if").value * 1e3, Qrf: +$("qrf").value, nif: +$("nif").value,
      Qif: +$("qif").value, eta: +$("eta").value, m: +$("m").value, G: 20,
    }),
    labels: (q, $, R, names) => {
      const fLO = q.fTune + q.fIF, fim = R.imageFreq(q.fTune, q.fIF);
      const imRej = R.imageRejectionDb(q.fTune, q.fIF, q.Qrf);
      const bw = R.ifBandwidth(q.fIF, q.Qif, q.eta, q.nif);
      const offB = q.fIF + (q.fTune - fB);
      const rejB = R.ifDb(offB, q.fIF, q.Qif, q.eta, q.nif) - R.ifDb(q.fIF, q.fIF, q.Qif, q.eta, q.nif);
      const onImage = Math.abs(fim - 1109e3) < 6e3;
      return {
        out: {
          tune: `${fmt(q.fTune / 1e3, 1)} kHz`, la: eng(q.levelA, "V"),
          lb: `${+$("lb").value > 0 ? "+" : ""}${$("lb").value} dB`, lc: `${+$("lc").value > 0 ? "+" : ""}${$("lc").value} dB`,
          if: "", qrf: fmt(q.Qrf), nif: `${q.nif}`, qif: fmt(q.Qif), eta: fmt(q.eta, 2), m: fmt(q.m, 2),
        },
        kpis: `
          <div><div class="k">Local oscillator</div><div class="v">${fmt(fLO / 1e3, 1)} kHz</div><div class="s">tuned + IF</div></div>
          <div><div class="k">Image</div><div class="v ${onImage ? "cr-warn" : ""}">${fmt(fim / 1e3, 1)} kHz</div>
            <div class="s">${onImage ? `${names[2] || "Station C"} is on it` : "no station there"}; front end ${fmt(imRej, 1)} dB</div></div>
          <div><div class="k">IF bandwidth</div><div class="v">${fmt(bw / 1e3, 2)} kHz</div><div class="s">same at every tuning</div></div>
          <div><div class="k">${names[1]}, 918 kHz</div><div class="v">${fmt(rejB, 1)} dB</div><div class="s">in the IF filter</div></div>`,
      };
    },
  },
  complete: {
    title: "Listen to the complete superhet",
    envLabel: "IF envelope after AGC",
    play: "▶ Superhet with AGC",
    baseGain: 0.12,
    controls: [
      range("tune", "Tuning", 895, 932, 0.5, 909),
      range("la", "Antenna, station A", -3.5, -0.5, 0.02, -2),
      range("lb", "Station B vs A", -40, 10, 1, 0),
      `<label>Tracking <select name="trk"><option value="3">three-point</option><option value="2">two-point</option><option value="1">one point</option></select><output data-for="trk"></output></label>`,
      range("qrf", "Front-end Q", 5, 80, 1, 30),
      `<label class="rx-check"><input type="checkbox" name="agc" checked> Automatic gain control</label>`,
      range("tau", "AGC time constant", -2.7, 0.3, 0.05, -0.7),
      range("fade", "Fading of station A", 0, 40, 1, 0),
      range("m", "Modulation depth", 0.3, 1, 0.05, 0.8),
      range("vol", "Volume", 0, 1, 0.01, 0.6),
    ],
    params: $ => {
      const trk = +$("trk").value, R = VARIANTS.complete._R;
      const osc = VARIANTS.complete._osc[trk] ||= trk === 3 ? R.solveTracking() : trk === 2 ? R.solveTracking([600e3, 1500e3]) : R.oneComponentOsc();
      const fTune = +$("tune").value * 1e3;
      return {
        fTune, levelA: 10 ** +$("la").value, levelB: 10 ** +$("la").value * 10 ** (+$("lb").value / 20), levelC: 0,
        trk, trackErr: R.trackingError(fTune, osc), Qrf: +$("qrf").value,
        agc: $("agc").checked, tauAgc: 10 ** +$("tau").value, fade: +$("fade").value, m: +$("m").value,
        fIF: 455e3, G: 1000, nif: 2, Qif: 100, eta: 1,
      };
    },
    labels: (q, $, R, names) => {
      const x = q.Qrf * ((q.fTune) / (q.fTune - q.trackErr) - (q.fTune - q.trackErr) / q.fTune);
      const feLoss = -10 * Math.log10(1 + x * x);
      const D = R.agcSteady(q.levelA, {G0: q.G, on: q.agc});
      const L = q.agc ? R.agcLoopGain(D) : 0;
      return {
        out: {
          tune: `${fmt(q.fTune / 1e3, 1)} kHz`, la: eng(q.levelA, "V"),
          lb: `${+$("lb").value > 0 ? "+" : ""}${$("lb").value} dB`, trk: "", qrf: fmt(q.Qrf),
          tau: eng(q.tauAgc, "s"), fade: q.fade ? `${q.fade} dB` : "none", m: fmt(q.m, 2),
        },
        kpis: `
          <div><div class="k">Tracking error here</div><div class="v ${Math.abs(feLoss) > 3 ? "cr-warn" : ""}">${fmt(q.trackErr / 1e3, 1)} kHz</div><div class="s">front end ${fmt(feLoss, 1)} dB off peak</div></div>
          <div><div class="k">Detector level</div><div class="v ${!q.agc && D > 6 ? "cr-warn" : ""}">${eng(Math.min(D, 99), "V")}</div><div class="s">${q.agc ? `AGC loop gain ${fmt(L, 1)}` : D > 6 ? "IF overloaded" : "no AGC"}</div></div>
          <div><div class="k">1 kHz audio</div><div class="v">${fmt(q.agc ? R.agcModulationLoss(1000, L, q.tauAgc) : 0, 1)} dB</div><div class="s">lost to the AGC</div></div>`,
      };
    },
    _osc: {},
  },
};

// ------------------------------------------------------------------ the player
export function mount(root, { R, urls, names = ["Station A", "Station B"], variant = "crystal" }) {
  const V = VARIANTS[variant];
  if (V) V._R = R;
  if (!V) throw new Error(`unknown receiver variant ${variant}`);
  root.classList.add("cr-panel", "rx");
  root.innerHTML = `
  <h4>${V.title}</h4>
  <div class="rx-controls">
    ${V.controls.join("\n    ")}
    <label class="rx-check"><input type="checkbox" name="norm"> Equalise loudness (hear the distortion of weak signals)</label>
  </div>
  <div class="rx-buttons">
    <button name="play">${V.play}</button>
    <button name="origA">▶ ${names[0]} as broadcast</button>
    <button name="origB">▶ ${names[1]} as broadcast</button>
    <button name="stop">■ Stop</button>
    <label class="rx-file">${names[0]} from your own file <input type="file" name="file" accept="audio/*,video/*"></label>
    <span class="rx-status"></span>
  </div>
  <div class="rx-kpis"></div>
  <canvas class="rx-scope" height="170"></canvas>
  <div class="rx-legend"></div>`;

  const $ = n => root.querySelector(`[name=${n}]`);
  const status = root.querySelector(".rx-status");
  const kpis = root.querySelector(".rx-kpis");
  const canvas = root.querySelector(".rx-scope");
  const legend = root.querySelector(".rx-legend");

  const src = {a: null, b: null};
  let ctx = null, proc = null, mode = null, pump = null;
  let pos = 0;                 // next sample index to render
  let until = 0;               // context time up to which audio is scheduled
  let queue = [];              // scheduled chunks: {node, t, i0, n, env, V, x}
  let peak = 0.05;             // slow peak follower for "equalise loudness"

  const q = () => ({...V.params($), vol: +$("vol").value, norm: $("norm").checked});

  function labels() {
    const p = q(), L = V.labels(p, $, R, names);
    for (const o of root.querySelectorAll(".rx-controls output")) {
      const k = o.dataset.for;
      o.textContent = k === "vol" ? `${fmt(p.vol * 100)} %` : (L.out[k] ?? "");
    }
    kpis.innerHTML = L.kpis;
  }

  function setLegend() {
    legend.innerHTML = mode === "rx"
      ? `<span style="color:#e76f51">━</span> ${V.envLabel || "RF envelope across the tuned circuit"} &nbsp; <span style="color:#1d3557">━</span> detector output &nbsp; (last 25 ms, volts)`
      : mode ? `<span style="color:#1d3557">━</span> programme audio as broadcast (last 25 ms)` : "";
  }

  // render one chunk ahead of the playhead and schedule it
  function renderChunk() {
    const N = mode === "a" ? src.a.length : mode === "b" ? src.b.length : Math.min(src.a.length, src.b.length);
    if (pos >= N) pos = 0;
    const n = Math.min(Math.round(CHUNK * FS), N - pos);
    const buf = ctx.createBuffer(1, n, FS), d = buf.getChannelData(0);
    const p = q();
    let env = null, Vv = null, x = null;
    if (mode === "rx") {
      env = new Float32Array(n); Vv = new Float32Array(n);
      const out = new Float32Array(n);
      proc.run(src.a, src.b, pos, n, out, env, Vv);
      let g = V.baseGain;
      if (p.norm) {
        let pk = 0;
        for (let i = 0; i < n; i++) pk = Math.max(pk, Math.abs(out[i]));
        peak = Math.max(pk, peak * Math.exp(-CHUNK / 3), 1e-6);   // fast attack, 3 s release
        g = 0.9 / peak;
      }
      for (let i = 0; i < n; i++) d[i] = Math.max(-1, Math.min(1, out[i] * g * p.vol));
    } else {
      x = (mode === "a" ? src.a : src.b).subarray(pos, pos + n);
      for (let i = 0; i < n; i++) d[i] = 0.45 * p.vol * x[i];
    }
    const node = ctx.createBufferSource();
    node.buffer = buf; node.connect(ctx.destination);
    const t = Math.max(until, ctx.currentTime + 0.03);
    node.start(t);
    queue.push({node, t, i0: pos, n, env, V: Vv, x});
    until = t + n / FS;
    pos += n;
  }

  function fill() {
    if (!mode) return;
    const now = ctx.currentTime;
    while (queue.length && queue[0].t + queue[0].n / FS < now - 0.1) queue.shift();
    while (until - now < AHEAD) renderChunk();
  }

  // drop audio that is scheduled but not yet playing, so a change is heard at once
  function flush() {
    const now = ctx.currentTime;
    const keep = [];
    for (const c of queue) {
      if (c.t > now + 0.01) { c.node.stop(); c.node.disconnect(); }
      else keep.push(c);
    }
    queue = keep;
    if (queue.length) {
      const last = queue[queue.length - 1];
      until = last.t + last.n / FS;
      pos = last.i0 + last.n;
    } else until = now;
  }

  function playhead() {
    if (!ctx || !queue.length) return null;
    const now = ctx.currentTime;
    for (const c of queue) if (now >= c.t && now < c.t + c.n / FS) return {c, k: Math.floor((now - c.t) * FS)};
    return null;
  }

  function stop() {
    if (pump) { clearInterval(pump); pump = null; }
    if (ctx) {
      const ph = playhead();
      if (ph) pos = ph.c.i0 + ph.k;
      for (const c of queue) { try { c.node.stop(); } catch (e) {} c.node.disconnect(); }
    }
    queue = []; mode = null; setLegend();
  }

  function start(m) {
    const ph = playhead();
    if (ph) pos = ph.c.i0 + ph.k;     // carry on from where the listener is
    for (const c of queue) { try { c.node.stop(); } catch (e) {} c.node.disconnect(); }
    queue = []; until = ctx.currentTime;
    mode = m; setLegend();
    if (m === "rx") proc.set(q());
    fill();
    if (!pump) pump = setInterval(fill, 40);
  }

  async function loadClip(list) {
    let last;
    for (const u of [].concat(list)) {
      try { return await decode(await fetch(u).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); })); }
      catch (e) { last = e; }
    }
    throw last;
  }

  async function ensure() {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) throw new Error("this browser has no Web Audio support");
    if (!ctx) ctx = new AC({sampleRate: FS});
    if (ctx.state === "suspended") await ctx.resume();
    if (!src.a) {
      status.textContent = "loading audio…";
      const [a, b] = await Promise.all(urls.map(loadClip));
      src.a = prepare(a, false); src.b = prepare(b, false);
      status.textContent = "";
    }
    if (!proc) proc = R.makeReceiver(variant, {fs: FS, fA, fB, ...q()});
  }
  const guard = f => async () => {
    try { await f(); }
    catch (e) { status.textContent = `audio unavailable here (${e.message || e}); try opening the page in a web browser`; }
  };

  $("play").onclick = guard(async () => { await ensure(); start("rx"); });
  $("origA").onclick = guard(async () => { await ensure(); start("a"); });
  $("origB").onclick = guard(async () => { await ensure(); start("b"); });
  $("stop").onclick = () => stop();
  $("file").onchange = guard(async e => {
    const f = e.target.files[0];
    if (!f) return;
    await ensure();
    status.textContent = "decoding your file…";
    src.a = prepare(await decode(await f.arrayBuffer()), true);
    status.textContent = `${names[0]} is now “${f.name}”`;
    if (pos >= src.a.length) pos = 0;
    if (mode) start(mode);
  });

  root.querySelectorAll(".rx-controls input, .rx-controls select").forEach(inp => inp.addEventListener("input", () => {
    labels();
    if (!proc) return;
    proc.set(q());
    if (mode) { flush(); fill(); }
  }));
  labels();

  // scope: the last 25 ms at the playhead
  const g2 = canvas.getContext("2d");
  let attached = false;   // the panel may not be on the page yet when the first frame runs
  function draw() {
    if (root.isConnected) attached = true;
    else if (attached) { stop(); return; }   // removed from the page: stop the audio and the loop
    else { requestAnimationFrame(draw); return; }
    const w = canvas.clientWidth, h = canvas.height;
    if (w && canvas.width !== w) canvas.width = w;
    g2.clearRect(0, 0, canvas.width, h);
    g2.strokeStyle = "#ddd"; g2.lineWidth = 1;
    for (let k = 0; k <= 4; k++) { const y = 8 + (h - 16) * k / 4; g2.beginPath(); g2.moveTo(0, y); g2.lineTo(canvas.width, y); g2.stroke(); }
    const ph = mode && playhead();
    if (ph) {
      // gather the last SCOPE seconds from the scheduled chunks
      const n = Math.floor(SCOPE * FS), idx = queue.indexOf(ph.c);
      const take = key => {
        const outA = new Float32Array(n);
        let need = n, ci = idx, k = ph.k;
        while (need > 0 && ci >= 0) {
          const arr = queue[ci][key];
          if (!arr) break;
          const s = Math.max(0, k - need);
          outA.set(arr.subarray(s, k), need - (k - s));
          need -= k - s; ci--; if (ci >= 0) k = queue[ci].n;
        }
        return outA;
      };
      const W = canvas.width;
      const trace = (arr, col, lo, hi) => {
        g2.strokeStyle = col; g2.lineWidth = 2; g2.beginPath();
        for (let x = 0; x < W; x++) {
          const v = arr[Math.floor((x / W) * (arr.length - 1))];
          const y = h - 8 - (h - 16) * ((v - lo) / (hi - lo));
          x ? g2.lineTo(x, y) : g2.moveTo(x, y);
        }
        g2.stroke();
      };
      g2.fillStyle = "#888"; g2.font = "11px sans-serif";
      if (mode === "rx") {
        const e = take("env"), vv = take("V");
        let top = 1e-9;
        for (let i = 0; i < n; i++) top = Math.max(top, e[i], vv[i]);
        top *= 1.1;
        trace(e, "#e76f51", 0, top); trace(vv, "#1d3557", 0, top);
        g2.fillText(`${eng(top, "V")} full scale`, 6, 18);
      } else {
        trace(take("x"), "#1d3557", -1.1, 1.1);
      }
    }
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
  return root;
}
