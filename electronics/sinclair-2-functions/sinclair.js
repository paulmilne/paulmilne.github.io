// sinclair.js: a register-level model of the Sinclair Scientific (1974)
//
// The calculator's TMS0805 chip holds three 11-digit BCD registers, A, B and C.
// Here each register is a JavaScript integer below 1e11, digit 0 being the most
// significant (S10 on the chip) and digit 10 the least (S0):
//
//   digit   0     1     2-3    4      5        6-10
//           sign  esign exp    spare  units    fraction (5 digits)
//
// Signs are stored as 0 (positive) or 5 (negative). In the working form used
// for calculation the mantissa's units digit is digit 5, so the 7-digit field
// in digits 4-10 holds the mantissa times 100000.
//
// The algorithms follow the annotated listing of the calculator's 320-word ROM
// published by Ken Shirriff (righto.com/sinclair). This is an independent
// model written in structured JavaScript, not an emulation of the ROM: it
// carries out the same decimal register operations in the same order, keeps
// the chip's single condition flag `cc` where the program depends on it, and
// counts the instructions each step would take, so that it reproduces the
// calculator's results, its bugs and its timing.

const P = i => 10 ** (10 - i);                 // place value of digit i
const POW10 = n => 10 ** n;

// field helpers: digits lo..hi of register R
export function field(R, lo, hi) { return Math.floor(R / P(hi)) % POW10(hi - lo + 1); }
function put(R, lo, hi, v) { return R - field(R, lo, hi) * P(hi) + v * P(hi); }

// Named digit fields (the chip's masks)
const F = {
  ALL: [0, 10], MS: [0, 0], ES: [1, 1], EXP: [2, 3], EXPSG: [0, 3], TOP: [0, 5],
  D4: [4, 4], MANT: [4, 10], CNT: [4, 8], D5: [5, 5], LOW: [10, 10],
};

// Seconds per instruction, calibrated against the published timings of
// sin 1 (7.5 s), arccos 0.2 (about 15 s) and arccos 0.0005 (1 min 48 s).
export const T_INSTR = 0.37e-3;

export class Sinclair {
  constructor() { this.reset(); }

  reset() {
    this.A = 0; this.B = 0; this.C = 0; this.cc = 0;
    this.t = this.t ?? 0;          // instruction counter keeps running through a reset
    this.f = {upLow: false, low: false, tan: false, cosTan: false, ret1: false,
              emode: false, opdone: false, newexp: false};
    this.count = 0;                // digits entered (kept in C's digit 4 on the chip)
    this.trace = this.trace ?? null;  // optional per-iteration trace for plots; kept through a reset
  }

  // ----- register primitives (each counts as one instruction) -----
  get(r, m) { return field(this[r], ...F[m]); }
  set(r, m, v) { this[r] = put(this[r], ...F[m], v); }
  addTo(dst, x, m, k) {            // dst.field = x.field + k (k a number or register name)
    const [lo, hi] = F[m], n = POW10(hi - lo + 1);
    const y = typeof k === 'string' ? field(this[k], lo, hi) : k;
    let s = field(this[x], lo, hi) + y;
    if (s >= n) { s -= n; this.cc = 1; }
    this[dst] = put(this[dst], lo, hi, s); this.t++;
  }
  subTo(dst, x, m, k) {            // dst.field = x.field - k ; dst null for compare
    const [lo, hi] = F[m], n = POW10(hi - lo + 1);
    const y = typeof k === 'string' ? field(this[k], lo, hi) : k;
    let s = field(this[x], lo, hi) - y;
    if (s < 0) { s += n; this.cc = 1; }
    if (dst) this[dst] = put(this[dst], lo, hi, s);
    this.t++;
  }
  copy(dst, src, m) { const [lo, hi] = F[m]; this[dst] = put(this[dst], lo, hi, field(this[src], lo, hi)); this.t++; }
  setK(dst, m, k) { const [lo, hi] = F[m]; this[dst] = put(this[dst], lo, hi, k); this.t++; }
  swap(x, y, m) {
    const [lo, hi] = F[m], a = field(this[x], lo, hi), b = field(this[y], lo, hi);
    this[x] = put(this[x], lo, hi, b); this[y] = put(this[y], lo, hi, a); this.t++;
  }
  shl(r, m) { const [lo, hi] = F[m]; this[r] = put(this[r], lo, hi, (field(this[r], lo, hi) * 10) % POW10(hi - lo + 1)); this.t++; }
  shr(r, m) { const [lo, hi] = F[m]; this[r] = put(this[r], lo, hi, Math.floor(field(this[r], lo, hi) / 10)); this.t++; }
  // branch on the condition flag: returns true if taken, and clears it
  br(onSet) { this.t++; const taken = onSet ? this.cc === 1 : this.cc === 0; this.cc = 0; return taken; }
  test(flag) { this.t++; if (this.f[flag]) this.cc = 1; }

  // ----- keyboard -----
  // keys: '0'-'9', 'E', '+', '-', 'x', '/', 'up', 'down', 'C'
  press(key) {
    const t0 = this.t;
    this.cc = 0; this.B = 0;
    this.A = put(this.A, 4, 4, 0);                      // the display shift clears digit 4
    if (key === 'C') { this.reset(); return 1; }
    if (/^[0-9]$/.test(key)) this.digit(+key);
    else if (key === 'E') { this.f.emode = true; this.f.newexp = true; this.t += 3; }
    else if (key === 'up') { this.f.upLow = true; this.t += 2; }
    else if (key === 'down') { this.f.low = true; this.f.upLow = true; this.t += 3; }
    else if (key === '+') { if (this.f.upLow) this.trig(); else this.addsub(); }
    else if (key === '-') {
      if (this.f.upLow) { this.f.cosTan = true; this.trig(); }
      else {
        if (this.f.newexp) {        // E - : negate the exponent
          this.addTo('A', 'A', 'ES', 5);
          if (this.br(false)) return this.t - t0;
        }
        this.addTo('A', 'A', 'MS', 5); this.cc = 0;
        this.addsub();
      }
    }
    else if (key === 'x') { if (this.f.upLow) this.logKey(); else this.mult(); }
    else if (key === '/') {
      if (this.f.upLow) { this.f.tan = true; this.f.cosTan = true; this.trig(); }
      else { this.f.cosTan = true; this.divide(); }
    }
    return this.t - t0;
  }

  digit(d) {
    if (this.f.emode) {             // exponent digit
      this.f.newexp = false;
      this.set('A', 'EXP', (this.get('A', 'EXP') * 10 + d) % 100); this.t += 4;
      return;
    }
    if (this.f.opdone) { this.A = 0; this.f.opdone = false; this.count = 0; }
    const pos = 5 + this.count;     // digit position for this keystroke
    if (pos <= 10) this.A = put(this.A, pos, pos, d);
    this.count = (this.count + 1) % 10;
    this.t += 6 + this.count;
  }

  // ----- finishing: normalise, then copy A to C -----
  normalize() {
    this.subTo(null, 'A', 'MANT', 1);                    // mantissa zero?
    if (this.br(true)) { this.reset(); this.zeroed = true; return; }
    for (;;) {                                           // shift left until digit 4 is non-zero
      this.subTo(null, 'A', 'D4', 1);
      if (this.br(false)) break;
      this.shl('A', 'MANT');
      this.subTo(null, 'A', 'ES', 5);
      if (this.br(false)) {                              // exponent negative: magnitude up
        this.addTo('A', 'A', 'EXP', 1);
      } else {
        this.subTo('A', 'A', 'EXP', 1);
        if (!this.br(false)) {                           // went below zero
          this.setK('A', 'ES', 5); this.setK('A', 'EXP', 1);
        }
        this.subTo('A', 'A', 'EXP', 1); this.addTo('A', 'A', 'EXP', 1);
      }
      this.br(false); this.t++;
    }
    this.shr('A', 'MANT');                               // back one place: units in digit 5
    this.subTo(null, 'A', 'ES', 5);
    if (!this.br(true)) { this.subTo('A', 'A', 'EXP', 1); this.subTo('A', 'A', 'EXP', 1); }
    this.addTo('A', 'A', 'EXP', 1);
    this.br(false);
    if (this.f.ret1) return;                             // 'subroutine' return into division
    this.finish();
  }
  finish() {
    this.t++;
    const f = this.f;
    f.emode = f.newexp = false; f.opdone = true; this.t += 2;
    f.upLow = f.low = f.tan = f.cosTan = f.ret1 = false;
    this.subTo(null, 'A', 'EXP', 1);                     // exponent zero: clear its sign
    if (!this.br(false)) {
      for (;;) { this.addTo('A', 'A', 'ES', 5); if (!this.br(false)) break; }
    }
    this.copy('C', 'A', 'ALL');
    this.count = 0;
    this.t++;
  }

  // ----- addition and subtraction: A = C + A -----
  addsub() {
    this.count = 0;
    this.setK('C', 'D4', 0);
    this.copy('B', 'C', 'ALL');
    this.addTo('C', 'A', 'EXP', 'B'); this.br(false);
    this.addTo('C', 'A', 'ES', 'B'); this.subTo('C', 'C', 'ES', 5);
    let differ = this.br(false);
    if (!differ) {                                       // exponents of the same sign
      this.subTo(null, 'A', 'EXP', 'B');
      if (!this.br(false)) this.swap('A', 'B', 'ALL');
      this.subTo('C', 'A', 'EXP', 'B');
    }
    this.subTo(null, 'A', 'ES', 5);                      // make A the one with the positive exponent
    if (!this.br(true)) this.swap('A', 'B', 'ALL');
    this.subTo(null, 'A', 'MANT', 1);                    // make A non-zero
    if (!this.br(false)) this.swap('A', 'B', 'ALL');
    for (;;) {                                           // align: shift B right by the exponent difference
      this.subTo('C', 'C', 'EXP', 1);
      if (this.br(true)) break;
      this.shr('B', 'MANT'); this.br(false);
    }
    this.addTo('C', 'A', 'MS', 'B'); this.subTo('C', 'C', 'MS', 5);
    let tryAdd = !this.br(false);
    for (;;) {
      if (tryAdd) {
        this.addTo('A', 'A', 'MANT', 'B');
        if (this.br(false)) break;                       // no overflow: done
        this.swap('A', 'B', 'MANT'); this.swap('A', 'B', 'MS');
      }
      this.subTo('A', 'A', 'MANT', 'B');                 // subtract; if negative, add back and swap
      if (this.br(true)) { tryAdd = true; continue; }
      this.br(false); break;
    }
    this.normalize();
  }

  // ----- multiplication and division -----
  mult() {
    this.count = 0;
    this.setK('C', 'D4', 0);
    this.copy('B', 'C', 'ALL');
    this.swap('A', 'B', 'MANT');                         // B = this entry, A = previous
    this.addTo('C', 'A', 'ES', 'B'); this.subTo('C', 'C', 'ES', 5);
    if (this.br(false)) {                                // exponent signs differ: subtract magnitudes
      this.subTo(null, 'A', 'EXP', 'B');
      if (!this.br(false)) this.swap('A', 'B', 'EXPSG');
      this.subTo('A', 'A', 'EXP', 'B'); this.br(false);
    } else {
      this.addTo('A', 'A', 'EXP', 'B');
    }
    this.addTo('A', 'A', 'MS', 'B'); this.br(false);     // sign of the product
    this.test('cosTan');
    this.setK('A', 'MANT', 0);
    if (this.br(true)) return this.divMant();
    this.multMant();
    if (this.f.low) return this.alogRet();
    this.normalize();
  }
  multMant() {                                           // A = B x C by repeated addition, digit by digit
    do {
      this.shr('A', 'MANT');
      for (;;) {
        this.subTo(null, 'C', 'LOW', 1);
        if (this.br(true)) break;
        this.subTo('C', 'C', 'LOW', 1);
        this.addTo('A', 'A', 'MANT', 'B');
        if (!this.br(false)) break;                      // overflow ends this digit early
      }
      this.shr('C', 'MANT');
      this.subTo(null, 'C', 'MANT', 1);
    } while (this.br(false));
    this.t++;
  }
  divide() {
    this.f.ret1 = true; this.t += 3;
    this.normalize();                                    // normalise the divisor
    if (this.zeroed) { this.zeroed = false; return; }    // dividing by zero resets the calculator
    this.f.ret1 = false; this.t++;
    this.addTo('A', 'A', 'ES', 5); this.br(false);       // dividing: negate the exponent
    this.t++;
    this.mult();
  }
  divMant() {                                            // A = C / B by long division, 6 digits
    this.setK('A', 'D4', 4);                             // digit counter
    for (;;) {
      this.subTo(null, 'C', 'MANT', 'B');
      if (!this.br(true)) {
        this.subTo('C', 'C', 'MANT', 'B'); this.addTo('A', 'A', 'MANT', 1); this.br(false);
        continue;
      }
      this.addTo('C', 'A', 'D4', 1);
      if (this.br(true)) break;
      this.shl('A', 'MANT'); this.copy('A', 'C', 'D4'); this.shl('C', 'MANT'); this.br(false);
    }
    this.setK('A', 'D4', 0);
    this.test('upLow');
    if (this.br(true)) return this.addLog();
    this.normalize();
  }

  // ----- trigonometry: rotate a vector in steps of 0.001 radian -----
  trig() {
    for (;;) {                                           // shift the mantissa right by |exponent|
      this.subTo('A', 'A', 'EXP', 1);
      if (this.br(true)) break;
      this.shr('A', 'MANT'); this.br(false);
    }
    this.setK('A', 'EXPSG', 1); this.subTo('A', 'A', 'EXPSG', 1);   // clear signs and exponent
    this.C = 0; this.t++;
    const tr = this.trace;
    this.test('low');
    let enterBody = false;
    if (this.br(true)) {
      this.test('tan');
      if (this.br(true)) {                               // arctan: start at (x, y) = (z, 1)
        this.copy('C', 'A', 'ALL');
        this.setK('B', 'D5', 1);
        this.br(false);
        enterBody = true;
      } else {
        this.addTo('A', 'A', 'CNT', 1);                  // asin/acos: target + 0.001 (undone below)
      }
    }
    if (!enterBody) {
      this.setK('B', 'CNT', 5); this.shr('B', 'MANT');   // sin = 0.0005
      this.addTo('C', 'C', 'D5', 1);                     // cos = 1
    }
    for (;;) {
      if (!enterBody) {                                  // TRIGLOOP: count down the angle in milliradians
        this.subTo('A', 'A', 'CNT', 1);
        if (this.br(true)) return this.trigDone();
      }
      enterBody = false;
      // TRGLOOP2: C = C - B/1000, B = B + C/1000, each rounded
      for (let i = 0; i < 3; i++) { this.C = (this.C * 10) % 1e11; this.t++; }
      this.addTo('C', 'C', 'CNT', 5);
      this.subTo('C', 'C', 'ALL', 'B');
      for (let i = 0; i < 3; i++) { this.C = Math.floor(this.C / 10); this.t++; }
      for (let i = 0; i < 3; i++) { this.B = (this.B * 10) % 1e11; this.t++; }
      this.addTo('C', 'C', 'CNT', 5);
      this.addTo('B', 'C', 'ALL', 'B');
      this.subTo('C', 'C', 'CNT', 5);
      for (let i = 0; i < 3; i++) { this.B = Math.floor(this.B / 10); this.t++; }
      if (tr) tr.push([this.C, this.B]);
      this.test('low');
      if (this.br(false)) continue;                      // plain sin/cos/tan: next step
      // arc functions (or a plain function after a carry or borrow): count the steps
      this.addTo('A', 'A', 'EXPSG', 1);
      this.test('tan');
      if (!this.br(false)) {                             // arctan: stop when x goes negative
        this.subTo(null, 'C', 'D4', 1);
        if (this.br(true)) { enterBody = true; continue; }
        this.br(false);
        return this.arcDone();
      }
      this.test('cosTan');
      if (!this.br(true)) {                              // arcsin: stop when sin exceeds the target
        this.subTo(null, 'A', 'MANT', 'B');
        if (this.br(false)) { enterBody = true; continue; }
        this.br(false);
        return this.arcDone();
      }
      this.subTo(null, 'A', 'MANT', 1);                  // arccos: stop when cos falls below the target
      this.swap('A', 'B', 'MANT');
      this.subTo(null, 'C', 'MANT', 'B');
      this.swap('A', 'B', 'MANT');
      if (this.br(false)) { enterBody = true; continue; }
      return this.arcDone();
    }
  }
  arcDone() {                                            // step count / 1000 is the angle
    for (let i = 0; i < 5; i++) { this.A = Math.floor(this.A / 10); this.t++; }
    this.t++;
    this.normalize();
  }
  trigDone() {
    this.test('tan');
    if (this.br(true)) {                                 // tan = sin / cos
      this.copy('A', 'C', 'ALL'); this.copy('C', 'B', 'ALL'); this.B = 0; this.t++;
      this.f.upLow = false; this.t++;
      this.cc = 0; this.t++;
      return this.divide();
    }
    this.test('cosTan');
    if (this.br(true)) this.copy('B', 'C', 'ALL');
    this.swap('A', 'B', 'ALL');
    this.t++;
    this.normalize();
  }

  // ----- logarithms: count multiplications by 0.99 -----
  logKey() {
    this.test('low');
    if (this.br(false)) return this.log();
    // antilog: split the argument into integer and fractional parts
    for (;;) {
      this.subTo(null, 'A', 'EXP', 1);
      if (this.br(true)) break;                          // exponent zero
      this.subTo(null, 'A', 'ES', 5);
      if (this.br(true)) { this.shl('A', 'MANT'); break; }  // positive exponent: assumed to be 1
      this.shr('A', 'MANT'); this.subTo('A', 'A', 'EXP', 1); this.br(false);
    }
    this.setK('A', 'EXP', 0);
    this.shl('A', 'TOP'); this.shl('A', 'TOP');          // integer part into digits 2-3
    this.log();
  }
  log() {
    this.C = 0; this.t++;
    this.addTo('C', 'C', 'D4', 1);                       // C = 10
    this.logLoop();
  }
  logLoop() {
    for (;;) {
      this.copy('B', 'C', 'MANT'); this.shr('B', 'MANT'); this.shr('B', 'MANT');
      this.subTo('C', 'C', 'MANT', 'B');                 // C = C x 0.99
      if (this.trace) this.trace.push(field(this.C, 4, 10));
      this.test('newexp');
      if (this.br(true)) {                               // antilog: loop a set number of times
        this.subTo('A', 'A', 'CNT', 1);
        if (this.br(false)) continue;
        return this.alogFinish();
      }
      this.addTo('C', 'C', 'EXPSG', 1);                  // count
      this.subTo(null, 'C', 'D5', 1);
      if (!this.br(false)) break;                        // until C < 1
    }
    // undo the last step, and add 100 x (C - 1) to the count for two more digits
    this.subTo('B', 'C', 'EXPSG', 1);
    this.addTo('C', 'C', 'MANT', 'B');
    this.subTo('C', 'C', 'D5', 1);
    for (let i = 0; i < 4; i++) { this.B = Math.floor(this.B / 10); this.t++; }
    this.addTo('B', 'C', 'MANT', 'B');
    this.swap('A', 'B', 'MANT');
    this.test('low');
    if (this.br(true)) return this.antilog();
    this.copy('C', 'B', 'ALL');
    this.f.tan = !this.f.tan; this.t++;
    this.test('tan');
    if (this.br(true)) return this.logLoop();           // second pass, on the argument
    this.copy('C', 'A', 'MANT');
    this.setK('A', 'MANT', 0);
    this.divMant();                                      // log10(m) = count(m) / count(10)
  }
  addLog() {                                             // add the original exponent
    this.copy('C', 'A', 'MANT');
    this.setK('A', 'MANT', 0);
    this.A = Math.floor(this.A / 10); this.t++;
    this.A = Math.floor(this.A / 10); this.t++;
    this.setK('A', 'EXP', 0);
    this.br(false);
    this.addsub();
  }
  antilog() {                                            // 10^f = 10 x 0.99^(229.15 (1 - f))
    this.copy('C', 'A', 'MANT');
    this.setK('A', 'MANT', 0);
    this.setK('A', 'D5', 1);
    this.subTo('A', 'A', 'MANT', 'B');
    this.swap('A', 'B', 'MANT');
    this.br(false);
    this.setK('A', 'MANT', 0); this.t++;
    this.multMant();
    this.alogRet();
  }
  alogRet() {
    this.shr('A', 'MANT');
    this.f.newexp = true; this.t++;
    this.br(false);
    this.log();
  }
  alogFinish() {                                         // divide by 1 + remainder/100
    this.addTo('A', 'A', 'CNT', 1);
    this.shl('A', 'MANT');
    this.addTo('A', 'A', 'D5', 1);
    this.addTo('C', 'C', 'MANT', 'B');
    this.swap('A', 'B', 'MANT');
    this.f.upLow = false; this.t++;
    this.br(true);
    this.setK('A', 'MANT', 0);
    this.divMant();
  }

  // ----- display -----
  // The display shows A shifted one place left: five mantissa digits and a
  // two-digit exponent, each with its sign.
  display() {
    const A = this.A, m = field(A, 5, 9);
    const s = field(A, 0, 0) ? '-' : ' ', es = field(A, 1, 1) ? '-' : ' ';
    const md = String(m).padStart(5, '0');
    return `${s}${md[0]}.${md.slice(1)} ${es}${String(field(A, 2, 3)).padStart(2, '0')}`;
  }
  value(R = this.A) {
    const m = field(R, 4, 10) / 1e5, e = field(R, 2, 3);
    return (field(R, 0, 0) ? -1 : 1) * m * 10 ** (field(R, 1, 1) ? -e : e);
  }
  shown(R = this.A) {                                    // the five displayed digits only
    const m = field(R, 4, 9) / 1e4, e = field(R, 2, 3);
    return (field(R, 0, 0) ? -1 : 1) * m * 10 ** (field(R, 1, 1) ? -e : e);
  }
}

// Key sequence for typing a value x (0 <= x < 10) as a user would: units digit,
// then five decimals.
export const keysFor = x => x.toFixed(5).replace('.', '').split('').join(' ');

// The function keys: arrow then operation key.
export const FN_KEYS = {sin: 'up +', cos: 'up -', tan: 'up /', asin: 'down +', acos: 'down -',
  atan: 'down /', log: 'up x', alog: 'down x'};

// Evaluate one function as the calculator would, from power-on.
export function evaluate(fn, x, opts = {}) {
  const c = new Sinclair();
  for (const k of keysFor(x).split(' ')) c.press(k);
  if (opts.trace) c.trace = [];
  const [arrow, op] = FN_KEYS[fn].split(' ');
  c.press(arrow);
  const steps = c.press(op);
  return {value: c.shown(), full: c.value(), steps, seconds: steps * T_INSTR, trace: c.trace, calc: c};
}

// Convenience: run a key sequence such as "0 5 up +" from power-on.
export function run(keys) {
  const c = new Sinclair();
  let n = 0;
  for (const k of keys.split(/\s+/).filter(Boolean)) n = c.press(k);
  return {calc: c, steps: n, seconds: n * T_INSTR};
}
