import { chama } from './_chama';
// Incêndio: duas labaredas que disputam a altura.
export default chama({ w: 64, h: 72, semente: 163, voltas: 3, rasgo: 1.15, grao: [7, 14], fagulhas: 7, vento: 5,
  linguas: [{ x: -0.36, larg: 12, alt: 47, pulsa: 0.35, torce: 5 }, { x: 0.22, larg: 12, alt: 45, pulsa: 0.35, torce: 6 }, { x: 0.56, larg: 7, alt: 20, pulsa: 0.4, torce: 3 }] });
