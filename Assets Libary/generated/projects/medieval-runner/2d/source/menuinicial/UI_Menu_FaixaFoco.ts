import { piece } from '../vilaui/_kit';
import { faixa, BRASS } from './_faixa';
// Botão do menu inicial em foco: mesma faixa com fios de latão.
export default piece(210, 20, c => faixa(c, 210, 20, BRASS[2], 34, 5), 2);
