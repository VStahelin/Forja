import { NADA, T, com, fbm, mistura, pintura } from './_tinta';
// Borda do aviso de ataque, 1 m por 0,25 m a 256 px/m, de fora (y 0) para dentro. Emenda na horizontal.
// Fio escuro, barra viva gasta e, para dentro, dois dentes por metro. O shader usa só a barra nas faixas.
export default pintura(256, 64, (x, y) => {
  const n = fbm(x / 16, y / 16, 16, 4, 3), n2 = fbm(x / 32, 0.5, 8, 4, 9);
  if (y < 3 + n2 * 2) return com(T.sangue0, 0.85);
  const fim = 15 + (n2 - 0.5) * 5;
  if (y < fim) return mistura(T.sangue2, T.sangue3, (0.72 - (y - 4) / 14) * 1.3 + (n - 0.5) * 0.9);
  if (y < fim + 2.5) return com(T.sangue1, 0.9);
  const u = Math.abs((x % 128) - 64), alto = 58 - n2 * 3;
  const meia = 15 * (1 - (y - 17) / (alto - 17));          // meia largura do dente nesta altura
  if (y < alto && u < meia) {
    if (u > meia - 2.6) return com(T.sangue1, 0.95);
    return mistura(T.sangue2, T.sangue3, (x % 128) < 64 ? 0.62 : 0.05);
  }
  return NADA;
});
