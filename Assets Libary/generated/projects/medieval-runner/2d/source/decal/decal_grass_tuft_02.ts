/** Tufo de grama seca 02: alto e estreito, inclinado pelo vento. Final: T_Decal_GrassTuft_02.png */
import { defineAsset } from '@core';
import { RULES } from '../_theme';
import { desenharTufo } from './_grass';

const MATRIZ = [
  '...........d....',
  '..........d.....',
  '....d.....c.....',
  '.....d...c...c..',
  '.....c...c..c...',
  '......c.c..c....',
  '......c.c..c....',
  '...c..bcb.c.....',
  '....c.b.bcb.....',
  '....cbb.bb......',
  '.....bbcbb......',
  '.....bbbab......',
  '......abab......',
  '......abaa......',
  '.....aaaaa......',
  '.....aaaa.......',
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
