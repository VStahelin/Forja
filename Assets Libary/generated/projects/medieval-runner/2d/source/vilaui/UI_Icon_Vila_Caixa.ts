import { piece, iron, SLATE } from './_kit';
// Caixa de opção vazia, 2× (40 × 40).
export default piece(20, 20, c => {
  for (let y = 3; y <= 16; y++) for (let x = 3; x <= 16; x++) c.set(x, y, y === 3 || x === 3 ? SLATE[0] : SLATE[1]);
  iron(c, 0, 0, 19, 19, 4, 1);
});
