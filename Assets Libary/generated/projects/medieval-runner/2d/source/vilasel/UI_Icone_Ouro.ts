import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Ouro (40 × 40), em 18 × 18: moeda de ouro grossa.
export default icone(18, c => {
  for (let y = 0; y < 18; y++) for (let x = 0; x < 18; x++) {
    const d = Math.hypot(x - 8.5, y - 8.5);
    if (d > 7.6) continue;
    const lit = x + y < 14;
    c.set(x, y, d > 6.4 ? (lit ? GOLD[2] : GOLD[1]) : d > 5 ? (lit ? GOLD[3] : GOLD[2]) : lit ? GOLD[2] : GOLD[1]);
  }
  c.set(6, 5, GOLD[3]); c.set(5, 6, GOLD[3]);
  for (let y = 6; y <= 11; y++) c.set(9, y, GOLD[0]);
});
