// Who gets the gains? Apply a change in US stock prices, house prices and private-business values to the asset
// holdings of each wealth group in the Federal Reserve's Distributional Financial Accounts, and see how the resulting
// change in net worth is split, in total and per household. DC pensions are assumed to be 60% invested in equities;
// DB pension entitlements are treated as fixed promises. Holdings are in millions of dollars.
import { GAINS } from "./gains_data.js";
export function split(stock, house, biz) {
  const out = {}; let tot = 0;
  for (const [g, h] of Object.entries(GAINS.hold)) {
    const d = h["Corporate equities and mutual fund shares"] * stock + h["DC pension entitlements"] * 0.6 * stock + h["Real estate"] * house + h["Unincorporated businesses"] * biz;
    out[g] = { total: d, perHousehold: d * 1e6 / (GAINS.pop_share[g] * GAINS.households_m * 1e6), base: h["Net worth"] }; tot += d;
  }
  for (const g in out) out[g].share = tot ? out[g].total / tot : 0;
  return { groups: out, total: tot };
}
const COLS = { "top 0.1%": "#b03a2e", "next 0.9%": "#d9622b", "next 9%": "#c9a227", "50th–90th": "#1f5fa8", "bottom 50%": "#2a9d6f" };
export function mountGains(host) {
  host.innerHTML = "";
  const el = (t, cls, h) => { const e = document.createElement(t); if (cls) e.className = cls; if (h != null) e.innerHTML = h; return e; };
  const wrap = el("div", "gn-wrap"), ctl = el("div", "gn-ctl"), out = el("div", "gn-out"); wrap.append(ctl, out); host.append(wrap);
  const mk = (min, max, step, val) => { const l = el("label", "gn-lab"), s = el("span"), i = el("input"); i.type = "range"; Object.assign(i, { min, max, step, value: val }); l.append(s, i); ctl.append(l); return [i, s]; };
  const [ss, ls] = mk(-40, 60, 1, 20), [hs, lh] = mk(-30, 40, 1, 0), [bs, lb] = mk(-30, 40, 1, 0);
  const fmt = (x) => { const a = Math.abs(x), s = x < 0 ? "−" : ""; return a >= 1e6 ? `${s}$${(a / 1e6).toFixed(1)} trillion` : `${s}$${(a / 1e3).toFixed(0)} billion`; };
  const fmtH = (x) => { const a = Math.abs(x), s = x < 0 ? "−$" : "$"; return a >= 1e6 ? `${s}${(a / 1e6).toFixed(2)}m` : `${s}${Math.round(a).toLocaleString()}`; };
  function draw() {
    const s = +ss.value / 100, h = +hs.value / 100, b = +bs.value / 100;
    ls.textContent = `Stock prices: ${ss.value > 0 ? "+" : ""}${ss.value}%`; lh.textContent = `House prices: ${hs.value > 0 ? "+" : ""}${hs.value}%`; lb.textContent = `Private-business values: ${bs.value > 0 ? "+" : ""}${bs.value}%`;
    const r = split(s, h, b);
    const bar = Object.entries(r.groups).map(([g, v]) => `<div class="gn-seg" style="width:${Math.max(0, 100 * v.share)}%;background:${COLS[g]}" title="${g}"></div>`).join("");
    const rows = Object.entries(r.groups).map(([g, v]) => `<tr><td><span style="color:${COLS[g]}">■</span> ${g}</td><td>${(100 * GAINS.pop_share[g]).toFixed(1)}%</td><td>${(100 * v.share).toFixed(1)}%</td><td>${fmtH(v.perHousehold)}</td><td>${(100 * v.total / v.base).toFixed(1)}%</td></tr>`).join("");
    out.innerHTML = `<div class="gn-bar">${bar}</div><p>Total change in US household net worth: <b>${fmt(r.total)}</b>.</p>` +
      `<table><tr><th>group</th><th>of households</th><th>share of the change</th><th>per household</th><th>change in the group's net worth</th></tr>${rows}</table>` +
      `<p class="gn-note">Holdings as of ${GAINS.date}. A rise in house prices is the one change that reaches the middle; a rise in stock prices mostly reaches the top 10%. Shares of a fall are computed the same way.</p>`;
  }
  [ss, hs, bs].forEach((i) => (i.oninput = draw)); draw();
}
