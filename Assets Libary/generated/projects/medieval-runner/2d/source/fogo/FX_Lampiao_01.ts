import { chama } from './_chama';
// Lampião: gota calma, quase parada. 24 x 36 px, a 58 px/m.
export default chama({ w: 24, h: 36, semente: 3, voltas: 1, rasgo: 0.35, pe: 4, calor: 0.08,
  linguas: [{ x: 0, larg: 5.5, alt: 25, pulsa: 0.1, torce: 1.3 }] });
