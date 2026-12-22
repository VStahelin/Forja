import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Medalhão do retrato (92 × 92), em 46 × 46: aro duplo de latão, centro vazio.
export default piece(46, 46, c => {
  for (let y = 0; y < 46; y++) for (let x = 0; x < 46; x++) {
    const d = Math.hypot(x - 22.5, y - 22.5);
    if (d > 22.6 || d < 17) continue;
    const lit = (x - 22.5) + (y - 22.5) < 0;
    let col = d > 21.8 || d < 17.8 ? K : d > 20.4 ? (lit ? BRASS[3] : BRASS[1]) : d > 19.2 ? BRASS[2] : (lit ? IRON[3] : IRON[1]);
    c.set(x, y, col);
  }
  for (const [x, y] of [[22, 1], [22, 43], [1, 22], [43, 22]]) rivet(c, x, y);
});
