import { NADA, T, com, fbm, mistura, pintura } from './_tinta';
// Seta da faixa de aviso, 1 m a 256 px/m, uma por metro, apontando para baixo (+Z, o herói). Duas abas em planos de tom.
export default pintura(256, 256, (x, y) => {
  const lado = Math.abs(x - 128), n = fbm(x / 16, y / 16, 16, 16, 4);
  const s = y - 150 + lado * 0.62 + (n - 0.5) * 5;          // distância até a ponta, no eixo da seta
  if (lado > 112 || s < -52 || s > 30) return NADA;
  if (s > 26 || lado > 109 || s < -49) return com(T.sangue0, 0.8);
  if (s > 12) return mistura(T.sangue2, T.sangue3, 0.75 + (n - 0.5));
  return com(mistura(T.sangue1, T.sangue2, (x < 128 ? 0.8 : 0.45) + (n - 0.5) * 0.5), 0.95 * Math.min(1, (s + 60) / 60));
});
