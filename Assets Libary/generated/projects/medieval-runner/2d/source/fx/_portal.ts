/**
 * Helper da superfície do portal (não é exportado: começa com "_").
 *
 * Textura 64 × 64 tileável na vertical (e também na horizontal): todas as ondas
 * usam frequências inteiras sobre o lado do tile, então y = 0 continua y = 63.
 * O shader do Godot rola a UV em Y.
 *
 * Faixas onduladas de energia quantizadas em 4 níveis da rampa, com dither
 * Bayer entre níveis (pixel art, sem gradiente liso). Cada nível tem seu alpha
 * (ALPHAS.portal*, ~60% a ~90%). As colunas das bordas laterais ficam mais claras.
 */
import { PixelCanvas } from '@core/pixel';
import { ALPHAS, RULES, comAlpha } from '../_theme';

const BAYER = [
  [0, 8, 2, 10],
  [12, 4, 14, 6],
  [3, 11, 1, 9],
  [15, 7, 13, 5],
].map((linha) => linha.map((v) => (v + 0.5) / 16));

const TAU = Math.PI * 2;

/** Hash inteiro determinístico para faíscas (periódico no tile). */
function faisca(x: number, y: number): boolean {
  const h = (x * 73856093) ^ (y * 19349663);
  return ((h >>> 0) % 97) === 0;
}

export function desenharPortal(rampa: readonly string[]): PixelCanvas {
  const lado = RULES.portal;
  const pc = new PixelCanvas(lado, lado);
  const alphas = [ALPHAS.portalFundo, ALPHAS.portalMeio, ALPHAS.portalForte, ALPHAS.portalBorda];
  const cores = rampa.map((cor, i) => comAlpha(cor, alphas[i]));

  for (let y = 0; y < lado; y++) {
    for (let x = 0; x < lado; x++) {
      const u = x / lado;
      const v = y / lado;
      // Faixas principais: 2 ondas por tile, entortadas na horizontal.
      const faixa = Math.sin(TAU * (2 * v + 0.18 * Math.sin(TAU * 2 * u)));
      // Estrias finas na diagonal, dando sensação de fluxo.
      const estria = Math.sin(TAU * (5 * v + 1 * u + 0.1 * Math.sin(TAU * 3 * v)));
      let valor = ((0.75 * faixa + 0.25 * estria) + 1) / 2;
      // Crista clara e fina no topo de cada faixa (a onda de energia).
      if (faixa > 0.93) valor += 0.35;
      // Bordas laterais mais claras (realce de 4 px de cada lado).
      const distBorda = Math.min(x, lado - 1 - x);
      if (distBorda < 4) valor += (4 - distBorda) * 0.22;
      // Quantiza em 4 níveis com dither ordenado entre eles.
      // Dither só numa faixa estreita de transição (0,5 de amplitude), para as
      // faixas ficarem legíveis e não virarem ruído.
      const nivel = Math.max(0, Math.min(3, Math.floor(valor * 3 + 0.5 + (BAYER[y % 4][x % 4] - 0.5) * 0.5)));
      pc.set(x, y, cores[nivel]);
      if (distBorda >= 4 && nivel >= 2 && faisca(x, y)) pc.set(x, y, cores[3]);
    }
  }
  return pc;
}
