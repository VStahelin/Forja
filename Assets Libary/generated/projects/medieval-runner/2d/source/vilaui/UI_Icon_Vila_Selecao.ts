import { piece, plate, plankButton, campaignWindow, brassBar, iron, slate, corner, BRASS, K } from './_kit';
// Contorno de retrato selecionado (48 × 48), em 24 × 24 e 2×: aro de latão com centro vazio.
export default piece(24, 24, c => { for (let y = 0; y < 24; y++) for (let x = 0; x < 24; x++) { const d = Math.min(x, y, 23 - x, 23 - y); if (d > 3 || x + y < 2 || 23 - x + y < 2 || x + 23 - y < 2 || 46 - x - y < 2) continue; c.set(x, y, d === 0 || d === 3 ? K : d === 1 ? BRASS[3] : BRASS[1]); } }, 2);
