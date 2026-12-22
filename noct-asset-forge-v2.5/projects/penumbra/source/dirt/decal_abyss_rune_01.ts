/**
 * Runa abissal no chão: anel duplo, oito traços radiais e um glifo central abstrato (sem texto).
 * Marca onde um inimigo vai surgir ou onde o abismo vazou. 256 x 256 = 2 x 2 m, fundo transparente.
 * Abissal é cor restrita: só runa, olho, projétil e órgão de inimigo.
 */
import { RAMPS } from '../_theme';
import { decal, noise, segmentDistance } from '../_surface';

const glow = RAMPS.abissal;
const c = 128;
const strokes: [number, number, number, number][] = [];
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2 + 0.2;
  const r0 = i % 2 ? 62 : 54;
  strokes.push([c + Math.cos(a) * r0, c + Math.sin(a) * r0, c + Math.cos(a) * 88, c + Math.sin(a) * 88]);
}
// Glifo central: um olho vertical cortado por uma barra torta.
strokes.push([c, c - 38, c - 14, c], [c - 14, c, c, c + 38], [c, c + 38, c + 14, c], [c + 14, c, c, c - 38], [c - 26, c + 10, c + 24, c - 8]);

export default decal(256, 256, (x, y) => {
  const r = Math.hypot(x - c, y - c);
  const broken = noise(x, y, 16, 16, 321, 256) < 0.22; // trechos gastos no chão
  let d = Math.min(Math.abs(r - 96), Math.abs(r - 104) + 1);
  for (const [ax, ay, bx, by] of strokes) d = Math.min(d, segmentDistance(x, y, ax, ay, bx, by));
  if (Math.hypot(x - c, y - c) < 5) d = 0; // pupila
  if (d < 1.6 && !broken) return { coverage: 1, color: d < 0.7 ? glow[3] : glow[2] };
  // Halo: dithering do ciano para o verde-escuro.
  if (d < 7) return { coverage: (7 - d) / 7 * (broken ? 0.5 : 1), color: d < 3.5 ? glow[1] : glow[0] };
  return null;
});
