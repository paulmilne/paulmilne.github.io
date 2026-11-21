import { K, yearsTo, warming } from "../../sci-fi/kardashev-1-scale/kardashev.js";
import { design } from "../../sci-fi/kardashev-2-dyson-sphere/dyson.js";
import { simulate, FACTORS } from "../../sci-fi/kardashev-3-fermi-paradox/drake.js";
console.log(K(1.908e13).toFixed(3), yearsTo(1.908e13, 3.83e26, 0.023).toFixed(0), warming(1e16).toFixed(2));
const D = design("Sun-like (G2, 5,772 K)", 1, 1, 1, 0); console.log(D.T.toFixed(0), (D.mass / 3.3e23).toFixed(2), (D.statite * 1000).toFixed(3), D.K.toFixed(2));
const S = simulate(FACTORS.map(f => [f[2], f[3]]), 50, 200000); console.log(S.pAlone.toFixed(3), S.median.toFixed(2));
