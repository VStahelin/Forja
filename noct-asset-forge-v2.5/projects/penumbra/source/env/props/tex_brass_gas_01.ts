/**
 * Latão da Era do Gás: chapa escovada na horizontal, colarinho a cada 1 m, oxidação nos vincos.
 * Para: manômetro, válvula, lampião a gás, ferragens do candelabro. 256 px = 2 x 2 m.
 * O eixo x dá a volta no cano (U), as faixas ficam em y.
 */
import { rampPick } from '../../_masonry';
import { PALETTES as p, RAMPS } from '../../_theme';
import { noise, surface } from '../../_surface';

const brass = RAMPS.latao;
const patina = RAMPS.pedra_verde;

export default surface((x, y) => {
  const band = y % 128;

  // Colarinho: 10 px em relevo com junta escura dos dois lados.
  if (band === 0 || band === 13) return p.abismo1;
  if (band >= 1 && band <= 12) {
    if (band === 1 || band === 2) return brass[4];
    if (band === 12) return brass[1];
    // Parafusos do colarinho a cada 32 px.
    const bx = x % 32;
    if (band >= 5 && band <= 8 && bx >= 14 && bx <= 17) return band === 5 ? brass[4] : bx === 17 || band === 8 ? brass[0] : brass[2];
    return rampPick(brass, 0.62 + (noise(x, y, 32, 2, 801) - 0.5) * 0.3, x, y);
  }

  // Oxidação verde nos vincos logo abaixo e acima do colarinho.
  const crevice = band < 20 ? 20 - band : band > 122 ? band - 122 : 0;
  const grime = noise(x, y, 16, 8, 802);
  if (crevice > 0 && grime * crevice > 2.4) return rampPick(patina, 0.25 + grime * 0.45, x, y);

  // Escovado: riscos horizontais finos, manchas de embaçamento largas.
  const brushed = noise(x, y, 4, 96, 803);
  const tarnish = noise(x, y, 10, 8, 804);
  const value = 0.4 + (brushed - 0.5) * 0.22 - (tarnish - 0.5) * 0.4;
  return rampPick(brass, value, x, y);
});
