import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Salão das Guildas (96 × 96), em 40 × 40: estandarte cor de ferrugem com brasão de latão, na haste.
export default icone(40, c => {
  for (let y = 2; y <= 38; y++) { c.set(19, y, BRASS[2]); c.set(20, y, BRASS[1]); }
  c.fillPolygon([[17, 3], [22, 3], [19, 0]], BRASS[3]);
  for (let x = 8; x <= 31; x++) { c.set(x, 6, BRASS[3]); c.set(x, 7, BRASS[1]); }
  c.fillPolygon([[10, 8], [29, 8], [29, 31], [24, 27], [19, 31], [14, 27], [10, 31]], RUST[2]);
  c.fillPolygon([[10, 8], [12, 8], [12, 29], [10, 31]], RUST[3]);
  c.fillPolygon([[27, 8], [29, 8], [29, 31], [27, 29]], RUST[1]);
  c.fillPolygon([[19, 12], [25, 16], [23, 23], [19, 26], [15, 23], [13, 16]], BRASS[2]);
  c.fillPolygon([[19, 12], [25, 16], [19, 15], [13, 16]], BRASS[3]);
  for (let y = 16; y <= 23; y++) c.set(19, y, BRASS[0]);
});
