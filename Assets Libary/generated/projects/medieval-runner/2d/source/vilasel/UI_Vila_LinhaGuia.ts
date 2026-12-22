import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Linha guia (16 × 150), em 8 × 75: fio de luz dourada e ponto aceso embaixo.
export default piece(8, 75, c => {
  for (let y = 0; y < 68; y++) { c.set(3, y, y < 40 ? STRAW[3] : STRAW[2]); c.set(4, y, STRAW[2]); }
  for (let y = 66; y < 75; y++) for (let x = 0; x < 8; x++) {
    const d = Math.hypot(x - 3.5, y - 70.5);
    if (d < 2.2) c.set(x, y, PERG[4]); else if (d < 3.4) c.set(x, y, STRAW[3]); else if (d < 4.2 && bayer(x, y) < 0.5) c.set(x, y, STRAW[2]);
  }
});
