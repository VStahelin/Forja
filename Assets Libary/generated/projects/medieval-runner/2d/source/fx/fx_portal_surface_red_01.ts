/**
 * Superfície do portal, variação vermelha (rampa portal_sangue).
 * Final: T_FX_PortalSurface_Red_01.png (64 × 64, tileável na vertical).
 * Alpha parcial: sem `antialiasing: 'none'` (que forçaria alpha 0/255).
 */
import { defineAsset } from '@core';
import { RAMPS, RULES } from '../_theme';
import { desenharPortal } from './_portal';

export default defineAsset({
  width: RULES.portal,
  height: RULES.portal,
  scale: 1,
  render({ ctx }) {
    desenharPortal(RAMPS.portal_sangue).render(ctx);
  },
});
