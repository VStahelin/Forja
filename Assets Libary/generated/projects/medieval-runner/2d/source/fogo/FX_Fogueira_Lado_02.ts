import { chama } from './_chama';
// Fogueira: moita baixa de chamas curtas, na beira da lenha.
export default chama({ w: 28, h: 36, semente: 29, voltas: 3, rasgo: 0.8, grao: [4, 8], fagulhas: 2,
  linguas: [{ x: -0.42, larg: 5, alt: 14, pulsa: 0.35 }, { x: 0.05, larg: 5.5, alt: 20, pulsa: 0.3 }, { x: 0.45, larg: 4.5, alt: 12, pulsa: 0.4 }] });
