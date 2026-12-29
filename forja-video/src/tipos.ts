// Formato da edição (edicao.json). Todo tempo é em segundos desde o começo do vídeo, menos onde diz "do plano".
export type Entrada = { tipo: 'corte' | 'chicote' | 'zoom' | 'flash' | 'fade' | 'giro' | 'carimbo'; dura?: number; lado?: 1 | -1; cor?: string };
export type Efeito = { t: number; tipo: 'tremor' | 'soco' | 'flash' | 'cores'; forca?: number; dura?: number; cor?: string };
export type Plano = {
  t: number; dura: number; video?: string; de?: number; velocidade?: number; filtro?: string; volume?: number; cor?: string;
  /** Chaves [segundo do plano, escala, foco x, foco y], com o foco de 0 a 1. Entre elas o movimento acelera e freia. */
  camera?: [number, number, number, number][];
  entrada?: Entrada; vinheta?: number; desfoque?: number; arquivo?: string;
};
export type Texto = { t: number; dura: number; texto: string; estilo: 'titulo' | 'carimbo' | 'etiqueta' | 'rolando' | 'legal' | 'convite'; x?: number; y?: number; tamanho?: number; cor?: string; fundo?: string; giro?: number; velocidade?: number };
export type Imagem = { t: number; dura: number; arquivo: string; x?: number; y?: number; largura: number; entrada?: 'pancada' | 'fade' };
export type Palavra = { texto: string; de: number; ate: number };
export type Legenda = { quem: string; cor: string; de: number; ate: number; palavras: Palavra[]; sussurro?: boolean; sobe?: number };
export type Edicao = {
  largura: number; altura: number; fps: number; dura: number; servidor: string; fontes: { titulo: string; legenda: string };
  planos: Plano[]; efeitos: Efeito[]; textos: Texto[]; imagens: Imagem[]; legendas: Legenda[]; faixas?: [number, number][];
};
