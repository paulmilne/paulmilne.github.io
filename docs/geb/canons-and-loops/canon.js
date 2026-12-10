// GEB Part 8: a canon machine on Frederick the Great's theme, and an endlessly rising Shepard scale.

const C1 = "#1f5fa8", C2 = "#d9622b", NS = "http://www.w3.org/2000/svg";

// The Royal Theme (Musical Offering, BWV 1079), pitches in semitones above middle C. Rhythm simplified.
const THEME = (() => {
  const notes = [[0, 2], [3, 2], [7, 2], [8, 2], [-1, 2], [null, 1], [7, 1], [6, 1], [5, 1], [4, 1], [3, 1], [2, 1], [1, 1], [0, 1],
    [-1, 0.5], [-5, 0.5], [0, 1], [5, 1], [3, 2], [2, 2], [0, 4]];
  let t = 0; const ev = [];
  for (const [p, d] of notes) { if (p !== null) ev.push({ p, t, d }); t += d; }
  return { ev, T: t };
})();

const FORMS = {
  copy: { name: "Copy", f: (e) => e },
  transp: { name: "Transpose", f: (e, o) => ({ ...e, p: e.p + o.k }) },
  inv: { name: "Inversion", f: (e) => ({ ...e, p: -e.p }) },
  retro: { name: "Retrograde (crab)", f: (e) => ({ ...e, t: THEME.T - e.t - e.d }) },
  retinv: { name: "Retrograde inversion", f: (e) => ({ p: -e.p, t: THEME.T - e.t - e.d, d: e.d }) },
  aug: { name: "Augmentation ×2", f: (e) => ({ ...e, t: e.t * 2, d: e.d * 2 }) },
};
const PRESETS = [
  ["Canon at the octave", { form: "transp", k: 12, delay: 2 }],
  ["Crab canon", { form: "retro", k: 0, delay: 0 }],
  ["Canon by inversion", { form: "inv", k: 12, delay: 4 }],
  ["Canon by augmentation", { form: "aug", k: -12, delay: 0 }],
];

let ctx = null;
function audio() { if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)(); if (ctx.state === "suspended") ctx.resume(); return ctx; }
function note(ac, freq, t0, dur, gain = 0.18, pan = 0, type = "triangle") {
  const o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.value = freq;
  const p = ac.createStereoPanner ? ac.createStereoPanner() : null;
  g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(gain, t0 + 0.02); g.gain.setTargetAtTime(0, t0 + dur * 0.85, 0.05);
  o.connect(g); if (p) { p.pan.value = pan; g.connect(p); p.connect(ac.destination); } else g.connect(ac.destination);
  o.start(t0); o.stop(t0 + dur + 0.3);
}
const hz = (semi) => 261.63 * 2 ** (semi / 12);

export function mount(host) {
  host.innerHTML = "";
  const wrap = el("div", "font-size:.9rem"); host.appendChild(wrap);

  // ---- canon machine
  const b1 = box(wrap, "A canon machine on the Royal Theme");
  const pr = el("div", "display:flex;gap:.35rem;flex-wrap:wrap;margin-bottom:.45rem"); b1.appendChild(pr);
  const st = { form: "transp", k: 12, delay: 2, tempo: 132 };
  const pb = PRESETS.map(([name, s]) => { const b = button(name, () => { Object.assign(st, s); sync(); draw(); }); pr.appendChild(b); return [b, s]; });
  const ctl = el("div", "display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:.35rem 1rem;font-size:.82rem;margin-bottom:.4rem"); b1.appendChild(ctl);
  const fsel = document.createElement("select"); for (const k in FORMS) { const o = document.createElement("option"); o.value = k; o.textContent = FORMS[k].name; fsel.appendChild(o); }
  const kin = slider(-12, 12, 1), din = slider(0, 16, 1), tin = slider(60, 220, 4);
  const labs = [labelled(ctl, "Second voice", fsel), labelled(ctl, "Shift (semitones)", kin), labelled(ctl, "Delay (beats)", din), labelled(ctl, "Tempo (beats a minute)", tin)];
  fsel.onchange = () => { st.form = fsel.value; draw(); }; kin.oninput = () => { st.k = +kin.value; draw(); }; din.oninput = () => { st.delay = +din.value; draw(); }; tin.oninput = () => { st.tempo = +tin.value; draw(); };
  function sync() { fsel.value = st.form; kin.value = st.k; din.value = st.delay; tin.value = st.tempo; }
  sync();
  const svg = document.createElementNS(NS, "svg"); svg.style.cssText = "width:100%;display:block;background:#fbfcfe;border-radius:6px"; b1.appendChild(svg);
  const row = el("div", "display:flex;gap:.4rem;margin-top:.45rem;align-items:center;flex-wrap:wrap"); b1.appendChild(row);
  const play = button("▶ Play", () => playCanon()); play.style.cssText = chip(true);
  const solo = button("Theme alone", () => playCanon(true));
  const info = el("span", "font-size:.8rem;color:#666"); row.append(play, solo, info);

  function voice2() {
    const F = FORMS[st.form];
    return THEME.ev.map((e) => {
      const x = F.f(e, st);
      return { p: x.p + (st.form === "transp" ? 0 : st.k), t: x.t + st.delay, d: x.d };
    });
  }
  function draw() {
    playId++; b1.style.borderColor = "#d6dbe2"; b1.style.boxShadow = "none";
    pb.forEach(([b, s]) => (b.style.cssText = chip(s.form === st.form && s.k === st.k && s.delay === st.delay)));
    labs[1].textContent = `Shift (semitones): ${st.k > 0 ? "+" : ""}${st.k}`; labs[2].textContent = `Delay (beats): ${st.delay}`; labs[3].textContent = `Tempo: ${st.tempo} beats a minute`;
    const v1 = THEME.ev, v2 = voice2();
    const all = [...v1, ...v2], tmax = Math.max(...all.map((e) => e.t + e.d)), pmin = Math.min(...all.map((e) => e.p)) - 1, pmax = Math.max(...all.map((e) => e.p)) + 1;
    const W = 680, H = 230, X = (t) => 30 + (t / tmax) * (W - 40), Y = (p) => 10 + ((pmax - p) / (pmax - pmin)) * (H - 30);
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.innerHTML = "";
    for (let p = Math.ceil(pmin); p <= pmax; p++) if (((p % 12) + 12) % 12 === 0) { line(svg, 30, Y(p), W - 10, Y(p), "#dde3ea"); text(svg, 26, Y(p) + 4, p === 0 ? "C4" : `C${4 + p / 12}`, "end"); }
    for (let t = 0; t <= tmax; t += 4) { line(svg, X(t), 8, X(t), H - 18, "#eef1f5"); text(svg, X(t), H - 4, String(t), "middle"); }
    const bar = (e, c) => { const r = document.createElementNS(NS, "rect"); Object.entries({ x: X(e.t), y: Y(e.p) - 4, width: Math.max(2, X(e.t + e.d) - X(e.t) - 1.5), height: 8, rx: 2, fill: c, opacity: .85 }).forEach(([k, v]) => r.setAttribute(k, v)); svg.appendChild(r); return r; };
    bars = [v1.map((e) => [e, bar(e, C1)]), v2.map((e) => [e, bar(e, C2)])];
    head = document.createElementNS(NS, "line"); Object.entries({ x1: 0, x2: 0, y1: 8, y2: H - 18, stroke: "#333", "stroke-width": 1.5, opacity: 0 }).forEach(([k, v]) => head.setAttribute(k, v)); svg.appendChild(head);
    Xs = X;
    info.innerHTML = "";
    lamp1 = lamp(C1, "theme"); lamp2 = lamp(C2, `second voice: ${FORMS[st.form].name.toLowerCase()}`); info.append(lamp1, lamp2);
  }
  let bars = [[], []], head = null, Xs = null, lamp1 = null, lamp2 = null, playId = 0;
  function lamp(c, t) { const s = el("span", "display:inline-flex;align-items:center;gap:.3rem;margin-right:.7rem;padding:.05rem .45rem;border-radius:999px;transition:background .08s"); s.innerHTML = `<b style="color:${c}">■</b> ${t}`; s.dataset.c = c; return s; }
  function light(l, on) { if (!l) return; l.style.background = on ? l.dataset.c : "transparent"; l.style.color = on ? "#fff" : ""; l.firstChild.style.color = on ? "#fff" : l.dataset.c; }
  function show(beat, alone) {
    // which voice is sounding at this beat: light its label, its notes and the panel border
    const on = [0, 1].map((v) => (v === 1 && alone) ? false : bars[v].some(([e]) => beat >= e.t && beat < e.t + e.d));
    [0, 1].forEach((v) => bars[v].forEach(([e, r]) => { const a = !(v === 1 && alone) && beat >= e.t && beat < e.t + e.d; r.setAttribute("opacity", beat < 0 ? .85 : a ? 1 : .35); r.setAttribute("stroke", a ? "#111" : "none"); }));
    light(lamp1, on[0]); light(lamp2, on[1]);
    b1.style.borderColor = on[0] ? C1 : on[1] ? C2 : "#d6dbe2";
    b1.style.boxShadow = on[0] && on[1] ? `0 0 0 3px ${C2}` : on[0] || on[1] ? `0 0 0 1px ${on[0] ? C1 : C2}` : "none";
    if (head) { head.setAttribute("opacity", beat < 0 ? 0 : .7); if (beat >= 0) { head.setAttribute("x1", Xs(beat)); head.setAttribute("x2", Xs(beat)); } }
  }
  function playCanon(alone = false) {
    const ac = audio(), spb = 60 / st.tempo, t0 = ac.currentTime + 0.1;
    THEME.ev.forEach((e) => note(ac, hz(e.p), t0 + e.t * spb, e.d * spb, 0.16, -0.4));
    if (!alone) voice2().forEach((e) => note(ac, hz(e.p), t0 + e.t * spb, e.d * spb, 0.14, 0.4, "sine"));
    const end = Math.max(...[...bars[0], ...(alone ? [] : bars[1])].map(([e]) => e.t + e.d));
    const id = ++playId;
    const tick = () => {
      if (id !== playId) return;
      const beat = (ac.currentTime - t0) / spb;
      if (beat > end) { show(-1); return; }
      show(beat, alone); requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
  draw();
  host.__show = (beat, alone) => show(beat, alone);

  // ---- Shepard scale
  const b2 = box(wrap, "The endlessly rising scale (Shepard tones)");
  b2.appendChild(el("div", "font-size:.84rem;margin-bottom:.4rem", "Each tone is a stack of octaves under a fixed bell-shaped loudness curve. As the scale rises, the top octaves fade out and new bottom ones fade in, so after twelve steps the sound is exactly where it started, yet every step sounded like a step up."));
  const r2 = el("div", "display:flex;gap:.4rem;align-items:center;flex-wrap:wrap"); b2.appendChild(r2);
  const up = button("▶ Rise for 36 steps", () => shepard(1)); up.style.cssText = chip(true);
  const down = button("Fall for 36 steps", () => shepard(-1));
  r2.append(up, down);
  const svg2 = document.createElementNS(NS, "svg"); svg2.setAttribute("viewBox", "0 0 680 170"); svg2.style.cssText = "width:100%;display:block;margin-top:.4rem"; b2.appendChild(svg2);
  const base = 32.7, OCT = 8, mu = Math.log2(261.63 / base), sigma = 1.6;
  const amp = (f) => Math.exp(-((Math.log2(f / base) - mu) ** 2) / (2 * sigma * sigma));
  function drawShepard(step) {
    svg2.innerHTML = "";
    line(svg2, 20, 150, 660, 150, "#999");
    let d = ""; for (let x = 0; x <= 640; x += 4) { const l = (x / 640) * OCT; d += (x ? "L" : "M") + (20 + x) + "," + (150 - 120 * Math.exp(-((l - mu) ** 2) / (2 * sigma * sigma))); }
    const p = document.createElementNS(NS, "path"); p.setAttribute("d", d); p.setAttribute("fill", "none"); p.setAttribute("stroke", "#c7d0db"); p.setAttribute("stroke-dasharray", "4 4"); svg2.appendChild(p);
    const sc = ((step % 12) + 12) % 12;
    for (let o = 0; o < OCT; o++) { const l = o + sc / 12, x = 20 + (l / OCT) * 640, a = Math.exp(-((l - mu) ** 2) / (2 * sigma * sigma)); line(svg2, x, 150, x, 150 - 120 * a, C1, null, 4); }
    text(svg2, 20, 166, "low", "start"); text(svg2, 660, 166, "high (log frequency)", "end"); text(svg2, 340, 14, `step ${step}: pitch class ${["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B"][sc]}`, "middle", "#333", 12);
  }
  drawShepard(0);
  let timers = [];
  function shepard(dir) {
    timers.forEach(clearTimeout); timers = [];
    const ac = audio(), dt = 0.32, t0 = ac.currentTime + 0.1;
    b2.style.borderColor = C1; b2.style.boxShadow = `0 0 0 1px ${C1}`;
    timers.push(setTimeout(() => { b2.style.borderColor = "#d6dbe2"; b2.style.boxShadow = "none"; }, (0.1 + 36 * dt) * 1000));
    for (let s = 0; s < 36; s++) {
      const step = dir * s, sc = ((step % 12) + 12) % 12;
      for (let o = 0; o < OCT; o++) { const f = base * 2 ** (o + sc / 12); note(ac, f, t0 + s * dt, dt * 0.95, 0.09 * amp(f), 0, "sine"); }
      timers.push(setTimeout(() => drawShepard(step), (0.1 + s * dt) * 1000));
    }
  }
}

function slider(min, max, step) { const r = document.createElement("input"); Object.assign(r, { type: "range", min, max, step }); r.style.width = "100%"; return r; }
function labelled(parent, t, input) { const l = el("label", "display:flex;flex-direction:column;gap:.1rem"); const s = el("span", "", t); l.append(s, input); parent.appendChild(l); return s; }
function box(parent, title) { const b = el("div", "border:2px solid #d6dbe2;border-radius:8px;padding:.7rem .9rem;margin:.6rem 0;transition:border-color .08s,box-shadow .08s"); b.appendChild(el("div", "font-weight:600;margin-bottom:.4rem", title)); parent.appendChild(b); return b; }
function el(tag, css = "", t) { const e = document.createElement(tag); if (css) e.style.cssText = css; if (t !== undefined) e.textContent = t; return e; }
function button(t, f) { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = f; b.style.cssText = chip(false); return b; }
function chip(on) { return `font:inherit;font-size:.8rem;padding:.18rem .6rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? C1 : "#ccc"};background:${on ? C1 : "#fff"};color:${on ? "#fff" : "inherit"}`; }
function line(s, x1, y1, x2, y2, c, dash, w = 1) { const l = document.createElementNS(NS, "line"); Object.entries({ x1, y1, x2, y2, stroke: c, "stroke-width": w }).forEach(([k, v]) => l.setAttribute(k, v)); if (dash) l.setAttribute("stroke-dasharray", dash); s.appendChild(l); }
function text(s, x, y, t, anchor = "start", fill = "#777", size = 10) { const e = document.createElementNS(NS, "text"); Object.entries({ x, y, "text-anchor": anchor, fill, "font-size": size, "font-family": "inherit" }).forEach(([k, v]) => e.setAttribute(k, v)); e.textContent = t; s.appendChild(e); }
