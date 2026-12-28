import { chama } from './_chama';
// Tocha: chama puxada pelo vento, com pedaços que se soltam. 36 x 40 px.
export default chama({ w: 36, h: 40, semente: 13, voltas: 3, rasgo: 1.05, grao: [5, 9], vento: -9, fagulhas: 3,
  linguas: [{ x: 0, larg: 7.5, alt: 30, pulsa: 0.2, torce: 3 }] });
