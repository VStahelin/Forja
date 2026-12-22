import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Personagem (72 × 72), em 30 × 30: elmo de aço com fenda e crista em degrau.
export default icone(30, c => {
  c.fillPolygon([[7, 10], [11, 5], [18, 5], [22, 10], [22, 25], [15, 27], [7, 25]], IRON[3]);
  c.fillPolygon([[7, 10], [11, 5], [14, 5], [10, 10], [10, 25], [7, 25]], IRON[4]);
  c.fillPolygon([[19, 8], [22, 10], [22, 25], [19, 26]], IRON[2]);
  for (let x = 9; x <= 20; x++) { c.set(x, 14, '#0b1418'); c.set(x, 15, '#0b1418'); }
  for (let y = 16; y <= 24; y++) c.set(14, y, '#0b1418');
  for (let y = 2; y <= 8; y++) { c.set(14, y, IRON[4]); c.set(15, y, IRON[2]); }
  for (const [x, y] of [[9, 20], [19, 20], [9, 11], [19, 11]]) c.set(x, y, BRASS[3]);
});
