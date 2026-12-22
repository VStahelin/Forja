/**
 * Vila do Portão (vilahub) · tela da vila em camadas.
 * Referência: Medieval Runner Battle/docs/Imagens referencia/Cidade 1.jpg
 * Decupagem: Medieval Runner Battle/docs/arte/vila-cidade-1.md
 *
 * Toda camada é um PNG de VW x VH (a grade nativa da referência, 1 px de arte = 5,3125 px da imagem).
 * As camadas têm posse exclusiva dos pixels: empilhadas em qualquer ordem, recompõem a cena inteira.
 * Os dados (matriz de caracteres + paleta por camada) ficam em _dados/ e saem de tools/decupar_cidade1.py.
 * Ordem de desenho no Godot: Fundo, Rua, Portao, Salao, Ferreiro, Casa, Taverna, Quadro; os _Brilho por cima.
 */
import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { PALETTES as P } from '../_theme';

export const VW = 512, VH = 288;

export interface Camada {
  id: string;
  /** Canto superior esquerdo da matriz na tela. */
  x: number;
  y: number;
  /** Caractere da matriz -> cor. '.' é transparente. */
  paleta: Record<string, string>;
  matriz: string[];
}

/** Camada de arte: a matriz desenhada na posição dela, o resto transparente. */
export function camada(c: Camada) {
  return defineAsset({
    width: VW, height: VH, scale: 1, antialiasing: 'none',
    render({ ctx }) {
      const px = new PixelCanvas(VW, VH);
      px.drawMatrix(c.matriz, c.paleta, c.x, c.y);
      px.render(ctx);
    },
  });
}

/**
 * Contorno de destaque de um local (hover): anel de 3 px em volta da silhueta da camada.
 * 1 px ouro claro colado na silhueta, 1 px ouro, 1 px ouro em xadrez (meia intensidade sem alpha parcial).
 * No Godot o anel entra por cima, com modulate/alpha animado.
 */
export function brilho(c: Camada) {
  return defineAsset({
    width: VW, height: VH, scale: 1, antialiasing: 'none',
    render({ ctx }) {
      const dentro = new Uint8Array(VW * VH);
      c.matriz.forEach((linha, j) => {
        for (let i = 0; i < linha.length; i++) {
          if (linha[i] !== '.') dentro[(c.y + j) * VW + c.x + i] = 1;
        }
      });
      // distância (Chebyshev) até a silhueta, até 3 px
      const dist = new Uint8Array(VW * VH);
      let borda: number[] = [];
      for (let k = 0; k < dentro.length; k++) if (dentro[k]) borda.push(k);
      const cores = [P.ouro3, P.ouro2, P.ouro2];
      const px = new PixelCanvas(VW, VH);
      for (let d = 1; d <= 3; d++) {
        const prox: number[] = [];
        for (const k of borda) {
          const x = k % VW, y = (k - x) / VW;
          for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
            const nx = x + dx, ny = y + dy;
            if (nx < 0 || ny < 0 || nx >= VW || ny >= VH) continue;
            const n = ny * VW + nx;
            if (dentro[n] || dist[n]) continue;
            dist[n] = d;
            prox.push(n);
            if (d < 3 || (nx + ny) % 2 === 0) px.set(nx, ny, cores[d - 1]);
          }
        }
        borda = prox;
      }
      px.render(ctx);
    },
  });
}
