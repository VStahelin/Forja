/**
 * vilahub2 · cores, luzes e névoa da Vila do Portão.
 * As cores-base foram medidas na referência "Cidade 1" (tons médios já sob a luz da noite)
 * e servem de albedo para o motor. Grade de 960 x 540: posição de luz em pixels de arte.
 */
export type RGB = [number, number, number];
const c = (h: string): RGB => [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255];

export const COR = {
  // céu
  ceuTopo: c('#0d1c29'), ceuMeio: c('#183043'), ceuHorizonte: c('#2c6274'), nuvem: c('#2a4a5c'), nuvemClara: c('#3d6b7c'),
  estrela: c('#c9dbe4'),
  // pedra fria (muralha, portão, salão)
  pedraEscura: c('#1c2833'), pedra: c('#2f3f4c'), pedraClara: c('#4a5c68'), pedraTopo: c('#61737e'), argamassa: c('#141c24'),
  musgo: c('#3f5a3c'),
  // pedra quente (ferreiro, embasamento)
  pedraQuente: c('#3a3634'), pedraQuenteClara: c('#5a524c'),
  // madeira e reboco
  madeiraEscura: c('#1e1714'), madeira: c('#3b2b20'), madeiraClara: c('#6b4c32'), madeiraBrilho: c('#93683f'),
  reboco: c('#8a7559'), rebocoEscuro: c('#5a4a3a'), rebocoClaro: c('#b49b74'),
  rebocoFrio: c('#6f6a60'),
  // telhados
  telha: c('#6a2f28'), telhaEscura: c('#3d1c1a'), telhaClara: c('#8c4334'),
  ardosia: c('#2e353d'), ardosiaClara: c('#47515a'), ardosiaEscura: c('#191f25'),
  // chão
  pedraRua: c('#47525a'), pedraRuaClara: c('#66717a'), juntaRua: c('#1b2126'), terra: c('#3e3328'), grama: c('#3a4a2e'), gramaSeca: c('#6a5a3a'),
  // luz e fogo
  fogo0: c('#6e2a0c'), fogo1: c('#d4651c'), fogo2: c('#f0a14a'), fogo3: c('#ffe3a0'),
  janela: c('#e8a64a'), janelaClara: c('#ffd27a'), lanterna: c('#ffcf6e'),
  portaoNevoa: c('#4f8e9e'), portaoNevoaClara: c('#7fb7bf'),
  metal: c('#59636e'), metalClaro: c('#9aa6ae'), papel: c('#b7a27a'), papelEscuro: c('#8a7552'), tinta: c('#5a4630'),
  estandarte: c('#5a2a2a'), estandarteClaro: c('#7a4a3e'),
  contorno: c('#0b0f13'), ouro: c('#e8b23a'), ouroClaro: c('#ffe08a'),
};

/** Fontes quentes: posição, raios (elipse) e força. */
export const LUZES: { x: number; y: number; rx: number; ry: number; cor: RGB; forca: number }[] = [
  { x: 300, y: 305, rx: 210, ry: 160, cor: c('#ff8a3a'), forca: 1.5 },   // forja do ferreiro
  { x: 278, y: 343, rx: 120, ry: 110, cor: c('#ffb45a'), forca: 1.0 },   // lanterna junto ao ferreiro
  { x: 652, y: 352, rx: 120, ry: 110, cor: c('#ffb45a'), forca: 0.9 },   // lanterna da direita
  { x: 430, y: 266, rx: 70, ry: 60, cor: c('#ffb45a'), forca: 0.9 },     // lanternas do portão
  { x: 523, y: 266, rx: 70, ry: 60, cor: c('#ffb45a'), forca: 0.9 },
  { x: 410, y: 300, rx: 50, ry: 40, cor: c('#ffb45a'), forca: 0.6 },     // postes no fundo da rua
  { x: 552, y: 300, rx: 50, ry: 40, cor: c('#ffb45a'), forca: 0.6 },
  { x: 136, y: 300, rx: 120, ry: 90, cor: c('#ffb45a'), forca: 0.45 },   // janelas da casa
  { x: 90, y: 410, rx: 90, ry: 70, cor: c('#ffb45a'), forca: 0.45 },
  { x: 380, y: 430, rx: 260, ry: 120, cor: c('#ffa64a'), forca: 0.45 }, // poça de luz na rua
];

export const NEVOA = {
  /** Luz ambiente da noite (multiplica o albedo). */
  ambiente: [0.92, 0.98, 1.08] as RGB,
  cor: c('#2a5f70'),
  /** Névoa máxima para prof = 1. */
  densidade: 0.55,
  /** Faixa extra de névoa rente ao chão perto do portão. */
  chao: 0.35,
};
