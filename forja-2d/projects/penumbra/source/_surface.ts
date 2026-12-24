/**
 * Base das texturas de material dos props do Penumbra.
 *
 * `surface` pinta um tile periódico de RULES.tileSize (256 px = 2 x 2 m a 128 px/m).
 * `decal` pinta uma marca com fundo transparente, com dithering Bayer na borda.
 * Ferramentas de forma (cápsula, distância periódica) ajudam a desenhar ossos, pregos e rebites.
 */

import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { bayer, periodicNoise, wrap } from './_masonry';
import { RULES } from './_theme';

export const TILE = RULES.tileSize;
export const meter = RULES.pxPerMeter;

/** Ruído periódico no tile (repete a cada `size` px). */
export function noise(x: number, y: number, cellsX: number, cellsY: number, seed: number, size = TILE): number {
  return periodicNoise(x, y, size, cellsX, cellsY, seed);
}

/** Hash inteiro em [0, 1), estável por semente. */
export function hash(a: number, b: number, seed: number): number {
  let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(seed, 2246822519);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}

/** Distância entre dois valores num eixo que dá a volta em `period`. */
export function wrapDelta(value: number, center: number, period = TILE): number {
  const d = wrap(value - center, period);
  return d > period / 2 ? d - period : d;
}

/** Distância de um ponto a um segmento (para cápsulas: ossos, escorridos, traços de runa). */
export function segmentDistance(px: number, py: number, ax: number, ay: number, bx: number, by: number): number {
  const dx = bx - ax;
  const dy = by - ay;
  const len2 = dx * dx + dy * dy || 1;
  const t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / len2));
  return Math.hypot(px - (ax + dx * t), py - (ay + dy * t));
}

/** Tile periódico: `paint` devolve a cor de cada pixel. */
export function surface(paint: (x: number, y: number) => string, size = TILE) {
  return defineAsset({
    width: size,
    height: size,
    scale: 1,
    antialiasing: 'none',
    render({ ctx }) {
      const pixels = new PixelCanvas(size, size);
      for (let y = 0; y < size; y++) {
        for (let x = 0; x < size; x++) pixels.set(x, y, paint(x, y));
      }
      pixels.render(ctx);
    },
  });
}

/**
 * Decalque com fundo transparente. `mark` devolve a cobertura (0 a 1, comparada com Bayer)
 * e a cor do pixel; cobertura 0 deixa transparente. Margem de 2 px sempre vazia.
 */
export function decal(
  width: number,
  height: number,
  mark: (x: number, y: number, threshold: number) => { coverage: number; color: string } | null,
) {
  return defineAsset({
    width,
    height,
    scale: 1,
    antialiasing: 'none',
    render({ ctx }) {
      const pixels = new PixelCanvas(width, height);
      for (let y = 2; y < height - 2; y++) {
        for (let x = 2; x < width - 2; x++) {
          const threshold = bayer(x, y);
          const m = mark(x, y, threshold);
          if (!m || m.coverage <= threshold) continue;
          pixels.set(x, y, m.color);
        }
      }
      pixels.render(ctx);
    },
  });
}
