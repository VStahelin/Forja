import { PixelCanvas } from '@core/pixel';
import { piece as basePiece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge,
  K, IRON, SLATE, BRASS, WOOD, LEATHER } from '../vilaui/_kit';

// HUD da seleção de destino na vila (21/12/2026), em pixel art, seguindo os 33 prompts de
// docs/arte/prompts/hud-vila.md. Cada peça é desenhada na metade do tamanho de uso numa tela de
// 1920 × 1080 e o Godot amplia 2×. Só cores da paleta do perfil.

/** Toda peça do HUD da vila sai em 2×: o PNG já tem o tamanho de uso e o Godot mostra 1:1. */
export function piece(w: number, h: number, draw: (c: PixelCanvas) => void) {
  return basePiece(w, h, draw, 2);
}
export const PERG = ['#4f483c', '#7a705e', '#a69a80', '#c9bd9f', '#ede9de'];   // pergaminho (osso + hud)
export const RUST = ['#2a140c', '#4a2412', '#73391b', '#9c5426'];              // estandarte e lacre
export const GOLD = ['#5a3a08', '#a8741a', '#e8b23a', '#ffe08a'];              // só em moeda
export const STRAW = ['#4a4226', '#6e6136', '#9a874a', '#c2ad66'];             // luz e halo (palha)

const BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]];
export const bayer = (x: number, y: number) => (BAYER[y & 3][x & 3] + 0.5) / 16;

/** Madeira escura das placas: a mesma madeira orgânica do kit nos tons mais fundos. */
export function darkWood(c: PixelCanvas, x0: number, y0: number, x1: number, y1: number, k = 5) {
  wood(c, x0, y0, x1, y1, k, 7, [WOOD[0], WOOD[1], WOOD[1], WOOD[2], WOOD[3]]);
}

/** Contorno com aro de latão de 3 px seguindo uma máscara (true = dentro da peça). */
export function brassRim(c: PixelCanvas, w: number, h: number, inside: (x: number, y: number) => boolean, rim = 3) {
  const dist = (x: number, y: number) => {
    for (let d = 0; d < rim; d++) {
      for (const [ox, oy] of [[d + 1, 0], [-d - 1, 0], [0, d + 1], [0, -d - 1]]) if (!inside(x + ox, y + oy)) return d;
    }
    return rim;
  };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    if (!inside(x, y)) continue;
    const d = dist(x, y);
    if (d >= rim) continue;
    const top = !inside(x, y - 1 - d) || !inside(x - 1 - d, y);
    c.set(x, y, d === 0 ? K : d === rim - 1 ? K : top ? BRASS[3] : BRASS[1]);
  }
}

/** Placa de local: madeira escura com pontas em seta e aro de latão. */
export function placaLocal(c: PixelCanvas, w: number, h: number, ox = 0, oy = 0, k = 61) {
  const ponta = Math.floor(h / 2.6);
  const inside = (x: number, y: number) => {
    x -= ox; y -= oy;
    if (y < 0 || y >= h || x < 0 || x >= w) return false;
    const m = Math.abs(y - (h - 1) / 2);
    return x >= ponta * (m / ((h - 1) / 2)) - 0.5 && w - 1 - x >= ponta * (m / ((h - 1) / 2)) - 0.5;
  };
  for (let y = oy; y < oy + h; y++) for (let x = ox; x < ox + w; x++) if (inside(x, y)) c.set(x, y, WOOD[1]);
  darkWood(c, ox + 3, oy + 3, ox + w - 4, oy + h - 4, k);
  // limpa o que saiu da silhueta e desenha o aro
  for (let y = oy; y < oy + h; y++) for (let x = ox; x < ox + w; x++) if (!inside(x, y) && x >= ox && x < ox + w) c.set(x, y, null);
  brassRim(c, ox + w, oy + h, inside, 3);
  // filete âmbar na borda de cima e cravos nas quinas
  for (let x = ox + ponta + 2; x < ox + w - ponta - 2; x++) if (hash(x >> 2, 0, k) > 0.7) c.set(x, oy + 1, BRASS[4]);
  for (const x of [ox + ponta + 3, ox + w - ponta - 5]) { rivet(c, x, oy + 4); rivet(c, x, oy + h - 6); }
}

/** Ícone desenhado por `draw` num canvas `n × n`, com contorno escuro de 1 px. */
export function icone(n: number, draw: (c: PixelCanvas) => void) {
  // Ícones em 3×: pixel mais largo e ícone maior que as placas (que ficam em 2×).
  return basePiece(n, n, c => { draw(c); c.addOutline(K, false); }, 3);
}

export function shadeRect(c: PixelCanvas, x0: number, y0: number, x1: number, y1: number, ramp: string[], k = 3) {
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const i = x === x0 || y === y0 ? ramp.length - 1 : x === x1 || y === y1 ? 0 : blot(x * 2, y * 2, k) > 0.7 ? ramp.length - 2 : Math.max(1, ramp.length - 3);
    c.set(x, y, ramp[Math.min(ramp.length - 1, i)]);
  }
}

export function disc(c: PixelCanvas, cx: number, cy: number, r: number, ramp: string[]) {
  for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) {
    const d = Math.hypot(x - cx, y - cy);
    if (d > r) continue;
    const lit = (x - cx) + (y - cy) < -r * 0.5;
    const dark = (x - cx) + (y - cy) > r * 0.6;
    c.set(x, y, lit ? ramp[ramp.length - 1] : dark ? ramp[0] : ramp[Math.max(1, ramp.length - 2)]);
  }
}

export function thick(c: PixelCanvas, x0: number, y0: number, x1: number, y1: number, col: string, t = 2) {
  for (let i = 0; i < t; i++) for (let j = 0; j < t; j++) c.line(x0 + i, y0 + j, x1 + i, y1 + j, col);
}

export { plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, K, IRON, SLATE, BRASS, WOOD, LEATHER };
