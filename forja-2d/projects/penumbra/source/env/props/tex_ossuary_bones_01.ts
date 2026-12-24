/**
 * Parede de ossário: fileiras de crânios intercaladas com duas fileiras de pontas de fêmur.
 * Para: estante de ossário, nichos de parede, catacumbas. 256 px = 2 x 2 m (crânio de ~25 cm).
 */
import { rampPick } from '../../_masonry';
import { PALETTES as p, RAMPS } from '../../_theme';
import { hash, noise, surface } from '../../_surface';

const bone = RAMPS.osso;
const unit = 64;
const skullW = 32;
const endStep = 16;

function skull(x: number, y: number, lx: number, ly: number, id: number): string | null {
  const jitter = Math.floor(hash(id, 1, 41) * 5) - 2;
  const u = lx - 16 - jitter;
  const v = ly - 15;
  const cranium = (u / 13) ** 2 + (v / 12) ** 2 < 1 && v <= 5;
  const jaw = Math.abs(u) <= 8 - Math.max(0, v - 9) && v > 3 && v <= 13;
  if (!cranium && !jaw) return null;
  const tone = (hash(id, 2, 41) - 0.5) * 0.3;
  // Órbitas e nariz no escuro.
  if ((Math.abs(u) - 5) ** 2 / 12 + (v - 2) ** 2 / 8 < 1) return (v < 2 ? p.abismo0 : p.abismo1);
  if (Math.abs(u) <= 1 - Math.floor((8 - v) / 2) + 1 && v >= 6 && v <= 8) return p.abismo1;
  // Dentes: linha de cima e de baixo com separação.
  if (v >= 10 && v <= 12 && Math.abs(u) <= 6) {
    if (v === 11 || u % 2 === 0) return bone[1];
    return bone[3];
  }
  // Contorno e luz de cima-esquerda.
  const rim = (u / 13) ** 2 + (v / 12) ** 2 > 0.8 && v < 4;
  const light = 0.62 + tone - v * 0.018 - u * 0.012 + (noise(x, y, 32, 32, 501) - 0.5) * 0.2;
  if (rim) return v < -6 && u < 2 ? bone[4] : bone[1];
  return rampPick(bone, light, x, y);
}

function boneEnd(x: number, y: number, ly: number, rowId: number): string {
  const offset = rowId % 2 ? endStep / 2 : 0;
  const col = Math.floor((x + offset) / endStep);
  const id = rowId * 64 + col;
  const jx = hash(id, 1, 43) * 2 - 1;
  const jy = hash(id, 2, 43) * 2 - 1;
  const u = ((x + offset) % endStep) - 7.5 - jx;
  const v = ly - 7.5 - jy;
  const r = Math.hypot(u, v * 1.08);
  if (r > 7.2) return r > 7.8 ? p.abismo0 : p.abismo1;
  const tone = (hash(id, 3, 43) - 0.5) * 0.4;
  // Cabeça do fêmur: dois lobos (côndilos) e o miolo poroso.
  if (r < 2.2) return hash(id, 4, 43) > 0.5 ? bone[0] : bone[1];
  if (r > 6) return u + v < -2 ? bone[3] : bone[0];
  const value = 0.55 + tone - (u + v) * 0.03 + (noise(x, y, 64, 64, 502) - 0.5) * 0.22;
  return rampPick(bone, value, x, y);
}

export default surface((x, y) => {
  const unitRow = Math.floor(y / unit);
  const ly = y % unit;
  if (ly < skullW) {
    const id = unitRow * 16 + Math.floor(x / skullW);
    const s = skull(x, y, x % skullW, ly, id);
    if (s) return s;
    // Fundo entre os crânios: sombra funda com pó de osso.
    return noise(x, y, 64, 64, 503) > 0.7 ? RAMPS.pedra[0] : p.abismo0;
  }
  const sub = ly - skullW;
  return boneEnd(x, y, sub % endStep, unitRow * 2 + Math.floor(sub / endStep));
});
