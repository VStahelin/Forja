import { piece, plate, plankButton, campaignWindow, brassBar, iron, slate, corner, BRASS, K } from './_kit';
// Encaixe de retrato no Salão (48 × 48), em 24 × 24 e 2×.
export default piece(24, 24, c => plate(c, 24, 24, [], { aro: 4, canto: 0, k: 50 }), 2);
