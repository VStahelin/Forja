import { chama } from './_chama';
// Incêndio: fogo baixo e largo que toma a madeira, com rajadas.
export default chama({ w: 64, h: 72, semente: 181, voltas: 3, rasgo: 1.05, grao: [6, 12], fagulhas: 9,
  linguas: [{ x: -0.62, larg: 8, alt: 22, pulsa: 0.45, torce: 3 }, { x: -0.28, larg: 10, alt: 35, pulsa: 0.4, torce: 4 }, { x: 0.08, larg: 9, alt: 26, pulsa: 0.45, torce: 4 }, { x: 0.4, larg: 10, alt: 38, pulsa: 0.4, torce: 5 }, { x: 0.7, larg: 6, alt: 17, pulsa: 0.45, torce: 3 }] });
