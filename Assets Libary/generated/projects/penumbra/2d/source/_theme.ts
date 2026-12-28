/**
 * Penumbra - Design System & Theme Tokens
 *
 * Fonte única da paleta do jogo (direção de arte v2, herdada do Cleaners).
 * Bate com o perfil da Forja 3D: Assets Libary/generated/projects/penumbra/perfil/regras.json
 * e com C:\Users\Dicks\projects\Penumbra\docs\arte\guia-de-estilo.md.
 * Nunca escreva hex solto num asset: use RAMPS e PALETTES daqui.
 *
 * Cada rampa vai da sombra para o brilho (índice 0 = mais escuro).
 * Restritas: fogo só em chama da Ordem e clarão do tiro; abissal só em olho, projétil,
 * runa e órgão de inimigo; gas só em lampião a gás; sangue só em ferida e decal.
 */

export const RAMPS = {
  abismo: ['#07080c', '#0d1018'],
  pedra: ['#1a202b', '#283041', '#3b4558', '#5a6577', '#8590a0'],
  pedra_verde: ['#13211f', '#1e3532', '#2f504b', '#4a7268', '#6f9a8c'],
  ferro: ['#16181d', '#262a31', '#3c414b', '#5e6470', '#9aa1ad'],
  musgo: ['#18240f', '#263a18', '#3a5424', '#577434', '#7f9a4a'],
  noite: ['#090b18', '#121730', '#1e2648', '#2f3a66', '#4a5788'],
  madeira: ['#1e140f', '#33221a', '#4f3524', '#734d31', '#9a6c44'],
  osso: ['#3d362e', '#615647', '#8f826b', '#b9ab8f', '#e3d9c0'],
  couro_tecido: ['#22181a', '#3a2828', '#563c37', '#7a5a4c', '#a08068'],
  ferrugem: ['#2a140c', '#4a2412', '#73391b', '#9c5426'],
  latao: ['#2a1f10', '#4a3819', '#74592a', '#a3823f', '#d8bb7a'],
  carne_morta: ['#1f1218', '#341d27', '#4d2b38', '#6b3d4b', '#8c5560'],
  fogo: ['#6e2a0c', '#d4651c', '#f5a63a', '#ffe3a0'],
  abissal: ['#0b2a2e', '#1f6f70', '#48ecee', '#c8fbf6'],
  gas: ['#2e4a3e', '#7fae94', '#c4e3c8', '#eef7e4'],
  sangue: ['#33070c', '#6e1018', '#9c1f24'],
} as const;

/** Cores soltas com nome, para juntas e acentos. */
export const PALETTES = {
  abismo0: RAMPS.abismo[0],
  abismo1: RAMPS.abismo[1],
  noiteFundo: RAMPS.noite[0],
} as const;

/** Regras numéricas compartilhadas por todos os assets do Penumbra. */
export const RULES = {
  /** Densidade de texel: pixels por metro. */
  pxPerMeter: 128,
  /** Lado de uma textura tileável de material de prop, em px (cobre 2 x 2 m). */
  tileSize: 256,
  /** Lado do tile de chão e largura do tile de parede, em px (cobre 8 m). */
  floorTile: 1024,
  /** Altura do tile de parede, em px (4 m). */
  wallHeightPx: 512,
} as const;
