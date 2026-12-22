/**
 * Wallbox — tokens visuais.
 * Mesmas cores do app (tema escuro, verde-esmeralda de destaque).
 * Nunca escreva hex soltos nos assets: use estes tokens.
 */

import { StrokeStyle, ShapeStyle, alpha } from '@core/brush';

export const PALETTES = {
  bg: '#0a0a0b',
  tileTop: '#1b1b20',
  tileBottom: '#0d0d10',
  track: '#2a2a31',
  accent: '#34d399',
  accentLit: '#a7f3d0',
  accentDark: '#059669',
  ink: '#04140d',
  white: '#f4f4f5',
};

export const RAMPS = {
  accent: { lit: PALETTES.accentLit, base: PALETTES.accent, dark: PALETTES.accentDark },
  tile: { top: PALETTES.tileTop, bottom: PALETTES.tileBottom },
};

export const STROKES = {
  // contorno fino do raio, só para destacar do brilho
  boltEdge: new StrokeStyle({ width: 2, color: alpha(PALETTES.accentLit, 0.55), renderer: 'clean', join: 'round' }),
};

export const SHAPE_STYLES = {
  track: new ShapeStyle({ fill: PALETTES.track }),
  monochrome: new ShapeStyle({ fill: PALETTES.white }),
};

/** Brilho suave do raio e do arco (glow neon discreto). */
export const GLOW = {
  bolt: { color: alpha(PALETTES.accent, 0.55), x: 0, y: 0, blur: 28 },
  arc: { color: alpha(PALETTES.accent, 0.35), x: 0, y: 0, blur: 16 },
};
