import { defineAsset } from '@core';
import { drawTile } from './_mark';

/** Camada de fundo do ícone adaptativo do Android: o mesmo fundo escuro com brilho do ícone. */
export default defineAsset({
  width: 512,
  height: 512,
  scale: 2,
  render({ ctx }) {
    drawTile(ctx, 512);
  },
});
