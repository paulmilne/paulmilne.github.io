import { build, GROUPS } from "../../explainers/group-theory-basics/cayley.js";
for (const k of Object.keys(GROUPS)) { const B = build(k); console.log(k, B.N, B.abelian, B.classes.length, B.simple); }
