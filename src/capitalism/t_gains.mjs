import { split } from "../../economics/capitalism-2-who-gets-the-gains/gains.js";
const r = split(0.2, 0, 0); for (const [g, v] of Object.entries(r.groups)) console.log(g, (100 * v.share).toFixed(1), Math.round(v.perHousehold));
const h = split(0, 0.2, 0); for (const [g, v] of Object.entries(h.groups)) console.log('house', g, (100 * v.share).toFixed(1));
