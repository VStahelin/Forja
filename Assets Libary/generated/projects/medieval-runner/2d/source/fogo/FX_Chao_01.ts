import { chama } from './_chama';
// Chão em chamas: moita larga e baixa. 48 x 40 px.
export default chama({ w: 48, h: 40, semente: 71, voltas: 3, rasgo: 0.95, grao: [5, 9], fagulhas: 3,
  linguas: [{ x: -0.6, larg: 6, alt: 14, pulsa: 0.4 }, { x: -0.2, larg: 8, alt: 24, pulsa: 0.3, torce: 3 }, { x: 0.22, larg: 7, alt: 18, pulsa: 0.4 }, { x: 0.6, larg: 5.5, alt: 12, pulsa: 0.45 }] });
