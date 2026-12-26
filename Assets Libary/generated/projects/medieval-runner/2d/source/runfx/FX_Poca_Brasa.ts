import { NADA, T, com, contorno, fbm, mistura, passo, pintura, rachadura } from './_tinta';
// A mesma poça acesa: crosta preta rachada em brasa e borda em fogo. O jogo pinta a do herói de ouro.
export default pintura(512, 512, (x, y) => {
  const dx = x - 256, dy = y - 256, a = Math.atan2(dy, dx), r = Math.hypot(dx, dy);
  const n = fbm(x / 34, y / 34, 64, 64, 5), d = contorno(a) - r + (n - 0.5) * 16;
  if (d < 0) return NADA;
  if (d < 5) return com(T.fogo0, 0.9);
  if (d < 13) return mistura(T.fogo1, T.fogo2, n * 1.6 - 0.4);
  if (d < 18) return T.fogo3;
  if (d < 25) return mistura(T.fogo2, T.fogo1, (d - 18) / 7);
  // Placas de crosta com brasa nas emendas, que esfriam para o meio da placa.
  const q = rachadura(x / 74 + (n - 0.5) * 0.35, y / 74 + (n - 0.5) * 0.35, 3), fria = fbm(x / 110, y / 110, 64, 64, 9);
  const larga = 0.035 + Math.max(0, fria - 0.42) * 0.22;
  if (q < larga * 0.35) return T.fogo3;
  if (q < larga) return mistura(T.fogo2, T.fogo1, (q / larga - 0.35) / 0.65);
  if (q < larga + 0.05) return T.fogo0;
  return mistura(T.breu0, T.madeira0, passo(0.35, 0.7, n) * 0.9);
});
