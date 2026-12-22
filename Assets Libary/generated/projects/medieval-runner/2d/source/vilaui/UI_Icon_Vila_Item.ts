import { piece, plate, plankButton, campaignWindow, brassBar, iron, slate, corner, BRASS, K } from './_kit';
// Encaixe de item da Casa (52 × 58), em 26 × 29 e 2×: slot de ferro com faixa de latão embaixo.
export default piece(26, 29, c => { plate(c, 26, 29, [], { aro: 4, canto: 0, k: 43 }); brassBar(c, 3, 22, 20, 5); }, 2);
