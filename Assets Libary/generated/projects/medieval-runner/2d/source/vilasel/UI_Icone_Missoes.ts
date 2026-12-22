import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Missões (72 × 72), em 30 × 30: pergaminho aberto com linhas e lacre.
export default icone(30, c => {
  shadeRect(c, 7, 5, 22, 25, [PERG[1], PERG[2], PERG[3]], 13);
  for (const y0 of [3, 24]) for (let y = y0; y < y0 + 3; y++) for (let x = 5; x <= 24; x++) c.set(x, y, y === y0 + 1 ? PERG[3] : PERG[1]);
  for (const y of [9, 12, 15, 18]) for (let x = 10; x <= (y === 18 ? 15 : 19); x++) if (x % 3 !== 0) c.set(x, y, WOOD[1]);
  for (let y = 19; y <= 23; y++) for (let x = 16; x <= 20; x++) if (Math.hypot(x - 18, y - 21) <= 2.3) c.set(x, y, RUST[2]);
  c.set(17, 20, RUST[3]);
});
