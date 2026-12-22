/**
 * Sombra blob 01: mancha redonda escura sob personagens e props.
 * Final: T_Decal_BlobShadow_01.png (32 × 32).
 *
 * Um único nível de alpha (ALPHAS.sombra) na cor breu0. A suavidade da borda
 * vem de dither ordenado Bayer 4 × 4 (densidade caindo do miolo para fora),
 * não de gradiente liso. Sem `antialiasing: 'none'`, porque esse modo forçaria
 * o alpha para 0/255; os retângulos inteiros do PixelCanvas já saem sem AA.
 */
import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { ALPHAS, PALETTES, RULES, comAlpha } from '../_theme';

/** Matriz Bayer 4 × 4 normalizada (limiares de 0 a 1). */
const BAYER = [
  [0, 8, 2, 10],
  [12, 4, 14, 6],
  [3, 11, 1, 9],
  [15, 7, 13, 5],
].map((linha) => linha.map((v) => (v + 0.5) / 16));

const lado = RULES.sombra;
/** Raio externo (px) e fração do raio onde o miolo sólido termina. */
const RAIO = 14.5;
const MIOLO = 0.5;

export default defineAsset({
  width: lado,
  height: lado,
  scale: 1,
  render({ ctx }) {
    const pc = new PixelCanvas(lado, lado);
    const cor = comAlpha(PALETTES.breu0, ALPHAS.sombra);
    const centro = (lado - 1) / 2;
    for (let y = 0; y < lado; y++) {
      for (let x = 0; x < lado; x++) {
        const d = Math.hypot(x - centro, y - centro) / RAIO;
        if (d >= 1) continue;
        // Densidade 1 no miolo, caindo (curva suave) até 0 na borda.
        const t = d <= MIOLO ? 0 : (d - MIOLO) / (1 - MIOLO);
        const densidade = 1 - t * t * (3 - 2 * t);
        if (densidade > BAYER[y % 4][x % 4]) pc.set(x, y, cor);
      }
    }
    pc.render(ctx);
  },
});
