/** Tufo de grama seca 01: leque aberto e largo. Final: T_Decal_GrassTuft_01.png */
import { defineAsset } from '@core';
import { RULES } from '../_theme';
import { desenharTufo } from './_grass';

const MATRIZ = [
  '................',
  '.......d........',
  '..c....d....d...',
  '..c...cd....c...',
  '...c..c.c..c....',
  '.d.c..c.c..c..c.',
  '.c.bc.b.c.cb.c..',
  '.c.b.cb.cb.b.c..',
  '..cb.bb.bb.bcb..',
  '..bb.bb.bbcb.b..',
  '...bbab.bb.bb...',
  '...babbabbabb...',
  '....abbabbaba...',
  '....aabaabaa....',
  '.....aaaaaaa....',
  '.....aaaaaa.....',
];

export default defineAsset({
  width: RULES.tufo,
  height: RULES.tufo,
  scale: 1,
  antialiasing: 'none',
  render({ ctx }) {
    desenharTufo(MATRIZ).render(ctx);
  },
});
