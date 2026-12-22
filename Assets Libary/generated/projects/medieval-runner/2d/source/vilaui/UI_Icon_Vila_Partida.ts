import { piece, plate, plankButton, campaignWindow, brassBar, iron, slate, corner, BRASS, K } from './_kit';
// Partida pelo Portão (320 × 58), em 160 × 29 e 2×.
export default piece(160, 29, c => plate(c, 160, 29, [], { aro: 4, canto: 8, k: 45 }), 2);
