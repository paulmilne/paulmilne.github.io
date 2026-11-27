// CircuitJS1 TRF receiver: tuned input, JFET RF stage with tuned drain load,
// explicit gate-drain capacitance Cgd, diode detector. Scaled frequencies as in Part 1.
const LZ = require("lz-string");
const fs = require("fs");
const elms = [], extras = [];
const add = s => { elms.push(s); return elms.length - 1; };
const PI2 = Math.PI / 2;
const AMP = +(process.env.AMP || 0.1);   // carrier amplitude at the antenna (V)

function station(x, yb, fc, fm, A, m) {
  const h = 64, sb = A * m / 2;
  add(`v ${x} ${yb} ${x} ${yb - h} 0 1 ${fc} ${A} 0 0 0.5`);
  add(`v ${x} ${yb - h} ${x} ${yb - 2 * h} 0 1 ${fc - fm} ${sb} 0 ${PI2} 0.5`);
  add(`v ${x} ${yb - 2 * h} ${x} ${yb - 3 * h} 0 1 ${fc + fm} ${sb} 0 ${-PI2} 0.5`);
  return yb - 3 * h;
}
const X0 = 112, GND = 592, Y = 144, YT = 48;
const yA = station(X0, GND, 20000, 400, AMP, 0.5);
const yTop = station(X0, yA, 26000, 900, AMP, 0.5);
add(`g ${X0} ${GND} ${X0} ${GND + 32} 0`);
add(`w ${X0} ${yTop} ${X0} ${Y} 0`);
add(`r ${X0} ${Y} 256 ${Y} 0 47000`);
add(`w 256 ${Y} 336 ${Y} 0`);
// input tuned circuit (gate)
add(`l 336 ${Y} 336 ${GND} 0 0.01 0`);
const c1 = add(`c 416 ${Y} 416 ${GND} 0 6.33e-9 0 0`);
add(`r 496 ${Y} 496 ${GND} 0 220000`);
add(`w 336 ${Y} 416 ${Y} 0`); add(`w 416 ${Y} 496 ${Y} 0`); add(`w 496 ${Y} 544 ${Y} 0`);
add(`w 544 ${Y} 544 256 0`); add(`w 544 256 544 384 0`); add(`w 544 384 576 384 0`);
// JFET: gate (576,384), drain (624,368), source (624,400)
add(`j 576 384 624 384 0 -4 0.00125`);
add(`r 624 400 624 ${GND} 0 390`);
add(`c 688 400 688 ${GND} 0 1e-6 0 0`);
add(`w 624 400 688 400 0`);
// drain tuned circuit to +12 V
add(`w 624 368 624 256 0`); add(`w 624 256 624 ${Y} 0`); add(`w 624 ${Y} 704 ${Y} 0`);
add(`l 704 ${YT} 704 ${Y} 0 0.01 0`);
const c2 = add(`c 784 ${YT} 784 ${Y} 0 6.33e-9 0 0`);
add(`r 864 ${YT} 864 ${Y} 0 220000`);
add(`w 704 ${Y} 784 ${Y} 0`); add(`w 784 ${Y} 864 ${Y} 0`);
add(`w 704 ${YT} 784 ${YT} 0`); add(`w 784 ${YT} 864 ${YT} 0`);
add(`R 864 ${YT} 944 ${YT} 0 0 40 12 0 0 0.5`);
// gate-drain capacitance
const cgd = add(`c 544 256 624 256 0 5e-13 0 0`);
// detector, AC coupled from the drain
add(`c 864 ${Y} 944 ${Y} 0 1e-8 0 0`);
add(`r 944 ${Y} 944 ${GND} 0 100000`);
add(`d 944 ${Y} 1040 ${Y} 2 1N34`);
const cdet = add(`c 1040 ${Y} 1040 ${GND} 0 3e-9 0 0`);
const rph = add(`r 1136 ${Y} 1136 ${GND} 0 100000`);
add(`w 1040 ${Y} 1136 ${Y} 0`);
// ground rail
for (const [a, b] of [[X0, 336], [336, 416], [416, 496], [496, 624], [624, 688], [688, 944], [944, 1040], [1040, 1136]])
  add(`w ${a} ${GND} ${b} ${GND} 0`);
const esc = s => s.replace(/ /g, "\\s");
const txt = (x, y, sz, s) => add(`x ${x} ${y} ${x + 100} ${y} 4 ${sz} ${esc(s)}`);
txt(132, GND - 100, 18, "Station A"); txt(132, GND - 80, 12, "20 kHz, 400 Hz tone");
txt(132, yA - 100, 18, "Station B"); txt(132, yA - 80, 12, "26 kHz, 900 Hz tone");
txt(350, Y - 24, 12, "input tuned circuit");
txt(470, 232, 12, "Cgd");
txt(720, YT - 16, 12, "drain tuned circuit");
txt(640, 430, 12, "JFET RF amplifier");
txt(990, Y - 44, 12, "detector and phones");
txt(40, GND + 72, 12, "Scaled frequencies, as in Part 1. Antenna carriers " + AMP + " V: below the bare detector's knee.");
extras.push(`o ${c1} 32 0 4102 0.1 0.0001 0 1 gate`);
extras.push(`o ${c2} 32 0 4102 5 0.0001 1 1 drain`);
extras.push(`o ${rph} 32 0 4102 5 0.0001 2 1 phones`);
extras.push(`38 ${c1} 0 2.5e-9 1e-8 Input\\stuning\\sC1`);
extras.push(`38 ${c2} 0 2.5e-9 1e-8 Drain\\stuning\\sC2`);
extras.push(`38 ${cgd} 0 1e-13 1e-11 Gate-drain\\scapacitance\\sCgd`);
const text = ["$ 1 1e-6 10.2 50 5 50 5e-11", ...elms, ...extras].join("\n") + "\n";
fs.writeFileSync("trf.txt", text);
fs.writeFileSync("trf.url", "https://www.falstad.com/circuit/circuitjs.html?ctz=" + LZ.compressToEncodedURIComponent(text));
fs.writeFileSync("trf.json", JSON.stringify(text));
console.log("elements", elms.length, "c1", c1, "c2", c2, "cgd", cgd, "rph", rph);
