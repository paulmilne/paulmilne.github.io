// calcui.js: an interactive Sinclair Scientific, driven by the model in sinclair.js.
//
// calculator(S) returns an element usable as an Observable view: its value is
// the state after the last keystroke, and it dispatches "input" on each key.

const SEG = {            // segments a b c d e f g
  '0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg',
  '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', '-': 'g', ' ': '',
};
const SEG_PATH = {       // in a 20 x 36 cell, slanted slightly
  a: 'M5,2 L17,2 L15,5 L7,5 Z', b: 'M18,3 L17,16 L14,14 L15,6 Z', c: 'M17,20 L16,33 L13,30 L14,22 Z',
  d: 'M3,34 L15,34 L13,31 L5,31 Z', e: 'M2,20 L4,22 L3,30 L0,33 Z', f: 'M3,3 L6,6 L5,14 L2,16 Z',
  g: 'M3,18 L5,16 L15,16 L17,18 L15,20 L5,20 Z',
};

function displaySVG(text, lit = 1) {
  // text: 9 characters: sign, 5 mantissa digits, exponent sign, 2 exponent digits
  const W = 24, chars = text.split('');
  let s = `<svg viewBox="-6 -4 ${W * 9 + 12} 44" class="sc-disp" role="img" aria-label="${text}">`;
  chars.forEach((ch, i) => {
    const x = i * W + (i >= 6 ? 8 : 0);
    s += `<g transform="translate(${x},0)">`;
    for (const k of 'abcdefg') {
      const on = (SEG[ch] || '').includes(k);
      s += `<path d="${SEG_PATH[k]}" class="${on ? 'on' : 'off'}" style="${on ? `opacity:${lit}` : ''}"/>`;
    }
    if (i === 1) s += `<circle cx="20" cy="33" r="1.8" class="on" style="opacity:${lit}"/>`;
    s += '</g>';
  });
  return s + '</svg>';
}

function dispText(c) {
  const d = c.display();              // e.g. " 1.2345 -03"
  const sign = d[0], mant = d.slice(1, 7).replace('.', ''), es = d[8], ex = d.slice(9, 11);
  return sign + mant + es + ex;
}

const LAYOUT = [
  [['up', '▲'], ['C', 'C'], null, null],
  [['7', '7'], ['8', '8'], ['9', '9'], ['x', '×', 'log', '10ˣ']],
  [['4', '4'], ['5', '5'], ['6', '6'], ['/', '÷', 'tan', 'tan⁻¹']],
  [['1', '1'], ['2', '2'], ['3', '3'], ['+', '+', 'sin', 'sin⁻¹']],
  [['down', '▼'], ['0', '0'], ['E', 'E'], ['-', '−', 'cos', 'cos⁻¹']],
];

export const regHTML = (name, R, S) => {
  const d = String(R).padStart(11, '0').split('');
  const cls = ['s', 'es', 'e', 'e', 'x', 'm', 'm', 'm', 'm', 'm', 'm'];
  return `<div class="sc-reg"><span class="sc-rn">${name}</span>${d.map((v, i) => `<span class="sc-d ${cls[i]}">${v}</span>`).join('')}</div>`;
};

export function calculator(S, opts = {}) {
  const c = new S.Sinclair();
  const root = document.createElement('div');
  root.className = 'sc-calc';
  root.innerHTML = `
    <div class="sc-body">
      <div class="sc-window"><div class="sc-dispwrap"></div></div>
      <div class="sc-keys"></div>
    </div>
    <div class="sc-side">
      <label class="sc-speed"><input type="checkbox"> Run at the real calculator's speed</label>
      <div class="sc-status"></div>
      <div class="sc-regs"></div>
      <div class="sc-legend"><span class="s">sign</span> <span class="es">exponent sign</span> <span class="e">exponent</span> <span class="m">mantissa (units, then five decimals)</span></div>
      <div class="sc-tape"></div>
    </div>`;
  const disp = root.querySelector('.sc-dispwrap'), keys = root.querySelector('.sc-keys'),
    status = root.querySelector('.sc-status'), regs = root.querySelector('.sc-regs'),
    tape = root.querySelector('.sc-tape'), speed = root.querySelector('.sc-speed input');
  let busy = false, tapeKeys = [], last = {steps: 0, seconds: 0, key: null, trace: null};

  const render = (lit = 1) => {
    disp.innerHTML = displaySVG(dispText(c), lit);
    regs.innerHTML = regHTML('A', c.A, S) + regHTML('B', c.B, S) + regHTML('C', c.C, S);
    const armed = c.f.low ? '▼ armed' : c.f.upLow ? '▲ armed' : '';
    status.innerHTML = last.key == null ? 'Press keys, or type them: digits, E, + − * /, ↑ ↓ for ▲ ▼, Esc to clear.' :
      `Last key: <b>${last.steps.toLocaleString('en-GB')}</b> instructions, about <b>${last.seconds < 0.1 ? (last.seconds * 1000).toFixed(0) + ' ms' : last.seconds.toFixed(1) + ' s'}</b> on the real calculator. ${armed}`;
    tape.textContent = tapeKeys.join(' ');
  };

  const label = k => ({up: '▲', down: '▼', x: '×', '/': '÷', '-': '−'})[k] ?? k;
  const press = k => {
    if (busy) return;
    if (k === 'C') { c.t = 0; c.reset(); tapeKeys = []; last = {steps: 0, seconds: 0, key: null}; render(); emit(); return; }
    const traced = (k === '+' || k === '-' || k === '/') && c.f.upLow;
    if (traced) c.trace = [];
    const steps = c.press(k);
    last = {steps, seconds: steps * S.T_INSTR, key: k, trace: c.trace};
    c.trace = null;
    tapeKeys.push(label(k));
    if (tapeKeys.length > 40) tapeKeys = tapeKeys.slice(-40);
    if (speed.checked && last.seconds > 0.05) {
      busy = true; root.classList.add('sc-busy');
      const t0 = performance.now(), dur = last.seconds * 1000;
      const tick = () => {
        const f = (performance.now() - t0) / dur;
        if (f >= 1) { busy = false; root.classList.remove('sc-busy'); render(); emit(); return; }
        disp.innerHTML = displaySVG('         ', 1);
        status.innerHTML = `Working… ${((dur - (performance.now() - t0)) / 1000).toFixed(1)} s to go`;
        requestAnimationFrame(tick);
      };
      tick();
    } else { render(); emit(); }
  };
  const emit = () => {
    root.value = {display: c.display(), value: c.shown(), A: c.A, B: c.B, C: c.C, ...last};
    root.dispatchEvent(new CustomEvent('input', {bubbles: true}));
  };

  for (const row of LAYOUT) for (const k of row) {
    const b = document.createElement('button');
    if (!k) { b.className = 'sc-key sc-blank'; b.disabled = true; keys.appendChild(b); continue; }
    b.className = 'sc-key' + (k[2] ? ' sc-op' : '') + (k[0] === 'up' || k[0] === 'down' ? ' sc-arrow' : '');
    b.innerHTML = (k[2] ? `<span class="sc-fn">${k[2]} <i>${k[3]}</i></span>` : '') + `<span class="sc-main">${k[1]}</span>`;
    b.title = k[2] ? `${k[1]}; ▲ then this key: ${k[2]}; ▼ then this key: ${k[3]}` : k[1];
    b.addEventListener('click', () => press(k[0]));
    keys.appendChild(b);
  }
  root.tabIndex = 0;
  root.addEventListener('keydown', e => {
    const map = {ArrowUp: 'up', ArrowDown: 'down', '*': 'x', x: 'x', Escape: 'C', c: 'C', e: 'E', E: 'E', Enter: '+'};
    const k = map[e.key] ?? (/^[0-9+\-/]$/.test(e.key) ? e.key : null);
    if (k) { e.preventDefault(); press(k); }
  });
  for (const k of (opts.keys || '').split(/\s+/).filter(Boolean)) press(k);
  render(); emit();
  root.press = press;
  return root;
}

export const CSS = `
.sc-calc { display: flex; flex-wrap: wrap; gap: 1.2rem; align-items: flex-start; margin: 1rem 0; outline: none; }
.sc-body { background: #1b1b1f; border-radius: 14px; padding: 14px 14px 16px; width: 260px; box-shadow: 0 2px 8px rgba(0,0,0,.25); }
.sc-window { background: #2a0d14; border-radius: 6px; padding: 10px 6px; margin-bottom: 14px; box-shadow: inset 0 0 6px #000; }
.sc-disp { width: 100%; height: auto; display: block; }
.sc-disp .on { fill: #ff2a2a; filter: drop-shadow(0 0 1.5px #ff4040); }
.sc-disp .off { fill: #3a1218; }
.sc-busy .sc-disp .on { fill: #3a1218; filter: none; }
.sc-keys { display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; }
.sc-key { position: relative; height: 42px; border-radius: 6px; border: none; background: #e9e6dc; color: #111; font: 600 1.05rem system-ui, sans-serif; cursor: pointer; padding: 10px 0 0; }
.sc-key:active { transform: translateY(1px); background: #d6d2c6; }
.sc-key.sc-op { background: #2f6fb0; color: #fff; }
.sc-key.sc-arrow { background: #c9c4b5; }
.sc-key.sc-blank { background: transparent; cursor: default; }
.sc-fn { position: absolute; top: 2px; left: 0; right: 0; font: 500 .56rem system-ui, sans-serif; opacity: .85; letter-spacing: .02em; }
.sc-fn i { font-style: normal; opacity: .8; }
.sc-side { flex: 1 1 300px; min-width: 260px; font-size: .86rem; }
.sc-status { min-height: 2.6em; margin: .4rem 0 .6rem; }
.sc-reg { font: 1rem ui-monospace, SFMono-Regular, Menlo, monospace; margin: .15rem 0; white-space: nowrap; }
.sc-rn { display: inline-block; width: 1.4em; font-weight: 700; opacity: .7; }
.sc-d { display: inline-block; width: 1.25em; text-align: center; border-radius: 3px; margin-right: 1px; }
.sc-d.s, .sc-legend .s { background: #f4d6d6; } .sc-d.es, .sc-legend .es { background: #f6e3c4; }
.sc-d.e, .sc-legend .e { background: #fbf0c0; } .sc-d.m, .sc-legend .m { background: #d6e7f4; }
.sc-d.x { background: #eee; color: #999; }
.sc-legend { font-size: .74rem; margin: .4rem 0; } .sc-legend span { padding: 0 .3em; border-radius: 3px; }
.sc-tape { font: .8rem ui-monospace, monospace; opacity: .7; min-height: 1.2em; }
.sc-speed { font-size: .82rem; }
`;
