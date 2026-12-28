/**
 * Chapa de ferro rebitada, com ferrugem escorrendo dos rebites.
 * Para: cano de gás, corpo da válvula, portão da cripta, vagonete. 256 px = 2 x 2 m, chapas de 1 x 0,5 m.
 */
import { rampPick } from '../../_masonry';
import { PALETTES as p, RAMPS } from '../../_theme';
import { hash, noise, surface } from '../../_surface';

const plateW = 128;
const plateH = 64;
const rivetStep = 16;
const iron = RAMPS.ferro;
const rust = RAMPS.ferrugem;

export default surface((x, y) => {
  const row = Math.floor(y / plateH);
  const shift = row % 2 ? plateW / 2 : 0;
  const px = (x + shift) % plateW;
  const py = y % plateH;
  const col = Math.floor((x + shift) / plateW) % 2;

  // Emenda entre chapas: 1 px escuro, chapa de cima sobreposta com realce.
  if (py === 0 || px === 0) return p.abismo1;
  if (py === 1) return iron[3];
  if (px === 1) return iron[2];
  if (py === plateH - 1 || px === plateW - 1) return iron[0];

  // Rebites: fileira a 5 px de cada emenda, um a cada 16 px.
  const rx = ((px - 8) % rivetStep + rivetStep) % rivetStep - rivetStep / 2;
  const nearTop = py - 5;
  const nearBottom = py - (plateH - 6);
  for (const dy of [nearTop, nearBottom]) {
    if (Math.abs(rx) <= 1 && Math.abs(dy) <= 1) {
      if (dy === -1 && rx <= 0) return iron[4];
      if (dy === 1 || rx === 1) return iron[1];
      return iron[3];
    }
  }
  const rxV = py % rivetStep - rivetStep / 2;
  for (const dx of [px - 5, px - (plateW - 6)]) {
    if (Math.abs(rxV) <= 1 && Math.abs(dx) <= 1) {
      if (rxV === -1 && dx <= 0) return iron[4];
      if (rxV === 1 || dx === 1) return iron[1];
      return iron[3];
    }
  }

  // Ferrugem descendo dos rebites de cima.
  const streak = noise(x, y, 64, 8, 731);
  const below = py - 7;
  const rivetId = Math.floor((px - 8 + rivetStep / 2) / rivetStep) + row * 37 + col * 11;
  if (hash(rivetId, 5, 78) < 0.4 && Math.abs(rx) <= (streak > 0.6 ? 1 : 0) && below > 0 && below < 6 + streak * 20) {
    const fade = below / (6 + streak * 20);
    return rampPick(rust, 0.75 - fade * 0.7, x, y);
  }

  // Manchas de oxidação e marcas de martelo.
  const patch = noise(x, y, 16, 16, 732);
  const hammer = noise(x, y, 40, 40, 733);
  if (patch > 0.8 && hammer > 0.45) return rampPick(rust, (patch - 0.8) * 2.5, x, y);
  const tone = (hash(row, col, 77) - 0.5) * 0.16;
  const edge = py < 4 ? 0.1 : py > plateH - 5 ? -0.12 : 0;
  const value = 0.42 + tone + (patch - 0.5) * 0.3 + (hammer - 0.5) * 0.16 + edge;
  return rampPick(iron.slice(0, 4), value, x, y);
});
