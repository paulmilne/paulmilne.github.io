// CircuitJS1 superheterodyne: broad preselector, a multiplying mixer with a separate local
// oscillator, a double-tuned IF transformer at 12 kHz, and the diode detector.
// Scaled frequencies: stations at 20, 26 and 44 kHz; LO 32 kHz puts station A on the IF and
// station C (44 kHz) on the image.
const LZ = require("lz-string");
const fs = require("fs");
const elms = [], extras = [];
const add = s => { elms.push(s); return elms.length - 1; };
const PI2 = Math.PI / 2;
const AMP = 0.5;

function station(x, yb, fc, fm, A, m) {
  const h = 64, sb = A * m / 2;
  add(`v ${x} ${yb} ${x} ${yb - h} 0 1 ${fc} ${A} 0 0 0.5`);
  add(`v ${x} ${yb - h} ${x} ${yb - 2 * h} 0 1 ${fc - fm} ${sb} 0 ${PI2} 0.5`);
  add(`v ${x} ${yb - 2 * h} ${x} ${yb - 3 * h} 0 1 ${fc + fm} ${sb} 0 ${-PI2} 0.5`);
  return yb - 3 * h;
}
const X0 = 112, GND = 784, Y = 144;
const yA = station(X0, GND, 20000, 400, AMP, 0.5);
const yB = station(X0, yA, 26000, 900, AMP, 0.5);
const yTop = station(X0, yB, 44000, 250, AMP, 0.5);
add(`g ${X0} ${GND} ${X0} ${GND + 32} 0`);
add(`w ${X0} ${yTop} ${X0} ${Y} 0`);
add(`r ${X0} ${Y} 256 ${Y} 0 10000`);
add(`w 256 ${Y} 336 ${Y} 0`);
// preselector (front-end tuned circuit), deliberately broad
add(`l 336 ${Y} 336 ${GND} 0 0.01 0`);
const cf = add(`c 416 ${Y} 416 ${GND} 0 6.33e-9 0 0`);
add(`r 448 ${Y} 448 ${GND} 0 47000`);
add(`w 336 ${Y} 416 ${Y} 0`); add(`w 416 ${Y} 448 ${Y} 0`); add(`w 448 ${Y} 528 ${Y} 0`);
for (const [a, b] of [[X0, 336], [336, 416], [416, 448]]) add(`w ${a} ${GND} ${b} ${GND} 0`);
// mixer: VCVS output = 20*a*b ; inputs a (528,240) b (528,272); outputs + (624,240) - (624,272)
add(`w 528 ${Y} 528 240 0`);
add(`212 528 240 576 240 0 2 20*a*b`);
// local oscillator
const lo = add(`v 512 400 512 336 0 1 32000 1 0 0 0.5`);
add(`w 512 336 512 272 0`); add(`w 512 272 528 272 0`);
add(`g 512 400 512 432 0`);
add(`g 624 272 624 304 0`);
// IF transformer: two tuned circuits at 12 kHz, capacitively coupled
const YI = 240, YB2 = 400;
add(`r 624 ${YI} 704 ${YI} 0 9100`);
add(`l 704 ${YI} 704 ${YB2} 0 0.01 0`);
add(`c 768 ${YI} 768 ${YB2} 0 1.759e-8 0 0`);
add(`r 832 ${YI} 832 ${YB2} 0 9100`);
add(`w 704 ${YI} 768 ${YI} 0`); add(`w 768 ${YI} 832 ${YI} 0`);
const cc = add(`c 832 ${YI} 896 ${YI} 0 2.9e-9 0 0`);
add(`l 896 ${YI} 896 ${YB2} 0 0.01 0`);
const c2 = add(`c 960 ${YI} 960 ${YB2} 0 1.759e-8 0 0`);
add(`r 1024 ${YI} 1024 ${YB2} 0 4700`);
add(`w 896 ${YI} 960 ${YI} 0`); add(`w 960 ${YI} 1024 ${YI} 0`);
// detector
add(`d 1024 ${YI} 1120 ${YI} 2 1N34`);
add(`c 1120 ${YI} 1120 ${YB2} 0 3e-9 0 0`);
const rph = add(`r 1184 ${YI} 1184 ${YB2} 0 100000`);
add(`w 1120 ${YI} 1184 ${YI} 0`);
for (const [a, b] of [[704, 768], [768, 832], [832, 896], [896, 960], [960, 1024], [1024, 1120], [1120, 1184]])
  add(`w ${a} ${YB2} ${b} ${YB2} 0`);
add(`g 704 ${YB2} 704 ${YB2 + 32} 0`);
const esc = s => s.replace(/ /g, "\\s");
const txt = (x, y, sz, s) => add(`x ${x} ${y} ${x + 100} ${y} 4 ${sz} ${esc(s)}`);
txt(132, GND - 100, 18, "Station A"); txt(132, GND - 80, 12, "20 kHz, 400 Hz tone");
txt(132, yA - 100, 18, "Station B"); txt(132, yA - 80, 12, "26 kHz, 900 Hz tone");
txt(132, yB - 100, 18, "Station C"); txt(132, yB - 80, 12, "44 kHz, 250 Hz tone");
txt(330, Y - 24, 12, "preselector");
txt(540, 210, 12, "mixer 20ab");
txt(540, 460, 12, "local oscillator");
txt(700, YI - 40, 12, "IF transformer, 12 kHz");
txt(1030, YI - 40, 12, "detector and phones");
txt(40, GND + 72, 12, "Scaled frequencies. LO 32 kHz: A (20 kHz) lands on the 12 kHz IF, and so does its image, C (44 kHz).");
extras.push(`o ${cf} 32 0 4102 1 0.0001 0 1 preselector`);
extras.push(`o ${c2} 32 0 4102 1 0.0001 1 1 IF`);
extras.push(`o ${rph} 32 0 4102 1 0.0001 2 1 phones`);
extras.push(`38 ${lo} 5 14000 40000 Local\\soscillator\\s(Hz)`);
extras.push(`38 ${cf} 0 2.5e-9 1e-8 Preselector\\stuning`);
extras.push(`38 ${cc} 0 3e-10 1.5e-8 IF\\scoupling\\scapacitor`);
const text = ["$ 1 1e-6 10.2 50 5 50 5e-11", ...elms, ...extras].join("\n") + "\n";
fs.writeFileSync("superhet.txt", text);
fs.writeFileSync("superhet.url", "https://www.falstad.com/circuit/circuitjs.html?ctz=" + LZ.compressToEncodedURIComponent(text));
console.log("n", elms.length, "cf", cf, "lo", lo, "c2", c2, "rph", rph, "cc", cc);
