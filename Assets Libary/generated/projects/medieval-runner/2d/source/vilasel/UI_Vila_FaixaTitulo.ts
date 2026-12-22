import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Faixa do título (560 × 92), em 280 × 46: pergaminho com rolos nas pontas e moldura escura.
export default piece(280, 46, c => {
  for (let y = 7; y <= 38; y++) for (let x = 16; x <= 263; x++) {
    const v = blot(x, y, 74);
    let col = v < 0.2 ? PERG[2] : PERG[3];
    if (y <= 8 || y >= 37) col = PERG[1];
    c.set(x, y, col);
  }
  for (const x0 of [3, 264]) for (let y = 3; y <= 42; y++) for (let x = x0; x < x0 + 13; x++) {
    const u = (x - x0) / 12;
    let col = u < 0.2 ? PERG[1] : u < 0.45 ? PERG[3] : u < 0.75 ? PERG[2] : PERG[0];
    if (y === 3 || y === 42 || x === x0 || x === x0 + 12) col = K;
    c.set(x, y, col);
  }
  for (let x = 16; x <= 263; x++) { c.set(x, 6, K); c.set(x, 39, K); c.set(x, 5, WOOD[2]); c.set(x, 40, WOOD[1]); c.set(x, 4, K); c.set(x, 41, K); }
  for (const x of [20, 256]) { rivet(c, x, 5); rivet(c, x, 39); }
});
