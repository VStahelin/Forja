/**
 * Helper dos tufos de grama seca (não é exportado: começa com "_").
 *
 * Cada tufo é uma matriz 16 × 16 desenhada à mão. A base fica na última linha
 * (rodapé da imagem), porque no Godot o tufo vai em dois planos cruzados em X
 * com o pivô no chão. Lâminas claras na ponta e escuras na raiz.
 *
 * Legenda: a = palha0 (raiz), b = palha1, c = palha2, d = palha3 (ponta), '.' = vazio.
 */
import { PixelCanvas } from '@core/pixel';
import { RAMPS, RULES } from '../_theme';

const CORES = {
  a: RAMPS.palha[0],
  b: RAMPS.palha[1],
  c: RAMPS.palha[2],
  d: RAMPS.palha[3],
};

/** Desenha a matriz do tufo e confere se ela tem exatamente 16 × 16. */
export function desenharTufo(matriz: string[]): PixelCanvas {
  const lado = RULES.tufo;
  if (matriz.length !== lado || matriz.some((linha) => linha.length !== lado)) {
    throw new Error(`Matriz do tufo precisa ter ${lado} × ${lado}.`);
  }
  const pc = new PixelCanvas(lado, lado);
  pc.drawMatrix(matriz, CORES);
  return pc;
}
