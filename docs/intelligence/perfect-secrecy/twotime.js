// A one-time pad used twice. Two messages (letters and space, 27 symbols) are enciphered by adding the same key mod 27.
// Subtracting the ciphertexts removes the key: C1 - C2 = M1 - M2. Guess a word in one message (a crib) at some position
// and the difference gives the letters of the other message there. Plausible text means a good guess.
const AL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ ";
const M1 = "MEET THE COURIER AT THE CAFE ON FRIDAY AND BRING THE FILM FROM THE STATION";
const M2 = "THE SOURCE SAYS THE VISITOR WILL TRAVEL TO VIENNA NEXT WEEK BY NIGHT TRAIN";
// English letter frequencies (per cent), with space
const FREQ = { " ": 18.3, E: 10.2, T: 7.5, A: 6.5, O: 6.2, N: 5.7, I: 5.7, S: 5.3, R: 5.0, H: 4.9, L: 3.3, D: 3.3, U: 2.3, C: 2.2, M: 2.0, F: 1.8,
  W: 1.7, G: 1.6, P: 1.5, Y: 1.4, B: 1.3, V: 0.8, K: 0.6, X: 0.15, J: 0.1, Q: 0.08, Z: 0.07 };
const v = (s) => [...s].map(c => AL.indexOf(c)), m27 = (x) => ((x % 27) + 27) % 27, txt = (a) => a.map(x => AL[x]).join("");
function prng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
export function setup(seed = 1949) {
  const r = prng(seed), n = M1.length, K = Array.from({ length: n }, () => Math.floor(r() * 27));
  const C1 = v(M1).map((x, i) => m27(x + K[i])), C2 = v(M2).map((x, i) => m27(x + K[i])), D = C1.map((x, i) => m27(x - C2[i]));
  return { n, K, C1, C2, D };
}
export function implied(D, crib, at, inFirst) {   // letters of the other message implied by crib placed at `at`
  return v(crib).map((x, i) => inFirst ? m27(x - D[at + i]) : m27(D[at + i] + x));
}
export function score(a) { let s = 0; a.forEach((x, i) => { s += Math.log(FREQ[AL[x]] / 100); if (i && x === 26 && a[i - 1] === 26) s -= 4; }); return s / a.length; }
export function mountTwoTime(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const S = setup(), n = S.n, rec = [Array(n).fill(null), Array(n).fill(null)];
  const wrap = el("div", "tt-wrap"); host.append(wrap);
  const ctl = el("div", "tt-ctl"); wrap.append(ctl);
  const crib = el("input", "tt-crib"); crib.value = " THE "; crib.spellcheck = false;
  const which = el("select", "tt-sel"); which.innerHTML = `<option value="1">in message 1</option><option value="2">in message 2</option>`;
  const pos = el("input"); pos.type = "range"; pos.min = 0; pos.step = 1; pos.value = 0;
  const lab = el("span", "tt-dim");
  const bKeep = el("button", "tt-btn", "Keep this guess"), bClear = el("button", "tt-btn", "Clear"), bAns = el("button", "tt-btn", "Show the messages");
  const l1 = el("label", "tt-lab", "Crib "); l1.append(crib, which); ctl.append(l1);
  const l2 = el("label", "tt-lab"); l2.append(lab, pos); ctl.append(l2, bKeep, bClear, bAns);
  const grid = el("div", "tt-grid"); wrap.append(grid);
  const best = el("div", "tt-best"); wrap.append(best);
  function row(name, arr, cls, hi, off = 0) {
    const r = el("div", "tt-row"); r.append(el("span", "tt-name", name));
    const cells = el("span", "tt-cells");
    arr.forEach((x, j) => { const i = j + off; const c = el("span", "tt-c " + (cls || "") + (hi && hi(i) ? " tt-hi" : ""), x == null ? "·" : (x === 26 ? "&nbsp;" : AL[x])); if (x === 26 && cls === "tt-ct") c.innerHTML = "_"; cells.append(c); });
    r.append(cells); return r;
  }
  function render() {
    const c = crib.value.toUpperCase().replace(/[^A-Z ]/g, ""); const L = c.length; pos.max = Math.max(0, n - L);
    if (+pos.value > n - L) pos.value = n - L; const at = +pos.value, first = which.value === "1";
    lab.textContent = `at position ${at} `;
    const imp = L ? implied(S.D, c, at, first) : [], inR = (i) => i >= at && i < at + L;
    const show1 = rec[0].slice(), show2 = rec[1].slice();
    for (let i = 0; i < L; i++) { (first ? show1 : show2)[at + i] = v(c)[i]; (first ? show2 : show1)[at + i] = imp[i]; }
    grid.innerHTML = ""; const half = Math.ceil(n / 2);
    for (const off of [0, half]) { const sl = (a) => a.slice(off, off + half), blk = el("div", "tt-blk");
      blk.append(row(`cipher 1`, sl(S.C1), "tt-ct", null, off), row("cipher 2", sl(S.C2), "tt-ct", null, off), row("1 − 2", sl(S.D), "tt-ct", null, off),
        row("message 1", sl(show1), "tt-pt", inR, off), row("message 2", sl(show2), "tt-pt", inR, off));
      grid.append(blk); }
    // best positions for this crib
    if (L) {
      const sc = []; for (let a = 0; a <= n - L; a++) sc.push([score(implied(S.D, c, a, first)), a]);
      sc.sort((x, y) => y[0] - x[0]);
      best.innerHTML = `<span class="tt-dim">Most English-looking results for this crib (click to try):</span> ` +
        sc.slice(0, 6).map(([s, a]) => `<button class="tt-pick" data-a="${a}">${a}: “${txt(implied(S.D, c, a, first)).replace(/ /g, "␣")}”</button>`).join(" ");
      best.querySelectorAll(".tt-pick").forEach(b => b.onclick = () => { pos.value = b.dataset.a; render(); });
    } else best.innerHTML = "";
  }
  bKeep.onclick = () => { const c = crib.value.toUpperCase().replace(/[^A-Z ]/g, ""), at = +pos.value, first = which.value === "1", imp = implied(S.D, c, at, first);
    for (let i = 0; i < c.length; i++) { rec[first ? 0 : 1][at + i] = v(c)[i]; rec[first ? 1 : 0][at + i] = imp[i]; } render(); };
  bClear.onclick = () => { rec[0].fill(null); rec[1].fill(null); render(); };
  bAns.onclick = () => { v(M1).forEach((x, i) => rec[0][i] = x); v(M2).forEach((x, i) => rec[1][i] = x); render(); };
  [crib, which].forEach(e => e.oninput = render); pos.oninput = render; which.onchange = render;
  render();
}
