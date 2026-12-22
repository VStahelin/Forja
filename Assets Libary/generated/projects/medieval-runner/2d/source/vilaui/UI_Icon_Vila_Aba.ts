import { piece, plate, plankButton, campaignWindow, brassBar, iron, slate, corner, BRASS, K } from './_kit';
// Aba de compra e venda (152 × 40), desenhada em 76 × 20 e exportada em 2×.
export default piece(76, 20, c => plate(c, 76, 20, [], { aro: 4, canto: 6, k: 41 }), 2);
