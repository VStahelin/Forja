import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Ajustes (40 × 40), em 18 × 18: engrenagem de ferro com furo.
export default icone(18, c => {
  for (let y = 0; y < 18; y++) for (let x = 0; x < 18; x++) {
    const dx = x - 8.5, dy = y - 8.5, d = Math.hypot(dx, dy), a = Math.atan2(dy, dx);
    const dente = Math.cos(a * 8) > 0.3 ? 8.2 : 6.2;
    if (d > dente || d < 2.2) continue;
    c.set(x, y, dx + dy < -2 ? IRON[4] : dx + dy > 3 ? IRON[2] : IRON[3]);
  }
});
