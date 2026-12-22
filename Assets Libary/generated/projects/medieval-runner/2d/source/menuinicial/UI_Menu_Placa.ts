import { piece, slate, iron, rivet, BRASS, IRON, K } from '../vilaui/_kit';
// Placa do estágio no menu inicial: faixa de ardósia com pontas de ferro em seta e um arabesco de ferro em cima (2×, 660 × 64).
export default piece(330, 32, c => {
  const y0 = 10, y1 = 30;
  slate(c, 8, y0, 321, y1, 9);
  iron(c, 8, y0, 321, y1, 2, 0);
  // pontas em seta
  for (const lado of [-1, 1]) {
    const bx = lado < 0 ? 8 : 321;
    for (let i = 0; i <= 10; i++) for (let y = y0 + i; y <= y1 - i; y++) c.set(bx + lado * (i ? i : 0) - (lado < 0 ? 0 : 0), y, i < 2 ? IRON[3] : IRON[2]);
    for (let i = 0; i <= 10; i++) { c.set(bx + lado * i, y0 + i, K); c.set(bx + lado * i, y1 - i, K); }
    rivet(c, lado < 0 ? 14 : 315, (y0 + y1) >> 1, BRASS);
  }
  // arabesco: barra fina com volutas e um losango no meio
  const cx = 165;
  for (let x = cx - 44; x <= cx + 44; x++) c.set(x, 7, IRON[3]);
  for (let x = cx - 44; x <= cx + 44; x++) c.set(x, 8, IRON[1]);
  for (const s of [-1, 1]) {
    for (let i = 0; i < 6; i++) { c.set(cx + s * (44 + i), 7 - Math.floor(i / 2), IRON[3]); }
    c.set(cx + s * 50, 3, IRON[3]); c.set(cx + s * 49, 2, IRON[3]); c.set(cx + s * 48, 2, IRON[3]); c.set(cx + s * 47, 3, IRON[3]); c.set(cx + s * 48, 4, IRON[2]);
    for (let i = 0; i < 14; i++) c.set(cx + s * (8 + i), 6 - (i > 3 && i < 10 ? 1 : 0), IRON[4]);
  }
  for (let i = 0; i < 5; i++) for (let j = -i; j <= i; j++) { c.set(cx + j, 1 + i, i === 0 ? BRASS[4] : BRASS[2]); c.set(cx + j, 9 - i, BRASS[1]); }
  c.addOutline(K, false);
}, 2);
