/**
 * Helper dos ícones de HUD (não é exportado: começa com "_").
 *
 * Os ícones ficam na diagonal de 45° (cabo embaixo à esquerda, ponta em cima à
 * direita), que é a diagonal mais limpa em pixel art. Cada pixel é pintado por
 * uma função das coordenadas diagonais:
 *   s = x - y  (ao longo da arma, cresce para cima/direita)
 *   c = x + y  (através da arma, cresce para baixo/direita)
 * Depois vem o contorno escuro de 1 px (breu0).
 */
import { PixelCanvas } from '@core/pixel';
import { PALETTES, RULES } from '../_theme';

export type Pintor = (s: number, c: number) => string | null;

/** `descer` desloca o desenho N px para baixo (margem para o contorno). */
export function desenharIcone(pintor: Pintor, descer = 0): PixelCanvas {
  const lado = RULES.icone;
  const pc = new PixelCanvas(lado, lado);
  for (let y = 0; y < lado; y++) {
    for (let x = 0; x < lado; x++) {
      const yy = y - descer;
      const cor = pintor(x - yy, x + yy);
      if (cor) pc.set(x, y, cor);
    }
  }
  pc.addOutline(PALETTES.breu0);
  return pc;
}
