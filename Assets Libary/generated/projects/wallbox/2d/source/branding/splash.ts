import { defineAsset } from '@core';
import { drawMark } from './_mark';

/** Marca da tela de abertura (fundo transparente; a cor de fundo vem do app.json). */
export default defineAsset({
  width: 512,
  height: 512,
  scale: 2,
  render({ ctx }) {
    drawMark(ctx, 256, 256, 420);
  },
});
