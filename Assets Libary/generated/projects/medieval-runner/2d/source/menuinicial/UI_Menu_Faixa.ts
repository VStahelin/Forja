import { piece } from '../vilaui/_kit';
import { faixa, IRON } from './_faixa';
// Botão do menu inicial em repouso: faixa de ardósia 420 × 40 na tela (2×) que some nas laterais.
export default piece(210, 20, c => faixa(c, 210, 20, IRON[2], 34, 5), 2);
