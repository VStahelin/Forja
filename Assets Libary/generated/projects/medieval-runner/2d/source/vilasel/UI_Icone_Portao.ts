import { icone, shadeRect, disc, thick, rivet, hash, K, IRON, BRASS, WOOD, LEATHER, PERG, RUST, GOLD, STRAW } from './_sel';
// Portão da vila (96 × 96), em 40 × 40: duas torres com ameias, arco escuro e grade erguida.
export default icone(40, c => {
  const pedra = [IRON[1], IRON[2], IRON[3], IRON[4]];
  shadeRect(c, 3, 10, 13, 37, pedra, 1); shadeRect(c, 26, 10, 36, 37, pedra, 2); shadeRect(c, 12, 17, 27, 37, pedra, 3);
  for (const x of [3, 7, 11, 26, 30, 34]) shadeRect(c, x, 6, x + 2, 9, pedra, 4);
  for (const x of [13, 18, 23]) shadeRect(c, x, 14, x + 2, 16, pedra, 5);
  for (let y = 23; y <= 37; y++) for (let x = 15; x <= 24; x++) { const r = Math.hypot(x - 19.5, y - 27.5); if (y >= 27.5 || r <= 5) c.set(x, y, '#0b1418'); }
  for (const x of [16, 19, 22]) for (let y = 23; y <= 28; y++) c.set(x, y, IRON[2]);
  for (let x = 15; x <= 24; x++) c.set(x, 26, IRON[2]);
  for (const x of [7, 31]) for (let y = 16; y <= 19; y++) c.set(x, y, '#0b1418');
});
