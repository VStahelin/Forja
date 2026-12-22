import { defineAsset } from '@core';
import { drawMark } from './_mark';

/** Ícone monocromático (ícones temáticos do Android 13+): silhueta branca, fundo transparente. */
export default defineAsset({
  width: 512,
  height: 512,
  scale: 2,
  render({ ctx }) {
    drawMark(ctx, 256, 256, 266, 'mono');
  },
});
