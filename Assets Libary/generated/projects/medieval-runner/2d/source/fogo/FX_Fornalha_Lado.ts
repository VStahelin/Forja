import { chama } from './_chama';
// Fornalha do ferreiro: chamas curtas sobre o carvão.
export default chama({ w: 24, h: 24, semente: 67, voltas: 4, rasgo: 0.75, grao: [4, 8], calor: 0.16, fagulhas: 1,
  linguas: [{ x: -0.35, larg: 4.5, alt: 13, pulsa: 0.4, torce: 1 }, { x: 0.2, larg: 6, alt: 17, pulsa: 0.3, torce: 1 }] });
