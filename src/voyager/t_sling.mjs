import { flyby } from "../../space/voyager-2-slingshot/slingshot.js";
const P = { jupiter: { mu: 1.26686534e8, R: 71492, Vp: 12.74 }, saturn: { mu: 3.7931187e7, R: 60268, Vp: 9.59 }, uranus: { mu: 5.793939e6, R: 25559, Vp: 6.83 } };
for (const [k, v, th, rp] of [["jupiter", 7.88, -131, 9.72], ["saturn", 10.8, -81.9, 2.62], ["uranus", 14.75, -74.2, 4.19]]) {
  const F = flyby(P[k], v, th, rp, 1); console.log(k, (F.delta * 180 / Math.PI).toFixed(1), F.sin.toFixed(2), F.sout.toFixed(2)); }
