// Fair division of a Yule log. Three elves value different parts of the log (chocolate, cream, berries).
// Each person has a row showing how much they like each part of the log; the area under their curve is value,
// so the shaded areas between the cuts are what each piece is worth to that person, printed as percentages.
// "I cut, Holly chooses": drag the knife, Holly takes the piece she values more. "Moving knife": a knife sweeps along
// the log and each elf shouts stop when the piece behind it is worth a third to them (Dubins–Spanier).
import { C, el, shell, stage, bar, button, choice, loop, out, hint } from "../toylib.js";
const EL = [{ n: "Holly", c: "#e0525a", like: "chocolate", f: (x) => 0.4 + 2.2 * Math.exp(-(((x - 0.15) / 0.12) ** 2)) },
  { n: "Ivy", c: "#2fb37e", like: "cream", f: (x) => 0.3 + 2.0 * Math.exp(-(((x - 0.55) / 0.16) ** 2)) },
  { n: "Jack", c: "#5b9bf0", like: "berries", f: (x) => 0.5 + 1.8 * Math.exp(-(((x - 0.9) / 0.1) ** 2)) },
  { n: "You", c: "#e8ecf5", like: "everything equally", f: () => 1 }];
const YOU = 3, M = 600;
const Z = [], cum = EL.map((e) => { const a = [0]; for (let i = 0; i < M; i++) a.push(a[i] + e.f((i + 0.5) / M) / M); Z.push(a[M]); return a.map((v) => v / a[M]); });
// every curve is scaled so the whole log is worth 100% to everyone: equal areas, drawn on one common scale
const dens = (p, x) => EL[p].f(x) / Z[p];
let DMAX = 0; for (let p = 0; p < EL.length; p++) for (let i = 0; i <= 200; i++) DMAX = Math.max(DMAX, dens(p, i / 200));
const val = (p, a, b) => cum[p][Math.round(b * M)] - cum[p][Math.round(a * M)];
const pct = (v) => (100 * v).toFixed(0) + "%";

export function mount(host) {
  let ready = false;
  const w = shell(host), st = stage(w, 0.72, () => ready && draw()), b = bar(w), o = out(w);
  const hn = hint(w, "");
  let mode = "two", cut = 0.5, chosen = true, knife = 0, running = false, done = [], pause = 0;
  choice(b, [["two", "I cut, Holly chooses"], ["three", "Moving knife, three elves"]], "two", (v) => { mode = v; reset(); });
  const go = button(b, "Start the knife", () => { if (mode === "three") { reset(); running = true; } }, "go");
  function reset() {
    knife = 0; running = false; done = []; pause = 0; chosen = true; go.style.display = mode === "three" ? "" : "none";
    hn.textContent = mode === "two"
      ? "Drag the knife along the log and let go. Holly takes whichever piece is worth more to her; you get the other. Each row shows what the pieces are worth to that person: the shaded area under their curve."
      : "Press the button. The knife sweeps from the left; watch each elf's row count up the piece behind the knife, and the first to reach 33% shouts stop and takes it.";
    draw();
  }
  const L = () => 70, R = () => st.W - 24, X = (x) => L() + (R() - L()) * x;

  // pieces as [a, b, owner or null]
  function pieces() {
    if (mode === "two") {
      if (!chosen) return [[0, cut, null], [cut, 1, null]];
      const hollyLeft = val(0, 0, cut) >= 0.5; return [[0, cut, hollyLeft ? 0 : YOU], [cut, 1, hollyLeft ? YOU : 0]];
    }
    const ps = done.slice(), start = done.length ? done[done.length - 1][1] : 0;
    if (done.length < 3) { if (knife > start) ps.push([start, knife, "live"]); ps.push([Math.max(start, knife), 1, "rest"]); }
    return ps;
  }
  function drawLog(c, y0, lh, ps) {
    // the log, drawn piece by piece with a small gap at each cut
    ps.forEach(([a, bq, who], k) => {
      const gapL = a > 0 ? 3 : 0, gapR = bq < 1 ? 3 : 0, xa = X(a) + gapL, xb = X(bq) - gapR;
      c.save(); c.beginPath(); c.rect(xa, y0, Math.max(0, xb - xa), lh); c.clip();
      for (let i = 0; i < 300; i++) { const x = i / 300, choc = Math.exp(-(((x - 0.15) / 0.16) ** 2)), cream = Math.exp(-(((x - 0.55) / 0.18) ** 2)), ber = Math.exp(-(((x - 0.9) / 0.12) ** 2));
        const r = 92 + 140 * cream + 60 * ber, g = 58 + 150 * cream - 10 * ber, bb = 32 + 120 * cream + 40 * ber;
        c.fillStyle = `rgb(${Math.min(255, r)},${Math.min(255, g)},${Math.min(255, bb)})`; c.fillRect(X(x), y0, (R() - L()) / 300 + 1, lh); }
      for (let q = 0; q < 9; q++) { const x = 0.82 + 0.16 * ((q * 0.37) % 1), y = y0 + 8 + ((q * 23) % (lh - 16)); c.fillStyle = "#b3122e"; c.beginPath(); c.arc(X(x), y, 4, 0, 7); c.fill(); }
      for (let q = 0; q < 7; q++) { c.strokeStyle = "rgba(60,30,10,0.5)"; c.lineWidth = 1; c.beginPath(); c.moveTo(X(0.02 + 0.04 * q), y0 + 4); c.lineTo(X(0.02 + 0.04 * q + 0.02), y0 + lh - 4); c.stroke(); }
      if (who === "rest") { c.fillStyle = "rgba(10,20,40,0.45)"; c.fillRect(xa, y0, xb - xa, lh); }
      c.restore();
      if (typeof who === "number") { // name tag on the piece
        const t = who === YOU ? "Yours" : EL[who].n + "'s", cx = (xa + xb) / 2; c.font = "600 13px system-ui,sans-serif"; const tw = c.measureText(t).width + 14;
        c.fillStyle = "rgba(10,20,40,0.82)"; c.beginPath(); c.roundRect ? c.roundRect(cx - tw / 2, y0 + lh / 2 - 11, tw, 22, 11) : c.rect(cx - tw / 2, y0 + lh / 2 - 11, tw, 22); c.fill();
        c.fillStyle = EL[who].c; c.textAlign = "center"; c.fillText(t, cx, y0 + lh / 2 + 5); c.textAlign = "left";
      }
    });
  }
  function drawRow(c, p, y, h, ps) {
    const e = EL[p], base = y + h - 4, top = y + 18, sc = (base - top) / DMAX;
    c.fillStyle = e.c; c.font = "600 12px system-ui,sans-serif"; c.fillText(e.n, 8, y + h / 2 - 2);
    c.font = "11px system-ui,sans-serif"; c.globalAlpha = 0.75; c.fillText("likes " + e.like, X(0), y + 12); c.globalAlpha = 1;
    // own piece and envy, once everything is shared out
    const finished = mode === "two" ? chosen : done.length === 3;
    const mine = ps.find((s) => s[2] === p), myVal = mine ? val(p, mine[0], mine[1]) : 0;
    ps.forEach(([a, bq, who]) => {
      if (bq - a < 1e-6) return;
      const owned = typeof who === "number", col = owned ? EL[who].c : who === "live" ? "#ffcf5a" : "#8a97ad";
      c.beginPath(); c.moveTo(X(a), base);
      for (let i = 0; i <= 80; i++) { const x = a + (bq - a) * i / 80; c.lineTo(X(x), base - dens(p, x) * sc); }
      c.lineTo(X(bq), base); c.closePath();
      c.fillStyle = col; c.globalAlpha = who === "rest" ? 0.12 : 0.42; c.fill(); c.globalAlpha = 1;
      if (finished && who === p) { c.strokeStyle = "#ffffff"; c.lineWidth = 2; c.stroke(); }
      const v = val(p, a, bq), wpx = X(bq) - X(a);
      if (who !== "rest" && wpx > 34) {
        const envy = finished && owned && who !== p && v > myVal + 1e-9 && mine;
        c.font = "700 13px system-ui,sans-serif"; c.textAlign = "center";
        const ty = base - 8, cx = (X(a) + X(bq)) / 2;
        c.fillStyle = "rgba(10,20,40,0.7)"; const t = pct(v) + (envy ? " · envy!" : ""), tw = c.measureText(t).width + 10; c.fillRect(cx - tw / 2, ty - 13, tw, 18);
        c.fillStyle = envy ? "#ffcf5a" : who === "live" ? "#ffcf5a" : "#f4f8ff"; c.fillText(t, cx, ty); c.textAlign = "left";
      }
    });
    c.strokeStyle = e.c; c.lineWidth = 2; c.beginPath();
    for (let i = 0; i <= 200; i++) { const x = i / 200, yy = base - dens(p, x) * sc; i ? c.lineTo(X(x), yy) : c.moveTo(X(x), yy); } c.stroke();
    c.strokeStyle = "rgba(200,210,230,0.25)"; c.lineWidth = 1; c.beginPath(); c.moveTo(X(0), base + 0.5); c.lineTo(X(1), base + 0.5); c.stroke();
  }
  function draw() {
    const c = st.ctx, W = st.W, H = st.H; c.fillStyle = C.night; c.fillRect(0, 0, W, H);
    const ps = pieces(), y0 = 30, lh = 56;
    drawLog(c, y0, lh, ps);
    // knife
    const kx = mode === "two" ? cut : knife;
    if (mode === "two" || (done.length < 3 && (running || knife > 0))) {
      c.strokeStyle = "#f4f8ff"; c.lineWidth = 3; c.beginPath(); c.moveTo(X(kx), y0 - 14); c.lineTo(X(kx), H - 6); c.stroke();
      c.fillStyle = "#c9d3e6"; c.beginPath(); c.moveTo(X(kx) - 6, y0 - 26); c.lineTo(X(kx) + 6, y0 - 26); c.lineTo(X(kx) + 2, y0 - 14); c.lineTo(X(kx) - 2, y0 - 14); c.fill();
    }
    const rows = mode === "two" ? [YOU, 0] : [0, 1, 2], top = y0 + lh + 14, rh = (H - top - 4) / rows.length;
    rows.forEach((p, k) => drawRow(c, p, top + k * rh, rh - 6, ps));
    st.hud.textContent = "";
    if (mode === "two") {
      const vl = val(0, 0, cut), hollyLeft = vl >= 0.5, mine = hollyLeft ? 1 - cut : cut, hers = Math.max(vl, 1 - vl);
      o.innerHTML = !chosen ? `Holly values the pieces at ${pct(vl)} and ${pct(1 - vl)}. Let go to cut.` :
        `Holly takes the ${hollyLeft ? "left" : "right"} piece, worth <b>${pct(hers)}</b> to her. You get <b>${pct(mine)}</b> by your measure. ` +
        (Math.abs(cut - 0.5) < 0.01 ? "Cutting exactly in half guarantees you 50%, whatever she picks." : mine < 0.5 ? "You got less than half: a cut at your own halfway point would have guaranteed 50%." : "You got more than half because her tastes differ from yours: she happily gives up the part you value more than she does.");
    } else if (done.length === 3) {
      const envy = done.some(([a, bq, p]) => done.some(([a2, b2, q]) => q !== p && val(p, a2, b2) > val(p, a, bq) + 1e-9));
      o.innerHTML = `Everyone got at least a third by their own measure: ${done.map(([a, bq, p]) => `<b style="color:${EL[p].c}">${EL[p].n}</b> ${pct(val(p, a, bq))}`).join(", ")}. ` +
        (envy ? "<b>But someone envies another elf's piece</b> (marked in their row): proportional is not the same as envy-free." : "Nobody envies anybody this time.");
    } else if (running) {
      const start = done.length ? done[done.length - 1][1] : 0, left = [0, 1, 2].filter((p) => !done.some((d) => d[2] === p));
      o.innerHTML = "The piece behind the knife is worth " + left.map((p) => `<b style="color:${EL[p].c}">${pct(val(p, start, knife))}</b> to ${EL[p].n}`).join(", ") + ". The first to reach 33% shouts stop.";
    } else o.innerHTML = "";
  }
  let drag = false;
  const setCut = (e) => { cut = Math.max(0.02, Math.min(0.98, (st.pos(e)[0] - L()) / (R() - L()))); };
  st.cv.addEventListener("pointerdown", (e) => { if (mode !== "two") return; drag = true; chosen = false; st.cv.setPointerCapture(e.pointerId); setCut(e); draw(); });
  st.cv.addEventListener("pointermove", (e) => { if (drag) { setCut(e); draw(); } });
  st.cv.addEventListener("pointerup", () => { if (drag) { drag = false; chosen = true; draw(); } });
  ready = true; reset();
  loop(st.box, (dt) => {
    if (!running) return;
    if (pause > 0) { pause -= dt; return; }
    const start = done.length ? done[done.length - 1][1] : 0, left = [0, 1, 2].filter((p) => !done.some((d) => d[2] === p));
    if (left.length === 1) { done.push([start, 1, left[0]]); running = false; knife = 1; draw(); return; }
    knife = Math.min(1, Math.max(knife, start) + dt * 0.08);
    const shout = left.filter((p) => val(p, start, knife) >= 1 / 3);
    if (shout.length) { done.push([start, knife, shout[0]]); pause = 1.2; }
    draw();
  });
}
