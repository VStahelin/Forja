/**
 * Pedra entalhada da cripta: painéis rebaixados de 1 m com moldura, marcas de cinzel e musgo no fundo.
 * Para: sarcófago, pedestal da estátua, pia batismal. 256 px = 2 x 2 m.
 */
import { rampPick } from '../../_masonry';
import { PALETTES as p, RAMPS } from '../../_theme';
import { noise, surface } from '../../_surface';

const stone = RAMPS.pedra;
const moss = RAMPS.musgo;
const panel = 128;
const frame = 12;

export default surface((x, y) => {
  const px = x % panel;
  const py = y % panel;
  const grain = noise(x, y, 24, 24, 601);
  const big = noise(x, y, 4, 4, 602);
  const chisel = noise(x, y, 64, 16, 603);

  // Rachaduras finas.
  const crackLine = Math.abs(noise(x, y, 6, 16, 604) - 0.5);
  if (crackLine < 0.01 && big > 0.68) return p.abismo1;

  const inFrame = px < frame || py < frame || px >= panel - frame || py >= panel - frame;
  if (!inFrame) {
    // Chanfro do rebaixo: luz em cima e à esquerda, sombra embaixo e à direita.
    const top = py - frame;
    const left = px - frame;
    const bottom = panel - frame - 1 - py;
    const right = panel - frame - 1 - px;
    const edge = Math.min(top, left, bottom, right);
    if (edge === 0) return top === 0 || left === 0 ? stone[0] : stone[3];
    if (edge === 1) return top === 1 || left === 1 ? stone[1] : stone[2];
    // Musgo junta no canto de baixo do painel.
    if (bottom < 8 && big * (8 - bottom) > 3.2) return rampPick(moss, 0.2 + grain * 0.5, x, y);
    const value = 0.32 + (grain - 0.5) * 0.3 + (big - 0.5) * 0.3 + (chisel - 0.5) * 0.18;
    return rampPick(stone.slice(0, 4), value, x, y);
  }

  // Moldura: superfície alta, mais clara e polida pelo tempo.
  if (px === 0 || py === 0) return stone[0];
  if (py === 1) return stone[4];
  const value = 0.55 + (grain - 0.5) * 0.25 + (big - 0.5) * 0.3;
  return rampPick(stone, value, x, y);
});
