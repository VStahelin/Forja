import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Barra de atalhos (900 × 92), em 450 × 46: bandeja com seis compartimentos e mãos de ferro nas pontas.
export default piece(450, 46, c => {
  plate(c, 450, 46, [], { k: 72, canto: 0 });
  for (let i = 1; i < 6; i++) { const x = Math.round(i * 450 / 6); for (let y = 8; y < 39; y++) { c.set(x, y, K); c.set(x + 1, y, BRASS[2]); c.set(x + 2, y, K); } }
  for (const sx of [1, -1]) {
    const x0 = sx > 0 ? 0 : 449;
    for (let j = 0; j < 46; j++) for (let i = 0; i < 18; i++) {
      const lim = 18 - Math.floor(Math.abs(j - 23) * 0.7);
      if (i > lim) continue;
      const x = x0 + sx * i;
      c.set(x, j, i === lim || i === 0 || j === 0 || j === 45 ? K : i === 1 ? IRON[4] : IRON[3]);
    }
    rivet(c, x0 + sx * 5 - (sx < 0 ? 1 : 0), 22, BRASS);
  }
});
