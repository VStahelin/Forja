import { T, com, fbm, mistura, passo, pintura } from './_tinta';
// Miolo do aviso, 1 m a 256 px/m, emenda nos dois sentidos: tinta de sangue em pinceladas na diagonal.
export default pintura(256, 256, (x, y) => {
  const d = (x + y) / 32, e = (x - y) / 128;
  const v = fbm(d, e + 8, 16, 4, 5), m = fbm(x / 64, y / 64, 4, 4, 2);
  const t = passo(0.42, 0.62, v * 0.75 + m * 0.25);
  return com(mistura(T.sangue1, T.sangue2, t), 0.55 + t * 0.35);
});
