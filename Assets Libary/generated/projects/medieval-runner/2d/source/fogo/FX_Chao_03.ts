import { chama } from './_chama';
// Chão em chamas: fogo rasteiro que corre na borda.
export default chama({ w: 48, h: 40, semente: 97, voltas: 4, rasgo: 0.85, grao: [4, 7], vento: 4, fagulhas: 4,
  linguas: [{ x: -0.68, larg: 5, alt: 11, pulsa: 0.5 }, { x: -0.35, larg: 6, alt: 16, pulsa: 0.45 }, { x: 0, larg: 6, alt: 12, pulsa: 0.5 }, { x: 0.32, larg: 6, alt: 18, pulsa: 0.45 }, { x: 0.65, larg: 4.5, alt: 10, pulsa: 0.5 }] });
