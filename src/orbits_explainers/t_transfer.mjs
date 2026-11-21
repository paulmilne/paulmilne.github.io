import { hohmann } from "../../explainers/patched-conics/transfer.js";
for (const [a, b] of [["Earth", "Mars"], ["Earth", "Venus"], ["Earth", "Jupiter"], ["Earth", "Neptune"]]) { const R = hohmann(a, b, 200, 500);
  console.log(a, b, (R.tof / 86400).toFixed(0), 'd', R.vinf1.toFixed(2), R.c3.toFixed(1), R.dv1.toFixed(2), R.vinf2.toFixed(2), R.dv2.toFixed(2), (R.syn / 86400).toFixed(0), (R.phase * 180 / Math.PI).toFixed(1), (R.soi1/1e3).toFixed(0)); }
