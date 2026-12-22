import { defineAsset } from '@core';
import { drawMark, drawTile } from './_mark';

/** Ícone completo (iOS e ícone legado do Android): fundo + marca. */
export default defineAsset({
  width: 512,
  height: 512,
  scale: 2,
  render({ ctx }) {
    drawTile(ctx, 512);
    drawMark(ctx, 256, 256, 300);
  },
});
