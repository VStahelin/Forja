import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Sair (72 × 72), em 30 × 30: porta de madeira entreaberta e seta de latão.
export default icone(30, c => {
  shadeRect(c, 4, 3, 17, 27, [IRON[1], IRON[2], IRON[3]], 14);
  for (let y = 5; y <= 26; y++) for (let x = 6; x <= 15; x++) c.set(x, y, '#0b1418');
  c.fillPolygon([[6, 5], [11, 7], [11, 25], [6, 26]], WOOD[2]);
  c.fillPolygon([[6, 5], [7, 5], [7, 26], [6, 26]], WOOD[3]);
  for (const y of [9, 21]) for (let x = 7; x <= 10; x++) c.set(x, y, IRON[3]);
  for (let x = 14; x <= 23; x++) { c.set(x, 15, BRASS[3]); c.set(x, 16, BRASS[1]); }
  c.fillPolygon([[22, 11], [27, 15], [27, 16], [22, 20]], BRASS[2]);
});
