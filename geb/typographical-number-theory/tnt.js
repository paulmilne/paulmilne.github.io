// GEB Part 5: a Typographical Number Theory workbench. Parse a TNT string, check that it is well formed,
// translate it, and test its truth with the quantifiers checked over 0..B. Plus a derivation to step through.

const C1 = "#1f5fa8", OK = "#2a9d6f", BAD = "#c0392b", AMB = "#b08d3c";

function normalise(s) {
  return s.replace(/\s+/g, "")
    .replace(/'/g, "′")
    .replace(/A([a-e]′*):/g, "∀$1:").replace(/E([a-e]′*):/g, "∃$1:")
    .replace(/->|=>/g, "⊃").replace(/[&^]/g, "∧").replace(/\|/g, "∨")
    .replace(/[*.]/g, "·");
}

class ParseError extends Error {}

function parse(src) {
  const s = [...src]; let i = 0;
  const peek = () => s[i], eat = (c) => { if (s[i] !== c) throw new ParseError(`expected ${c} at position ${i + 1}${s[i] ? `, found ${s[i]}` : ""}`); i++; };
  function variable() {
    if (!/[a-e]/.test(s[i] || "")) throw new ParseError(`expected a variable (a to e) at position ${i + 1}`);
    let v = s[i++]; while (s[i] === "′") v += s[i++]; return v;
  }
  function term() {
    const c = peek();
    if (c === "0") { i++; return { t: "0" }; }
    if (c === "S") { i++; return { t: "S", a: term() }; }
    if (c === "(") {
      i++; const a = term(); const op = peek();
      if (op !== "+" && op !== "·") throw new ParseError(`expected + or · at position ${i + 1}`);
      i++; const b = term(); eat(")"); return { t: op, a, b };
    }
    if (/[a-e]/.test(c || "")) return { t: "var", v: variable() };
    throw new ParseError(`expected a term at position ${i + 1}${c ? `, found ${c}` : ""}`);
  }
  function formula() {
    const c = peek();
    if (c === "~") { i++; return { f: "~", a: formula() }; }
    if (c === "∀" || c === "∃") {
      i++; const v = variable(); eat(":"); const body = formula();
      if (!free(body).has(v)) throw new ParseError(`${c}${v}: quantifies ${v}, which must be free in what follows`);
      return { f: c, v, a: body };
    }
    if (c === "<") {
      i++; const a = formula(); const op = peek();
      if (!["∧", "∨", "⊃"].includes(op)) throw new ParseError(`expected ∧, ∨ or ⊃ at position ${i + 1}`);
      i++; const b = formula(); eat(">"); return { f: op, a, b };
    }
    const a = term(); eat("="); const b = term(); return { f: "=", a, b };
  }
  const out = formula();
  if (i < s.length) throw new ParseError(`unexpected ${s[i]} at position ${i + 1}`);
  return out;
}

function freeT(t, acc = new Set()) {
  if (t.t === "var") acc.add(t.v); else if (t.a) { freeT(t.a, acc); if (t.b) freeT(t.b, acc); }
  return acc;
}
function free(f) {
  if (f.f === "=") return new Set([...freeT(f.a), ...freeT(f.b)]);
  if (f.f === "~") return free(f.a);
  if (f.f === "∀" || f.f === "∃") { const s = free(f.a); s.delete(f.v); return s; }
  return new Set([...free(f.a), ...free(f.b)]);
}

function numeral(t) { let n = 0; while (t.t === "S") { n++; t = t.a; } return t.t === "0" ? n : null; }
function convT(t) {
  const n = numeral(t); if (n !== null) return String(n);
  if (t.t === "var") return t.v.replace(/′/g, "'");
  if (t.t === "S") { let k = 0, u = t; while (u.t === "S") { k++; u = u.a; } return `(${convT(u)} + ${k})`; }
  return `(${convT(t.a)} ${t.t === "+" ? "+" : "×"} ${convT(t.b)})`;
}
function conv(f) {
  switch (f.f) {
    case "=": return `${strip(convT(f.a))} = ${strip(convT(f.b))}`;
    case "~": return f.a.f === "=" ? `${strip(convT(f.a.a))} ≠ ${strip(convT(f.a.b))}` : `not (${conv(f.a)})`;
    case "∀": return `for every ${f.v.replace(/′/g, "'")}, ${conv(f.a)}`;
    case "∃": return `there is ${f.v.replace(/′/g, "'")} with ${conv(f.a)}`;
    case "∧": return `(${conv(f.a)} and ${conv(f.b)})`;
    case "∨": return `(${conv(f.a)} or ${conv(f.b)})`;
    case "⊃": return `(if ${conv(f.a)} then ${conv(f.b)})`;
  }
}
const strip = (x) => x.replace(/^\((.*)\)$/, "$1");

function evalT(t, env) {
  switch (t.t) {
    case "0": return 0n;
    case "S": return evalT(t.a, env) + 1n;
    case "var": return env[t.v];
    case "+": return evalT(t.a, env) + evalT(t.b, env);
    case "·": return evalT(t.a, env) * evalT(t.b, env);
  }
}
function evalF(f, env, B) {
  switch (f.f) {
    case "=": return evalT(f.a, env) === evalT(f.b, env);
    case "~": return !evalF(f.a, env, B);
    case "∧": return evalF(f.a, env, B) && evalF(f.b, env, B);
    case "∨": return evalF(f.a, env, B) || evalF(f.b, env, B);
    case "⊃": return !evalF(f.a, env, B) || evalF(f.b, env, B);
    case "∀": for (let k = 0n; k <= B; k++) if (!evalF(f.a, { ...env, [f.v]: k }, B)) return false; return true;
    case "∃": for (let k = 0n; k <= B; k++) if (evalF(f.a, { ...env, [f.v]: k }, B)) return true; return false;
  }
}
const hasQ = (f) => f.f === "∀" || f.f === "∃" || (f.a && f.a.f && hasQ(f.a)) || (f.b && f.b.f && hasQ(f.b));

const PRESETS = [
  ["Axiom 1", "∀a:~Sa=0"],
  ["Axiom 3", "∀a:∀b:(a+Sb)=S(a+b)"],
  ["1 + 1 = 2", "(S0+S0)=SS0"],
  ["2 is not a square", "~∃a:(a·a)=SS0"],
  ["every number is even or odd", "∀a:∃b:<a=(b+b)∨a=S(b+b)>"],
  ["5 is prime", "~∃a:∃b:<(SSa·SSb)=SSSSS0>"],
  ["open: b is a square", "∃a:(a·a)=b"],
  ["ill-formed", "∀a:(a+0)=b+0"],
];

// A full TNT derivation of ∀a:(0+a)=a, using the rules of GEB chapters VII and VIII.
const DERIVATION = [
  ["∀a:(a+0)=a", "axiom 2", 0],
  ["(0+0)=0", "specification (0 for a)", 0],
  ["[", "push into a fantasy", 0],
  ["(0+a)=a", "premise", 1],
  ["S(0+a)=Sa", "add S", 1],
  ["∀a:∀b:(a+Sb)=S(a+b)", "carry-over of axiom 3", 1],
  ["∀b:(0+Sb)=S(0+b)", "specification (0 for a)", 1],
  ["(0+Sa)=S(0+a)", "specification (a for b)", 1],
  ["(0+Sa)=Sa", "transitivity (lines 8, 5)", 1],
  ["]", "pop out of the fantasy", 0],
  ["<(0+a)=a⊃(0+Sa)=Sa>", "fantasy rule", 0],
  ["∀a:<(0+a)=a⊃(0+Sa)=Sa>", "generalization", 0],
  ["∀a:(0+a)=a", "induction (lines 2, 12)", 0],
];

export function mount(host) {
  host.innerHTML = "";
  const wrap = el("div", "font-size:.9rem"); host.appendChild(wrap);

  const b1 = box(wrap, "Type a TNT string");
  const pre = el("div", "display:flex;flex-wrap:wrap;gap:.3rem;margin-bottom:.45rem"); b1.appendChild(pre);
  const inp = document.createElement("input"); inp.style.cssText = "width:100%;font-family:ui-monospace,Menlo,monospace;font-size:1rem;padding:.25rem .4rem;box-sizing:border-box";
  for (const [name, s] of PRESETS) { const b = button(name, () => { inp.value = s; run(); }); pre.appendChild(b); }
  b1.appendChild(inp);
  b1.appendChild(el("div", "font-size:.75rem;color:#777;margin-top:.25rem", "Keyboard shortcuts: A for ∀, E for ∃, ' for ′, * for ·, & for ∧, | for ∨, -> for ⊃. Variables are a to e with primes; numerals are 0, S0, SS0, …"));
  const brow = el("label", "display:flex;gap:.5rem;align-items:center;font-size:.82rem;margin:.45rem 0 .2rem");
  const Bin = document.createElement("input"); Object.assign(Bin, { type: "range", min: 3, max: 40, value: 12 });
  const Bl = el("span"); brow.append("Check quantifiers over 0 to", Bin, Bl); b1.appendChild(brow);
  const out = el("div", "margin-top:.35rem;line-height:1.6"); b1.appendChild(out);
  inp.oninput = run; Bin.oninput = run;

  function run() {
    Bl.textContent = Bin.value;
    const s = normalise(inp.value);
    if (!s) { out.innerHTML = ""; return; }
    let f;
    try { f = parse(s); } catch (e) {
      out.innerHTML = `<div style="font-family:ui-monospace,Menlo,monospace">${esc(s)}</div><div style="color:${BAD};font-weight:600">Not well formed: ${esc(e.message)}</div>`;
      return;
    }
    const fv = [...free(f)];
    let html = `<div style="font-family:ui-monospace,Menlo,monospace;font-size:1.02rem">${esc(s)}</div>`;
    html += `<div><span style="color:${OK};font-weight:600">Well formed.</span> ${fv.length ? `Open: free variable${fv.length > 1 ? "s" : ""} ${fv.join(", ")}, so it is not a statement until they are fixed.` : "Closed: it makes a definite claim."}</div>`;
    html += `<div>In ordinary notation: <i>${esc(conv(f))}</i></div>`;
    if (!fv.length) {
      const B = BigInt(Bin.value);
      let v; try { v = evalF(f, {}, B); } catch (e) { v = null; }
      if (v === null) html += `<div>Too large to evaluate.</div>`;
      else if (!hasQ(f)) html += `<div>Truth: <b style="color:${v ? OK : BAD}">${v ? "true" : "false"}</b> (no quantifiers, so this is exact).</div>`;
      else html += `<div>Checked with every quantifier running over 0 to ${Bin.value}: <b style="color:${v ? OK : BAD}">${v ? "true" : "false"}</b>. <span style="color:${AMB}">A finite check is evidence, not proof:</span> the formula talks about all numbers, and so would a TNT derivation.</div>`;
    }
    out.innerHTML = html;
  }
  inp.value = PRESETS[3][1]; run();

  // derivation stepper
  const b2 = box(wrap, "A TNT derivation of ∀a:(0+a)=a, one step at a time");
  const ctl = el("div", "display:flex;gap:.4rem;margin-bottom:.4rem"); b2.appendChild(ctl);
  const list = el("div", "font-family:ui-monospace,Menlo,monospace;font-size:.86rem;line-height:1.7"); b2.appendChild(list);
  let k = 1;
  const next = button("Next step", () => { k = Math.min(DERIVATION.length, k + 1); draw(); }); next.style.cssText = chip(true);
  const all = button("Show all", () => { k = DERIVATION.length; draw(); });
  const reset = button("Restart", () => { k = 1; draw(); });
  ctl.append(next, all, reset);
  function draw() {
    list.innerHTML = DERIVATION.slice(0, k).map(([s, why, d], i) =>
      `<div style="display:grid;grid-template-columns:2rem 1fr;gap:.4rem"><span style="color:#999">${i + 1}</span>` +
      `<span style="padding-left:${d * 1.6}rem">${esc(s)}<span style="font-family:system-ui,sans-serif;font-size:.78rem;color:#777;margin-left:.8rem">${esc(why)}</span></span></div>`).join("");
  }
  draw();
}

function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function box(parent, title) { const b = el("div", "border:1px solid #d6dbe2;border-radius:8px;padding:.7rem .9rem;margin:.6rem 0"); b.appendChild(el("div", "font-weight:600;margin-bottom:.4rem", title)); parent.appendChild(b); return b; }
function el(tag, css = "", t) { const e = document.createElement(tag); if (css) e.style.cssText = css; if (t !== undefined) e.textContent = t; return e; }
function button(t, f) { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = f; b.style.cssText = chip(false); return b; }
function chip(on) { return `font:inherit;font-size:.8rem;padding:.18rem .6rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? C1 : "#ccc"};background:${on ? C1 : "#fff"};color:${on ? "#fff" : "inherit"}`; }

export { parse, normalise, free, evalF, conv };
