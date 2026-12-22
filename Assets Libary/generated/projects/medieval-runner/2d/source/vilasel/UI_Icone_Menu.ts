import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Menu (40 × 40), em 18 × 18: pergaminho enrolado de pé.
export default icone(18, c => {
  shadeRect(c, 5, 3, 13, 15, [PERG[1], PERG[2], PERG[3]], 15);
  for (const y0 of [1, 14]) for (let y = y0; y < y0 + 3; y++) for (let x = 3; x <= 15; x++) c.set(x, y, y === y0 + 1 ? PERG[3] : PERG[1]);
  for (const y of [6, 8, 10]) for (let x = 7; x <= 11; x++) c.set(x, y, WOOD[1]);
});
