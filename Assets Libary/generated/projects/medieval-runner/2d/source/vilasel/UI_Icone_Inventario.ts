import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Inventário (72 × 72), em 30 × 30: mochila de couro com fivela.
export default icone(30, c => {
  shadeRect(c, 6, 8, 23, 27, [LEATHER[0], LEATHER[1], LEATHER[2], LEATHER[3]], 11);
  for (let y = 4; y <= 8; y++) for (let x = 11; x <= 18; x++) if (y === 4 || x === 11 || x === 18) c.set(x, y, LEATHER[3]);
  c.fillPolygon([[6, 8], [23, 8], [23, 15], [6, 15]], LEATHER[3]);
  for (let x = 6; x <= 23; x++) c.set(x, 15, LEATHER[0]);
  for (let y = 13; y <= 17; y++) for (let x = 13; x <= 16; x++) c.set(x, y, y === 13 || y === 17 || x === 13 || x === 16 ? BRASS[3] : LEATHER[0]);
  shadeRect(c, 9, 20, 20, 25, [LEATHER[1], LEATHER[2], LEATHER[3]], 12);
});
