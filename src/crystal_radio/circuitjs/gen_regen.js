// CircuitJS1 regenerative receiver: a JFET Hartley stage held below oscillation.
// The tuned circuit's coil is tapped a quarter of the way up; a source follower feeds back
// through the "reaction" resistor into the tap. Less resistance, more feedback.
const LZ = require("lz-string");
const fs = require("fs");
const elms = [], extras = [];
const add = s => { elms.push(s); return elms.length - 1; };
const PI2 = Math.PI / 2;
const AMP = +(process.env.AMP || 0.25);
const RREACT = +(process.env.RR || 20000);

function station(x, yb, fc, fm, A, m) {
  const h = 64, sb = A * m / 2;
  add(`v ${x} ${yb} ${x} ${yb - h} 0 1 ${fc} ${A} 0 0 0.5`);
  add(`v ${x} ${yb - h} ${x} ${yb - 2 * h} 0 1 ${fc - fm} ${sb} 0 ${PI2} 0.5`);
  add(`v ${x} ${yb - 2 * h} ${x} ${yb - 3 * h} 0 1 ${fc + fm} ${sb} 0 ${-PI2} 0.5`);
  return yb - 3 * h;
}
const X0 = 112, GND = 592, Y = 144, YS = 368;
const yA = station(X0, GND, 20000, 400, AMP, 0.5);
const yTop = station(X0, yA, 26000, 900, AMP, 0.5);
add(`g ${X0} ${GND} ${X0} ${GND + 32} 0`);
add(`w ${X0} ${yTop} ${X0} ${Y} 0`);
add(`r ${X0} ${Y} 256 ${Y} 0 220000`);
add(`w 256 ${Y} 336 ${Y} 0`);
// tuned circuit: C, coil loss, tapped coil (L1 above the tap, L2 below)
const ct = add(`c 336 ${Y} 336 ${GND} 0 6.33e-9 0 0`);
add(`r 416 ${Y} 416 ${GND} 0 220000`);
add(`l 496 ${Y} 496 ${YS} 0 0.0075 0`);
add(`l 496 ${YS} 496 ${GND} 0 0.0025 0`);
add(`w 336 ${Y} 416 ${Y} 0`); add(`w 416 ${Y} 496 ${Y} 0`); add(`w 496 ${Y} 560 ${Y} 0`);
// JFET source follower: gate (576,208), drain (624,192), source (624,224)
add(`w 560 ${Y} 560 208 0`); add(`w 560 208 576 208 0`);
add(`j 576 208 624 208 0 -4 0.00125`);
add(`w 624 192 624 80 0`);
add(`R 624 80 624 32 0 0 40 12 0 0 0.5`);
add(`w 624 224 624 ${YS} 0`);
add(`r 624 ${YS} 624 ${GND} 0 2200`);
// reaction: source -> Cf -> R_reaction -> tap
add(`c 624 ${YS} 560 ${YS} 0 1e-7 0 0`);
const rr = add(`r 560 ${YS} 496 ${YS} 0 ${RREACT}`);
// detector from the follower's output
add(`w 624 ${YS} 704 ${YS} 0`);
add(`c 704 ${YS} 784 ${YS} 0 1e-8 0 0`);
add(`r 784 ${YS} 784 ${GND} 0 100000`);
add(`d 784 ${YS} 880 ${YS} 2 default`);
add(`c 880 ${YS} 880 ${GND} 0 3e-9 0 0`);
const rph = add(`r 976 ${YS} 976 ${GND} 0 100000`);
add(`w 880 ${YS} 976 ${YS} 0`);
for (const [a, b] of [[X0, 336], [336, 416], [416, 496], [496, 624], [624, 784], [784, 880], [880, 976]])
  add(`w ${a} ${GND} ${b} ${GND} 0`);
const esc = s => s.replace(/ /g, "\\s");
const txt = (x, y, sz, s) => add(`x ${x} ${y} ${x + 100} ${y} 4 ${sz} ${esc(s)}`);
txt(132, GND - 100, 18, "Station A"); txt(132, GND - 80, 12, "20 kHz, 400 Hz tone");
txt(132, yA - 100, 18, "Station B"); txt(132, yA - 80, 12, "26 kHz, 900 Hz tone");
txt(140, Y - 24, 12, "loose antenna coupling");
txt(340, Y - 24, 12, "tuned circuit, tapped coil");
txt(640, 150, 12, "JFET source follower");
txt(470, YS + 40, 12, "reaction");
txt(790, YS - 40, 12, "detector and phones");
txt(40, GND + 72, 12, "Scaled frequencies. Lower the reaction resistance for more feedback; below about 15k the stage oscillates.");
extras.push(`o ${ct} 32 0 4102 1 0.0001 0 1 tuned\\scircuit`);
extras.push(`o ${rph} 32 0 4102 5 0.0001 1 1 phones`);
extras.push(`38 ${ct} 0 2.5e-9 1e-8 Tuning\\scapacitor`);
extras.push(`38 ${rr} 0 5000 100000 Reaction\\sresistance`);
const text = ["$ 1 1e-6 10.2 50 5 50 5e-11", ...elms, ...extras].join("\n") + "\n";
fs.writeFileSync("regen.txt", text);
fs.writeFileSync("regen.url", "https://www.falstad.com/circuit/circuitjs.html?ctz=" + LZ.compressToEncodedURIComponent(text));
console.log("n", elms.length, "ct", ct, "rr", rr, "rph", rph);
