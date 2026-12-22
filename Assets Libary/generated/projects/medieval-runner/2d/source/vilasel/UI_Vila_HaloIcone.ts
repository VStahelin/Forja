import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Halo do ícone do local (160 × 92), em 80 × 46: meia-coroa de latão com raios e luz em pontilhado.
export default piece(80, 46, c => {
  for (let y = 0; y < 46; y++) for (let x = 0; x < 80; x++) {
    const d = Math.hypot(x - 39.5, y - 45);
    if (d < 35 && bayer(x, y) < (1 - d / 35) * 0.75) c.set(x, y, d < 19 ? STRAW[3] : STRAW[2]);
    if (d >= 36 && d <= 39) {
      const a = Math.atan2(45 - y, x - 39.5);
      c.set(x, y, d > 38.2 || d < 36.6 ? K : a > 1.6 ? BRASS[3] : BRASS[2]);
    }
  }
  for (let i = 0; i < 9; i++) {
    const a = Math.PI * (0.1 + 0.8 * i / 8);
    for (let r = 39; r < 44; r++) c.set(Math.round(39.5 + r * Math.cos(a)), Math.round(45 - r * Math.sin(a)), BRASS[3]);
  }
});
