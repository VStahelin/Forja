import { chama } from './_chama';
// Fogueira: labareda grande do meio, com línguas que se soltam. 44 x 56 px, a 33 px/m.
export default chama({ w: 44, h: 56, semente: 5, voltas: 2, rasgo: 1.0, grao: [7, 13], fagulhas: 5,
  linguas: [{ x: -0.05, larg: 11, alt: 42, pulsa: 0.2, torce: 4 }, { x: -0.36, larg: 6.5, alt: 25, pulsa: 0.35, torce: 2.5 }, { x: 0.36, larg: 7, alt: 29, pulsa: 0.3, torce: 3 }] });
