import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Placa de local em destaque (410 × 104), em 205 × 52: brilho em pontilhado ordenado e fitas atrás das pontas.
export default piece(205, 52, c => {
  for (let y = 0; y < 52; y++) for (let x = 0; x < 205; x++) {
    const dx = Math.max(0, Math.abs(x - 102) - 79) / 22, dy = Math.max(0, Math.abs(y - 25.5) - 14) / 11;
    const g = 1 - Math.hypot(dx, dy);
    if (g > 0 && bayer(x, y) < g * 0.55) c.set(x, y, g > 0.55 ? STRAW[3] : STRAW[2]);
  }
  for (const sx of [-1, 1]) {
    const x0 = sx < 0 ? 4 : 175;
    for (let y = 30; y < 42; y++) for (let i = 0; i < 26; i++) {
      const x = x0 + i;
      const v = sx < 0 ? i : 25 - i;
      if (v < 4 && Math.abs(y - 36) < 4 - v) continue;
      c.set(x, y, y === 30 || y === 41 ? K : y < 33 ? PERG[3] : PERG[2]);
    }
  }
  placaLocal(c, 170, 37, 17, 7, 80);
});
