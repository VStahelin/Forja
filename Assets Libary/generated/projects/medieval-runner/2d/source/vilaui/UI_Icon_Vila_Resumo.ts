import { piece, plate, plankButton, campaignWindow, brassBar, iron, slate, corner, BRASS, K } from './_kit';
// Quadro de estatísticas e recompensas (322 × 210), em 161 × 105 e 2×.
export default piece(161, 105, c => { plate(c, 161, 105, [], { k: 49 }); brassBar(c, 5, 155, 34, 4); brassBar(c, 5, 155, 68, 4); }, 2);
