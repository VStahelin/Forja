import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Guilda (72 × 72), em 30 × 30: escudete cor de ferrugem com flor-de-lis de latão.
export default icone(30, c => {
  c.fillPolygon([[6, 4], [24, 4], [24, 17], [15, 27], [6, 17]], RUST[2]);
  c.fillPolygon([[6, 4], [9, 4], [9, 17], [15, 24], [15, 27], [6, 17]], RUST[3]);
  for (let x = 6; x <= 24; x++) c.set(x, 4, BRASS[3]);
  c.fillPolygon([[15, 7], [17, 11], [15, 15], [13, 11]], BRASS[3]);
  c.fillPolygon([[10, 11], [13, 13], [14, 17], [11, 15]], BRASS[2]);
  c.fillPolygon([[20, 11], [17, 13], [16, 17], [19, 15]], BRASS[2]);
  for (let x = 11; x <= 19; x++) c.set(x, 17, BRASS[1]);
  for (let y = 15; y <= 20; y++) c.set(15, y, BRASS[2]);
});
