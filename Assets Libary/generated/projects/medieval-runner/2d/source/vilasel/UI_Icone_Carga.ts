import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Carga (40 × 40), em 18 × 18: peso de ferro em sino com alça.
export default icone(18, c => {
  for (let y = 1; y <= 6; y++) for (let x = 6; x <= 11; x++) if (Math.abs(Math.hypot(x - 8.5, y - 4) - 2.5) < 0.9) c.set(x, y, IRON[3]);
  c.fillPolygon([[5, 7], [12, 7], [15, 16], [2, 16]], IRON[2]);
  c.fillPolygon([[5, 7], [7, 7], [5, 16], [2, 16]], IRON[4]);
  for (let x = 3; x <= 14; x++) c.set(x, 16, IRON[1]);
});
