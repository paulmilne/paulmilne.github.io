// Kittiwake 14 speed polar from the velocity prediction program (see the post), with two comparison boats.
// Data: polar3.json, written by src/sailing/kittiwake/fig_part3.py from the output of kw_vpp.py.

const COL = { "Kittiwake 14": "#b03a2e", "Wayfarer": "#7a7a7a", "Drascombe Longboat": "#1f5fa8" };

export async function mount(host) {
  const D = await (await fetch(new URL("polar3.json", import.meta.url))).json();
  const K = Object.fromEntries(D.keys.map((k, i) => [k, i]));
  const NS = "http://www.w3.org/2000/svg";
  const st = { tws: 12, twa: 45, show: { "Wayfarer": false, "Drascombe Longboat": true } };
  host.innerHTML = "";
  const wrap = document.createElement("div"); wrap.style.cssText = "font-size:.9rem;"; host.appendChild(wrap);

  const top = document.createElement("div");
  top.style.cssText = "display:flex;gap:.6rem 1.2rem;flex-wrap:wrap;align-items:center;margin:.2rem 0 .5rem;";
  wrap.appendChild(top);
  const lab = document.createElement("label"); lab.style.cssText = "display:flex;flex-direction:column;font-size:.82rem;min-width:240px;flex:1;";
  const labT = document.createElement("span"); const rng = document.createElement("input");
  Object.assign(rng, { type: "range", min: 0, max: D.tws.length - 1, step: 1, value: D.tws.indexOf(st.tws) });
  rng.oninput = () => { st.tws = D.tws[+rng.value]; draw(); };
  lab.append(labT, rng); top.appendChild(lab);
  const chips = document.createElement("div"); chips.style.cssText = "display:flex;gap:.35rem;flex-wrap:wrap;align-items:center;font-size:.82rem;";
  chips.append("Compare with:");
  const cbtn = {};
  for (const n of ["Wayfarer", "Drascombe Longboat"]) {
    const b = document.createElement("button"); b.type = "button"; b.textContent = n;
    b.onclick = () => { st.show[n] = !st.show[n]; draw(); }; chips.appendChild(b); cbtn[n] = b;
  }
  top.appendChild(chips);

  const grid = document.createElement("div");
  grid.style.cssText = "display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:.7rem;align-items:start;";
  wrap.appendChild(grid);
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "-40 -330 380 660"); svg.style.cssText = "width:100%;max-width:420px;display:block;margin:0 auto;touch-action:none;cursor:crosshair;";
  grid.appendChild(svg);
  const side = document.createElement("div"); grid.appendChild(side);
  const note = document.createElement("div"); note.style.cssText = "font-size:.8rem;opacity:.72;margin-top:.35rem;";
  note.textContent = "Tap or drag on the polar to pick a course. Distance from the centre is boat speed in knots; the wind blows from the top. Model output, not measurements: see the method in the text.";
  wrap.appendChild(note);

  const R = 300, VMAX = 7;
  const xy = (twa, v) => { const a = twa * Math.PI / 180, r = v / VMAX * R; return [r * Math.sin(a), -r * Math.cos(a)]; };
  const el = (tag, attrs, parent = svg) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };
  const txt = (x, y, s, attrs = {}) => { const t = el("text", { x, y, "font-size": 13, fill: "currentColor", "font-family": "inherit", ...attrs }); t.textContent = s; return t; };
  const rows = (n) => D.polar[n][String(st.tws)];

  function pick(ev) {
    const pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
    const p = pt.matrixTransform(svg.getScreenCTM().inverse());
    let a = Math.atan2(Math.max(p.x, 0.001), -p.y) * 180 / Math.PI;
    a = Math.max(30, Math.min(180, Math.round(a / 5) * 5)); st.twa = a; draw();
  }
  let down = false;
  svg.addEventListener("pointerdown", (e) => { down = true; try { svg.setPointerCapture(e.pointerId); } catch (_) {} pick(e); });
  svg.addEventListener("pointermove", (e) => { if (down) pick(e); });
  svg.addEventListener("pointerup", () => (down = false));

  function draw() {
    svg.innerHTML = "";
    for (let v = 1; v <= VMAX; v++) {
      el("path", { d: `M0,${-v / VMAX * R} A${v / VMAX * R},${v / VMAX * R} 0 0 1 0,${v / VMAX * R}`, fill: "none", stroke: "rgba(128,128,128,.25)" });
      txt(-6, -v / VMAX * R + 4, `${v}`, { "text-anchor": "end", "font-size": 11, opacity: .6 });
    }
    for (let a = 0; a <= 180; a += 30) { const [x, y] = xy(a, VMAX); el("line", { x1: 0, y1: 0, x2: x, y2: y, stroke: "rgba(128,128,128,.2)" }); const [tx, ty] = xy(a, VMAX + 0.45); txt(tx, ty + 4, `${a}°`, { "text-anchor": "middle", "font-size": 11, opacity: .6 }); }
    const hs = D.boats["Kittiwake 14"].hull_speed_kn;
    el("path", { d: `M0,${-hs / VMAX * R} A${hs / VMAX * R},${hs / VMAX * R} 0 0 1 0,${hs / VMAX * R}`, fill: "none", stroke: "#b03a2e", "stroke-dasharray": "5 5", opacity: .55 });
    { const [x, y] = xy(150, hs); txt(x + 6, y + 14, `hull speed ${hs.toFixed(1)} kn`, { fill: "#b03a2e", "font-size": 11 }); }
    txt(14, -312, "↓ wind", { "font-size": 13, opacity: .7 });

    for (const n of ["Drascombe Longboat", "Wayfarer", "Kittiwake 14"]) {
      if (n !== "Kittiwake 14" && !st.show[n]) continue;
      const pts = rows(n).filter((r) => r[K.v] > 0).map((r) => xy(r[K.twa], r[K.v]));
      el("path", { d: "M0,0 L" + pts.map((p) => p.map((c) => c.toFixed(1)).join(",")).join(" L"), fill: "none", stroke: COL[n], "stroke-width": n === "Kittiwake 14" ? 3 : 2, "stroke-linejoin": "round", opacity: n === "Kittiwake 14" ? 1 : .8 });
    }
    // best VMG angles for the Kittiwake
    const kr = rows("Kittiwake 14");
    const up = kr.reduce((b, r) => (r[K.v] * Math.cos(r[K.twa] * Math.PI / 180) > b[K.v] * Math.cos(b[K.twa] * Math.PI / 180) ? r : b));
    const dn = kr.reduce((b, r) => (-r[K.v] * Math.cos(r[K.twa] * Math.PI / 180) > -b[K.v] * Math.cos(b[K.twa] * Math.PI / 180) ? r : b));
    for (const [r, lab] of [[up, "best upwind"], [dn, "best downwind"]]) {
      const [x, y] = xy(r[K.twa], r[K.v]); el("circle", { cx: x, cy: y, r: 6, fill: "#fff", stroke: "#b03a2e", "stroke-width": 2.5 });
      txt(x + 9, y + (lab === "best upwind" ? -6 : 16), lab, { fill: "#b03a2e", "font-size": 12, "font-weight": 600 });
    }
    const sel = kr.find((r) => r[K.twa] === st.twa) || kr[0];
    { const [x, y] = xy(st.twa, VMAX); el("line", { x1: 0, y1: 0, x2: x, y2: y, stroke: "currentColor", opacity: .35, "stroke-width": 1.5 });
      const [px, py] = xy(sel[K.twa], sel[K.v]); el("circle", { cx: px, cy: py, r: 7, fill: "#b03a2e" }); }

    // controls
    labT.innerHTML = `True wind speed: <b>${st.tws} knots</b>`;
    for (const n in cbtn) { const on = st.show[n]; cbtn[n].style.cssText = `font:inherit;font-size:.82rem;padding:.2rem .65rem;border-radius:999px;cursor:pointer;border:1px solid ${on ? COL[n] : "var(--bs-border-color,#ccc)"};background:${on ? "rgba(0,0,0,.04)" : "var(--bs-body-bg,#fff)"};color:${on ? COL[n] : "inherit"};font-weight:${on ? 600 : 400};`; }

    // read-outs for the selected course
    const v = sel[K.v], wave = sel[K.rr], fric = sel[K.rv] + sel[K.rapp], ind = sel[K.ri], tot = wave + fric + ind;
    const rh = Math.max(sel[K.rm_hull], 0), rc = Math.max(sel[K.rm_crew], 0), rt = rh + rc;
    const vmgUp = up[K.v] * Math.cos(up[K.twa] * Math.PI / 180), vmgDn = -dn[K.v] * Math.cos(dn[K.twa] * Math.PI / 180);
    const bar = (parts) => `<div style="display:flex;height:14px;border-radius:4px;overflow:hidden;margin:.2rem 0 .15rem;background:rgba(128,128,128,.15)">${parts.map(([w, c]) => `<div style="width:${(100 * w).toFixed(1)}%;background:${c}"></div>`).join("")}</div>`;
    const cell = (k, val, sub) => `<div><div style="font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;opacity:.65">${k}</div><div style="font-size:1.08rem;font-weight:600">${val}</div><div style="font-size:.78rem;opacity:.7">${sub}</div></div>`;
    const trim = sel[K.reef] < 0.995 ? `reefed to ${(100 * sel[K.reef] ** 2).toFixed(0)}% of the sail area` : sel[K.flat] < 0.9 ? "sails flattened to cut heel" : "full sail";
    const others = ["Wayfarer", "Drascombe Longboat"].filter((n) => st.show[n]).map((n) => {
      const r = rows(n).find((q) => q[K.twa] === st.twa); return r ? `<span style="color:${COL[n]}">${n}: ${r[K.v].toFixed(2)} kn</span>` : "";
    }).join(" · ");
    side.innerHTML = `
      <div style="font-weight:600;margin:.1rem 0 .4rem">Kittiwake 14 at ${st.twa}° to the true wind, ${st.tws} knots</div>
      <div style="display:grid;grid-template-columns:repeat(2,minmax(120px,1fr));gap:.45rem .9rem;font-variant-numeric:tabular-nums">
        ${cell("Boat speed", `${v.toFixed(2)} kn`, `${(100 * v / hs).toFixed(0)}% of hull speed (Froude ${sel[K.fn].toFixed(2)})`)}
        ${cell("Heel / leeway", `${sel[K.heel].toFixed(0)}° / ${sel[K.leeway].toFixed(1)}°`, trim)}
        ${cell("Best upwind", `${up[K.twa]}°`, `VMG ${vmgUp.toFixed(2)} kn`)}
        ${cell("Best downwind", `${dn[K.twa]}°`, `VMG ${vmgDn.toFixed(2)} kn`)}
      </div>
      <div style="margin-top:.6rem;font-size:.82rem"><b>Resistance ${tot.toFixed(0)} N</b>
        ${bar([[wave / tot, "#b03a2e"], [fric / tot, "#c9a227"], [ind / tot, "#7b4fa8"]])}
        <span style="color:#b03a2e">waves ${wave.toFixed(0)}</span> · <span style="color:#a7861b">friction ${fric.toFixed(0)}</span> · <span style="color:#7b4fa8">induced (leeway) ${ind.toFixed(0)}</span></div>
      <div style="margin-top:.5rem;font-size:.82rem"><b>Righting moment ${rt.toFixed(0)} N·m</b>
        ${rt > 0 ? bar([[rh / rt, "#1f5fa8"], [rc / rt, "#2a9d6f"]]) : bar([])}
        <span style="color:#1f5fa8">hull shape and weight ${rh.toFixed(0)}</span> · <span style="color:#2a9d6f">crew sitting out ${rc.toFixed(0)}</span></div>
      ${others ? `<div style="margin-top:.5rem;font-size:.82rem">${others}</div>` : ""}`;
  }
  draw();
}
