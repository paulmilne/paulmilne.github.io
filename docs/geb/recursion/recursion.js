// GEB Part 4: recursive sequences, Hofstadter's Diagram G, and a recursive transition network for noun phrases.

const C1 = "#1f5fa8", C2 = "#d9622b", C3 = "#2a9d6f", PU = "#7b4fa8", GR = "#888";
const NS = "http://www.w3.org/2000/svg";

function seqs(N) {
  const G = [0], H = [0], F = [1], M = [0], Q = [0, 1, 1], Fib = [0, 1];
  for (let n = 1; n <= N; n++) {
    G[n] = n - G[G[n - 1]];
    H[n] = n - H[H[H[n - 1]]];
    F[n] = n - M[F[n - 1]];
    M[n] = n - F[M[n - 1]];
  }
  for (let n = 3; n <= N; n++) Q[n] = Q[n - Q[n - 1]] + Q[n - Q[n - 2]];
  for (let n = 2; n <= Math.min(N, 70); n++) Fib[n] = Fib[n - 1] + Fib[n - 2];
  return { G, H, F, M, Q, Fib };
}

const DEFS = {
  G: { label: "G", rule: "G(0) = 0,  G(n) = n − G(G(n−1))", rate: "G(n)/n → 1/φ ≈ 0.618" },
  H: { label: "H", rule: "H(0) = 0,  H(n) = n − H(H(H(n−1)))", rate: "H(n)/n → 0.6823…, the real root of x³ + x − 1" },
  FM: { label: "F and M", rule: "F(0) = 1, M(0) = 0,  F(n) = n − M(F(n−1)),  M(n) = n − F(M(n−1))", rate: "both → 1/φ; they differ only one less than a Fibonacci number" },
  Q: { label: "Q", rule: "Q(1) = Q(2) = 1,  Q(n) = Q(n − Q(n−1)) + Q(n − Q(n−2))", rate: "Q(n)/n wanders around 1/2; nobody has proved Q is even defined for every n" },
  Fib: { label: "Fibonacci", rule: "F(0) = 0, F(1) = 1,  F(n) = F(n−1) + F(n−2)", rate: "F(n+1)/F(n) → φ ≈ 1.618" },
};

export function mount(host) {
  host.innerHTML = "";
  const wrap = el("div", "font-size:.9rem"); host.appendChild(wrap);
  const S = seqs(20000);

  // ---------------- panel 1: sequences
  const b1 = box(wrap, "Recursive sequences");
  const chips = el("div", "display:flex;flex-wrap:wrap;gap:.35rem;margin-bottom:.4rem"); b1.appendChild(chips);
  const st = { k: "G", N: 200 };
  const btn = {};
  for (const k in DEFS) { const b = button(DEFS[k].label, () => { st.k = k; draw1(); }); chips.appendChild(b); btn[k] = b; }
  const lab = el("label", "display:flex;gap:.5rem;align-items:center;font-size:.82rem;margin:.2rem 0");
  const rng = document.createElement("input"); Object.assign(rng, { type: "range", min: 20, max: 20000, step: 10, value: st.N }); rng.style.flex = "1";
  const rl = el("span", "min-width:7rem"); lab.append(rl, rng); b1.appendChild(lab);
  rng.oninput = () => { st.N = +rng.value; draw1(); };
  const rule = el("div", "font-family:ui-monospace,Menlo,monospace;font-size:.82rem;margin:.3rem 0"); b1.appendChild(rule);
  const svg = document.createElementNS(NS, "svg"); svg.setAttribute("viewBox", "0 0 640 260"); svg.style.cssText = "width:100%;max-width:640px;display:block"; b1.appendChild(svg);
  const terms = el("div", "font-family:ui-monospace,Menlo,monospace;font-size:.78rem;margin-top:.3rem;color:#444;word-break:break-word"); b1.appendChild(terms);
  const rate = el("div", "font-size:.82rem;margin-top:.25rem"); b1.appendChild(rate);

  function draw1() {
    for (const k in btn) btn[k].style.cssText = chip(k === st.k);
    const N = st.k === "Fib" ? Math.min(st.N, 40) : st.N;
    rl.textContent = `n up to ${N}`;
    const D = DEFS[st.k]; rule.textContent = D.rule; rate.textContent = D.rate;
    const series = st.k === "FM" ? [[S.F, C3, "F"], [S.M, PU, "M"]] : [[S[st.k], st.k === "Q" ? C1 : st.k === "H" ? C2 : C1, D.label]];
    const ymax = Math.max(...series.map(([a]) => Math.max(...a.slice(0, N + 1))));
    svg.innerHTML = "";
    const X = (n) => 40 + (n / N) * 590, Y = (v) => 240 - (v / ymax) * 220;
    line(svg, 40, 240, 630, 240, GR); line(svg, 40, 20, 40, 240, GR);
    text(svg, 36, 24, ymax.toLocaleString(), "end"); text(svg, 36, 244, "0", "end"); text(svg, 630, 256, `n = ${N}`, "end");
    if (st.k !== "Fib") { const r = st.k === "Q" ? 0.5 : st.k === "H" ? 0.6823278 : 0.6180340; line(svg, X(0), Y(0), X(N), Y(r * N), "#bbb", "4 4"); }
    for (const [a, c] of series) {
      const step = Math.max(1, Math.floor(N / 1200));
      let d = "";
      for (let n = 0; n <= N; n += step) d += (n ? "L" : "M") + X(n).toFixed(1) + "," + Y(a[n] ?? 0).toFixed(1);
      const p = document.createElementNS(NS, "path"); p.setAttribute("d", d); p.setAttribute("fill", "none"); p.setAttribute("stroke", c); p.setAttribute("stroke-width", st.k === "Q" && N > 2000 ? .5 : 1.4); svg.appendChild(p);
    }
    terms.textContent = series.map(([a, , name]) => `${name}: ` + a.slice(st.k === "Q" ? 1 : 0, 31).join(", ") + ", …").join("\n");
  }
  draw1();

  // ---------------- panel 2: Diagram G
  const b2 = box(wrap, "Diagram G: the tree in which n sits directly above G(n)");
  const lab2 = el("label", "display:flex;gap:.5rem;align-items:center;font-size:.82rem;margin:.2rem 0");
  const rng2 = document.createElement("input"); Object.assign(rng2, { type: "range", min: 5, max: 54, step: 1, value: 33 }); rng2.style.flex = "1";
  const rl2 = el("span", "min-width:7rem"); lab2.append(rl2, rng2); b2.appendChild(lab2);
  const svg2 = document.createElementNS(NS, "svg"); svg2.style.cssText = "width:100%;max-width:640px;display:block"; b2.appendChild(svg2);
  const note2 = el("div", "font-size:.8rem;color:#555;margin-top:.3rem"); b2.appendChild(note2);
  rng2.oninput = draw2;
  function draw2() {
    const N = +rng2.value; rl2.textContent = `nodes 1 to ${N}`;
    const kids = Array.from({ length: N + 1 }, () => []);
    for (let n = 2; n <= N; n++) kids[S.G[n]].push(n);
    const depth = [0, 0]; for (let n = 2; n <= N; n++) depth[n] = depth[S.G[n]] + 1;
    const maxd = Math.max(...depth.slice(1));
    const pos = []; let leaf = 0;
    const place = (n) => { if (!kids[n].length) { pos[n] = leaf++; return pos[n]; } const xs = kids[n].map(place); pos[n] = (Math.min(...xs) + Math.max(...xs)) / 2; return pos[n]; };
    place(1);
    const W = 640, H = 40 + maxd * 46, sx = (W - 40) / Math.max(1, leaf - 1);
    svg2.setAttribute("viewBox", `0 0 ${W} ${H + 20}`); svg2.innerHTML = "";
    const P = (n) => [20 + pos[n] * sx, H - depth[n] * 46];
    for (let n = 2; n <= N; n++) { const [x, y] = P(n), [px, py] = P(S.G[n]); line(svg2, x, y, px, py, "#9bb"); }
    for (let n = 1; n <= N; n++) {
      const [x, y] = P(n), fib = [1, 2, 3, 5, 8, 13, 21, 34, 55].includes(n);
      const c = document.createElementNS(NS, "circle"); c.setAttribute("cx", x); c.setAttribute("cy", y); c.setAttribute("r", 10); c.setAttribute("fill", fib ? C2 : C1); svg2.appendChild(c);
      text(svg2, x, y + 3.5, String(n), "middle", "#fff", 9);
    }
    const perRow = Array(maxd + 1).fill(0); for (let n = 1; n <= N; n++) perRow[depth[n]]++;
    note2.textContent = `Nodes on each level, from the root up: ${perRow.join(", ")}. Orange nodes are Fibonacci numbers; full levels hold Fibonacci-many nodes, and every node has one or two branches above it.`;
  }
  draw2();

  // ---------------- panel 3: recursive transition network
  const b3 = box(wrap, "A recursive transition network: FANCY NOUN");
  const row = el("div", "display:flex;gap:.5rem;align-items:center;flex-wrap:wrap;font-size:.82rem"); b3.appendChild(row);
  const dsel = document.createElement("input"); Object.assign(dsel, { type: "range", min: 0, max: 5, step: 1, value: 2 });
  const dl = el("span"); const again = button("Generate", gen); again.style.cssText = chip(true);
  row.append("Maximum depth", dsel, dl, again); dsel.oninput = gen;
  const outp = el("div", "margin:.55rem 0;line-height:2.1;font-size:.95rem"); b3.appendChild(outp);
  const stack = el("pre", "font-size:.75rem;background:#f6f8fb;border-radius:6px;padding:.5rem;max-height:14rem;overflow:auto;margin:0"); b3.appendChild(stack);
  const W_ = {
    art: ["the", "a"], adj: ["silly", "tiny", "golden", "recursive", "crab-like", "eternal", "musical"],
    noun: ["tortoise", "crab", "fugue", "canon", "theorem", "record player", "anteater", "genie"],
    prep: ["on", "beside", "inside", "under"], verb: ["plays", "proves", "admires", "contains", "sings"], rel: ["that", "which"],
  };
  const pick = (a) => a[Math.floor(Math.random() * a.length)];
  function gen() {
    const maxD = +dsel.value; dl.textContent = String(maxD);
    const trace = [];
    function ornate(d) {
      const ws = [pick(W_.art)]; const na = Math.floor(Math.random() * 3); for (let i = 0; i < na; i++) ws.push(pick(W_.adj)); ws.push(pick(W_.noun));
      if (ws[0] === "a" && /^[aeiou]/.test(ws[1])) ws[0] = "an";
      trace.push(`${"  ".repeat(d + 1)}ORNATE NOUN → "${ws.join(" ")}"`);
      return ws.join(" ");
    }
    function fancy(d) {
      trace.push(`${"  ".repeat(d)}push FANCY NOUN (depth ${d + 1})`);
      let s = ornate(d);
      const r = Math.random();
      if (d < maxD && r < 0.8) {
        if (r < 0.4) s += ` ${pick(W_.prep)} ` + wrapSpan(fancy(d + 1), d + 1);
        else s += ` ${pick(W_.rel)} ${pick(W_.verb)} ` + wrapSpan(fancy(d + 1), d + 1);
      }
      trace.push(`${"  ".repeat(d)}pop  FANCY NOUN (depth ${d + 1})`);
      return s;
    }
    const COLS = ["#1f5fa8", "#d9622b", "#2a9d6f", "#7b4fa8", "#b03a2e", "#c9a227"];
    function wrapSpan(s, d) { return `<span style="border-bottom:2px solid ${COLS[d % 6]};padding-bottom:${d * 3}px">${s}</span>`; }
    outp.innerHTML = wrapSpan(fancy(0), 0);
    stack.textContent = trace.join("\n");
  }
  gen();
}

function box(parent, title) { const b = el("div", "border:1px solid #d6dbe2;border-radius:8px;padding:.7rem .9rem;margin:.6rem 0"); b.appendChild(el("div", "font-weight:600;margin-bottom:.4rem", title)); parent.appendChild(b); return b; }
function el(tag, css = "", t) { const e = document.createElement(tag); if (css) e.style.cssText = css; if (t !== undefined) e.textContent = t; return e; }
function button(t, f) { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = f; b.style.cssText = chip(false); return b; }
function chip(on) { return `font:inherit;font-size:.82rem;padding:.2rem .65rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? C1 : "#ccc"};background:${on ? C1 : "#fff"};color:${on ? "#fff" : "inherit"}`; }
function line(s, x1, y1, x2, y2, c, dash) { const l = document.createElementNS(NS, "line"); Object.entries({ x1, y1, x2, y2, stroke: c, "stroke-width": 1 }).forEach(([k, v]) => l.setAttribute(k, v)); if (dash) l.setAttribute("stroke-dasharray", dash); s.appendChild(l); }
function text(s, x, y, t, anchor = "start", fill = "#555", size = 11) { const e = document.createElementNS(NS, "text"); Object.entries({ x, y, "text-anchor": anchor, fill, "font-size": size, "font-family": "inherit" }).forEach(([k, v]) => e.setAttribute(k, v)); e.textContent = t; s.appendChild(e); }
