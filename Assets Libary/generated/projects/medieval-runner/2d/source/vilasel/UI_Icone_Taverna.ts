import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Taverna (96 × 96), em 40 × 40: caneca de madeira com aros de latão e espuma.
export default icone(40, c => {
  shadeRect(c, 9, 12, 27, 36, [WOOD[0], WOOD[1], WOOD[2], WOOD[3]], 7);
  for (const x of [13, 18, 23]) for (let y = 13; y <= 35; y++) c.set(x, y, WOOD[1]);
  for (const y of [15, 31]) for (let x = 9; x <= 27; x++) { c.set(x, y, BRASS[3]); c.set(x, y + 1, BRASS[1]); }
  for (let y = 16; y <= 31; y++) for (let x = 28; x <= 34; x++) { const r = Math.hypot(x - 28, y - 23.5); if (r <= 7 && r >= 4) c.set(x, y, WOOD[2]); }
  for (let y = 5; y <= 13; y++) for (let x = 7; x <= 29; x++) {
    const bump = 2 * Math.sin(x * 0.9) + (x > 18 ? 1 : 0);
    if (y >= 9 - bump) c.set(x, y, y < 9 ? PERG[4] : PERG[3]);
  }
  for (let y = 13; y <= 20; y++) c.set(26, y, PERG[3]);
});
