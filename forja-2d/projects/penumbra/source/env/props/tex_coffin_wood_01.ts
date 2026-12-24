/**
 * Tábuas de caixão (1890), com pregos de ferro nas emendas.
 * Para: pilha de caixões, tampa de caixão, caixotes. 256 px = 2 x 2 m, tábuas de 25 cm na horizontal.
 */
import { rampPick } from '../../_masonry';
import { PALETTES as p, RAMPS } from '../../_theme';
import { TILE, hash, noise, surface, wrapDelta } from '../../_surface';

const plankH = 32;
const planks = TILE / plankH;
const wood = RAMPS.madeira;
const iron = RAMPS.ferro;

/** Emendas de topo: cada tábua tem 1 ou 2 cortes em x, fixos por semente. */
const joints: number[][] = Array.from({ length: planks }, (_, row) => {
  const first = Math.floor(hash(row, 1, 71) * TILE);
  return hash(row, 2, 71) > 0.45 ? [first, (first + 96 + Math.floor(hash(row, 3, 71) * 48)) % TILE] : [first];
});

export default surface((x, y) => {
  const row = Math.floor(y / plankH);
  const ly = y - row * plankH;
  const rowJoints = joints[row];

  // Junta entre tábuas: 2 px escuros, borda de cima clara (a luz vem de cima).
  if (ly === 0) return p.abismo1;
  if (ly === plankH - 1) return wood[0];

  let jointDist = 99;
  let jointX = 0;
  for (const jx of rowJoints) {
    const d = wrapDelta(x, jx);
    if (Math.abs(d) < Math.abs(jointDist)) {
      jointDist = d;
      jointX = jx;
    }
  }
  if (Math.abs(jointDist) < 1) return p.abismo1;

  // Pregos: dois por lado da emenda, cabeça 3 x 3 com realce em cima.
  for (const side of [-5, 5]) {
    for (const ny of [7, plankH - 8]) {
      const dx = wrapDelta(x, jointX + side);
      const dy = ly - ny;
      if (Math.abs(dx) <= 1 && Math.abs(dy) <= 1) {
        if (dy === -1 && dx <= 0) return iron[3];
        if (dy === 1 || dx === 1) return iron[0];
        return iron[2];
      }
      // Ferrugem escorrendo abaixo do prego.
      if (Math.abs(dx) <= 1 && dy > 1 && dy < 7 && noise(x, y, 64, 32, 412) > 0.55 - dy * 0.03) {
        return RAMPS.ferrugem[dy < 4 ? 1 : 0];
      }
    }
  }

  // Veio da madeira: ruído esticado no x, cada tábua com tom próprio.
  const plankTone = (hash(row, 9, 33) - 0.5) * 0.22;
  const grain = noise(x, y + row * 7, 12, 96, 551);
  const fine = noise(x, y, 48, 128, 552);
  const wear = noise(x, y, 8, 8, 553);
  const edgeShade = ly < 3 ? 0.12 : ly > plankH - 5 ? -0.14 : 0;
  const nearJoint = Math.abs(jointDist) < 4 ? -0.12 : 0;
  // Racha comprida ao longo do veio.
  if (grain > 0.8 && fine < 0.3) return wood[0];
  const value = 0.42 + plankTone + (grain - 0.5) * 0.45 + (fine - 0.5) * 0.18 + (wear - 0.5) * 0.25 + edgeShade + nearJoint;
  return rampPick(wood, value, x, y);
});
