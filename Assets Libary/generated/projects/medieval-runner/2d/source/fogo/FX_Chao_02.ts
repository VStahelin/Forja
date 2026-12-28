import { chama } from './_chama';
// Chão em chamas: labareda alta no meio.
export default chama({ w: 48, h: 40, semente: 83, voltas: 3, rasgo: 1.0, grao: [6, 11], fagulhas: 3,
  linguas: [{ x: 0.05, larg: 9, alt: 32, pulsa: 0.25, torce: 4 }, { x: -0.38, larg: 6, alt: 15, pulsa: 0.4 }, { x: 0.45, larg: 6, alt: 17, pulsa: 0.4 }] });
