(async () => { const c = await p.$('canvas'); const bb = await c.boundingBox(); const X = (y) => bb.x + 44 + (bb.width - 58) * (y - 1980) / 44;
 await p.mouse.move(X(2008), bb.y + 150); await p.mouse.down(); for (let y = 2008; y <= 2024.4; y += 0.5) await p.mouse.move(X(y), bb.y + 150 - (y - 2008) * 4); await p.mouse.up();
 await p.click('.dw-go'); await p.waitForTimeout(1300); })()
