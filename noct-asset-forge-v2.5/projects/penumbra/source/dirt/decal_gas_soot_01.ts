/**
 * Fuligem de gás subindo pela parede: nasce estreita embaixo (válvula, lampião) e abre para cima.
 * 256 x 256 = 2 x 2 m, fundo transparente.
 */
import { PALETTES as p, RAMPS } from '../_theme';
import { decal, noise } from '../_surface';

export default decal(256, 256, (x, y) => {
  const rise = (250 - y) / 240; // 0 na base, 1 no topo
  if (rise < 0) return null;
  const sway = (noise(x, y, 3, 4, 311, 256) - 0.5) * 50 * rise;
  const width = 34 + rise * 80;
  const dx = Math.abs(x - 128 - sway) / width;
  const wisps = noise(x, y, 10, 6, 312, 256);
  const coverage = (1 - dx) * (1.7 - rise * 1.1) + (wisps - 0.5) * 0.7;
  const color = coverage > 1.05 ? p.abismo0 : coverage > 0.7 ? p.abismo1 : RAMPS.noite[1];
  return { coverage, color };
});
