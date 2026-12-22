import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Barra superior (1920 × 96), em 960 × 48: faixa de ardósia com filete de latão e mãos de ferro nas pontas.
export default piece(960, 48, c => {
  slate(c, 0, 0, 959, 38, 71);
  for (let x = 0; x < 960; x++) { c.set(x, 39, K); c.set(x, 40, BRASS[3]); c.set(x, 41, BRASS[2]); c.set(x, 42, BRASS[0]); c.set(x, 43, K); }
  for (let x = 0; x < 960; x++) if (hash(x >> 2, 40, 7) > 0.86) c.set(x, 40, BRASS[4]);
  // Mãos de ferro em degraus nas pontas, descendo além do filete.
  for (const sx of [1, -1]) {
    const x0 = sx > 0 ? 0 : 959;
    for (let j = 0; j < 48; j++) for (let i = 0; i < 26; i++) {
      const lim = 26 - Math.floor(j * 0.5);
      if (i > lim || j > 46) continue;
      const x = x0 + sx * i;
      const bord = i === lim || j === 46 || i === 0;
      c.set(x, j, bord ? K : i === 1 || j === 0 ? IRON[4] : (i + j) % 9 === 0 ? IRON[2] : IRON[3]);
    }
    for (const [i, j] of [[5, 6], [5, 30], [16, 6]]) rivet(c, x0 + sx * i - (sx < 0 ? 1 : 0), j, BRASS);
  }
});
