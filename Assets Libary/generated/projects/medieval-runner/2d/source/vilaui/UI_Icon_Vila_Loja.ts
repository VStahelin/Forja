import { piece, plate, plankButton, campaignWindow, brassBar, iron, slate, corner, BRASS, K } from './_kit';
// Encaixe de mercadoria do Ferreiro (75 × 76), em 37 × 38 e 2×.
export default piece(37, 38, c => plate(c, 37, 38, [], { aro: 4, canto: 6, k: 44 }), 2);
