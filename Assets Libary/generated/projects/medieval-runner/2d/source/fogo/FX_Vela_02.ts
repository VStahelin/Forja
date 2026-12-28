import { chama } from './_chama';
// Vela: chama que se inclina com a corrente de ar.
export default chama({ w: 16, h: 24, semente: 19, voltas: 1, rasgo: 0.3, pe: 4, calor: 0.06, vento: 1.5,
  linguas: [{ x: -0.04, larg: 3, alt: 17, pulsa: 0.16, torce: 1.4 }] });
