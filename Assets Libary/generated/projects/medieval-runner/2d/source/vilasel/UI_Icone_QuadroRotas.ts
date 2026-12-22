import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Quadro de rotas (96 × 96), em 40 × 40: mapa meio enrolado com trilha e marcador.
export default icone(40, c => {
  shadeRect(c, 6, 14, 33, 33, [PERG[1], PERG[2], PERG[3]], 9);
  for (const x0 of [3, 32]) for (let y = 12; y <= 35; y++) for (let x = x0; x < x0 + 5; x++) c.set(x, y, x === x0 + 1 ? PERG[3] : x === x0 + 3 ? PERG[1] : PERG[2]);
  const trilha = [[9, 30], [12, 27], [15, 28], [18, 25], [21, 26], [24, 22]];
  for (const [x, y] of trilha) { c.set(x, y, WOOD[1]); c.set(x + 1, y, WOOD[1]); }
  c.fillPolygon([[20, 4], [28, 4], [28, 12], [24, 18], [20, 12]], RUST[2]);
  c.fillPolygon([[20, 4], [23, 4], [23, 12], [24, 18], [20, 12]], RUST[3]);
  for (let y = 7; y <= 9; y++) for (let x = 23; x <= 25; x++) c.set(x, y, PERG[4]);
});
