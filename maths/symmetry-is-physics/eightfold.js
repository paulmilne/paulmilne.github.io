// The eightfold way: hadrons placed by isospin I3 and hypercharge Y = B + S, the weight diagrams of SU(3).
// Masses in MeV from the Particle Data Group. Click a particle for its quark content.
const SETS = {
  octet: {name: "Baryon octet (spin ½)", parts: [
    ["n", -0.5, 1, "udd", 939.57], ["p", 0.5, 1, "uud", 938.27], ["Σ⁻", -1, 0, "dds", 1197.45], ["Σ⁰", 0.13, 0, "uds", 1192.64], ["Λ", -0.13, 0, "uds", 1115.68],
    ["Σ⁺", 1, 0, "uus", 1189.37], ["Ξ⁻", -0.5, -1, "dss", 1321.71], ["Ξ⁰", 0.5, -1, "uss", 1314.86]]},
  decuplet: {name: "Baryon decuplet (spin 3⁄2)", parts: [
    ["Δ⁻", -1.5, 1, "ddd", 1232], ["Δ⁰", -0.5, 1, "udd", 1232], ["Δ⁺", 0.5, 1, "uud", 1232], ["Δ⁺⁺", 1.5, 1, "uuu", 1232],
    ["Σ*⁻", -1, 0, "dds", 1387.2], ["Σ*⁰", 0, 0, "uds", 1383.7], ["Σ*⁺", 1, 0, "uus", 1382.8],
    ["Ξ*⁻", -0.5, -1, "dss", 1535.0], ["Ξ*⁰", 0.5, -1, "uss", 1531.8], ["Ω⁻", 0, -2, "sss", 1672.45]]},
  mesons: {name: "Pseudoscalar mesons (spin 0)", parts: [
    ["K⁰", -0.5, 1, "d s̄", 497.61], ["K⁺", 0.5, 1, "u s̄", 493.68], ["π⁻", -1, 0, "d ū", 139.57], ["π⁰", 0.13, 0, "(uū − dd̄)/√2", 134.98], ["η", -0.13, 0, "mostly (uū + dd̄ − 2ss̄)/√6", 547.86],
    ["π⁺", 1, 0, "u d̄", 139.57], ["K⁻", -0.5, -1, "s ū", 493.68], ["K̄⁰", 0.5, -1, "s d̄", 497.61]]}
};
export function mount(host, {Plot, htl}) {
  let cur = "decuplet", hide = true, sel = null;
  const root = htl.html`<div class="sp-panel"><div class="sp-btns"></div><div class="sp-grid"><div class="sp-plot"></div><div class="sp-side"></div></div></div>`;
  const btns = root.querySelector(".sp-btns"), P = root.querySelector(".sp-plot"), side = root.querySelector(".sp-side");
  const bs = Object.entries(SETS).map(([k, v]) => { const b = htl.html`<button class="sp-b">${v.name}</button>`; b.onclick = () => { cur = k; sel = null; draw(); }; btns.append(b); return [k, b]; });
  const hb = htl.html`<button class="sp-b sp-hide">Show Ω⁻</button>`; hb.onclick = () => { hide = !hide; sel = hide ? null : "Ω⁻"; draw(); }; btns.append(hb);
  function draw() {
    bs.forEach(([k, b]) => b.classList.toggle("on", k === cur)); hb.style.display = cur === "decuplet" ? "" : "none"; hb.textContent = hide ? "Reveal the Ω⁻ (found 1964)" : "Hide the Ω⁻ (as in 1962)";
    const rows = SETS[cur].parts.map(([n, x, y, q, m]) => ({n, x, y, q, m})), shown = rows.filter(r => !(cur === "decuplet" && hide && r.n === "Ω⁻"));
    const gap = cur === "decuplet" && hide ? [{x: 0, y: -2}] : [];
    const edges = []; const key = r => `${r.x.toFixed(2)},${r.y}`;
    P.innerHTML = "";
    P.append(Plot.plot({width: 360, height: 330, marginLeft: 40, marginBottom: 40, x: {domain: [-2, 2], label: "isospin I₃", ticks: [-1.5, -1, -0.5, 0, 0.5, 1, 1.5]}, y: {domain: [-2.5, 1.6], label: "hypercharge Y", ticks: [-2, -1, 0, 1]},
      marks: [Plot.gridX({strokeOpacity: 0.06}), Plot.gridY({strokeOpacity: 0.1}),
        Plot.dot(gap, {x: "x", y: "y", r: 17, stroke: "#c9a227", strokeWidth: 2, strokeDasharray: "4,3"}), Plot.text(gap, {x: "x", y: "y", text: () => "?", fontSize: 18, fill: "#c9a227", fontWeight: 700}),
        Plot.dot(shown, {x: "x", y: "y", r: 17, fill: d => d.n === sel ? "#e9c46a" : (d.n === "Ω⁻" ? "#e76f51" : "#2a9d8f"), fillOpacity: 0.85}),
        Plot.text(shown, {x: "x", y: "y", text: "n", fill: "white", fontSize: 12, fontWeight: 600})]}));
    const groups = P.querySelectorAll('g[aria-label="dot"]'), circles = groups[groups.length - 1].querySelectorAll("circle");
    circles.forEach((ci, i) => { ci.style.cursor = "pointer"; ci.addEventListener("click", () => { sel = shown[i].n; draw(); }); });
    P.querySelectorAll('g[aria-label="text"] text').forEach(t => t.style.pointerEvents = "none");
    const info = sel ? rows.find(r => r.n === sel) : null;
    let extra = "";
    if (cur === "decuplet") {
      const avg = (names) => { const v = rows.filter(r => names.includes(r.n)).map(r => r.m); return v.reduce((a, b) => a + b, 0) / v.length; };
      const d = avg(["Δ⁻", "Δ⁰", "Δ⁺", "Δ⁺⁺"]), sg = avg(["Σ*⁻", "Σ*⁰", "Σ*⁺"]), xi = avg(["Ξ*⁻", "Ξ*⁰"]), step = ((sg - d) + (xi - sg)) / 2;
      extra = `<p>Each row down adds one strange quark and about the same mass: Δ → Σ* is ${(sg - d).toFixed(0)} MeV, Σ* → Ξ* is ${(xi - sg).toFixed(0)} MeV. Equal spacing predicts the missing corner at about <b>${(xi + step).toFixed(0)} MeV</b>, with strangeness −3 and charge −1.${hide ? "" : ` The Ω⁻ was found at Brookhaven in 1964 at <b>1,672 MeV</b>.`}</p>`;
    }
    if (cur === "octet") extra = `<p>The Gell-Mann–Okubo formula links the four masses: (N + Ξ)/2 = 1,128.6 MeV against (3Λ + Σ)/4 = 1,135.0 MeV, within 0.6%.</p>`;
    if (cur === "mesons") extra = `<p>The pattern is the same octet as the baryons', made of a quark and an antiquark. Flavour SU(3) is only approximate: the strange quark is heavier, which is why the kaons and η weigh more than the pions.</p>`;
    side.innerHTML = "";
    side.append(htl.html`<div>${info ? htl.html`<p class="sp-big">${info.n}</p><p>Quarks: <b>${info.q}</b><br>Mass: <b>${info.m.toLocaleString("en-GB")} MeV</b><br>I₃ = ${info.n === "Σ⁰" || info.n === "Λ" || info.n === "π⁰" || info.n === "η" ? 0 : info.x}, Y = ${info.y}</p>` : htl.html`<p class="sp-note">Click a particle.</p>`}</div>`);
    const d2 = document.createElement("div"); d2.innerHTML = extra; side.append(d2);
  }
  host.append(root); draw();
}
