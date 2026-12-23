/** Notas musicais do bardo da praça: três quadros de 16 × 16 lado a lado (colcheia, semínima, duas colcheias). Final: T_FX_NotaMusical_01.png */
import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { PALETTES, RAMPS } from '../_theme';

// o = contorno, a = sombra, b = meio, c = brilho.
const CORES = { o: PALETTES.breu1, a: RAMPS.portal_ouro[1], b: RAMPS.portal_ouro[2], c: RAMPS.portal_ouro[3] };

const COLCHEIA = [
  '................',
  '......ooo.......',
  '......ocboo.....',
  '......ocbbbo....',
  '......ocoabbo...',
  '......oco.oabo..',
  '......oco..obo..',
  '......oco..obo..',
  '......oco.oao...',
  '...ooooco..o....',
  '..obccbbo.......',
  '.obccbbbo.......',
  '.obbbbbao.......',
  '.oabbbao........',
  '..ooooo.........',
  '................',
];
const SEMINIMA = [
  '................',
  '........ooo.....',
  '........oco.....',
  '........oco.....',
  '........oco.....',
  '........oco.....',
  '........oco.....',
  '........oco.....',
  '........oco.....',
  '.....ooooco.....',
  '....obccbbo.....',
  '...obccbbbo.....',
  '...obbbbbao.....',
  '...oabbbao......',
  '....ooooo.......',
  '................',
];
const DUPLA = [
  '................',
  '.......oooooooo.',
  '....ooocccccbbo.',
  '....occbbbbbbbo.',
  '....ocbooooocbo.',
  '....oco....oco..',
  '....oco....oco..',
  '....oco....oco..',
  '....oco....oco..',
  '.ooooco.ooooco..',
  'obccbboobccbbo..',
  'obbbbbaobbbbbo..',
  'oabbbaooabbbao..',
  '.oooooo.ooooo...',
  '................',
  '................',
];

export default defineAsset({
  width: 48,
  height: 16,
  scale: 1,
  antialiasing: 'none',
  render({ ctx }) {
    const pc = new PixelCanvas(48, 16);
    [COLCHEIA, SEMINIMA, DUPLA].forEach((m, i) => {
      if (m.length !== 16 || m.some((l) => l.length !== 16)) throw new Error(`Nota ${i}: a matriz precisa ter 16 × 16.`);
      pc.drawMatrix(m.map((l) => '.'.repeat(16 * i) + l), CORES);
    });
    pc.render(ctx);
  },
});
