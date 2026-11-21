import { planetImage, transmit } from "../../explainers/error-correcting-codes/ecc.js";
const img = planetImage();
for (const e of [1, 2, 3, 4, 5]) { const row = [e]; for (const c of ["none", "hamming", "golay", "conv"]) { const t0 = Date.now(), r = transmit(img, c, e); row.push(`${c} ${r.ber.toExponential(1)} (${Date.now() - t0}ms)`); } console.log(row.join(" | ")); }
