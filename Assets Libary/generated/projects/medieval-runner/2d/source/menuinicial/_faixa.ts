import { PixelCanvas } from '@core/pixel';
import { slate, SLATE, BRASS, IRON, K } from '../vilaui/_kit';
// Faixa de ardósia que some em degradê pontilhado nas laterais (menu inicial).
const BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]];
export function faixa(c: PixelCanvas, w: number, h: number, linha: string, fade = 34, k = 5) {
  slate(c, 0, 0, w - 1, h - 1, k);
  for (let x = 0; x < w; x++) { c.set(x, 0, linha); c.set(x, h - 1, linha); c.set(x, 1, SLATE[0]); }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const d = Math.min(x, w - 1 - x);
    if (d >= fade) continue;
    const a = d / fade;                      // 0 na ponta, 1 no corpo
    if (a * 16 <= BAYER[y % 4][x % 4]) c.set(x, y, null);
  }
}
export function seta(c: PixelCanvas) {
  // triângulo apontando para a direita, 8 × 13, com luz em cima e contorno
  for (let x = 0; x < 7; x++) for (let y = x; y <= 12 - x; y++) c.set(x, y, y < 6 ? BRASS[3] : y === 6 ? BRASS[4] : BRASS[1]);
  for (let x = 0; x < 7; x++) { c.set(x, x, K); c.set(x, 12 - x, K); }
  for (let y = 0; y <= 12; y++) c.set(0, y, K);
}
export { SLATE, BRASS, IRON, K };
