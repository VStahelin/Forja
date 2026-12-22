/**
 * vilaportaov2 · motor da cena da Vila do Portão (redesenho procedural da referência "Cidade 1").
 *
 * Cada camada é desenhada numa grade de 1920 x 1080 (1 pixel de arte = 1 px na tela de 1920 x 1080).
 * Formas são polígonos rasterizados aqui; a cor de cada pixel vem de um material (pedra, telha,
 * madeira, reboco, paralelepípedo...) e depois passa pela luz da cena (ambiente frio de noite,
 * fontes quentes das lanternas e da forja, névoa por profundidade). Nada é copiado da referência:
 * ela só serve de gabarito de posição, proporção e cor.
 */
import { defineAsset, createNoise2D } from '@core';
import { PixelCanvas } from '@core/pixel';
import { COR, LUZES, NEVOA, type RGB } from './_tema';

export const GW = 1920, GH = 1080, PX = 1;
export type Pt = [number, number];

const n2 = createNoise2D('vila-portao');
/** Ruído suave em [0, 1]. */
export function ruido(x: number, y: number, escala = 1): number {
  return n2(x / escala, y / escala) * 0.5 + 0.5;
}
/** Hash inteiro determinístico em [0, 1). */
export function hash(x: number, y: number, s = 0): number {
  let h = (Math.floor(x) * 374761393 + Math.floor(y) * 668265263 + s * 982451653) | 0;
  h = (h ^ (h >>> 13)) * 1274126177 | 0;
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
export const mix = (a: RGB, b: RGB, t: number): RGB => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
export const mul = (a: RGB, k: number): RGB => [a[0] * k, a[1] * k, a[2] * k];
export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const smooth = (a: number, b: number, v: number) => { const t = clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); };

/** Material: devolve a cor-base (albedo, 0..1) do pixel, ou null para não pintar. */
export type Material = (x: number, y: number) => RGB | null;

export interface Opcoes {
  /** 0 = primeiro plano, 1 = fundo (mais névoa, menos contraste). */
  prof?: number;
  /** Quanto as luzes quentes afetam a forma (0..1). */
  quente?: number;
  /** Brilho próprio (fogo, janela acesa, névoa do portão): ignora a luz. */
  emissivo?: boolean;
}

/** Uma camada em construção: cor em ponto flutuante + alfa. */
export class Tela {
  r = new Float32Array(GW * GH); g = new Float32Array(GW * GH); b = new Float32Array(GW * GH);
  a = new Uint8Array(GW * GH);

  pinta(x: number, y: number, c: RGB, o: Opcoes = {}) {
    if (x < 0 || y < 0 || x >= GW || y >= GH) return;
    const k = y * GW + x;
    const v = o.emissivo ? c : ilumina(x, y, c, o);
    this.r[k] = v[0]; this.g[k] = v[1]; this.b[k] = v[2]; this.a[k] = 1;
  }

  /** Polígono simples (par-ímpar), preenchido pelo material. */
  poligono(pts: Pt[], mat: Material, o: Opcoes = {}) {
    let y0 = GH, y1 = 0;
    for (const p of pts) { y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
    y0 = Math.max(0, Math.floor(y0)); y1 = Math.min(GH - 1, Math.ceil(y1));
    for (let y = y0; y <= y1; y++) {
      const yc = y + 0.5, xs: number[] = [];
      for (let i = 0; i < pts.length; i++) {
        const [ax, ay] = pts[i], [bx, by] = pts[(i + 1) % pts.length];
        if ((ay <= yc && by > yc) || (by <= yc && ay > yc)) xs.push(ax + (yc - ay) / (by - ay) * (bx - ax));
      }
      xs.sort((p, q) => p - q);
      for (let i = 0; i + 1 < xs.length; i += 2) {
        for (let x = Math.max(0, Math.round(xs[i])); x < Math.min(GW, Math.round(xs[i + 1])); x++) {
          const c = mat(x, y);
          if (c) this.pinta(x, y, c, o);
        }
      }
    }
  }

  ret(x: number, y: number, w: number, h: number, mat: Material, o: Opcoes = {}) {
    this.poligono(quad(x, y, w, h), mat, o);
  }

  /** Disco (lua, barril visto de frente, brilho). */
  disco(cx: number, cy: number, rx: number, ry: number, mat: Material, o: Opcoes = {}) {
    for (let y = Math.floor(cy - ry); y <= cy + ry; y++) for (let x = Math.floor(cx - rx); x <= cx + rx; x++) {
      const dx = (x + 0.5 - cx) / rx, dy = (y + 0.5 - cy) / ry;
      if (dx * dx + dy * dy <= 1) { const c = mat(x, y); if (c) this.pinta(x, y, c, o); }
    }
  }

  /** Linha grossa (vigas, postes, cordas). */
  linha(ax: number, ay: number, bx: number, by: number, larg: number, mat: Material, o: Opcoes = {}) {
    const dx = bx - ax, dy = by - ay, len = Math.hypot(dx, dy) || 1;
    const nx = -dy / len * larg / 2, ny = dx / len * larg / 2;
    this.poligono([[ax + nx, ay + ny], [bx + nx, by + ny], [bx - nx, by - ny], [ax - nx, ay - ny]], mat, o);
  }

  /** Contorno escuro de 1 px nas bordas da silhueta (leitura do recorte, como na referência). */
  contorno(cor: RGB = COR.contorno, forca = 0.7) {
    const borda: number[] = [];
    for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
      const k = y * GW + x;
      if (!this.a[k]) continue;
      if (x === 0 || y === 0 || x === GW - 1 || y === GH - 1) continue;
      if (!this.a[k - 1] || !this.a[k + 1] || !this.a[k - GW] || !this.a[k + GW]) borda.push(k);
    }
    for (const k of borda) {
      this.r[k] += (cor[0] - this.r[k]) * forca; this.g[k] += (cor[1] - this.g[k]) * forca; this.b[k] += (cor[2] - this.b[k]) * forca;
    }
  }

  /** Copia para a grade de pixels e desenha no canvas do export. */
  render(ctx: CanvasRenderingContext2D) {
    const px = new PixelCanvas(GW, GH, PX);
    for (let k = 0; k < GW * GH; k++) {
      if (!this.a[k]) continue;
      px.set(k % GW, (k / GW) | 0, hex([this.r[k], this.g[k], this.b[k]]) + (this.a[k]>1 ? this.a[k].toString(16).padStart(2,"0") : ""));
    }
    px.render(ctx);
  }
}

export function hex(c: RGB): string {
  const h = (v: number) => Math.round(clamp01(v) * 255).toString(16).padStart(2, '0');
  return `#${h(c[0])}${h(c[1])}${h(c[2])}`;
}

export function quad(x: number, y: number, w: number, h: number): Pt[] {
  return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
}

/** Luz da cena: ambiente frio + fontes quentes + névoa azul por profundidade. */
export function ilumina(x: number, y: number, c: RGB, o: Opcoes = {}): RGB {
  const prof = o.prof ?? 0, quente = o.quente ?? 1;
  let r = c[0] * NEVOA.ambiente[0], g = c[1] * NEVOA.ambiente[1], b = c[2] * NEVOA.ambiente[2];
  if (quente > 0) {
    for (const l of LUZES) {
      const d = Math.hypot((x - l.x) / l.rx, (y - l.y) / l.ry);
      if (d >= 1) continue;
      const f = (1 - d) * (1 - d) * l.forca * quente;
      r += c[0] * l.cor[0] * f; g += c[1] * l.cor[1] * f; b += c[2] * l.cor[2] * f;
    }
  }
  const nv = clamp01(prof * NEVOA.densidade + NEVOA.chao * smooth(250, 330, y) * (1 - smooth(330, 420, y)) * prof);
  return [r + (NEVOA.cor[0] - r) * nv, g + (NEVOA.cor[1] - g) * nv, b + (NEVOA.cor[2] - b) * nv];
}

/** Asset de camada: desenha com `pinta` e exporta 1920 x 1080. */
export function camada(pinta: (t: Tela) => void) {
  return defineAsset({
    width: GW * PX, height: GH * PX, scale: 1, antialiasing: 'none',
    render({ ctx }) { const t = new Tela(); pinta(t); t.render(ctx); },
  });
}

/** Contorno de destaque (hover) que segue a silhueta real da camada: anel de 3 px de arte. */
export function brilho(pinta: (t: Tela) => void) {
  return defineAsset({
    width: GW * PX, height: GH * PX, scale: 1, antialiasing: 'none',
    render({ ctx }) {
      const t = new Tela(); pinta(t);
      const dist = new Uint8Array(GW * GH);
      let borda: number[] = [];
      for (let k = 0; k < t.a.length; k++) if (t.a[k]) borda.push(k);
      const px = new PixelCanvas(GW, GH, PX);
      const cores = [hex(COR.ouroClaro), hex(COR.ouro), hex(COR.ouro)];
      for (let d = 1; d <= 3; d++) {
        const prox: number[] = [];
        for (const k of borda) {
          const x = k % GW, y = (k - x) / GW;
          for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
            const nx = x + dx, ny = y + dy;
            if (nx < 0 || ny < 0 || nx >= GW || ny >= GH) continue;
            const n = ny * GW + nx;
            if (t.a[n] || dist[n]) continue;
            dist[n] = d; prox.push(n);
            if (d < 3 || (nx + ny) % 2 === 0) px.set(nx, ny, cores[d - 1]);
          }
        }
        borda = prox;
      }
      px.render(ctx);
    },
  });
}


