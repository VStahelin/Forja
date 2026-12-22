import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Casa Arsenal (96 × 96), em 40 × 40: escudo de ponta com espada cruzada atrás.
export default icone(40, c => {
  thick(c, 30, 3, 8, 33, IRON[4], 2); thick(c, 31, 4, 9, 34, IRON[2], 1);
  thick(c, 8, 26, 14, 32, BRASS[2], 2); thick(c, 6, 32, 9, 35, WOOD[2], 2);
  c.fillPolygon([[8, 8], [30, 8], [30, 22], [19, 36], [8, 22]], RUST[2]);
  c.fillPolygon([[8, 8], [11, 8], [11, 22], [19, 33], [19, 36], [8, 22]], RUST[3]);
  for (let x = 8; x <= 30; x++) { c.set(x, 8, BRASS[3]); c.set(x, 9, BRASS[1]); }
  for (let y = 10; y <= 33; y++) c.set(19, y, BRASS[2]);
  for (let x = 10; x <= 28; x++) c.set(x, 17, BRASS[2]);
});
