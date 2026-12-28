import { chama } from './_chama';
// Inimigo queimando: chamas espalhadas, uma de cada vez.
export default chama({ w: 40, h: 48, semente: 113, voltas: 3, rasgo: 1.2, grao: [5, 10], pe: 7, fagulhas: 4, calor: -0.06,
  linguas: [{ x: -0.3, larg: 6, alt: 36, pulsa: 0.35, torce: 4 }, { x: 0.32, larg: 6.5, alt: 32, pulsa: 0.4, torce: 3.5 }] });
