import { piece, plate, plankButton, campaignWindow, brassBar, iron, slate, corner, BRASS, K } from './_kit';
// Confirmação de saída ou reinício (500 × 260), em 250 × 130 e 2×.
export default piece(250, 130, c => campaignWindow(c, 250, 130, 84, 42), 2);
