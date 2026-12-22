import { piece } from '../vilaui/_kit';
// Círculo de aviso: anel duplo irregular, quatro marcas e miolo pontilhado.
const V = ['#7a1c16', '#b8321f', '#e8553a'];
const h = (x: number, y: number) => { const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return n - Math.floor(n); };
export default piece(48, 48, c => {
  for (let y = 0; y < 48; y++) for (let x = 0; x < 48; x++) {
    const dx = x - 23.5, dy = y - 23.5, a = Math.atan2(dy, dx);
    const r = Math.hypot(dx, dy) + Math.sin(a * 7) * 0.5 + Math.sin(a * 3 + 1) * 0.5;
    if (r > 23) continue;
    if (r > 20.5) c.set(x, y, r > 22 ? V[1] : V[2]);
    else if (r > 16.5 && r < 18 && h(Math.round(a * 6), 3) > 0.3) c.set(x, y, V[1]);
    else if (r > 11 && r < 20 && Math.min(Math.abs(dx), Math.abs(dy)) < 1.6) c.set(x, y, V[2]);
    else if ((x + y) % 2 === 0 && h(x >> 1, y >> 1) < 0.6) c.set(x, y, V[0]);
  }
}, 2);
