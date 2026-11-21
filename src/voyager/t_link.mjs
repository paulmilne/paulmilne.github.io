import { budget } from "../../space/voyager-4-communications/linkbudget.js";
const base = { Pt: 18, Dsc: 3.66, effS: 0.63, band: "X", loss: 3, margin: 3 };
for (const [n, au, g, T, c] of [["Jupiter", 4.53, "64 m (1980s)", 25, "Golay + convolutional (Jupiter, Saturn)"], ["Saturn", 10.39, "64 m (1980s)", 25, "Golay + convolutional (Jupiter, Saturn)"], ["Uranus", 19.82, "64 m (1980s)", 25, "Reed–Solomon + convolutional (Uranus on)"], ["Neptune", 29.58, "70 m + two 34 m + VLA", 22, "Reed–Solomon + convolutional (Uranus on)"], ["now", 173.1, "70 m", 22, "Reed–Solomon + convolutional (Uranus on)"]]) {
  const b = budget({ ...base, au, ground: g, T, code: c }); console.log(n, b.Gt.toFixed(1), b.Gr.toFixed(1), b.Pr.toFixed(1), Math.round(b.rate), (b.owlt / 3600).toFixed(2)); }
