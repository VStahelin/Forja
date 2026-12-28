import { chama } from './_chama';
// Bola de fogo da Maga: miolo redondo com cauda revolta. 40 x 48 px.
export default chama({ w: 40, h: 48, semente: 127, voltas: 4, rasgo: 1.0, grao: [5, 10], pe: 12, calor: 0.2, fagulhas: 5,
  linguas: [{ x: 0, larg: 11, alt: 36, pulsa: 0.15, torce: 3 }] });
