import { piece, plate } from './_kit';
// Aviso temporário no rodapé, 2× na run (720 × 114).
export default piece(360, 57, c => plate(c, 360, 57, [], { k: 25 }));
