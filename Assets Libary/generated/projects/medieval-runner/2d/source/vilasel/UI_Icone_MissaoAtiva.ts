import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Missão ativa (40 × 40), em 18 × 18: ponto de exclamação de palha clara.
export default icone(18, c => {
  c.fillPolygon([[6, 1], [11, 1], [10, 11], [7, 11]], STRAW[3]);
  c.fillPolygon([[6, 1], [8, 1], [8, 11], [7, 11]], PERG[4]);
  for (let y = 13; y <= 16; y++) for (let x = 7; x <= 10; x++) c.set(x, y, STRAW[3]);
});
