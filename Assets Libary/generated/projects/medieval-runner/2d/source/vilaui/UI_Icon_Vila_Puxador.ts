import { piece, BRASS, K } from './_kit';
// Puxador do volume, desenhado em 12 × 18 e exportado em 2× (24 × 36), tamanho em que o Godot o mostra.
export default piece(12, 18, c => {
  for (let y = 0; y < 18; y++) for (let x = 0; x < 12; x++) {
    const d = Math.min(x, 11 - x, y, 17 - y);
    if (x + y < 2 || 11 - x + y < 2 || x + 17 - y < 2 || 28 - x - y < 2) continue;
    let col = d === 0 ? K : (x <= 2 || y <= 2) ? BRASS[3] : (x >= 9 || y >= 15) ? BRASS[1] : BRASS[2];
    if ((x === 4 || x === 7) && y >= 5 && y <= 12) col = BRASS[0];
    c.set(x, y, col);
  }
  c.set(3, 3, BRASS[4]);
}, 2);
