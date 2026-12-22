import { piece, plate } from './_kit';
// Efeito temporário de óleo, 2× na run (260 × 54).
export default piece(130, 27, c => plate(c, 130, 27, [], { aro: 4, canto: 7, k: 23 }));
