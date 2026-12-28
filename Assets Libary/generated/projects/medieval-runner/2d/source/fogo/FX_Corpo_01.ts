import { chama } from './_chama';
// Inimigo queimando: línguas compridas que lambem o corpo. 40 x 48 px.
export default chama({ w: 40, h: 48, semente: 101, voltas: 3, rasgo: 1.15, grao: [5, 12], pe: 7, fagulhas: 4, calor: -0.06,
  linguas: [{ x: -0.4, larg: 5.5, alt: 28, pulsa: 0.3, torce: 3 }, { x: 0, larg: 6.5, alt: 39, pulsa: 0.2, torce: 4 }, { x: 0.4, larg: 5.5, alt: 24, pulsa: 0.35, torce: 3 }] });
