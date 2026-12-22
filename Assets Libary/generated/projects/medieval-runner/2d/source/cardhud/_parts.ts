/**
 * Cartas de escolha de habilidade (cardhud).
 * Referência: Medieval Runner Battle/docs/Imagens referencia/Escolha de upgrade style sheet.jpeg
 * Cada camada é um PNG do mesmo tamanho (CW x CH). A carta ocupa 74 x 107 px a partir de (OX, OY).
 * As camadas são empilhadas na ordem: Glow, Panel, Border, Plates, Gems, Extra, SlotFrame, SlotBg, ícone.
 */
import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { PALETTES as P, comAlpha } from '../_theme';

export const CW = 90, CH = 124, OX = 8, OY = 8, W = 74, H = 107;
/** Caixa da moldura do ícone, relativa à carta. */
export const SLOT = { x: 20, y: 21, w: 35, h: 36 };
/** Área interna do ícone (onde entram SlotBg e o ícone 26 x 27). */
export const ICON = { x: SLOT.x + 4, y: SLOT.y + 4, w: SLOT.w - 8, h: SLOT.h - 8 };

export type Rarity = 'Comum' | 'Incomum' | 'Raro' | 'Epico' | 'Lendario';

interface Ramp {
  out: string; hi: string; mid: string; lo: string; gap: string; inner: string;
  panel: string; dither: string;
  plateHi: string; plate: string; plateLo: string; plateEdge: string;
  gemRing: string; gem: string; gemHi: string;
  slotHi: string; slotMid: string; slotLo: string; slotDark: string;
  bg0: string; bg1: string; bg2: string; bg3: string;
  glow: string | null; glowAlpha: number[];
}

export const RAMPS: Record<Rarity, Ramp> = {
  Comum: {
    out: '#15161a', hi: '#7e7f83', mid: '#57585c', lo: '#4c4d51', gap: '#1d2027', inner: '#4b4f56',
    panel: '#30373d', dither: '#252b32',
    plateHi: '#8c8d90', plate: '#626264', plateLo: '#4f5051', plateEdge: '#2e3034',
    gemRing: '#3a3b3f', gem: '#7c7c80', gemHi: '#b4b3b7',
    slotHi: '#a6a7ab', slotMid: '#6c6d71', slotLo: '#4e4f53', slotDark: '#1d1f25',
    bg0: '#252c33', bg1: '#2f383f', bg2: '#3c474e', bg3: '#4a585e',
    glow: null, glowAlpha: [],
  },
  Incomum: {
    out: '#191a15', hi: '#a89071', mid: '#625042', lo: '#4c3f34', gap: '#252322', inner: '#496143',
    panel: '#303e31', dither: '#263228',
    plateHi: '#a89a7c', plate: '#7a684e', plateLo: '#615241', plateEdge: '#3a3027',
    gemRing: '#3a3227', gem: '#5f8f4c', gemHi: '#b9d394',
    slotHi: '#a88e6c', slotMid: '#6e5948', slotLo: '#54463a', slotDark: '#1e2324',
    bg0: '#1c2a1f', bg1: '#24382a', bg2: '#2f4a34', bg3: '#3d6040',
    glow: '#4f8f3e', glowAlpha: [0, 127, 91, 64, 42, 24],
  },
  Raro: {
    out: '#161b24', hi: '#a8bdcf', mid: '#677888', lo: '#56646f', gap: '#1c242d', inner: '#3e5f7f',
    panel: '#22374a', dither: '#1a2b3b',
    plateHi: '#c0d0dd', plate: '#8a98a3', plateLo: '#6d7b86', plateEdge: '#38434f',
    gemRing: '#2c3a52', gem: '#4f88c4', gemHi: '#c9e8fc',
    slotHi: '#b8cad8', slotMid: '#818d9c', slotLo: '#5f6b78', slotDark: '#1b1f2f',
    bg0: '#141c3a', bg1: '#1a2650', bg2: '#22336a', bg3: '#2d4586',
    glow: '#3f7ec4', glowAlpha: [0, 92, 78, 53, 37, 25],
  },
  Epico: {
    out: '#18151f', hi: '#8f92a0', mid: '#575560', lo: '#47464f', gap: '#1e1e2a', inner: '#523369',
    panel: '#2f273f', dither: '#241e31',
    plateHi: '#a0a4ae', plate: '#6a6973', plateLo: '#53525d', plateEdge: '#2c2a36',
    gemRing: '#3a2a52', gem: '#9b4fd2', gemHi: '#e29cfa',
    slotHi: '#a2a4b1', slotMid: '#706b7e', slotLo: '#55516a', slotDark: '#211c30',
    bg0: '#1c1430', bg1: '#2a1b48', bg2: '#3d2468', bg3: '#57338e',
    glow: '#9a44d4', glowAlpha: [0, 190, 100, 74, 54, 38, 22],
  },
  Lendario: {
    out: '#24160b', hi: '#fcd46d', mid: '#b2722d', lo: '#8c5823', gap: '#452510', inner: '#6b502e',
    panel: '#473622', dither: '#38291a',
    plateHi: '#f6e489', plate: '#c78a3c', plateLo: '#a5692b', plateEdge: '#5a3414',
    gemRing: '#7a4a18', gem: '#d89c3e', gemHi: '#fff5a6',
    slotHi: '#f4ca66', slotMid: '#c5873e', slotLo: '#94591f', slotDark: '#3a1e1b',
    bg0: '#4a1408', bg1: '#7a240c', bg2: '#b4421a', bg3: '#e9782a',
    glow: '#f0a63a', glowAlpha: [0, 171, 75, 56, 38, 24],
  },
};

/** Hash inteiro determinístico para desgaste. */
export function hash(x: number, y: number, s = 0): number {
  let h = (x * 374761393 + y * 668265263 + s * 2147483647) | 0;
  h = (h ^ (h >>> 13)) * 1274126177 | 0;
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

export function layer(draw: (c: PixelCanvas) => void, alpha = false) {
  return defineAsset({
    width: CW, height: CH, scale: 1, antialiasing: alpha ? 'native' : 'none',
    render({ ctx }) { const c = new PixelCanvas(CW, CH); draw(c); c.render(ctx); },
  });
}

/** Desenha na carta: coordenadas relativas ao canto da carta. */
function put(c: PixelCanvas, x: number, y: number, col: string | null) {
  if (col) c.set(OX + x, OY + y, col);
}

// ---------------------------------------------------------------- Painel
const BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]];
export function panel(c: PixelCanvas, r: Rarity) {
  const R = RAMPS[r];
  const x0 = 4, y0 = 5, x1 = W - 6, y1 = H - 6;
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const dx = Math.min(x - x0, x1 - x), dy = Math.min(y - y0, y1 - y);
    // Vinheta em xadrez: mancha triangular nos cantos e faixa fina que some ao longo das bordas.
    const corner = Math.max(0, 1 - (dx + dy) / 22);
    const edgeX = Math.max(0, 1 - dx / 2.5) * (0.35 + 0.65 * Math.max(0, 1 - dy / 40));
    const edgeY = Math.max(0, 1 - dy / 3.5) * (0.35 + 0.65 * Math.max(0, 1 - dx / 30));
    const t = Math.max(corner * 1.25, edgeX, edgeY);
    let col = R.panel;
    if ((x + y) % 2 === 0 && t > BAYER[y & 3][x & 3] / 16 + 0.03) col = R.dither;
    put(c, x, y, col);
  }
}

// ---------------------------------------------------------------- Moldura (barras + linha interna)
export function border(c: PixelCanvas, r: Rarity) {
  const R = RAMPS[r];
  const wear = (x: number, y: number, col: string, alt: string) => hash(x, y, 7) < 0.12 ? alt : col;
  // contorno escuro externo
  for (let x = 0; x < W; x++) { put(c, x, -1, R.out); put(c, x, H, R.out); }
  for (let y = 0; y < H; y++) { put(c, -1, y, R.out); put(c, W, y, R.out); }
  // barras horizontais
  for (let x = 0; x < W; x++) {
    put(c, x, 0, wear(x, 0, R.hi, R.mid)); put(c, x, 1, R.mid); put(c, x, 2, wear(x, 2, R.lo, R.mid));
    put(c, x, H - 3, wear(x, H - 3, R.hi, R.mid)); put(c, x, H - 2, R.mid); put(c, x, H - 1, R.lo);
  }
  // barras verticais: 2 px à esquerda (claro, médio) e 3 px à direita (claro, médio, escuro)
  for (let y = 0; y < H; y++) {
    put(c, 0, y, wear(0, y, R.hi, R.mid)); put(c, 1, y, R.mid);
    put(c, W - 3, y, wear(W - 3, y, R.hi, R.mid)); put(c, W - 2, y, R.mid); put(c, W - 1, y, R.lo);
  }
  // sulco escuro e linha interna
  for (let x = 2; x < W - 3; x++) { put(c, x, 3, R.gap); put(c, x, H - 4, R.gap); }
  for (let y = 3; y < H - 3; y++) { put(c, 2, y, R.gap); put(c, W - 4, y, R.gap); }
  for (let x = 3; x < W - 4; x++) { put(c, x, 4, R.inner); put(c, x, H - 5, R.inner); }
  for (let y = 4; y < H - 4; y++) { put(c, 3, y, R.inner); put(c, W - 5, y, R.inner); }
}

// ---------------------------------------------------------------- Placas dos cantos
/** Placa do canto superior esquerdo em coordenadas locais (0..10); espelhada para os demais. */
function plateCell(x: number, y: number, R: Ramp): string | null {
  // y local 0..10 corresponde a y da carta -1..9
  const maxX = y <= 2 ? 10 : 12 - y;
  if (x > maxX) return null;
  if (x === maxX && y >= 3) return R.plateEdge;
  if (y === 0) return R.plateHi;
  if (x === 0) return y > 7 ? R.plate : R.plateHi;
  if (x === maxX && y <= 2) return R.plateHi;
  if (y >= 7 && x <= 3) return R.plateLo;
  return hash(x, y, 3) < 0.15 ? R.plateLo : R.plate;
}

export function plates(c: PixelCanvas, r: Rarity) {
  const R = RAMPS[r];
  for (let ly = 0; ly <= 10; ly++) for (let lx = 0; lx <= 10; lx++) {
    const col = plateCell(lx, ly, R);
    if (!col) continue;
    const y = ly - 1;
    put(c, lx, y, col);                 // sup. esq.
    put(c, W - 1 - lx, y, col);         // sup. dir.
    put(c, lx, H - 1 - y, col);         // inf. esq.
    put(c, W - 1 - lx, H - 1 - y, col); // inf. dir.
  }
  // contorno escuro em volta das placas
  for (const [px, py, sx, sy] of [[0, -1, 1, 1], [W - 1, -1, -1, 1], [0, H, 1, -1], [W - 1, H, -1, -1]]) {
    for (let i = -1; i <= 11; i++) { put(c, px + sx * i, py - sy, R.out); put(c, px - sx, py + sy * i, R.out); }
  }
}

// ---------------------------------------------------------------- Gemas / rebites
export function gems(c: PixelCanvas, r: Rarity) {
  const R = RAMPS[r];
  const g = (cx: number, cy: number, mx: number, my: number) => {
    // 4 x 4 arredondado: anel, núcleo 2 x 2 com brilho no canto superior esquerdo
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
      if ((i === 0 || i === 3) && (j === 0 || j === 3)) continue;
      const ring = i === 0 || i === 3 || j === 0 || j === 3;
      const col = ring ? R.gemRing : (i === 1 && j === 1 ? R.gemHi : R.gem);
      put(c, mx > 0 ? cx + i : cx - i, my > 0 ? cy + j : cy - j, col);
    }
  };
  g(1, 1, 1, 1); g(W - 2, 1, -1, 1); g(1, H - 2, 1, -1); g(W - 2, H - 2, -1, -1);
}

// ---------------------------------------------------------------- Moldura do ícone
export function slotFrame(c: PixelCanvas, r: Rarity) {
  const R = RAMPS[r];
  const { x: sx, y: sy, w, h } = SLOT;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const d = Math.min(i, j, w - 1 - i, h - 1 - j);
    if (d > 3) continue;
    const topLeft = i <= j ? (i < w - 1 - j) : (j < h - 1 - i);
    const onTL = Math.min(i, j) === d && (i === d ? true : j === d) && (i - d < w - 2 * d - 1 || j === d);
    let col: string;
    if (d === 0) col = R.slotDark;
    else if (d === 1) col = (i === 1 || j === 1) && i < w - 2 && j < h - 2 ? (hash(i, j, 5) < 0.2 ? R.slotMid : R.slotHi) : R.slotMid;
    else if (d === 2) col = (i === 2 || j === 2) && i < w - 3 && j < h - 3 ? R.slotMid : R.slotLo;
    else col = R.slotDark;
    void topLeft; void onTL;
    put(c, sx + i, sy + j, col);
  }
  // sombra projetada para dentro do painel
  for (let i = 1; i <= w; i++) put(c, sx + i, sy + h, R.gap);
  for (let j = 1; j <= h; j++) put(c, sx + w, sy + j, R.gap);
}

export function slotBg(c: PixelCanvas, r: Rarity) {
  const R = RAMPS[r];
  const { x: ix, y: iy, w, h } = ICON;
  const cx = (w - 1) / 2, cy = (h - 1) / 2;
  const ramp = [R.bg0, R.bg1, R.bg2, R.bg3];
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const d = Math.hypot((i - cx) / (w / 2), (j - cy) / (h / 2));
    const v = Math.max(0, Math.min(3, (1.15 - d) * 3.2));
    const b = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]][j & 3][i & 3] / 16;
    const k = Math.min(3, Math.floor(v + b * 0.9));
    put(c, ix + i, iy + j, ramp[k]);
  }
}

// ---------------------------------------------------------------- Brilho externo
export function glow(c: PixelCanvas, r: Rarity) {
  const R = RAMPS[r];
  if (!R.glow) return;
  const A = R.glowAlpha;
  for (let y = -OY; y < CH - OY; y++) for (let x = -OX; x < CW - OX; x++) {
    const dx = x < 0 ? -x : x >= W ? x - W + 1 : 0;
    const dy = y < -1 ? -1 - y : y > H ? y - H : 0;
    if (dx === 0 && dy === 0) continue;
    const d = Math.hypot(dx, dy);
    const k = Math.floor(d - 0.5);
    if (k < 0 || k >= A.length) continue;
    const b = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]][(y + 64) & 3][(x + 64) & 3] / 16;
    const frac = d - 0.5 - k;
    // anel colado na moldura é sólido; os de fora misturam com o próximo por Bayer
    const a = k >= 2 && frac > b ? (A[k + 1] ?? 0) : A[k];
    if (a > 0) put(c, x, y, comAlpha(R.glow, a));
  }
}

export { P };

// ---------------------------------------------------------------- Ícones
import { ICON_ART } from './_icons';
export function iconLayer(name: string) {
  const art = ICON_ART[name];
  return defineAsset({
    width: ICON.w, height: ICON.h, scale: 1, antialiasing: 'none',
    render({ ctx }) { const c = new PixelCanvas(ICON.w, ICON.h); c.drawMatrix(art.rows, art.pal); c.render(ctx); },
  });
}

// ---------------------------------------------------------------- Extras por raridade
/** Épico: cantoneiras rúnicas dentro do painel. */
export function runes(c: PixelCanvas) {
  const hi = '#c67af0', mid = '#8a45c2', dk = '#4e2a72';
  const bracket = (fx: (x: number) => number, fy: (y: number) => number) => {
    for (let x = 7; x <= 13; x++) put(c, fx(x), fy(6), hi);
    put(c, fx(14), fy(5), hi); put(c, fx(15), fy(4), mid);
    put(c, fx(6), fy(6), mid);
    for (let y = 7; y <= 15; y++) put(c, fx(6), fy(y), y < 13 ? hi : mid);
    for (let y = 8; y <= 15; y++) put(c, fx(7), fy(y), dk);
    put(c, fx(8), fy(10), hi); put(c, fx(9), fy(10), hi); put(c, fx(9), fy(9), mid);
    for (let x = 7; x <= 13; x++) put(c, fx(x), fy(7), dk);
  };
  const id = (v: number) => v, mx = (x: number) => W - 1 - x, my = (y: number) => H - 1 - y;
  bracket(id, id); bracket(mx, id); bracket(id, my); bracket(mx, my);
}

/** Pontos de luz soltos em volta da carta (faíscas do épico, brilhos do lendário). */
function spark(c: PixelCanvas, x: number, y: number, core: string, arm: string | null, size = 1) {
  put(c, x, y, core);
  if (!arm) return;
  for (let i = 1; i <= size; i++) { put(c, x - i, y, arm); put(c, x + i, y, arm); put(c, x, y - i, arm); put(c, x, y + i, arm); }
}

export function epicSparks(c: PixelCanvas) {
  const hi = comAlpha('#d58cff', 235), mid = comAlpha('#a052dc', 200), lo = comAlpha('#7a38b0', 150);
  for (const [x, y] of [[16, -5], [55, -3], [13, -8], [79, 33], [78, 80], [3, 111], [50, 114], [-6, 58], [76, -6], [-5, 96]]) put(c, x, y, mid);
  for (const [x, y] of [[57, -2], [-3, 30], [79, 34], [2, 112]]) put(c, x, y, hi);
  // losango de energia na lateral esquerda e direita
  for (const [x, y] of [[-3, 29], [-4, 30], [-2, 30], [-3, 31]]) put(c, x, y, mid);
  for (const [x, y] of [[-2, 27], [-4, 33], [76, 64], [77, 66], [76, 68]]) put(c, x, y, lo);
}

export function crest(c: PixelCanvas) {
  const L = '#ffe39a', G = '#e8b444', M = '#a8741a', K = '#4a2a0e';
  // metade esquerda do brasão, da borda (u = 19) para o centro (u = 0); espelhada no eixo x = 36,5
  const half = [
    '..................kL',
    '..................kL',
    '.................kLG',
    '..........kkkk...kGG',
    '...kk...kkGLLGk.k.kG',
    '..kLGk.kGGkkkGGkGk.G',
    '..kGkGkGk....kGkGkkG',
    'kkkGGGGGGGGGGGGGGGGM',
    'GGMMMMMMMMMMMMMMMMMM',
  ];
  const col: Record<string, string> = { L, G, M, k: K };
  half.forEach((row, j) => [...row].forEach((ch, i) => {
    const u = 19 - i; const k = col[ch]; if (!k) return;
    put(c, 36 - u, j - 9, k); put(c, 37 + u, j - 9, k);
  }));
}

export function legendSparkles(c: PixelCanvas) {
  const core = comAlpha('#fff1b0', 240), arm = comAlpha('#f0b850', 170), dot = comAlpha('#e8a840', 150);
  spark(c, 57, 30, core, arm, 1); spark(c, 15, 44, core, arm, 1); spark(c, 16, 112, core, arm, 1); spark(c, 59, -6, core, arm, 1);
  for (const [x, y] of [[77, 60], [79, 92], [-4, 70], [70, -5], [5, -6], [44, 113], [78, 20]]) put(c, x, y, dot);
}
