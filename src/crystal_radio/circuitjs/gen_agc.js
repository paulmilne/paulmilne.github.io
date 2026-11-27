// CircuitJS1 superhet with automatic gain control. As Part 4, but the mixer's gain is
// 20*exp(-c) and c is the detector's output filtered by R_agc C_agc (time constant 22 ms).
// Closing the switch grounds the AGC line. The antenna resistor sets the signal strength.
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
const X0 = 112, GND = 592, Y = 144;
const yA = station(X0, GND, 20000, 400, AMP, 0.5);
const yTop = station(X0, yA, 26000, 900, AMP, 0.5);
add(`g ${X0} ${GND} ${X0} ${GND + 32} 0`);
add(`w ${X0} ${yTop} ${X0} ${Y} 0`);
const rant = add(`r ${X0} ${Y} 256 ${Y} 0 10000`);
add(`w 256 ${Y} 336 ${Y} 0`);
add(`l 336 ${Y} 336 ${GND} 0 0.01 0`);
const cf = add(`c 416 ${Y} 416 ${GND} 0 6.33e-9 0 0`);
add(`r 448 ${Y} 448 ${GND} 0 47000`);
add(`w 336 ${Y} 416 ${Y} 0`); add(`w 416 ${Y} 448 ${Y} 0`); add(`w 448 ${Y} 528 ${Y} 0`);
for (const [a, b] of [[X0, 336], [336, 416], [416, 448]]) add(`w ${a} ${GND} ${b} ${GND} 0`);
// mixer with gain control: inputs a (528,240) b (528,272) c (528,304); outputs + (624,240) - (624,272)
add(`w 528 ${Y} 528 240 0`);
add(`212 528 240 576 240 0 3 300*a*b*exp(-c)`);
const lo = add(`v 512 400 512 336 0 1 32000 1 0 0 0.5`);
add(`w 512 336 512 272 0`); add(`w 512 272 528 272 0`);
add(`g 512 400 512 432 0`);
add(`g 624 272 624 304 0`);
const YI = 240, YB2 = 400;
add(`r 624 ${YI} 704 ${YI} 0 9100`);
add(`l 704 ${YI} 704 ${YB2} 0 0.01 0`);
add(`c 768 ${YI} 768 ${YB2} 0 1.759e-8 0 0`);
add(`r 832 ${YI} 832 ${YB2} 0 9100`);
add(`w 704 ${YI} 768 ${YI} 0`); add(`w 768 ${YI} 832 ${YI} 0`);
add(`c 832 ${YI} 896 ${YI} 0 2.9e-9 0 0`);
add(`l 896 ${YI} 896 ${YB2} 0 0.01 0`);
const c2 = add(`c 960 ${YI} 960 ${YB2} 0 1.759e-8 0 0`);
add(`r 1024 ${YI} 1024 ${YB2} 0 4700`);
add(`w 896 ${YI} 960 ${YI} 0`); add(`w 960 ${YI} 1024 ${YI} 0`);
add(`d 1024 ${YI} 1120 ${YI} 2 1N34`);
add(`c 1120 ${YI} 1120 ${YB2} 0 3e-9 0 0`);
const rph = add(`r 1184 ${YI} 1184 ${YB2} 0 100000`);
add(`w 1120 ${YI} 1184 ${YI} 0`);
for (const [a, b] of [[704, 768], [768, 832], [832, 896], [896, 960], [960, 1024], [1024, 1120], [1120, 1184]])
  add(`w ${a} ${YB2} ${b} ${YB2} 0`);
add(`g 704 ${YB2} 704 ${YB2 + 32} 0`);
// AGC: detector output -> R_agc -> node N (C_agc to ground) -> back to the mixer's c input
add(`w 1184 ${YI} 1248 ${YI} 0`);
add(`r 1248 ${YI} 1248 416 0 100000`);
const cagc = add(`c 1248 416 1312 416 0 2.2e-7 0 0`);
add(`g 1312 416 1312 448 0`);
add(`w 1248 416 1248 480 0`);
add(`w 1248 480 528 480 0`);
add(`w 528 480 528 304 0`);
// AGC defeat switch (open = AGC working)
add(`w 1248 480 1312 480 0`);
add(`s 1312 480 1376 480 0 true false`);
add(`g 1376 480 1376 512 0`);
const esc = s => s.replace(/ /g, "\\s");
const txt = (x, y, sz, s) => add(`x ${x} ${y} ${x + 100} ${y} 4 ${sz} ${esc(s)}`);
txt(132, GND - 100, 18, "Station A"); txt(132, GND - 80, 12, "20 kHz, 400 Hz tone");
txt(132, yA - 100, 18, "Station B"); txt(132, yA - 80, 12, "26 kHz, 900 Hz tone");
txt(140, Y - 24, 12, "antenna strength");
txt(330, Y - 24, 12, "preselector");
txt(540, 210, 12, "mixer, gain 300 exp(-c)");
txt(540, 460, 12, "local oscillator");
txt(700, YI - 40, 12, "IF transformer, 12 kHz");
txt(1030, YI - 40, 12, "detector and phones");
txt(820, 500, 12, "AGC line, 22 ms time constant");
txt(1330, 520, 12, "close to defeat AGC");
txt(40, GND + 72, 12, "Scaled frequencies. Raise the antenna resistance to weaken the signal; with AGC the phones level barely changes.");
extras.push(`o ${c2} 32 0 4102 1 0.0001 0 1 IF`);
extras.push(`o ${rph} 32 0 4102 1 0.0001 1 1 phones`);
extras.push(`o ${cagc} 32 0 4102 1 0.0001 2 1 AGC\\svoltage`);
extras.push(`38 ${rant} 0 1000 1000000 Antenna\\sresistance`);
extras.push(`38 ${lo} 5 14000 40000 Local\\soscillator\\s(Hz)`);
extras.push(`38 ${cf} 0 2.5e-9 1e-8 Preselector\\stuning`);
const text = ["$ 1 1e-6 10.2 50 5 50 5e-11", ...elms, ...extras].join("\n") + "\n";
fs.writeFileSync("agc.txt", text);
fs.writeFileSync("agc.url", "https://www.falstad.com/circuit/circuitjs.html?ctz=" + LZ.compressToEncodedURIComponent(text));
console.log("n", elms.length, "c2", c2, "rph", rph, "cagc", cagc, "rant", rant);
