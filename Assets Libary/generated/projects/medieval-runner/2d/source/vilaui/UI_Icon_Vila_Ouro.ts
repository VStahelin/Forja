import { piece, plate } from './_kit';
// Ouro da partida e tempo até o Ogro, 2× na run (480 × 108). Dois compartimentos.
export default piece(240, 54, c => plate(c, 240, 54, [137], { k: 22 }));
