// Hides a door's post until its day (UK time); ?preview on the URL opens every door.
import { DAYS, BONUS, isOpen } from "./days.js";
export function lock(day) {
  if (isOpen(day)) return;
  const main = document.querySelector("main") || document.body;
  [...main.children].forEach((c) => { if (!c.matches("header, #title-block-header")) c.style.display = "none"; });
  const box = document.createElement("div");
  box.style.cssText = "margin:3rem auto;max-width:520px;text-align:center;padding:2rem;border-radius:14px;background:#0b1d3a;color:#eef4ff;font:16px system-ui,sans-serif";
  const t = (day === BONUS[0] ? BONUS : DAYS[day - 1])[2], open = new Date(Date.UTC(2026, 11, day)), tick = () => { const s = Math.max(0, (open - new Date()) / 1000), d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60);
    box.querySelector(".cd").textContent = `${d} days, ${h} hours and ${m} minutes to go`; if (s <= 0) location.reload(); };
  box.innerHTML = `<div style="font-size:54px">❄</div><h2 style="color:#fff;margin:.4rem 0">Door ${day} is still closed</h2><p>"${t}" opens on ${day} December.</p><p class="cd" style="color:#9fc3ff"></p><p><a href="../index.html" style="color:#ffd27a">Back to the calendar</a></p>`;
  main.prepend(box); tick(); setInterval(tick, 30000);
}
