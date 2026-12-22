/**
 * Medieval Run Battle - Tokens de tema 2D
 *
 * Fonte única da paleta 2D do jogo. Os valores vêm do perfil de estilo:
 * Assets Libary/generated/projects/medieval-runner/perfil/regras.json (campo "paleta").
 * Nunca escreva hex solto num asset: use PALETTES, RAMPS e ALPHAS daqui.
 *
 * Cada rampa vai da sombra para o brilho (índice 0 = mais escuro).
 * Sem preto puro e sem branco puro (regra do perfil).
 */

export const PALETTES = {
  // Breu e névoa
  breu0: '#070c0e',
  breu1: '#0b1418',
  nevoa0: '#0d181e',
  nevoa1: '#12232c',
  nevoa2: '#3a4950',

  // Metal (aço frio)
  metal0: '#191b1a',
  metal1: '#2c2f2f',
  metal2: '#474b4b',
  metal3: '#6c706d',
  metal4: '#9a9b94',

  // Madeira
  madeira0: '#2a1c12',
  madeira1: '#3f2a1a',
  madeira2: '#59402a',
  madeira3: '#7a5a3a',

  // Couro
  couro0: '#362a1f',
  couro1: '#45382c',
  couro2: '#59412b',
  couro3: '#6b5037',
  couro4: '#9c764a',

  // Palha (grama seca)
  palha0: '#4a4226',
  palha1: '#6e6136',
  palha2: '#9a874a',
  palha3: '#c2ad66',

  // Fogo (só chama, brasa e clarão)
  fogo0: '#6e2a0c',
  fogo1: '#d4651c',
  fogo2: '#e0a04e',
  fogo3: '#ffe3a0',

  // Portal bom (ouro)
  ouro0: '#5a3a08',
  ouro1: '#a8741a',
  ouro2: '#e8b23a',
  ouro3: '#ffe08a',

  // Portal ruim (sangue)
  sangue0: '#4a0a0c',
  sangue1: '#8c1418',
  sangue2: '#d42a24',
  sangue3: '#ff7a5a',
} as const;

const P = PALETTES;

/** Rampas ordenadas da sombra para o brilho. */
export const RAMPS = {
  breu: [P.breu0, P.breu1],
  metal: [P.metal0, P.metal1, P.metal2, P.metal3, P.metal4],
  madeira: [P.madeira0, P.madeira1, P.madeira2, P.madeira3],
  couro: [P.couro0, P.couro1, P.couro2, P.couro3, P.couro4],
  palha: [P.palha0, P.palha1, P.palha2, P.palha3],
  fogo: [P.fogo0, P.fogo1, P.fogo2, P.fogo3],
  portal_ouro: [P.ouro0, P.ouro1, P.ouro2, P.ouro3],
  portal_sangue: [P.sangue0, P.sangue1, P.sangue2, P.sangue3],
} as const;

/**
 * Níveis de alpha (0 a 255) usados em assets com transparência parcial
 * (sombra blob e superfície do portal). Poucos níveis, sempre discretos.
 */
export const ALPHAS = {
  /** Sombra blob: um único nível; a suavidade vem do dither, não do alpha. */
  sombra: 176,
  /** Superfície do portal: faixa entre ~60% e ~90%. */
  portalFundo: 153,
  portalMeio: 191,
  portalForte: 217,
  portalBorda: 230,
} as const;

/** Aplica um nível de alpha (0-255) a uma cor #rrggbb, gerando #rrggbbaa. */
export function comAlpha(hex: string, a: number): string {
  const v = Math.max(0, Math.min(255, Math.round(a)));
  return `${hex}${v.toString(16).padStart(2, '0')}`;
}

/** Regras numéricas compartilhadas pelos assets 2D. */
export const RULES = {
  /** Tufo de grama: lado em px. */
  tufo: 16,
  /** Sombra blob: lado em px. */
  sombra: 32,
  /** Superfície do portal: lado em px (tileável na vertical). */
  portal: 64,
  /** Ícone de HUD: lado em px. */
  icone: 32,
} as const;
