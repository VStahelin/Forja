import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Contador de ouro (250 × 60), em 125 × 30: placa com ponta em seta à esquerda.
export default piece(125, 30, c => {
  plate(c, 125, 30, [], { k: 75, aro: 4, canto: 0 });
  for (let y = 0; y < 30; y++) { const m = Math.abs(y - 14.5); const corte = Math.floor((m / 14.5) * 10); for (let x = 0; x < corte; x++) c.set(x, y, null); if (corte < 125) { c.set(corte, y, K); c.set(corte + 1, y, y < 15 ? IRON[4] : IRON[2]); c.set(corte + 2, y, IRON[3]); } }
  rivet(c, 119, 3); rivet(c, 119, 25);
});
