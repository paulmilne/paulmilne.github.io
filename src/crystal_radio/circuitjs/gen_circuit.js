// Builds the CircuitJS1 crystal-set circuit text and its compressed ?ctz= URL.
// Frequencies are scaled down (20 kHz and 26 kHz carriers) so the RF and the
// audio envelope are both visible on CircuitJS's scopes at once.
const LZ = require("lz-string");
const fs = require("fs");

const elms = [];          // circuit elements (index matters for scopes and sliders)
const extras = [];        // scope ("o") and slider ("38") lines
const add = (s, name) => { elms.push(s); return elms.length - 1; };
const PI2 = Math.PI / 2;

// One AM station = carrier plus two sidebands, as three AC sources in series:
// (1 + m sin wm t) sin wc t = sin wc t + (m/2) cos (wc-wm)t - (m/2) cos (wc+wm)t
function station(x, yBottom, fc, fm, A, m) {
  const h = 64, sb = A * m / 2;
  add(`v ${x} ${yBottom} ${x} ${yBottom - h} 0 1 ${fc} ${A} 0 0 0.5`);
  add(`v ${x} ${yBottom - h} ${x} ${yBottom - 2 * h} 0 1 ${fc - fm} ${sb} 0 ${PI2} 0.5`);
  add(`v ${x} ${yBottom - 2 * h} ${x} ${yBottom - 3 * h} 0 1 ${fc + fm} ${sb} 0 ${-PI2} 0.5`);
  return yBottom - 3 * h;
}

const X0 = 112, GND = 592;
// antenna: station A (20 kHz carrier, 400 Hz tone) and station B (26 kHz, 900 Hz tone)
const yA = station(X0, GND, 20000, 400, 4, 0.5);
const yTop = station(X0, yA, 26000, 900, 4, 0.5);
add(`g ${X0} ${GND} ${X0} ${GND + 32} 0`);

// antenna probe (left of the source stack)
const pAnt = add(`p 48 ${yTop} 48 ${GND} 1 0`);
add(`w 48 ${yTop} ${X0} ${yTop} 0`);
add(`w 48 ${GND} ${X0} ${GND} 0`);

// antenna/source resistance into the top of the tank
const Y = 144;
add(`w ${X0} ${yTop} ${X0} ${Y} 0`);
add(`r ${X0} ${Y} 256 ${Y} 0 47000`);
add(`w 256 ${Y} 336 ${Y} 0`);

// tank: L = 10 mH, C tunes ~16-32 kHz; parallel R = coil loss
add(`l 336 ${Y} 336 ${GND} 0 0.01 0`);
const cTune = add(`c 416 ${Y} 416 ${GND} 0 6.33e-9 0 0`);
add(`r 496 ${Y} 496 ${GND} 0 220000`);
add(`w 336 ${Y} 416 ${Y} 0`);
add(`w 416 ${Y} 496 ${Y} 0`);

// detector: 1N34 germanium point-contact diode, reservoir C, phones (load R)
add(`d 496 ${Y} 608 ${Y} 2 1N34`);
const cDet = add(`c 608 ${Y} 608 ${GND} 0 3e-9 0 0`);
const rPh = add(`r 704 ${Y} 704 ${GND} 0 100000`);
add(`w 608 ${Y} 704 ${Y} 0`);

// ground rail
add(`w ${X0} ${GND} 336 ${GND} 0`);
add(`w 336 ${GND} 416 ${GND} 0`);
add(`w 416 ${GND} 496 ${GND} 0`);
add(`w 496 ${GND} 608 ${GND} 0`);
add(`w 608 ${GND} 704 ${GND} 0`);

// labels
const esc = s => s.replace(/\\/g, "\\\\").replace(/ /g, "\\s");
add(`x 132 ${GND - 100} 300 ${GND - 100} 4 18 ${esc("Station A")}`);
add(`x 132 ${GND - 80} 300 ${GND - 80} 4 12 ${esc("20 kHz, 400 Hz tone")}`);
add(`x 132 ${yA - 100} 300 ${yA - 100} 4 18 ${esc("Station B")}`);
add(`x 132 ${yA - 80} 300 ${yA - 80} 4 12 ${esc("26 kHz, 900 Hz tone")}`);
add(`x 156 ${Y - 24} 260 ${Y - 24} 4 12 ${esc("antenna")}`);
add(`x 350 ${Y - 24} 470 ${Y - 24} 4 12 ${esc("tuned circuit")}`);
add(`x 520 ${Y - 24} 600 ${Y - 24} 4 12 ${esc("detector")}`);
add(`x 680 ${Y - 24} 760 ${Y - 24} 4 12 ${esc("phones")}`);
add(`x 40 ${GND + 72} 700 ${GND + 72} 4 12 ${esc("Scaled frequencies: a real set works at 0.5-1.6 MHz with 3-4 kHz audio.")}`);

// scopes: antenna, tank, phones (speed 32 x 1 us per pixel)
extras.push(`o ${pAnt} 32 0 4102 10 0.0001 0 1 antenna`);
extras.push(`o ${cTune} 32 0 4102 5 0.0001 1 1 tuned\\scircuit`);
extras.push(`o ${rPh} 32 0 4102 5 0.0001 2 1 phones`);

// sliders
extras.push(`38 ${cTune} 0 2.5e-9 1e-8 Tuning\\scapacitor`);
extras.push(`38 ${cDet} 0 2e-10 2e-8 Detector\\scapacitor`);

const header = "$ 1 1e-6 10.2 50 5 50 5e-11";
const text = [header, ...elms, ...extras].join("\n") + "\n";
fs.writeFileSync("crystal_set.txt", text);
const url = "https://www.falstad.com/circuit/circuitjs.html?ctz=" + LZ.compressToEncodedURIComponent(text);
fs.writeFileSync("crystal_set.url", url);
console.log(text);
console.log(url.length, "chars");
