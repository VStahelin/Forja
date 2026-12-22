import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Botão de ação da placa (116 × 30), em 58 × 15.
export default piece(58, 15, c => {
  slate(c, 1, 0, 56, 13, 81);
  for (let y = 0; y < 15; y++) for (let x = 0; x < 58; x++) {
    const d = edge(x, y, 0, -3, 57, 14, 3);
    if (d < 0) { c.set(x, y, null); continue; }
    if (d === 0) c.set(x, y, K); else if (d === 1) c.set(x, y, y > 11 || x > 55 ? BRASS[1] : BRASS[3]);
  }
});
