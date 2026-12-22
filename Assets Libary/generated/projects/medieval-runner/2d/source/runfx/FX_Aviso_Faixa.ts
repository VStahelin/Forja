import { piece } from '../vilaui/_kit';
// Ladrilho da faixa de aviso (0,45 a 1,1 m × 1 m): bordas gastas e uma seta por metro, apontando para baixo (+Z).
const V = ['#7a1c16', '#b8321f', '#e8553a'];
const h = (x: number, y: number) => { const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return n - Math.floor(n); };
export default piece(16, 32, c => {
  for (let y = 0; y < 32; y++) for (let x = 0; x < 16; x++) {
    const d = Math.min(x, 15 - x);
    if (d === 0 && h(x, y >> 1) < 0.35) continue;
    if (d <= 1) { c.set(x, y, V[d === 0 ? 0 : 1]); continue; }
    const s = y - 8 + Math.abs(x - 7.5);            // seta em V
    if (s >= 9 && s < 15) c.set(x, y, s < 11 ? V[2] : V[1]);
    else if ((x + y) % 2 === 0 && h(x >> 1, y >> 1) < 0.55) c.set(x, y, V[0]);
  }
}, 2);
