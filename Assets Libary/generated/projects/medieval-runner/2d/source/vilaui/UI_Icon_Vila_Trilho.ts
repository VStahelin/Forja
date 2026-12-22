import { piece, iron, BRASS, SLATE, K, hash } from './_kit';
// Trilho do volume, 2× (278 × 24): sulco escuro com aro de ferro e tampas de latão nas pontas.
export default piece(139, 12, c => {
  for (let y = 3; y <= 8; y++) for (let x = 6; x <= 132; x++) c.set(x, y, y === 3 ? SLATE[0] : hash(x >> 3, y, 3) > 0.8 ? SLATE[2] : SLATE[1]);
  iron(c, 4, 1, 134, 10, 3, 1);
  for (const x0 of [0, 131]) {
    for (let y = 1; y <= 10; y++) for (let x = x0; x < x0 + 8; x++) {
      const bord = y === 1 || y === 10 || x === x0 || x === x0 + 7;
      c.set(x, y, bord ? K : y <= 3 ? BRASS[3] : y >= 8 ? BRASS[1] : BRASS[2]);
    }
    c.set(x0 + 3, 4, BRASS[4]); c.set(x0 + 3, 5, BRASS[1]);
  }
});
