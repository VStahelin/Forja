/**
 * Cacos de osso e pó no chão: ossos longos quebrados, lascas e um meio crânio.
 * Vai ao pé da estante de ossário e em volta de onde o enxame nasce. 256 x 256 = 2 x 2 m, fundo transparente.
 */
import { rampPick } from '../_masonry';
import { PALETTES as p, RAMPS } from '../_theme';
import { decal, hash, noise, segmentDistance } from '../_surface';

const bone = RAMPS.osso;
const pieces = Array.from({ length: 22 }, (_, i) => {
  const a = hash(i, 1, 331) * Math.PI;
  const len = 6 + hash(i, 2, 331) ** 2 * 34;
  const ang = hash(i, 3, 331) * Math.PI * 2;
  const dist = hash(i, 4, 331) ** 0.7 * 92;
  const cx = 128 + Math.cos(ang) * dist;
  const cy = 128 + Math.sin(ang) * dist * 0.8;
  return { ax: cx - Math.cos(a) * len / 2, ay: cy - Math.sin(a) * len / 2, bx: cx + Math.cos(a) * len / 2, by: cy + Math.sin(a) * len / 2, w: 1.5 + hash(i, 5, 331) * 2.2 };
});

export default decal(256, 256, (x, y) => {
  // Meio crânio virado, perto do centro.
  const sx = x - 112;
  const sy = y - 120;
  const shell = (sx / 15) ** 2 + (sy / 12) ** 2;
  if (shell < 1 && sy < 4) {
    if ((sx - 4) ** 2 / 10 + (sy + 1) ** 2 / 7 < 1) return { coverage: 1, color: p.abismo1 };
    return { coverage: 1, color: shell > 0.75 ? bone[1] : rampPick(bone, 0.7 - sy * 0.03 - sx * 0.01, x, y) };
  }
  for (const b of pieces) {
    const d = segmentDistance(x, y, b.ax, b.ay, b.bx, b.by);
    if (d < b.w) {
      const lit = y < (b.ay + b.by) / 2 ? 0.15 : -0.1;
      return { coverage: 1, color: d > b.w - 1 ? bone[1] : rampPick(bone, 0.55 + lit, x, y) };
    }
    if (d < b.w + 1.5 && y > (b.ay + b.by) / 2) return { coverage: 0.7, color: p.abismo1 };
  }
  // Pó de osso em volta, ralo e manchado.
  const r = Math.hypot(x - 128, (y - 128) * 1.2) / 118;
  const dust = noise(x, y, 12, 12, 332, 256);
  const coverage = (1 - r) * 0.7 + (dust - 0.5) * 0.8 - 0.15;
  return { coverage, color: dust > 0.6 ? bone[1] : bone[0] };
});
