/**
 * Cera de vela escorrida: poça no alto e pingos descendo. Vai embaixo do candelabro votivo,
 * na borda do altar e no pedestal da estátua. 256 x 256 = 2 x 2 m, fundo transparente.
 */
import { RAMPS } from '../_theme';
import { decal, hash, noise } from '../_surface';

const wax = RAMPS.osso;
const drips = Array.from({ length: 14 }, (_, i) => ({
  x: 18 + i * 16 + Math.floor(hash(i, 1, 301) * 10),
  len: 20 + Math.floor(hash(i, 2, 301) ** 1.6 * 150),
  w: 2 + Math.floor(hash(i, 3, 301) * 3),
}));

export default decal(256, 256, (x, y) => {
  // Poça irregular no topo.
  const edge = 34 + (noise(x, 0, 12, 1, 302, 256) - 0.5) * 30;
  if (y < edge && x > 8 && x < 248) {
    const depth = edge - y;
    const tone = depth < 2 ? wax[1] : y < 6 ? wax[4] : noise(x, y, 16, 8, 303, 256) > 0.6 ? wax[4] : wax[3];
    return { coverage: Math.min(1, depth / 3), color: tone };
  }
  for (const d of drips) {
    const end = edge + d.len;
    const dx = x - d.x;
    const bulb = Math.hypot(dx, y - end) < d.w + 1.5;
    if ((Math.abs(dx) <= d.w / 2 && y >= edge - 1 && y < end) || bulb) {
      const tone = dx < 0 ? wax[4] : dx > d.w / 2 - 1 ? wax[1] : wax[3];
      return { coverage: 1, color: bulb && y > end ? wax[2] : tone };
    }
  }
  return null;
});
