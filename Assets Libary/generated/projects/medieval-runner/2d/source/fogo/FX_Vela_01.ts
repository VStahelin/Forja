import { chama } from './_chama';
// Vela: chama fina e parada, que respira. 16 x 24 px.
export default chama({ w: 16, h: 24, semente: 7, voltas: 1, rasgo: 0.2, pe: 4, calor: 0.1,
  linguas: [{ x: 0, larg: 3.2, alt: 16, pulsa: 0.08, torce: 0.7 }] });
