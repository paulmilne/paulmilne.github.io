// Type a message; build its Huffman code from the symbol counts; compare codeword lengths with surprise.
const log2 = (x) => Math.log(x) / Math.LN2;
export function huffman(counts) {
  // counts: Map symbol -> count. Returns Map symbol -> codeword string.
  const nodes = [...counts].map(([s, c]) => ({ w: c, s }));
  if (nodes.length === 1) return new Map([[nodes[0].s, "0"]]);
  let id = 0; nodes.forEach(n => n.id = id++);
  const pq = nodes.slice();
  while (pq.length > 1) {
    pq.sort((a, b) => a.w - b.w || a.id - b.id);
    const a = pq.shift(), b = pq.shift();
    pq.push({ w: a.w + b.w, l: a, r: b, id: id++ });
  }
  const code = new Map();
  (function walk(n, pre) { if (n.s !== undefined) { code.set(n.s, pre); return; } walk(n.l, pre + "0"); walk(n.r, pre + "1"); })(pq[0], "");
  return code;
}
export function mountHuffman(host) {
  host.innerHTML = `
  <div class="hf-wrap">
    <textarea class="hf-in" rows="3">she sells sea shells by the sea shore</textarea>
    <div class="hf-stats"></div>
    <div class="hf-table"></div>
    <div class="hf-bits"></div>
  </div>`;
  const inp = host.querySelector(".hf-in"), stats = host.querySelector(".hf-stats");
  const table = host.querySelector(".hf-table"), bitsEl = host.querySelector(".hf-bits");
  const show = (ch) => ch === " " ? "␣" : ch === "\n" ? "↵" : ch;
  function render() {
    const text = inp.value || " ";
    const counts = new Map(); for (const ch of text) counts.set(ch, (counts.get(ch) || 0) + 1);
    const n = text.length, code = huffman(counts);
    const rows = [...counts].sort((a, b) => b[1] - a[1]);
    let H = 0, L = 0;
    rows.forEach(([s, c]) => { const p = c / n; H -= p * log2(p); L += p * code.get(s).length; });
    const fixed = Math.ceil(log2(Math.max(2, counts.size)));
    stats.innerHTML = `
      <div><b>${n}</b> symbols, <b>${counts.size}</b> distinct</div>
      <div>entropy of the letter frequencies H = <b>${H.toFixed(3)}</b> bits/symbol</div>
      <div>Huffman average length = <b>${L.toFixed(3)}</b> bits/symbol (always H ≤ L &lt; H + 1)</div>
      <div>fixed-length code = ${fixed} bits/symbol; 8-bit ASCII = 8</div>
      <div>message: Huffman <b>${Math.round(L * n)}</b> bits, fixed ${fixed * n}, ASCII ${8 * n}</div>`;
    table.innerHTML = `<table><thead><tr><th>symbol</th><th>count</th><th>p</th><th>−log₂ p</th><th>code</th><th>length</th></tr></thead><tbody>` +
      rows.map(([s, c]) => { const p = c / n, cw = code.get(s);
        return `<tr><td>${show(s)}</td><td>${c}</td><td>${p.toFixed(3)}</td><td>${(-log2(p)).toFixed(2)}</td><td class="hf-code">${cw}</td><td>${cw.length}</td></tr>`; }).join("") +
      `</tbody></table>`;
    const enc = [...text].slice(0, 60).map(ch => `<span title="${show(ch)}">${code.get(ch)}</span>`).join("·");
    bitsEl.innerHTML = `<div class="hf-dim">Encoded (first 60 symbols, · between codewords, which the decoder does not need — no codeword is a prefix of another):</div><div class="hf-code">${enc}</div>`;
  }
  inp.oninput = render; render();
}
