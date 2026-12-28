import { chama } from './_chama';
// Lareira: leito largo e manso, que corre de um lado para o outro. 40 x 36 px, a 45 px/m.
export default chama({ w: 40, h: 36, semente: 8, voltas: 1, rasgo: 0.75, grao: [6, 10], calor: -0.02, fagulhas: 2,
  linguas: [{ x: -0.55, larg: 6, alt: 15, pulsa: 0.4, torce: 2 }, { x: -0.18, larg: 8, alt: 25, pulsa: 0.25, torce: 3 }, { x: 0.24, larg: 7.5, alt: 20, pulsa: 0.35, torce: 2.5 }, { x: 0.58, larg: 5.5, alt: 13, pulsa: 0.4, torce: 2 }] });
