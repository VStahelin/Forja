import { piece, BRASS, K } from './_kit';
// Marca de opção ativa, 2× (28 × 28): visto de latão em degraus.
export default piece(14, 14, c => {
  const pts: [number, number][] = [[2,7],[3,8],[4,9],[5,10],[6,9],[7,8],[8,7],[9,6],[10,5],[11,4],[12,3]];
  for (const [x, y] of pts) {
    c.set(x, y - 1, BRASS[3]); c.set(x, y, BRASS[2]); c.set(x, y + 1, BRASS[1]);
  }
  c.addOutline(K, false);
});
