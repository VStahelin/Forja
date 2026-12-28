/**
 * Tecido da Ordem (sarja azul-noite), com dobras largas e trama gasta.
 * Para: mortalha da estátua, pano sobre caixão, estandarte. 256 px = 2 x 2 m.
 */
import { rampPick } from '../../_masonry';
import { RAMPS } from '../../_theme';
import { noise, surface } from '../../_surface';

const cloth = RAMPS.noite;

export default surface((x, y) => {
  // Sarja: diagonal de 4 px.
  const twill = ((x + y) % 4) < 2 ? 0.06 : -0.06;
  // Dobras: ondas verticais largas, levemente tortas.
  const sway = noise(x, y, 4, 6, 901);
  const fold = Math.sin((x / 256) * Math.PI * 2 * 5 + sway * 3.2);
  // Desgaste: trama aberta onde o pano roçou.
  const wear = noise(x, y, 10, 10, 902);
  const thread = noise(x, y, 64, 64, 903);
  if (wear > 0.76 && thread > 0.66) return cloth[1];
  const value = 0.36 + fold * 0.2 + twill + (wear - 0.5) * 0.3 + (thread - 0.5) * 0.1;
  return rampPick(cloth, value, x, y);
});
