import { chama } from './_chama';
// Incêndio: parede de fogo com labareda alta. 64 x 72 px.
export default chama({ w: 64, h: 72, semente: 149, voltas: 2, rasgo: 1.1, grao: [8, 15], fagulhas: 8,
  linguas: [{ x: -0.5, larg: 9, alt: 30, pulsa: 0.35, torce: 4 }, { x: -0.1, larg: 14, alt: 54, pulsa: 0.2, torce: 6 }, { x: 0.32, larg: 11, alt: 40, pulsa: 0.3, torce: 5 }, { x: 0.62, larg: 7, alt: 22, pulsa: 0.4, torce: 3 }] });
