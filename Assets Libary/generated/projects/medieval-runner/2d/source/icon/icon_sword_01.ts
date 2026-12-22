/**
 * Ícone de HUD: espada. Final: ICO_Icon_Sword_01.png (32 × 32).
 * Lâmina de aço com lado claro e lado escuro, guarda de metal, cabo de madeira, pomo.
 */
import { defineAsset } from '@core';
import { RAMPS, RULES } from '../_theme';
import { desenharIcone } from './_icon';

const M = RAMPS.metal;
const W = RAMPS.madeira;
/** Linha central da espada (c constante). */
const EIXO = 31;

export default defineAsset({
  width: RULES.icone,
  height: RULES.icone,
  scale: 1,
  antialiasing: 'none',
  render({ ctx }) {
    desenharIcone((s, c) => {
      const lateral = c - EIXO;
      const afast = Math.abs(lateral);
      // Guarda: barra transversal.
      if (s >= -15 && s <= -14 && afast <= 5) return s === -14 ? M[3] : M[2];
      // Lâmina: 3 px de largura, ponta afinando.
      if (s >= -13 && afast <= 1 && s <= 22 - afast * 2) {
        if (lateral < 0) return M[4];
        if (lateral === 0) return s >= 20 ? M[4] : M[3];
        return M[2];
      }
      // Cabo de madeira com faixas de couro.
      if (s >= -21 && s <= -16 && afast <= 1) {
        if (s === -18) return RAMPS.couro[2];
        return lateral < 0 ? W[3] : lateral === 0 ? W[2] : W[1];
      }
      // Pomo.
      if (s >= -24 && s <= -22 && afast <= 1) return lateral < 0 ? M[4] : M[3];
      return null;
    }).render(ctx);
  },
});
