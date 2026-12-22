import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Painel de missão ativa (340 × 132), em 170 × 66: ardósia que se dissolve para a direita.
export default piece(170, 66, c => {
  for (let y = 0; y < 66; y++) for (let x = 0; x < 170; x++) {
    const fade = Math.max(0, (x - 80) / 90);
    if (bayer(x, y) < fade) continue;
    let col = blot(x, y, 78) < 0.3 ? SLATE[0] : SLATE[1];
    if (y < 2 || y > 63) col = bayer(x + 1, y) < fade * 1.2 ? SLATE[1] : y === 0 || y === 65 ? K : BRASS[2];
    c.set(x, y, col);
  }
  for (let y = 6; y < 60; y++) { c.set(0, y, K); c.set(1, y, BRASS[3]); c.set(2, y, BRASS[1]); c.set(3, y, K); }
});
