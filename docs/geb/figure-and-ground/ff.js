// GEB Part 3: figure and ground on the number line, and Post's race between a set's list and its complement's list.

const C1 = "#1f5fa8", LIGHT = "#e6edf6", HI = "#d9622b";

function figureFigure(nmax) {
  const R = [1], S = [2], used = new Set([1, 2]);
  while (R[R.length - 1] <= nmax) {
    R.push(R[R.length - 1] + S[S.length - 1]); used.add(R[R.length - 1]);
    let s = S[S.length - 1] + 1;
    while (used.has(s)) s++;
    S.push(s); used.add(s);
  }
  return { R, S };
}
const isPrime = (n) => { if (n < 2) return false; for (let d = 2; d * d <= n; d++) if (n % d === 0) return false; return true; };
const sumTwoSquares = (n) => { for (let a = 0; a * a <= n; a++) { const b = Math.round(Math.sqrt(n - a * a)); if (b * b === n - a * a) return [a, b]; } return null; };

const SETS = {
  ff: {
    name: "Figure-figure sequence",
    fig: "R: 1, 3, 7, 12, 18, …", ground: "S: 2, 4, 5, 6, 8, …",
    make(N) {
      const { R, S } = figureFigure(N); const inR = new Set(R);
      return {
        member: (k) => inR.has(k),
        why: (k) => {
          const i = R.indexOf(k);
          if (i === 0) return "R(1) = 1, the starting value";
          if (i > 0) return `R(${i + 1}) = R(${i}) + S(${i}) = ${R[i - 1]} + ${S[i - 1]}`;
          const j = S.indexOf(k);
          return j >= 0 ? `S(${j + 1}) = ${k}: the smallest number not yet used, so it is a gap of R` : "";
        },
      };
    },
  },
  comp: {
    name: "Composites and primes",
    fig: "composites (a × b, both at least 2)", ground: "1 and the primes",
    make() {
      return {
        member: (k) => k > 3 && !isPrime(k),
        why: (k) => {
          if (k === 1) return "1 is neither prime nor composite: it is in the ground";
          if (isPrime(k)) return `${k} is prime: no a × b with a, b ≥ 2 makes it`;
          for (let d = 2; d * d <= k; d++) if (k % d === 0) return `${k} = ${d} × ${k / d}`;
          return "";
        },
      };
    },
  },
  sq: {
    name: "Sums of two squares",
    fig: "a² + b²", ground: "everything else",
    make() {
      return {
        member: (k) => sumTwoSquares(k) !== null,
        why: (k) => { const p = sumTwoSquares(k); return p ? `${k} = ${p[0]}² + ${p[1]}²` : `${k} is not a sum of two squares (it has a prime ≡ 3 mod 4 to an odd power)`; },
      };
    },
  },
};

// The two lists for Post's race. Composites come in the order a formal system would produce them:
// every pair (a, b) with a, b >= 2, taken in order of a + b, gives the theorem "C(a × b)".
function compositeList(limit) {
  const out = [];
  for (let s = 4; out.length < limit; s++) for (let a = 2; a <= s - 2 && out.length < limit; a++) out.push({ v: a * (s - a), why: `${a} × ${s - a}` });
  return out;
}
function primeList(limit) {
  const out = [];
  for (let n = 2; out.length < limit; n++) if (isPrime(n)) out.push({ v: n, why: `nothing from 2 to ${Math.floor(Math.sqrt(n))} divides ${n}` });
  return out;
}

export function mount(host) {
  host.innerHTML = "";
  const wrap = el("div", "font-size:.9rem"); host.appendChild(wrap);

  // ---- panel 1: the grid
  const box1 = el("div", "border:1px solid #d6dbe2;border-radius:8px;padding:.7rem .9rem;margin:.6rem 0"); wrap.appendChild(box1);
  const top = el("div", "display:flex;flex-wrap:wrap;gap:.4rem;align-items:center;margin-bottom:.5rem"); box1.appendChild(top);
  const st = { set: "ff", N: 400, pick: null };
  const btns = {};
  for (const k of Object.keys(SETS)) {
    const b = document.createElement("button"); b.type = "button"; b.textContent = SETS[k].name;
    b.onclick = () => { st.set = k; st.pick = null; draw(); }; top.appendChild(b); btns[k] = b;
  }
  const legend = el("div", "font-size:.82rem;margin:.1rem 0 .45rem;display:flex;gap:1rem;flex-wrap:wrap"); box1.appendChild(legend);
  const grid = el("div", "display:grid;grid-template-columns:repeat(20,1fr);gap:2px;max-width:640px"); box1.appendChild(grid);
  const info = el("div", "min-height:1.4rem;margin-top:.5rem;font-size:.85rem"); box1.appendChild(info);

  function draw() {
    for (const k in btns) btns[k].style.cssText = chip(k === st.set);
    const S = SETS[st.set], m = S.make(st.N);
    let nf = 0;
    grid.innerHTML = "";
    for (let k = 1; k <= st.N; k++) {
      const on = m.member(k); if (on) nf++;
      const c = el("div", `font-size:.62rem;text-align:center;padding:.18rem 0;border-radius:2px;cursor:pointer;` +
        `background:${k === st.pick ? HI : on ? C1 : LIGHT};color:${on || k === st.pick ? "#fff" : "#5b6b7d"}`);
      c.textContent = k; c.onclick = () => { st.pick = k; draw(); }; grid.appendChild(c);
    }
    legend.innerHTML = `<span><b style="color:${C1}">■</b> figure: ${S.fig} (${nf} up to ${st.N})</span>` +
      `<span><b style="color:#b9c8da">■</b> ground: ${S.ground} (${st.N - nf})</span>`;
    info.innerHTML = st.pick ? `<b>${st.pick}</b>: ${m.why(st.pick)}` : "Click a number to see why it is in the figure or the ground.";
  }
  draw();

  // ---- panel 2: Post's race
  const box2 = el("div", "border:1px solid #d6dbe2;border-radius:8px;padding:.7rem .9rem;margin:.6rem 0"); wrap.appendChild(box2);
  box2.appendChild(el("div", "font-weight:600;margin-bottom:.4rem", "Post's race: is n composite or prime?"));
  const row = el("div", "display:flex;gap:.5rem;align-items:center;flex-wrap:wrap"); box2.appendChild(row);
  const inp = document.createElement("input"); Object.assign(inp, { type: "number", min: 2, max: 5000, value: 91 });
  inp.style.cssText = "width:6rem;font-size:.95rem;padding:.1rem .3rem";
  const go = document.createElement("button"); go.type = "button"; go.textContent = "Race"; go.style.cssText = chip(true);
  row.append("n =", inp, go);
  const res = el("div", "margin-top:.55rem"); box2.appendChild(res);
  const cols = el("div", "display:grid;grid-template-columns:1fr 1fr;gap:.8rem;margin-top:.4rem;font-family:ui-monospace,Menlo,monospace;font-size:.78rem"); box2.appendChild(cols);

  function race() {
    const n = Math.max(2, Math.min(5000, Math.floor(+inp.value || 2)));
    inp.value = n;
    const A = compositeList(20000), B = primeList(800);
    let step = 0, found = null;
    for (let k = 0; k < 20000 && !found; k++) {
      step++; if (A[k].v === n) { found = { side: "A", k }; break; }
      step++; if (k < B.length && B[k].v === n) { found = { side: "B", k }; break; }
    }
    const show = (L, side) => {
      const lim = found ? Math.min(found.k + 1, 12) : 12;
      const lines = L.slice(0, lim).map((e, i) => `${String(i + 1).padStart(4)}. ${e.v}` + (found && found.side === side && i === found.k ? `   ← ${e.why}` : ""));
      if (found && found.k + 1 > 12) lines.push("   …", `${String(found.k + 1).padStart(4)}. ${L[found.k].v}` + (found.side === side ? `   ← ${L[found.k].why}` : ""));
      return lines.join("\n");
    };
    res.innerHTML = found
      ? `<b>${n}</b> is <b style="color:${found.side === "A" ? C1 : HI}">${found.side === "A" ? "composite" : "prime"}</b>: it appeared in list ${found.side} after ${step} steps of the race (entry ${found.k + 1} of that list).`
      : `Not found within the budget.`;
    cols.innerHTML = "";
    const ca = el("pre", "margin:0;white-space:pre-wrap"), cb = el("pre", "margin:0;white-space:pre-wrap");
    ca.textContent = "List A: composites, in the order\nthe rule 'C(a × b)' produces them\n\n" + show(A, "A");
    cb.textContent = "List B: primes, each certified\nby 'no divisor up to √n'\n\n" + show(B, "B");
    cols.append(ca, cb);
  }
  go.onclick = race; inp.onchange = race; race();
}

function el(tag, css = "", text) { const e = document.createElement(tag); if (css) e.style.cssText = css; if (text !== undefined) e.textContent = text; return e; }
function chip(on) {
  return `font:inherit;font-size:.82rem;padding:.2rem .65rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? C1 : "#ccc"};` +
    `background:${on ? C1 : "#fff"};color:${on ? "#fff" : "inherit"}`;
}
