import { piece, plate } from './_kit';
// Efeito temporário de proteção, 2× na run (252 × 54).
export default piece(126, 27, c => plate(c, 126, 27, [], { aro: 4, canto: 7, k: 24 }));
