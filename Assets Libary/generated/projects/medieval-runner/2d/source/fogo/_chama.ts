import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { PALETTES as P } from '../_theme';
import { cor, mistura, ruido, type Cor } from '../runfx/_tinta';

// Chama em pixel art, em laço. Cada fogo do jogo é uma receita desta função: línguas (de onde a chama sai), ruído que
// sobe e rasga a ponta, vento e fagulhas. O ruído anda um número inteiro de voltas por laço, então o último
// quadro emenda no primeiro.

/** x: pé da língua, de -1 a 1. larg: meia largura no pé, em px. alt: altura média, em px. pulsa: quanto a altura varia. */
export type Lingua = { x: number; larg: number; alt: number; pulsa?: number; torce?: number };
export type Receita = {
  w: number; h: number; linguas: Lingua[];
  /** Muda o desenho inteiro sem mudar o tipo de fogo. */
  semente: number;
  quadros?: number;
  /** Força com que o ruído rasga a borda e a ponta. */
  rasgo?: number;
  /** Tamanho das línguas do ruído, em px (largura, altura). */
  grao?: [number, number];
  /** Voltas do ruído por laço: mais voltas, fogo mais nervoso. */
  voltas?: number;
  /** Px que a ponta anda para o lado por causa do vento. */
  vento?: number;
  /** Soma ao calor: mais alto, mais amarelo e claro. */
  calor?: number;
  /** Px do pé que ficam arredondados, para a chama que não sai de uma lenha. */
  pe?: number;
  fagulhas?: number;
  rampa?: Cor[];
};

const meio = (a: string, b: string) => mistura(cor(a), cor(b), 0.5);
export const FOGO: Cor[] = [cor(P.fogo0), meio(P.fogo0, P.fogo1), cor(P.fogo1), meio(P.fogo1, P.fogo2),
  cor(P.fogo2), meio(P.fogo2, P.fogo3), cor(P.fogo3)];
/** Quase sem cor: quem usa pinta no jogo (fogo-fátuo). */
export const PALIDA: Cor[] = [cor(P.nevoa1), cor(P.nevoa2), meio(P.nevoa2, P.metal4), cor(P.metal4),
  meio(P.metal4, P.fogo3), cor(P.fogo3)];

const TAU = Math.PI * 2;
const hex = (c: Cor) => '#' + c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');

export function chama(r: Receita) {
  const { w, h, semente: k } = r;
  const n = r.quadros ?? 32, rasgo = r.rasgo ?? 0.8, [gx, gy] = r.grao ?? [5, 9];
  const voltas = r.voltas ?? 2, vento = r.vento ?? 0, calor = r.calor ?? 0, rampa = r.rampa ?? FOGO;
  // Vaivém lento, próprio de cada língua e que fecha o laço.
  const onda = (t: number, i: number) => {
    const f = ruido(k * 0.37, i * 1.7, 64, 64, 5) * TAU;
    return 0.6 * Math.sin(TAU * t + f) + 0.4 * Math.sin(TAU * 2 * t + f * 2.3 + i);
  };
  return defineAsset({
    width: w, height: h, scale: 1, frames: n, fps: 16, antialiasing: 'none',
    animations: { queima: Array.from({ length: n }, (_, i) => i) },
    render({ ctx, frameIndex = 0 }) {
      const t = frameIndex / n;
      const q = new Int8Array(w * h).fill(-1);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const alto = h - 0.5 - y;
        let env = -9, sobe = 0;
        r.linguas.forEach((l, i) => {
          const a = l.alt * (1 + (l.pulsa ?? 0.18) * onda(t, i));
          const v = alto / a;
          if (v > 1.35) return;
          const curva = (l.torce ?? 2) * v * Math.sin(TAU * (t - v * 0.55) + i * 2.1 + k) + vento * v * v * (1 + 0.35 * onda(t, i + 9));
          const cx = w / 2 + (l.x * w) / 2 + curva;
          let meia = l.larg * Math.pow(Math.max(0, 1.12 - v), 0.8) * (0.8 + 0.35 * Math.sin(Math.min(1, v * 1.5) * Math.PI));
          if (r.pe && alto < r.pe) meia *= Math.sqrt(1 - (1 - alto / r.pe) ** 2);
          const e = 1 - Math.abs(x + 0.5 - cx) / Math.max(meia, 0.4) ** 1;
          if (e - v * 0.3 > env - sobe * 0.3) { env = e; sobe = v; }
        });
        if (env < -1.2) continue;
        const py = 6;
        const r1 = ruido(x / gx + k * 3.1, y / gy + t * py * voltas, 64, py, k);
        const r2 = ruido(x / (gx * 0.55) + k, y / (gy * 0.5) + t * py * 2 * voltas, 64, py * 2, k + 31);
        const s = (r1 * 0.65 + r2 * 0.35 - 0.5) * 2;
        const forma = env + s * rasgo * (0.12 + 0.75 * sobe);
        if (forma < 0.04) continue;
        const c = 0.24 + 0.85 * Math.min(1, forma) - 0.5 * sobe + 0.16 * s + calor;
        q[y * w + x] = Math.max(0, Math.min(rampa.length - 1, Math.floor(c * rampa.length)));
      }
      const px = new PixelCanvas(w, h);
      const em = (x: number, y: number) => (x < 0 || y < 0 || x >= w || y >= h ? -1 : q[y * w + x]);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const viz = [em(x - 1, y), em(x + 1, y), em(x, y - 1), em(x, y + 1)];
        let c = em(x, y);
        const perto = viz.filter((v) => v >= 0);
        if (c >= 0 && perto.length < 2) continue;             // pixel solto é sujeira
        if (c < 0 && perto.length === 4) c = Math.min(...viz);  // furo de um pixel também
        if (c < 0) continue;
        if (perto.length === 4 && viz.every((v) => v !== c)) c = viz.sort((a, b) => a - b)[1];
        px.set(x, y, hex(rampa[c]));
      }
      for (let i = 0; i < (r.fagulhas ?? 0); i++) {
        const a = ruido(i * 3.7 + 0.5, k + 0.5, 64, 64, 77), v = (t + a * 1.7 + i / (r.fagulhas ?? 1)) % 1;
        if (v > 0.8) continue;
        const l = r.linguas[i % r.linguas.length];
        const x = Math.round(w / 2 + (l.x * w) / 2 + (a - 0.5) * l.larg * 2 + vento * v + 2.5 * Math.sin(TAU * v * 1.3 + i));
        const y = Math.round(h - 1 - l.alt * 0.55 - v * (h - l.alt * 0.55));
        if (x > 0 && x < w && y >= 0) px.set(x, y, hex(rampa[v < 0.35 ? rampa.length - 2 : v < 0.6 ? 3 : 1]));
      }
      px.render(ctx);
    },
  });
}
