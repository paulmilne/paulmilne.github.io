// GEB Part 7: bounded and unbounded loops, Hofstadter's diagonal, and the growth of Ackermann's function.

const C1 = "#1f5fa8", C2 = "#d9622b", OK = "#2a9d6f", BAD = "#c0392b";

const PROGRAMS = {
  factorial: {
    name: "FACTORIAL (BlooP)",
    code: `DEFINE PROCEDURE "FACTORIAL" [N]:
BLOCK 0: BEGIN
  OUTPUT ⇐ 1;
  CELL(0) ⇐ 1;
  LOOP AT MOST N TIMES:
  BLOCK 1: BEGIN
    OUTPUT ⇐ OUTPUT × CELL(0);
    CELL(0) ⇐ CELL(0) + 1;
  BLOCK 1: END;
BLOCK 0: END.`,
    bounded: true, bound: (n) => n,
    run(n) { let out = 1n, c = 1n, steps = 0; for (let i = 0; i < n; i++) { out *= c; c++; steps++; } return { out, steps }; },
  },
  power: {
    name: "TWO-TO-THE (BlooP)",
    code: `DEFINE PROCEDURE "TWO-TO-THE" [N]:
BLOCK 0: BEGIN
  OUTPUT ⇐ 1;
  LOOP AT MOST N TIMES:
  BLOCK 1: BEGIN
    OUTPUT ⇐ OUTPUT × 2;
  BLOCK 1: END;
BLOCK 0: END.`,
    bounded: true, bound: (n) => n,
    run(n) { let out = 1n, steps = 0; for (let i = 0; i < n; i++) { out *= 2n; steps++; } return { out, steps }; },
  },
  prime: {
    name: "PRIME? (BlooP)",
    code: `DEFINE PROCEDURE "PRIME?" [N]:
BLOCK 0: BEGIN
  IF N = 0, THEN: QUIT BLOCK 0;
  CELL(0) ⇐ 2;
  LOOP AT MOST MINUS [N,2] TIMES:
  BLOCK 1: BEGIN
    IF REMAINDER [N,CELL(0)] = 0, THEN: QUIT BLOCK 0;
    CELL(0) ⇐ CELL(0) + 1;
  BLOCK 1: END;
  OUTPUT ⇐ YES;
BLOCK 0: END.`,
    bounded: true, bound: (n) => Math.max(0, n - 2),
    run(n) {
      if (n < 2) return { out: "NO", steps: 0 };
      let steps = 0;
      for (let d = 2; d < n; d++) { steps++; if (n % d === 0) return { out: "NO", steps }; }
      return { out: "YES", steps };
    },
  },
  wondrous: {
    name: "WONDROUS? (FlooP)",
    code: `DEFINE PROCEDURE "WONDROUS?" [N]:
BLOCK 0: BEGIN
  CELL(0) ⇐ N;
  MU-LOOP:
  BLOCK 1: BEGIN
    IF CELL(0) = 1, THEN: QUIT BLOCK 1;
    IF EVEN? [CELL(0)], THEN: CELL(0) ⇐ CELL(0) / 2;
    ELSE: CELL(0) ⇐ 3 × CELL(0) + 1;
  BLOCK 1: END;
  OUTPUT ⇐ YES;
BLOCK 0: END.`,
    bounded: false,
    run(n, cap = 100000) {
      let x = BigInt(Math.max(1, n)), steps = 0, peak = x;
      while (x !== 1n && steps < cap) { x = x % 2n === 0n ? x / 2n : 3n * x + 1n; if (x > peak) peak = x; steps++; }
      return { out: x === 1n ? "YES" : "still running", steps, peak };
    },
  },
};

const LISTED = [
  ["n + 1", (n) => n + 1], ["2n", (n) => 2 * n], ["n²", (n) => n * n], ["2ⁿ", (n) => 2 ** n],
  ["n!", (n) => { let f = 1; for (let i = 2; i <= n; i++) f *= i; return f; }],
  ["Fibonacci(n)", (n) => { let a = 0, b = 1; for (let i = 0; i < n; i++) [a, b] = [b, a + b]; return a; }],
  ["n mod 3", (n) => n % 3], ["triangle(n)", (n) => (n * (n + 1)) / 2],
];

export function mount(host) {
  host.innerHTML = "";
  const wrap = el("div", "font-size:.9rem"); host.appendChild(wrap);

  // ---- panel 1: programs
  const b1 = box(wrap, "Bounded loops and an unbounded one");
  const chips = el("div", "display:flex;gap:.35rem;flex-wrap:wrap;margin-bottom:.4rem"); b1.appendChild(chips);
  const grid = el("div", "display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:.7rem"); b1.appendChild(grid);
  const code = el("pre", "font-size:.76rem;background:#f6f8fb;border-radius:6px;padding:.55rem;margin:0;white-space:pre-wrap"); grid.appendChild(code);
  const right = el("div"); grid.appendChild(right);
  const row = el("div", "display:flex;gap:.4rem;align-items:center"); right.appendChild(row);
  const nin = document.createElement("input"); Object.assign(nin, { type: "number", min: 0, max: 100000, value: 27 }); nin.style.cssText = "width:7rem;font-size:.95rem;padding:.1rem .3rem";
  row.append("N =", nin);
  const res = el("div", "margin-top:.5rem;line-height:1.6"); right.appendChild(res);
  let cur = "wondrous";
  const btn = {};
  for (const k in PROGRAMS) { const b = button(PROGRAMS[k].name, () => { cur = k; run(); }); chips.appendChild(b); btn[k] = b; }
  function run() {
    for (const k in btn) btn[k].style.cssText = chip(k === cur);
    const P = PROGRAMS[cur]; code.textContent = P.code;
    let n = Math.max(0, Math.min(cur === "wondrous" ? 1e9 : 400, Math.floor(+nin.value || 0)));
    const r = P.run(n);
    const outStr = typeof r.out === "bigint" ? (r.out.toString().length > 60 ? r.out.toString().slice(0, 30) + "…(" + r.out.toString().length + " digits)" : r.out.toString()) : r.out;
    res.innerHTML = P.bounded
      ? `<div>Before the loop starts, its bound is fixed: <b>at most ${P.bound(n)} passes</b>.</div><div>Passes used: ${r.steps}</div><div>OUTPUT = <b style="color:${C1}">${outStr}</b></div><div style="color:${OK};font-size:.84rem;margin-top:.3rem">Guaranteed to stop: every loop in a BlooP program has a bound computed in advance.</div>`
      : `<div>No bound is set in advance: the MU-LOOP runs until something inside it says QUIT.</div><div>Passes used: ${r.steps.toLocaleString()} (highest value reached: ${r.peak.toLocaleString()})</div><div>OUTPUT = <b style="color:${r.out === "YES" ? C1 : BAD}">${r.out}</b></div><div style="color:${C2};font-size:.84rem;margin-top:.3rem">Every number tried so far reaches 1, but nobody has proved that every number does (the Collatz conjecture). So nobody knows whether this program halts for every N.</div>`;
  }
  nin.oninput = run; run();

  // ---- panel 2: diagonal
  const b2 = box(wrap, "Hofstadter's diagonal: Bluediag[N] = 1 + Blueprogram{#N}[N]");
  const tbl = el("table", "border-collapse:collapse;font-size:.82rem;font-variant-numeric:tabular-nums"); b2.appendChild(tbl);
  const K = LISTED.length;
  let html = "<tr><th style='text-align:left;padding:.2rem .5rem'>program #</th><th style='text-align:left;padding:.2rem .5rem'>computes</th>" + Array.from({ length: K }, (_, n) => `<th style='padding:.2rem .45rem;color:#777'>N=${n}</th>`).join("") + "</tr>";
  LISTED.forEach(([name, f], i) => {
    html += `<tr><td style='padding:.2rem .5rem;color:#777'>${i}</td><td style='padding:.2rem .5rem'>${name}</td>` + Array.from({ length: K }, (_, n) => `<td style='padding:.2rem .45rem;text-align:right;${n === i ? `background:#fde9df;color:${C2};font-weight:700` : ""}'>${f(n)}</td>`).join("") + "</tr>";
  });
  html += `<tr style='border-top:2px solid ${C1}'><td></td><td style='padding:.3rem .5rem;font-weight:700;color:${C1}'>Bluediag</td>` + Array.from({ length: K }, (_, n) => `<td style='padding:.3rem .45rem;text-align:right;font-weight:700;color:${C1}'>${LISTED[n][1](n) + 1}</td>`).join("") + "</tr>";
  tbl.innerHTML = html;
  b2.appendChild(el("div", "font-size:.84rem;margin-top:.45rem", "Bluediag adds 1 to the shaded diagonal, so it differs from program 0 at N = 0, from program 1 at N = 1, and so on: it cannot be anywhere in the list. If the list were all BlooP programs, Bluediag would be a function that always stops and can be computed, yet no BlooP program computes it."));

  // ---- panel 3: Ackermann
  const b3 = box(wrap, "Ackermann's function: computable, always stops, and not BlooP");
  const r3 = el("div", "display:flex;gap:.6rem;align-items:center;flex-wrap:wrap"); b3.appendChild(r3);
  const msel = document.createElement("select"); [0, 1, 2, 3, 4].forEach((m) => { const o = document.createElement("option"); o.value = m; o.textContent = m; msel.appendChild(o); }); msel.value = 3;
  const nsel = document.createElement("input"); Object.assign(nsel, { type: "number", min: 0, max: 50, value: 3 }); nsel.style.width = "4.5rem";
  r3.append("A(", msel, ",", nsel, ")");
  const o3 = el("div", "margin-top:.45rem;line-height:1.6"); b3.appendChild(o3);
  const ROWS = { 0: "n + 1", 1: "n + 2", 2: "2n + 3", 3: "2ⁿ⁺³ − 3", 4: "2^2^…^2 − 3, a tower of n + 3 twos" };
  function ack() {
    const m = +msel.value, n = Math.max(0, Math.min(50, Math.floor(+nsel.value || 0)));
    let val, calls = null;
    if (m <= 3 && (m < 3 || n <= 8)) { const r = ackCount(m, n); val = r.v; calls = r.calls; }
    else if (m === 3) val = 2n ** BigInt(n + 3) - 3n;
    else if (m === 4 && n <= 2) val = n === 0 ? 13n : n === 1 ? 65533n : 2n ** 65536n - 3n;
    const s = val === undefined ? null : val.toString();
    o3.innerHTML = `<div>Row m = ${m}: A(${m}, n) = ${ROWS[m]}</div>` +
      (s === null ? `<div>A(4, ${n}) has more digits than there are atoms in the observable universe; no computer will ever print it.</div>`
        : `<div>A(${m}, ${n}) = <b style="color:${C1}">${s.length > 50 ? s.slice(0, 20) + "…" + s.slice(-10) : s}</b>${s.length > 12 ? ` (${s.length.toLocaleString()} digits)` : ""}</div>`) +
      (calls !== null ? `<div style="font-size:.84rem;color:#555">Computed by the recursion itself in ${calls.toLocaleString()} calls.</div>` : `<div style="font-size:.84rem;color:#555">Too many calls to run the recursion; the value comes from the closed form for row ${m}.</div>`);
  }
  msel.onchange = ack; nsel.oninput = ack; ack();
}

function ackCount(m, n) {
  let calls = 0; const st = [m];
  while (st.length) { const mm = st.pop(); calls++; if (mm === 0) n = n + 1; else if (n === 0) { n = 1; st.push(mm - 1); } else { n = n - 1; st.push(mm - 1, mm); } }
  return { v: BigInt(n), calls };
}
function box(parent, title) { const b = el("div", "border:1px solid #d6dbe2;border-radius:8px;padding:.7rem .9rem;margin:.6rem 0;overflow-x:auto"); b.appendChild(el("div", "font-weight:600;margin-bottom:.4rem", title)); parent.appendChild(b); return b; }
function el(tag, css = "", t) { const e = document.createElement(tag); if (css) e.style.cssText = css; if (t !== undefined) e.textContent = t; return e; }
function button(t, f) { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = f; b.style.cssText = chip(false); return b; }
function chip(on) { return `font:inherit;font-size:.8rem;padding:.18rem .6rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? C1 : "#ccc"};background:${on ? C1 : "#fff"};color:${on ? "#fff" : "inherit"}`; }
