import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { PALETTES as P } from '../_theme';

// Pintura em alta dos efeitos de chão da run (26/12/2026): cada pixel é a média de 3 × 3 amostras de uma função,
// para o contorno sair liso. Regra do Vitor: chão sem pixel aparente por resolução baixa.

export type Cor = [number, number, number, number];
export const cor = (hex: string, a = 1): Cor => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).concat(a) as Cor;
export const T = Object.fromEntries(Object.entries(P).map(([k, v]) => [k, cor(v)])) as Record<keyof typeof P, Cor>;
export const NADA: Cor = [0, 0, 0, 0];

const oct = (n: number) => Math.round(Math.max(0, Math.min(255, n))).toString(16).padStart(2, '0');

/** `f` recebe a posição de 0 a w e de 0 a h e devolve a cor daquele ponto. */
export function pintura(w: number, h: number, f: (x: number, y: number) => Cor, n = 3) {
  return defineAsset({
    width: w, height: h, scale: 1, antialiasing: 'native',
    render({ ctx }) {
      const c = new PixelCanvas(w, h);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        let r = 0, g = 0, b = 0, a = 0;
        for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
          const s = f(x + (i + 0.5) / n, y + (j + 0.5) / n);
          r += s[0] * s[3]; g += s[1] * s[3]; b += s[2] * s[3]; a += s[3];
        }
        if (a > 0.004) c.set(x, y, '#' + oct(r / a) + oct(g / a) + oct(b / a) + oct((a / (n * n)) * 255));
      }
      c.render(ctx);
    },
  });
}

const h2 = (x: number, y: number, k: number) => {
  let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(k, 1274126177);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};
const mod = (a: number, b: number) => ((a % b) + b) % b;

/** Ruído de 0 a 1 que emenda a cada `px` por `py` células. */
export function ruido(x: number, y: number, px: number, py: number, k = 1) {
  const xi = Math.floor(x), yi = Math.floor(y), u = x - xi, v = y - yi;
  const s = u * u * (3 - 2 * u), t = v * v * (3 - 2 * v);
  const p = (i: number, j: number) => h2(mod(xi + i, px), mod(yi + j, py), k);
  return (p(0, 0) * (1 - s) + p(1, 0) * s) * (1 - t) + (p(0, 1) * (1 - s) + p(1, 1) * s) * t;
}
export const fbm = (x: number, y: number, px: number, py: number, k = 1) =>
  ruido(x, y, px, py, k) * 0.6 + ruido(x * 2, y * 2, px * 2, py * 2, k + 7) * 0.28 + ruido(x * 4, y * 4, px * 4, py * 4, k + 13) * 0.12;
export const mistura = (a: Cor, b: Cor, t: number): Cor => {
  const k = Math.max(0, Math.min(1, t));
  return a.map((v, i) => v + (b[i] - v) * k) as Cor;
};
export const com = (c: Cor, a: number): Cor => [c[0], c[1], c[2], a];
export const passo = (a: number, b: number, x: number) => {
  const t = Math.max(0, Math.min(1, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

/** Contorno das poças: raio em pixels no ângulo `a`, num quadro de 512. */
export const contorno = (a: number) => 236 + 9 * Math.sin(a * 3 + 0.7) + 6 * Math.sin(a * 5 + 2) + 3 * Math.sin(a * 11 + 1);

/** Distância à emenda entre as placas mais próximas (Voronoi), em células: 0 na rachadura. */
export function rachadura(x: number, y: number, k = 1) {
  let a = 9, b = 9;
  for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) {
    const cx = Math.floor(x) + i, cy = Math.floor(y) + j;
    const d = Math.hypot(cx + 0.15 + h2(cx, cy, k) * 0.7 - x, cy + 0.15 + h2(cx, cy, k + 5) * 0.7 - y);
    if (d < a) { b = a; a = d; } else if (d < b) b = d;
  }
  return b - a;
}
