/**
 * Moldura da tela de escolha (cabeçalho, barra de dica, seta e brilho de seleção).
 * Referência: Medieval Runner Battle/docs/Imagens referencia/Escolha de upgrade.jpeg (1 px = 6,94 px da imagem).
 */
import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { comAlpha } from '../_theme';
import { hash, CW, CH, OX, OY, W, H } from './_parts';

const BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]];
const S = { out: '#0f1216', hi: '#717a82', mid: '#4b5058', lo: '#363a41', dark: '#181a1f' };
const STEEL = { hi: '#9aa1a9', mid: '#686e76', lo: '#454a52', k: '#101418' };
const GOLD = { hi: '#c9a45e', mid: '#8a6a40', lo: '#5e4527', k: '#1d1a17', rivet: '#e0c48a', pit: '#3a2a18' };
const PANEL = { base: '#1e2932', dither: '#172028' };

export const BANNER = { w: 216, h: 34, x0: 7, x1: 209, y0: 13, y1: 33 };

function sized(w: number, h: number, draw: (c: PixelCanvas) => void, alpha = false) {
  return defineAsset({ width: w, height: h, scale: 1, antialiasing: alpha ? 'native' : 'none',
    render({ ctx }) { const c = new PixelCanvas(w, h); draw(c); c.render(ctx); } });
}

// ---------------------------------------------------------------- Cabeçalho
export const bannerPanel = () => sized(BANNER.w, BANNER.h, c => {
  const { x0, x1, y0, y1 } = BANNER;
  for (let y = y0 + 3; y <= y1 - 3; y++) for (let x = x0 + 4; x <= x1 - 3; x++) {
    const dx = Math.min(x - x0 - 4, x1 - 3 - x), dy = Math.min(y - y0 - 3, y1 - 3 - y);
    const t = Math.max(1 - dx / 10, 1 - dy / 2.2, 0.06);
    const d = (x + y) % 2 === 0 && t > BAYER[y & 3][x & 3] / 16;
    c.set(x, y, d ? PANEL.dither : PANEL.base);
  }
});

function plate(c: PixelCanvas, x: number, y: number) {
  for (let j = 0; j < 5; j++) for (let i = 0; i < 4; i++) {
    const col = j === 0 || i === 0 ? GOLD.hi : j === 4 || i === 3 ? GOLD.lo : GOLD.mid;
    c.set(x + i, y + j, col);
  }
  c.set(x + 1, y + 2, GOLD.rivet); c.set(x + 2, y + 2, GOLD.pit); c.set(x + 1, y + 3, GOLD.pit);
  for (let j = -1; j <= 5; j++) { c.set(x - 1, y + j, GOLD.k); c.set(x + 4, y + j, GOLD.k); }
  for (let i = -1; i <= 4; i++) { c.set(x + i, y - 1, GOLD.k); c.set(x + i, y + 5, GOLD.k); }
}

function finial(c: PixelCanvas, tipX: number, dir: 1 | -1, cy: number) {
  // ponta de seta de aço apontando para fora
  for (let i = 0; i <= 4; i++) {
    const half = Math.min(i, 3);
    for (let j = -half; j <= half; j++) {
      const col = j === -half ? STEEL.mid : j === half ? STEEL.k : STEEL.lo;
      c.set(tipX + dir * i, cy + j, col);
    }
  }
  c.set(tipX - dir, cy, STEEL.k);
}

export const bannerFrame = () => sized(BANNER.w, BANNER.h, c => {
  const { x0, x1, y0, y1 } = BANNER;
  for (let x = x0; x <= x1; x++) {
    c.set(x, y0 - 1, S.out);
    c.set(x, y0, hash(x, 1, 9) < 0.1 ? S.mid : S.hi); c.set(x, y0 + 1, S.mid); c.set(x, y0 + 2, S.dark);
    c.set(x, y1 - 2, hash(x, 2, 9) < 0.1 ? S.mid : S.hi); c.set(x, y1 - 1, S.mid); c.set(x, y1, S.dark);
  }
  for (let y = y0; y <= y1; y++) {
    c.set(x0, y, S.dark); c.set(x0 + 1, y, S.hi); c.set(x0 + 2, y, S.mid); c.set(x0 + 3, y, S.dark);
    c.set(x1 - 3, y, S.dark); c.set(x1 - 2, y, S.hi); c.set(x1 - 1, y, S.mid); c.set(x1, y, S.dark);
  }
  plate(c, x0, y0 - 1); plate(c, x0, y1 - 4); plate(c, x1 - 3, y0 - 1); plate(c, x1 - 3, y1 - 4);
  const cy = Math.round((y0 + y1) / 2);
  finial(c, x0 - 4, 1, cy); finial(c, x1 + 4, -1, cy);
});

export const bannerCrest = () => sized(BANNER.w, BANNER.h, c => {
  const cx = 108, base = BANNER.y0 - 1;
  const { hi, mid, lo, k } = STEEL;
  // ponta central
  c.set(cx, base - 11, k); c.set(cx, base - 10, hi); c.set(cx - 1, base - 9, mid); c.set(cx, base - 9, hi); c.set(cx + 1, base - 9, lo);
  for (let y = base - 8; y < base; y++) { c.set(cx, y, y < base - 5 ? mid : lo); c.set(cx - 1, y, k); c.set(cx + 1, y, k); }
  // braços em arco, espelhados: sobem da voluta da ponta até a ponta central
  for (const s of [-1, 1]) {
    const X = (u: number) => cx + s * u;
    for (let u = 3; u <= 29; u++) {
      const y = base - 8 + Math.round((u - 3) * 6 / 26);
      c.set(X(u), y - 1, k); c.set(X(u), y, u % 9 === 4 ? mid : hi); c.set(X(u), y + 1, lo); c.set(X(u), y + 2, k);
    }
    // voluta interna em S, logo abaixo do arco perto da ponta
    for (const [u, dy, col] of [[3, -5, k], [4, -5, mid], [5, -5, hi], [6, -4, hi], [6, -3, mid], [5, -2, lo], [4, -2, k], [4, -3, mid], [7, -2, k], [7, -1, lo], [8, -1, mid], [9, -1, k]] as [number, number, string][]) c.set(X(u), base + dy, col);
    // voluta da ponta: anel que fecha sobre a barra
    for (const [u, dy, col] of [[30, -3, k], [31, -4, k], [32, -4, hi], [33, -4, hi], [34, -3, mid], [34, -2, lo], [33, -1, lo], [32, -1, mid], [31, -2, k], [32, -2, k], [33, -2, lo], [30, -1, k], [29, 0, lo], [30, 0, mid]] as [number, number, string][]) c.set(X(u), base + dy, col);
  }
});

// ---------------------------------------------------------------- Barra de dica
export const HINT = { w: 154, h: 21 };
export const hintBar = () => sized(HINT.w, HINT.h, c => {
  const x0 = 4, x1 = HINT.w - 5, fade = 16;
  for (let x = x0; x <= x1; x++) {
    const e = Math.min(x - x0, x1 - x) / fade; // 0 na ponta, 1 no meio
    for (let y = 3; y <= 18; y++) {
      const line = y === 3 || y === 18;
      if (e < 1 && BAYER[y & 3][x & 3] / 16 >= e) continue;
      c.set(x, y, line ? comAlpha('#5f6669', 230) : comAlpha('#18202a', 222));
    }
  }
}, true);

// ---------------------------------------------------------------- Seleção
export const CURSOR = { w: 11, h: 13 };
export const cursor = () => sized(CURSOR.w, CURSOR.h, c => {
  const K = '#2a1a0c', L = '#f3d58a', G = '#d1a24f', M = '#8a6127';
  // seta apontando para a direita, com cabo curto
  for (let i = 0; i <= 5; i++) for (let j = -(5 - i); j <= 5 - i; j++) {
    const y = 6 + j, x = 4 + i;
    c.set(x, y, j < 0 ? L : j === 0 ? G : M);
  }
  for (const y of [5, 6, 7]) { c.set(1, y, y === 5 ? L : y === 6 ? G : M); c.set(2, y, y === 5 ? L : G); }
  c.addOutline(K);
});

/** Brilho dourado de carta selecionada; mesma tela das camadas da carta. */
export const selectGlow = () => sized(CW, CH, c => {
  const A = [0, 200, 120, 80, 52, 30, 16];
  for (let y = -OY; y < CH - OY; y++) for (let x = -OX; x < CW - OX; x++) {
    const dx = x < 0 ? -x : x >= W ? x - W + 1 : 0;
    const dy = y < -1 ? -1 - y : y > H ? y - H : 0;
    if (!dx && !dy) continue;
    const d = Math.hypot(dx, dy), k = Math.floor(d - 0.5);
    if (k < 0 || k >= A.length) continue;
    const b = BAYER[(y + 64) & 3][(x + 64) & 3] / 16;
    const a = k >= 2 && d - 0.5 - k > b ? (A[k + 1] ?? 0) : A[k];
    if (a) c.set(OX + x, OY + y, comAlpha('#ffc75a', a));
  }
}, true);
