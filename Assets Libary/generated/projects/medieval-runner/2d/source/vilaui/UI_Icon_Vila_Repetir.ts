import { piece, plate, plankButton, campaignWindow, brassBar, iron, slate, corner, BRASS, K } from './_kit';
// Ação secundária de repetir a partida (322 × 63), em 161 × 31 e 2×.
export default piece(161, 31, c => plate(c, 161, 31, [], { aro: 4, canto: 8, k: 47 }), 2);
