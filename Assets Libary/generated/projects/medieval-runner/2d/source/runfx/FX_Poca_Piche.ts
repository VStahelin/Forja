import { NADA, T, com, contorno, fbm, mistura, passo, pintura } from './_tinta';
// Poça de piche em alta (512 px para cerca de 2,9 m): corpo preto e grosso, beira que mostra o alcance
// no escuro, manchas de reflexo. A borda fica perto do raio inteiro, sem precisar de anel por cima.
export default pintura(512, 512, (x, y) => {
  const dx = x - 256, dy = y - 256, a = Math.atan2(dy, dx), r = Math.hypot(dx, dy), d = contorno(a) - r;
  if (d < 0) return NADA;
  const luz = (-dx - dy) / (r + 1) / 1.42;                  // 1 no lado da luz, alto à esquerda
  if (d < 4) return com(T.breu0, 0.95);
  // Brilho só na beira virada para a luz, com falhas; do outro lado a beira é só um tom acima do piche.
  const beira = luz * 0.85 + fbm(x / 40, y / 40, 13, 13, 6) - 0.45;
  if (d < 9 + luz * 5) return beira < 0.3 ? mistura(T.nevoa1, T.nevoa2, beira + 0.7) : mistura(T.nevoa2, T.metal3, beira);
  if (d < 14 + luz * 5) return T.nevoa1;
  const v = fbm((x + y * 0.5) / 90, (y - x * 0.35) / 46, 64, 64, 8);
  if (v > 0.66) return mistura(T.nevoa2, T.metal3, (v - 0.68) * 8);
  return mistura(T.breu0, T.nevoa1, passo(0.5, 0.66, v));
});
