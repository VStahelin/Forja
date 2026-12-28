import { chama } from './_chama';
// Fornalha do ferreiro: jato do fole, quase branco no pé. 32 x 34 px.
export default chama({ w: 32, h: 34, semente: 61, voltas: 4, rasgo: 0.7, grao: [4, 12], calor: 0.16, fagulhas: 4,
  linguas: [{ x: -0.22, larg: 6, alt: 22, pulsa: 0.25, torce: 1 }, { x: 0.12, larg: 7.5, alt: 28, pulsa: 0.2, torce: 1 }] });
