import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Mapa (72 × 72), em 30 × 30: pergaminho dobrado em três com caminhos.
export default icone(30, c => {
  c.fillPolygon([[3, 7], [11, 5], [11, 25], [3, 27]], PERG[3]);
  c.fillPolygon([[11, 5], [19, 7], [19, 27], [11, 25]], PERG[2]);
  c.fillPolygon([[19, 7], [27, 5], [27, 25], [19, 27]], PERG[3]);
  for (const [x, y] of [[5, 22], [7, 19], [9, 17], [12, 16], [14, 13], [17, 12], [20, 14], [22, 11], [24, 9]]) c.set(x, y, WOOD[1]);
  for (let y = 8; y <= 10; y++) for (let x = 22; x <= 24; x++) if ((x + y) % 2 === 0) c.set(x, y, RUST[2]);
});
