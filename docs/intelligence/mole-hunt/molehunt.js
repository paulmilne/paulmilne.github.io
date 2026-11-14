// The mole hunt. One of sixteen officers is the mole. Choose a group, feed them a planted secret
// (a barium meal), and see whether it reaches Moscow. If the mole was in the group it leaks with
// probability q (the mole's handlers do not act on everything); if not, it may still appear to leak,
// through another source or coincidence, with probability f. Suspicion is updated by Bayes' rule.
// "Smiley's choice" picks the group with the greatest expected information, as in src/intelligence/mole.py.
const NAMES = ["Ashby", "Barlow", "Carver", "Dunmore", "Ellery", "Fenwick", "Garland", "Hartigan",
               "Ingram", "Jessop", "Kellaway", "Lacey", "Marlow", "Norris", "Oakes", "Pembury"];
export function mountMolehunt(host) {
  host.innerHTML = "";
  const el = (t, cls, txt) => { const e = document.createElement(t); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const n = NAMES.length, box = el("div", "mh-box"), grid = el("div", "mh-grid"), side = el("div", "mh-side");
  box.append(grid, side); host.append(box);
  const mk = (min, max, step, val) => { const lab = el("label", "mh-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); lab.append(s, i); side.append(lab); return [i, s]; };
  const [sq, lq] = mk(0.3, 1, 0.05, 0.7), [sf, lf] = mk(0, 0.3, 0.01, 0.05);
  const btns = el("div", "mh-btns"); const B = (t) => { const b = el("button", "mh-btn", t); btns.append(b); return b; };
  const bFeed = B("Feed the secret to the selected"), bSmiley = B("Smiley's choice"), bClear = B("Clear selection"), bReveal = B("Reveal the mole"), bNew = B("New hunt");
  side.append(btns); const out = el("div", "mh-out"), log = el("div", "mh-log"); side.append(out, log);
  let post, mole, sel, tests, revealed, cards = [];
  const H = (p) => -p.reduce((s, x) => s + (x > 0 ? x * Math.log2(x) : 0), 0);
  const upd = (p, S, leaked, q, f) => { const r = p.map((x, i) => x * (S[i] ? (leaked ? q : 1 - q) : (leaked ? f : 1 - f))); const z = r.reduce((a, b) => a + b, 0); return r.map((x) => x / z); };
  function smiley() {
    const q = +sq.value, f = +sf.value, ord = [...post.keys()].sort((a, b) => post[b] - post[a]); let best = -1, bestS = null;
    for (let k = 1; k < n; k++) { const S = new Array(n).fill(false); ord.slice(0, k).forEach((i) => (S[i] = true));
      const m = ord.slice(0, k).reduce((a, i) => a + post[i], 0), pl = m * q + (1 - m) * f;
      const g = H(post) - pl * H(upd(post, S, true, q, f)) - (1 - pl) * H(upd(post, S, false, q, f)); if (g > best) { best = g; bestS = S; } }
    return bestS;
  }
  function newHunt() { post = new Array(n).fill(1 / n); mole = Math.floor(Math.random() * n); sel = new Array(n).fill(false); tests = 0; revealed = false; log.innerHTML = ""; render(); }
  function render() {
    grid.innerHTML = ""; cards = [];
    const top = post.indexOf(Math.max(...post));
    NAMES.forEach((nm, i) => { const c = el("div", "mh-card" + (sel[i] ? " mh-sel" : "") + (revealed && i === mole ? " mh-mole" : ""));
      c.append(el("div", "mh-name", nm)); const bar = el("div", "mh-bar"), fill = el("div", "mh-fill"); fill.style.width = (100 * post[i]).toFixed(1) + "%"; bar.append(fill); c.append(bar);
      c.append(el("div", "mh-p", (100 * post[i]).toFixed(1) + "%")); c.onclick = () => { if (revealed) return; sel[i] = !sel[i]; render(); }; grid.append(c); cards.push(c); });
    lq.textContent = `If the mole is given it, the secret leaks with probability q = ${(+sq.value).toFixed(2)}`;
    lf.textContent = `If not, it appears to leak anyway with probability f = ${(+sf.value).toFixed(2)}`;
    const k = sel.filter(Boolean).length;
    out.innerHTML = `<div><b>Secrets planted:</b> ${tests} · <b>uncertainty left:</b> ${H(post).toFixed(2)} of 4 bits</div>` +
      `<div><b>Most suspected:</b> ${NAMES[top]}, ${(100 * post[top]).toFixed(1)}%</div>` +
      `<div class="mh-dim">${k ? `${k} selected for the next secret.` : "Click officers to choose who receives the next secret."}</div>` +
      (post[top] >= 0.95 && !revealed ? `<div class="mh-ok">Smiley would be confident enough to act. Reveal to check.</div>` : "") +
      (revealed ? `<div class="${top === mole ? "mh-ok" : "mh-bad"}">The mole was ${NAMES[mole]}. ${top === mole ? "Your prime suspect was right." : `Your prime suspect, ${NAMES[top]}, was innocent.`}</div>` : "");
  }
  bFeed.onclick = () => { if (revealed || !sel.some(Boolean) || sel.every(Boolean)) return; const q = +sq.value, f = +sf.value;
    const leaked = Math.random() < (sel[mole] ? q : f); post = upd(post, sel, leaked, q, f); tests++;
    const who = sel.map((s, i) => (s ? NAMES[i] : null)).filter(Boolean);
    const line = el("div", leaked ? "mh-leak" : "mh-quiet", `#${tests}: given to ${who.length <= 4 ? who.join(", ") : who.length + " officers"} → ${leaked ? "it reached Moscow" : "nothing"}`);
    log.prepend(line); sel = new Array(n).fill(false); render(); };
  bSmiley.onclick = () => { if (revealed) return; sel = smiley(); render(); };
  bClear.onclick = () => { sel = new Array(n).fill(false); render(); };
  bReveal.onclick = () => { revealed = true; render(); };
  bNew.onclick = newHunt; sq.oninput = render; sf.oninput = render;
  newHunt(); return host;
}
