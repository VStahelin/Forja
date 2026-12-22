import { piece } from '../vilaui/_kit';
import { PEDRA, suave } from '../vilaui/_atlas';
// Poça de piche: contorno em bolhas, corpo quase preto com manchas orgânicas e brilho azulado.
export default piece(56, 56, c => {
  for (let y = 0; y < 56; y++) for (let x = 0; x < 56; x++) {
    const dx = x - 27.5, dy = y - 27.5, a = Math.atan2(dy, dx);
    const lim = 23 + 2.4 * Math.sin(a * 3 + 0.7) + 1.6 * Math.sin(a * 5 + 2) + 0.9 * Math.sin(a * 9);
    const r = Math.hypot(dx, dy);
    if (r > lim) continue;
    if (r > lim - 1.6) { c.set(x, y, '#070c0e'); continue; }
    const v = suave(PEDRA, x + 9, y + 4, 2.4, 2);
    c.set(x, y, v > 0.86 && r < lim - 5 ? '#3a4950' : v > 0.7 ? '#191b1a' : '#0b1418');
  }
}, 2);
