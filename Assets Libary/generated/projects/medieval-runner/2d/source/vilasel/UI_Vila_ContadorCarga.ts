import { piece, plate, plankButton, iron, slate, wood, brassBar, corners, rivet, hash, blot, edge, darkWood, brassRim, placaLocal, bayer, K, IRON, SLATE, BRASS, WOOD, LEATHER, PERG, STRAW } from './_sel';
// Contador de carga (230 × 60), em 115 × 30.
export default piece(115, 30, c => plate(c, 115, 30, [], { k: 76, aro: 4, canto: 6 }));
