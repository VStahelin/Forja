import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { MADEIRA, PEDRA, suave } from './_atlas';

// Kit de pixel art das placas da interface (21/12/2026), no padrão dos slots de habilidade
// e da placa do capítulo da run: ferro em bisel com contorno de 1 px, cantoneiras de latão
// com rebite, campo de ardósia azul-petróleo em manchas agrupadas e madeira em tábuas.
// As peças substituem as imagens geradas por prompt (guardadas em ../vilaui_prompt).
// Só cores da paleta do perfil (perfil/regras.json). Sem anti-aliasing.

export const K = '#070c0e';                       // breu: contorno
export const IRON = ['#191b1a', '#2c2f2f', '#474b4b', '#6c706d', '#9a9b94', '#d6d5cd'];
export const SLATE = ['#0b1418', '#0d181e', '#12232c', '#12242e', '#3a4950'];
export const BRASS = ['#685645', '#886e54', '#bba577', '#c9bd9f', '#ede9de'];
export const WOOD = ['#2a1c12', '#3f2a1a', '#59402a', '#7a5a3a', '#886e54'];
export const LEATHER = ['#362a1f', '#45382c', '#59412b', '#6b5037', '#9c764a'];

/** Peça desenhada em `w × h` pixels nativos e exportada com ampliação inteira `scale`. */
export function piece(w: number, h: number, draw: (c: PixelCanvas) => void, scale = 1) {
  return defineAsset({
    width: w * scale, height: h * scale, scale: 1, antialiasing: 'none',
    render({ ctx }) {
      const c = new PixelCanvas(w, h);
      draw(c);
      ctx.save();
      ctx.scale(scale, scale);
      c.render(ctx);
      ctx.restore();
    },
  });
}

export function hash(x: number, y: number, k: number) {
  let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(k | 0, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

/** Ruído em manchas: blocos de 3 a 5 px com bordas quebradas, nunca pontilhado solto. */
export function blot(x: number, y: number, k: number) {
  const a = hash(Math.floor((x + hash(y >> 3, 0, k) * 5) / 9), Math.floor((y + hash(x >> 3, 1, k) * 3) / 5), k);
  const b = hash(Math.floor((x + 2) / 4), Math.floor(y / 3), k + 7);
  return a * 0.8 + b * 0.2;
}

/** Distância à borda num retângulo de quinas chanfradas em degrau; -1 fora da silhueta. */
export function edge(x: number, y: number, x0: number, y0: number, x1: number, y1: number, ch: number) {
  const dx = Math.min(x - x0, x1 - x), dy = Math.min(y - y0, y1 - y);
  if (dx < 0 || dy < 0 || dx + dy < ch) return -1;
  return Math.min(dx, dy, Math.floor((dx + dy - ch) / 2));
}

/** Campo de ardósia escura: manchas orgânicas tiradas da pedra do atlas da Casa do Guerreiro,
 *  em três tons próximos da paleta, com sombra de encaixe no alto e à esquerda. */
export function slate(c: PixelCanvas, x0: number, y0: number, x1: number, y1: number, k = 1) {
  const ox = k * 13, oy = k * 7;
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const v = suave(PEDRA, x + ox, y + oy, 3, 2.5);
    let col = v < 0.32 ? SLATE[1] : v < 0.74 ? SLATE[2] : SLATE[3];
    if (y === y0 || x === x0) col = SLATE[0];
    else if ((y === y0 + 1 || x === x0 + 1) && v < 0.7) col = SLATE[1];
    c.set(x, y, col);
  }
}

/** Madeira em tábuas: o veio vem da madeira do atlas da Casa do Guerreiro (manchas alongadas,
 *  nada de traço reto), com juntas escuras interrompidas entre as tábuas. */
export function wood(c: PixelCanvas, x0: number, y0: number, x1: number, y1: number, k = 3, tabua = 7, ramp = WOOD) {
  const horizontal = x1 - x0 >= y1 - y0;
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const across = horizontal ? y - y0 : x - x0;
    const along = horizontal ? x - x0 : y - y0;
    const plank = Math.floor(across / tabua), inner = across % tabua;
    const v = suave(MADEIRA, along + plank * 37 + k * 9, inner + plank * 11 + k * 5, 2.5, 1.2);
    const base = hash(plank, 0, k) < 0.5 ? 1 : 0;
    let i = v < 0.3 ? base : v < 0.72 ? base + 1 : base + 2;
    if (inner === 0 && hash(along >> 3, plank, k) > 0.15) i = 0;
    else if (inner === 1 && v > 0.4) i = Math.min(i + 1, ramp.length - 2);
    c.set(x, y, ramp[Math.min(i, ramp.length - 2)]);
  }
}

/** Aro de ferro em bisel (luz no alto à esquerda), contorno de 1 px e quinas chanfradas. */
export function iron(c: PixelCanvas, x0: number, y0: number, x1: number, y1: number, w = 4, ch = 2) {
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const d = edge(x, y, x0, y0, x1, y1, ch);
    if (d < 0 || d >= w) continue;
    const lit = y - y0 < y1 - y || x - x0 < x1 - x;
    const low = y1 - y <= d || x1 - x <= d;
    let col: string;
    const ramp = [K, IRON[4], IRON[3], IRON[3], IRON[2], IRON[1]];
    const shade = [K, IRON[3], IRON[2], IRON[2], IRON[1], IRON[0]];
    if (d === 0 || d === w - 1) col = K;
    else {
      const i = Math.min(d, ramp.length - 1);
      col = low ? shade[i] : ramp[i];
      if (d === 1 && !low && hash(x >> 2, y >> 2, 5) > 0.82) col = IRON[5];
      if (d === 2 && hash(x >> 3, y >> 3, 6) > 0.86) col = IRON[1];
    }
    c.set(x, y, col);
  }
}

export function rivet(c: PixelCanvas, x: number, y: number, metal = BRASS) {
  c.set(x, y, metal[4]); c.set(x + 1, y, metal[2]);
  c.set(x, y + 1, metal[2]); c.set(x + 1, y + 1, metal[1]);
}

/** Cantoneira de latão em L no canto (sx, sy = -1 ou 1 apontam para dentro), com rebite. */
export function corner(c: PixelCanvas, x: number, y: number, sx: number, sy: number, arm = 7, t = 3) {
  for (let j = 0; j < arm; j++) for (let i = 0; i < arm; i++) {
    if (!(i < t || j < t)) continue;
    const px = x + sx * i, py = y + sy * j;
    let col = hash(px >> 1, py >> 1, 13) > 0.78 ? BRASS[1] : BRASS[2];
    if (i === 0 || j === 0) col = BRASS[3];
    if ((i === t - 1 && j >= t) || (j === t - 1 && i >= t) || i === arm - 1 || j === arm - 1) col = K;
    c.set(px, py, col);
  }
  rivet(c, x + sx * 1 - (sx < 0 ? 1 : 0), y + sy * 1 - (sy < 0 ? 1 : 0));
}

/** Cantoneiras nos quatro cantos de um retângulo. */
export function corners(c: PixelCanvas, x0: number, y0: number, x1: number, y1: number, arm = 7, t = 3) {
  corner(c, x0 + 1, y0 + 1, 1, 1, arm, t);
  corner(c, x1 - 1, y0 + 1, -1, 1, arm, t);
  corner(c, x0 + 1, y1 - 1, 1, -1, arm, t);
  corner(c, x1 - 1, y1 - 1, -1, -1, arm, t);
}

/** Barra de ferro vertical que divide compartimentos, com rebites nas pontas. */
export function divider(c: PixelCanvas, x: number, y0: number, y1: number) {
  for (let y = y0; y <= y1; y++) {
    c.set(x, y, K); c.set(x + 1, y, IRON[4]); c.set(x + 2, y, IRON[3]); c.set(x + 3, y, IRON[2]); c.set(x + 4, y, K);
  }
  rivet(c, x + 1, y0 + 2, BRASS); rivet(c, x + 2, y1 - 3, BRASS);
}

/** Barra de latão horizontal (separador), 6 px com contorno e brilho em trechos. */
export function brassBar(c: PixelCanvas, x0: number, x1: number, y: number, alto = 6) {
  for (let x = x0; x <= x1; x++) {
    for (let j = 0; j < alto; j++) {
      let col = j === 0 || j === alto - 1 ? K : j === 1 ? BRASS[3] : j === alto - 2 ? BRASS[0] : BRASS[2];
      if (j === 1 && hash(x >> 2, y, 9) > 0.85) col = BRASS[4];
      c.set(x, y + j, col);
    }
  }
}

/** Placa de campos: aro de ferro, cantoneiras e compartimentos de ardósia separados em `cortes`. */
export function plate(c: PixelCanvas, w: number, h: number, cortes: number[] = [], opts: { aro?: number, canto?: number, k?: number } = {}) {
  const a = opts.aro ?? 6, arm = opts.canto ?? 12;
  slate(c, a - 1, a - 1, w - a, h - a, opts.k ?? 1);
  iron(c, 0, 0, w - 1, h - 1, a, 2);
  for (const x of cortes) divider(c, x, a - 1, h - a);
  if (arm > 0) corners(c, 0, 0, w - 1, h - 1, arm, Math.max(3, Math.floor(arm / 2.4)));
}

/** Botão de tábua: madeira com aro de ferro fino e dois cravos em cada ponta. */
export function plankButton(c: PixelCanvas, w: number, h: number, k = 4) {
  wood(c, 2, 2, w - 3, h - 3, k, Math.max(4, Math.floor((h - 4) / 2)));
  iron(c, 0, 0, w - 1, h - 1, 3, 2);
  // Grampos de ferro nas pontas, com dois cravos cada.
  const g = Math.max(6, Math.floor(h / 3.5));
  for (const x0 of [2, w - 2 - g]) {
    for (let y = 2; y <= h - 3; y++) for (let x = x0; x < x0 + g; x++) {
      const bord = x === x0 || x === x0 + g - 1;
      c.set(x, y, bord ? K : x === x0 + 1 ? IRON[4] : x === x0 + g - 2 ? IRON[2] : IRON[3]);
    }
    rivet(c, x0 + Math.floor(g / 2) - 1, 4, BRASS); rivet(c, x0 + Math.floor(g / 2) - 1, h - 6, BRASS);
  }
}

/** Janela de campanha: moldura de tábuas, aro interno de ferro, campo de ardósia e cantoneiras grandes. */
export function campaignWindow(c: PixelCanvas, w: number, h: number, separador?: number, k = 7) {
  const m = 12;
  // Moldura de tábuas: laterais verticais, topo e base horizontais.
  wood(c, 0, 0, w - 1, m, k);
  wood(c, 0, h - 1 - m, w - 1, h - 1, k + 1);
  wood(c, 0, m, m, h - 1 - m, k + 2);
  wood(c, w - 1 - m, m, w - 1, h - 1 - m, k + 3);
  slate(c, m + 1, m + 1, w - m - 2, h - m - 2, k);
  // Contorno externo com quinas chanfradas e aro de ferro em volta do campo.
  iron(c, m - 2, m - 2, w - m + 1, h - m + 1, 3, 1);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const d = edge(x, y, 0, 0, w - 1, h - 1, 3);
    if (d < 0) c.set(x, y, null);
    else if (d === 0) c.set(x, y, K);
  }
  if (separador !== undefined) brassBar(c, m - 1, w - m, separador);
  // Cantoneiras de ferro triangulares nos quatro cantos, em bisel, com três rebites cada.
  const arm = 34;
  for (const [cx, cy, sx, sy] of [[0, 0, 1, 1], [w - 1, 0, -1, 1], [0, h - 1, 1, -1], [w - 1, h - 1, -1, -1]]) {
    for (let j = 0; j < arm; j++) for (let i = 0; i < arm; i++) {
      const s2 = i + j;
      if (s2 > arm || s2 < 3) continue;
      const x = cx + sx * i, y = cy + sy * j;
      let col: string;
      if (s2 === arm || s2 === 3 || i === 0 || j === 0) col = K;
      else if (s2 >= arm - 2) col = IRON[1];
      else if (i === 1 || j === 1 || s2 === 4) col = IRON[4];
      else col = hash(x >> 2, y >> 2, 11) > 0.84 ? IRON[2] : IRON[3];
      c.set(x, y, col);
    }
    for (const [i, j] of [[5, 5], [5, arm - 12], [arm - 12, 5]]) rivet(c, cx + sx * i - (sx < 0 ? 1 : 0), cy + sy * j - (sy < 0 ? 1 : 0), IRON);
  }
}
