import { chama } from './_chama';
// Lampião: pavio largo, a ponta se divide em duas.
export default chama({ w: 24, h: 36, semente: 11, voltas: 2, rasgo: 0.6, pe: 4, calor: 0.02,
  linguas: [{ x: -0.16, larg: 4.6, alt: 26, pulsa: 0.24, torce: 1.6 }, { x: 0.2, larg: 4.2, alt: 18, pulsa: 0.35, torce: 1.4 }] });
