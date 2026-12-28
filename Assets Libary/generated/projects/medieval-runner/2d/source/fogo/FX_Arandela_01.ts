import { chama } from './_chama';
// Arandela: cesto de ferro cheio de brasa, fogo cheio e redondo. 28 x 36 px.
export default chama({ w: 28, h: 36, semente: 41, voltas: 2, rasgo: 0.8, grao: [5, 9], fagulhas: 1,
  linguas: [{ x: -0.2, larg: 6, alt: 21, pulsa: 0.3 }, { x: 0.18, larg: 6.5, alt: 26, pulsa: 0.25, torce: 2.5 }] });
