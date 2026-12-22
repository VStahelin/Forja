import { piece, plate, wood, brassBar, K } from './_kit';
// Equipamento da partida, 2× na run (578 × 112): faixa de título em tábua e duas colunas.
export default piece(289, 56, c => {
  plate(c, 289, 56, [144], { k: 26 });
  wood(c, 5, 5, 283, 15, 26, 6);
  brassBar(c, 5, 283, 16);
});
