/**
 * Ícone de HUD: machado de arremesso. Final: ICO_Icon_ThrowingAxe_01.png (32 × 32).
 * Cabeça de aço com barba (abre para baixo), fio claro, encaixe escuro, contrapeso
 * curto atrás, cabo de madeira com empunhadura de couro.
 */
import { defineAsset } from '@core';
import { RAMPS, RULES } from '../_theme';
import { desenharIcone } from './_icon';

const M = RAMPS.metal;
const W = RAMPS.madeira;
const K = RAMPS.couro;
/** Lado superior/esquerdo do cabo (c do cabo = EIXO e EIXO + 1). */
const EIXO = 32;
/** Topo do cabo ao longo de s. */
const TOPO = 15;

export default defineAsset({
  width: RULES.icone,
  height: RULES.icone,
  scale: 1,
  antialiasing: 'none',
  render({ ctx }) {
    desenharIcone((s, c) => {
      // Cabeça: sai do cabo para cima/esquerda (c menor), abrindo em leque.
      const dc = EIXO - 1 - c;
      if (dc >= -1 && dc <= 12) {
        const sMin = 6 - 0.6 * Math.max(dc, 0);
        const sMax = 14 + 0.25 * Math.max(dc, 0);
        if (s >= sMin && s <= sMax) {
          if (dc >= 11) return M[4]; // fio
          if (dc <= 1) return M[1]; // encaixe no cabo
          if (s >= sMax - 1.2) return M[4]; // aresta superior iluminada
          if (s <= sMin + 1.2) return M[2]; // barba em sombra
          return M[3];
        }
      }
      // Contrapeso atrás do cabo.
      if (c >= EIXO + 2 && c <= EIXO + 4 && s >= 9 && s <= 13) return c === EIXO + 2 ? M[3] : M[2];
      // Cabo.
      if ((c === EIXO || c === EIXO + 1) && s >= -24 && s <= TOPO) {
        if (s <= -14) return (Math.floor((s + 24) / 2) % 2 === 0) ? K[3] : K[1];
        return c === EIXO ? W[3] : W[2];
      }
      return null;
    }, 1).render(ctx);
  },
});
