import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Ferreiro (96 × 96), em 40 × 40: bigorna de ferro e martelo apoiado.
export default icone(40, c => {
  c.fillPolygon([[4, 22], [32, 22], [36, 18], [36, 24], [28, 26], [24, 28], [24, 32], [28, 36], [10, 36], [14, 32], [14, 28], [8, 26]], IRON[2]);
  c.fillPolygon([[4, 22], [32, 22], [36, 18], [36, 20], [10, 21]], IRON[4]);
  for (let x = 6; x < 32; x++) c.set(x, 23, IRON[3]);
  for (let x = 12; x < 27; x++) c.set(x, 35, IRON[1]);
  thick(c, 12, 18, 26, 5, WOOD[3], 2); thick(c, 13, 19, 26, 7, WOOD[1], 1);
  c.fillPolygon([[22, 2], [31, 7], [28, 11], [19, 6]], IRON[3]);
  c.fillPolygon([[22, 2], [31, 7], [30, 8], [21, 3]], IRON[4]);
  c.set(33, 14, STRAW[3]); c.set(35, 12, STRAW[2]); c.set(6, 16, STRAW[3]);
});
