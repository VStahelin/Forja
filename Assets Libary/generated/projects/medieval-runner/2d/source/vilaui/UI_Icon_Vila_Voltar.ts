import { piece, plankButton, BRASS, K } from './_kit';
// Botão Voltar dos interiores (174 × 45 na tela de 1280 × 720), em 87 × 22 e 2×: tábua com seta de latão.
export default piece(87, 22, c => {
  plankButton(c, 87, 22, 91);
  const pts: [number, number][] = [];
  for (let x = 13; x <= 22; x++) { pts.push([x, 10]); pts.push([x, 11]); }
  for (let i = 0; i < 5; i++) for (let y = 10 - i; y <= 11 + i; y++) pts.push([12 + i - 4 + 0, y]);
  for (const [x, y] of pts) c.set(x, y, y <= 10 ? BRASS[3] : BRASS[1]);
  for (const [x, y] of pts) for (const [ox, oy] of [[1,0],[-1,0],[0,1],[0,-1]]) {
    if (!pts.some(([a, b]) => a === x + ox && b === y + oy)) c.set(x + ox, y + oy, K);
  }
}, 2);
