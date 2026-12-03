// GEB Part 6: Gödel numbering. Strings to numbers and back, MIU as arithmetic, and arithmoquining.

const C1 = "#1f5fa8", C2 = "#d9622b", OK = "#2a9d6f", BAD = "#c0392b";

// Codons: 0 = 666 and = = 111 as in GEB; the rest chosen for this post (and in src/geb/Godel.lean).
const CODON = {
  "0": 666, "S": 123, "=": 111, "+": 112, "·": 236, "(": 362, ")": 323, "<": 212, ">": 213, "[": 312, "]": 313,
  "a": 262, "′": 163, "∧": 161, "∨": 616, "⊃": 633, "~": 223, "∃": 333, "∀": 626, ":": 636,
};
const FROM = Object.fromEntries(Object.entries(CODON).map(([k, v]) => [v, k]));
// Gödel's own style: each symbol gets a small number, and the string becomes 2^c1 · 3^c2 · 5^c3 · ...
const SMALL = Object.fromEntries(Object.keys(CODON).map((k, i) => [k, i + 1]));
const PRIMES = (() => { const p = []; for (let n = 2; p.length < 200; n++) if (p.every((q) => n % q)) p.push(n); return p; })();

function normalise(s) {
  return s.replace(/\s+/g, "").replace(/'/g, "′").replace(/″/g, "′′").replace(/A([a-e]′*):/g, "∀$1:").replace(/E([a-e]′*):/g, "∃$1:")
    .replace(/->|=>/g, "⊃").replace(/[&^]/g, "∧").replace(/\|/g, "∨").replace(/[*.]/g, "·")
    // TNT's other variables b, c, d, e are a with primes in the strict alphabet: b = a′, c = a′′, ...
    .replace(/[b-e]/g, (c) => "a" + "′".repeat(c.charCodeAt(0) - 97));
}
const godel = (s) => [...s].map((c) => CODON[c]);
function digits(x) { const s = x.toString(); return s.length; }
function group3(s) { return s.replace(/\B(?=(\d{3})+(?!\d))/g, ","); }

export function mount(host) {
  host.innerHTML = "";
  const wrap = el("div", "font-size:.9rem"); host.appendChild(wrap);

  // ---- panel 1: encode and decode
  const b1 = box(wrap, "From strings to numbers, and back");
  const inp = document.createElement("input"); inp.value = "~∃a:(a·a)=SS0";
  inp.style.cssText = "width:100%;box-sizing:border-box;font-family:ui-monospace,Menlo,monospace;font-size:1rem;padding:.25rem .4rem";
  b1.appendChild(inp);
  b1.appendChild(el("div", "font-size:.75rem;color:#777;margin-top:.2rem", "Shortcuts as in Part 5: A for ∀, E for ∃, ' for ′, * for ·, & for ∧, -> for ⊃. b, c, d, e are written a′, a′′, … in the strict alphabet."));
  const o1 = el("div", "margin-top:.5rem;line-height:1.6"); b1.appendChild(o1);
  const dec = el("div", "margin-top:.7rem;display:flex;gap:.4rem;flex-wrap:wrap;align-items:center"); b1.appendChild(dec);
  const nin = document.createElement("input"); nin.value = "123666111123666"; nin.style.cssText = "flex:1;min-width:14rem;font-family:ui-monospace,Menlo,monospace;padding:.2rem .4rem";
  const dout = el("span", "font-family:ui-monospace,Menlo,monospace;font-weight:600");
  dec.append("Decode a number:", nin, dout);
  function enc() {
    const s = normalise(inp.value);
    const bad = [...s].filter((c) => !(c in CODON));
    if (bad.length) { o1.innerHTML = `<span style="color:${BAD}">Not in TNT's alphabet: ${[...new Set(bad)].join(" ")}</span>`; return; }
    if (!s) { o1.innerHTML = ""; return; }
    const cs = godel(s);
    const chips = [...s].map((c, i) => `<span style="display:inline-flex;flex-direction:column;align-items:center;margin:0 .12rem .25rem 0;border:1px solid #d6dbe2;border-radius:5px;padding:.05rem .25rem"><b style="font-family:ui-monospace,Menlo,monospace">${esc(c)}</b><span style="font-size:.72rem;color:${C1}">${cs[i]}</span></span>`).join("");
    const n = cs.join("");
    let primeStyle = "";
    if (s.length <= 60) {
      let g = 1n; for (let i = 0; i < s.length; i++) g *= BigInt(PRIMES[i]) ** BigInt(SMALL[s[i]]);
      const shown = [...s].slice(0, 6).map((c, i) => `${PRIMES[i]}<sup>${SMALL[c]}</sup>`).join(" · ") + (s.length > 6 ? " · …" : "");
      primeStyle = `<div style="margin-top:.35rem">Gödel's own 1931 style, with symbol numbers 1 to 20 as exponents of successive primes: ${shown} = a number with <b>${digits(g)}</b> digits.</div>`;
    }
    o1.innerHTML = `<div>${chips}</div><div>Gödel number (codons in reading order):</div><div style="font-family:ui-monospace,Menlo,monospace;word-break:break-all;color:${C1}">${group3(n)}</div><div style="font-size:.82rem;color:#555">${n.length} digits for ${s.length} symbols.</div>${primeStyle}`;
  }
  function decode() {
    const raw = nin.value.replace(/[^0-9]/g, "");
    if (!raw) { dout.textContent = ""; return; }
    const pad = raw.length % 3 ? "0".repeat(3 - (raw.length % 3)) + raw : raw;
    const out = [];
    for (let i = 0; i < pad.length; i += 3) { const c = FROM[+pad.slice(i, i + 3)]; if (!c) { dout.innerHTML = `<span style="color:${BAD}">${pad.slice(i, i + 3)} is not a codon</span>`; return; } out.push(c); }
    dout.textContent = "→ " + out.join("");
  }
  inp.oninput = enc; nin.oninput = decode; enc(); decode();

  // ---- panel 2: MIU as arithmetic
  const b2 = box(wrap, "The MIU system as arithmetic: M = 3, I = 1, U = 0");
  b2.appendChild(el("div", "font-size:.84rem;margin-bottom:.4rem", "Each rule becomes an operation on decimal numbers. Apply them from the axiom 31 (MI)."));
  const rr = el("div", "display:flex;gap:.35rem;flex-wrap:wrap"); b2.appendChild(rr);
  const hist = el("div", "font-family:ui-monospace,Menlo,monospace;font-size:.85rem;margin-top:.5rem;line-height:1.6"); b2.appendChild(hist);
  const miuSt = { steps: [{ n: "31", why: "axiom" }] };
  const RULES = [
    ["I: ends in 1? ×10", (n) => n.endsWith("1") ? [n + "0", "ends in 1, so multiply by 10"] : null],
    ["II: 3k → 3kk", (n) => { const k = n.slice(1); return [n + k, `k = ${k || "(empty)"}: append the digits after the 3 again`]; }],
    ["III: 111 → 0", (n) => { const i = n.indexOf("111", 1); return i < 0 ? null : [n.slice(0, i) + "0" + n.slice(i + 3), "replace the first 111 by 0"]; }],
    ["IV: 00 → (nothing)", (n) => { const i = n.indexOf("00", 1); return i < 0 ? null : [n.slice(0, i) + n.slice(i + 2), "delete the first 00"]; }],
  ];
  for (const [name, f] of RULES) rr.appendChild(button(name, () => { const cur = miuSt.steps[miuSt.steps.length - 1].n; const r = f(cur); if (r && r[0].length < 40) { miuSt.steps.push({ n: r[0], why: r[1] }); drawMIU(); } }));
  rr.appendChild(button("Restart", () => { miuSt.steps = [{ n: "31", why: "axiom" }]; drawMIU(); }));
  function drawMIU() {
    hist.innerHTML = miuSt.steps.map(({ n, why }) => {
      const ones = [...n].filter((c) => c === "1").length;
      const s = [...n].map((d) => ({ 3: "M", 1: "I", 0: "U" })[d]).join("");
      return `<div>${n.padEnd(22)} <span style="color:#999">${s.padEnd(20)}</span> <span style="font-family:system-ui;font-size:.78rem;color:#666">${why}; digit 1 occurs ${ones} time${ones === 1 ? "" : "s"} (${ones % 3} mod 3)</span></div>`;
    }).join("") + `<div style="font-family:system-ui;font-size:.82rem;margin-top:.3rem">Is 30 (MU) ever reached? The count of 1s is never a multiple of 3, as Part 1 proved; so "30 is a MIU-number" is a false statement of arithmetic.</div>`;
  }
  drawMIU();

  // ---- panel 3: arithmoquining
  const b3 = box(wrap, "Arithmoquining: putting a formula's own number inside it");
  const PRES = [
    ["“a″ is even”", "∃a:(a+a)=a′′", (u) => u % 2n === 0n, "even"],
    ["“a″ is a square”", "∃a:(a·a)=a′′", (u) => { const r = sqrt(u); return r * r === u; }, "a perfect square"],
    ["“a″ is a multiple of 3”", "∃a:((a+a)+a)=a′′", (u) => u % 3n === 0n, "a multiple of 3"],
  ];
  const pr = el("div", "display:flex;gap:.35rem;flex-wrap:wrap;margin-bottom:.4rem"); b3.appendChild(pr);
  const o3 = el("div", "line-height:1.65"); b3.appendChild(o3);
  let cur = 0;
  const pbtn = PRES.map(([name], i) => { const b = button(name, () => { cur = i; draw3(); }); pr.appendChild(b); return b; });
  function draw3() {
    pbtn.forEach((b, i) => (b.style.cssText = chip(i === cur)));
    const [, f, test, word] = PRES[cur];
    const u = BigInt(godel(f).join(""));
    const quined = f.replace("a′′", `S…S0`);
    const truth = test(u);
    o3.innerHTML =
      `<div>Formula, with free variable a′′: <code>${f}</code></div>` +
      `<div>Its Gödel number <i>u</i> = <span style="font-family:ui-monospace,Menlo,monospace;color:${C1};word-break:break-all">${group3(u.toString())}</span></div>` +
      `<div>Arithmoquine it: replace a′′ by the numeral for <i>u</i>, which is S written <i>u</i> times and then 0:</div>` +
      `<div><code>${quined}</code> &nbsp;<span style="font-size:.8rem;color:#666">(with about 10<sup>${u.toString().length - 1}</sup> S's: far too long to write, but perfectly definite)</span></div>` +
      `<div>The result is a closed statement that says: <i>the Gödel number of the formula I was made from is ${word}</i>. Here that is <b style="color:${truth ? OK : BAD}">${truth ? "true" : "false"}</b>.</div>` +
      `<div style="margin-top:.4rem;font-size:.84rem;color:#444">Gödel's sentence is made the same way, from the "uncle" ~∃a:∃a′:&lt;TNT-PROOF-PAIR{a,a′}∧ARITHMOQUINE{a′′,a′}&gt;. Arithmoquining the uncle gives a statement saying that <i>the arithmoquinification of the uncle has no proof</i>; and the arithmoquinification of the uncle is that statement itself.</div>`;
  }
  draw3();
}

function sqrt(n) { if (n < 2n) return n; let x = BigInt(Math.floor(Math.sqrt(Number(n)))); while (x * x > n) x--; while ((x + 1n) * (x + 1n) <= n) x++; return x; }
function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function box(parent, title) { const b = el("div", "border:1px solid #d6dbe2;border-radius:8px;padding:.7rem .9rem;margin:.6rem 0"); b.appendChild(el("div", "font-weight:600;margin-bottom:.4rem", title)); parent.appendChild(b); return b; }
function el(tag, css = "", t) { const e = document.createElement(tag); if (css) e.style.cssText = css; if (t !== undefined) e.textContent = t; return e; }
function button(t, f) { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = f; b.style.cssText = chip(false); return b; }
function chip(on) { return `font:inherit;font-size:.8rem;padding:.18rem .6rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? C1 : "#ccc"};background:${on ? C1 : "#fff"};color:${on ? "#fff" : "inherit"}`; }
