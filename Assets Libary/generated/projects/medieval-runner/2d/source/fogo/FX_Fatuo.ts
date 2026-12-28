import { chama, PALIDA } from './_chama';
// Fogo-fátuo do Necromante: véu fino que se enrola, pálido, para o jogo pintar de verde. 32 x 44 px.
export default chama({ w: 32, h: 44, semente: 131, voltas: 1, rasgo: 0.7, grao: [6, 14], pe: 7, calor: 0.06, fagulhas: 3, rampa: PALIDA,
  linguas: [{ x: 0, larg: 7.5, alt: 35, pulsa: 0.12, torce: 6 }] });
