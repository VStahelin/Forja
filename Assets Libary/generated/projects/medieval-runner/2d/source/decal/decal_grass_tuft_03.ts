/** Tufo de grama seca 03: touceira baixa e larga, lâminas caídas e uma espiga. Final: T_Decal_GrassTuft_03.png */
import { defineAsset } from '@core';
import { RULES } from '../_theme';
import { desenharTufo } from './_grass';

const MATRIZ = [
  '................',
  '................',
  '................',
  '................',
  '.........dd.....',
  '........dc......',
  '...d....c.......',
  '..c.c..c....d...',
  '.c...c.c...c.c..',
  '.c..cb.bc.c...c.',
  '...cb.bb.bcb....',
  '..cbb.bbbb.bc...',
  '.cbabbabbabbbc..',
  '..aabaabaabaa...',
  '..aaaaaaaaaaa...',
  '...aaaaaaaaa....',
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
