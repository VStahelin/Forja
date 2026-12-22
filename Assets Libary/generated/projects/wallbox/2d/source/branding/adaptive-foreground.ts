import { defineAsset } from '@core';
import { drawMark } from './_mark';

/**
 * Camada da frente do ícone adaptativo do Android (fundo transparente).
 * O launcher recorta o ícone em formas diferentes: a marca fica dentro do círculo
 * seguro central (66% do lado), então ocupa 52% para sobrar respiro.
 */
export default defineAsset({
  width: 512,
  height: 512,
  scale: 2,
  render({ ctx }) {
    drawMark(ctx, 256, 256, 266);
  },
});
