import { NADA, type Cor, com, cor, mistura, pintura } from './_tinta';
// Raio caindo do céu, 8 quadros de 160 × 400 em fila. O pé fica 26 px acima da base do quadro.
// 0 desce, 1 e 3 clarão cheio, 2 e 4 outro desenho mais fino, 5 a 7 se parte e some. Tons neutros: o jogo dá a cor.
const W = 160, H = 400, PE = H - 26;
const CLARO = cor('#f4f1e6'), MEIO = cor('#c9d2d6'), AURA = cor('#7d868c');
const h = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
type Traco = { p: [number, number][]; g: number };
/** Quebra o traço ao meio `vezes` vezes, cada vez com desvio menor: grandes cotovelos com quinas miúdas. */
function traco(x: number, y: number, x1: number, y1: number, solto: number, vezes: number, k: number, g: number): Traco {
  let p: [number, number][] = [[x, y], [x1, y1]];
  for (let v = 0; v < vezes; v++, solto *= 0.55) {
    p = p.flatMap((a, i) => {
      if (i === p.length - 1) return [a];
      const b = p[i + 1], s = h(k * 31 + v * 57 + i * 7) - 0.5, t = 0.38 + h(k * 13 + v * 11 + i) * 0.24;
      const lado = (Math.abs(s) * 0.6 + 0.2) * (s < 0 ? -1 : 1) * solto;
      return [a, [a[0] + (b[0] - a[0]) * t + lado, a[1] + (b[1] - a[1]) * t + (s * solto) / 5] as [number, number]];
    });
  }
  return { p, g };
}
function desenho(k: number, grosso: number): Traco[] {
  const tronco = traco(80 + (h(k) - 0.5) * 40, 0, 80, PE, 74, 5, k, grosso);
  const r = [tronco];
  for (const [i, lado] of [[6, 1], [12, -1], [17, 1], [22, -1]] as const) {
    const [x, y] = tronco.p[i];
    r.push(traco(x, y, Math.max(12, Math.min(148, x + lado * (30 + h(k + i) * 26))), y + 46 + h(k * 3 + i) * 40, 20, 3, k * 5 + i, grosso * 0.42));
  }
  return r;
}
const A = desenho(4, 4.4), B = desenho(12, 2.7);
const QUADROS: { t: Traco[]; ate: number; corte: number; pe: number }[] = [
  { t: [A[0]], ate: 0.72, corte: 0, pe: 0 }, { t: A, ate: 1, corte: 0, pe: 1 }, { t: B, ate: 1, corte: 0, pe: 0.8 },
  { t: A, ate: 1, corte: 0, pe: 1.1 }, { t: B, ate: 1, corte: 0.12, pe: 0.8 }, { t: B, ate: 1, corte: 0.4, pe: 0.6 },
  { t: B, ate: 1, corte: 0.62, pe: 0.42 }, { t: B, ate: 1, corte: 0.82, pe: 0.2 },
];
/** Distância ao traço, já descontada a grossura, que afina para a ponta nos galhos. */
function dist(x: number, y: number, t: Traco, galho: boolean, corte: number, k: number) {
  let m = 1e9;
  for (let i = 0; i < t.p.length - 1; i++) {
    const [ax, ay] = t.p[i], [bx, by] = t.p[i + 1], ux = bx - ax, uy = by - ay;
    const s = Math.max(0, Math.min(1, ((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy)));
    if (corte && h(k * 7 + i * 3 + i) < corte) continue;
    const g = t.g * (galho ? 1 - (i + s) / (t.p.length - 1) : 1.25 - (0.6 * (i + s)) / (t.p.length - 1)) * (1 - corte * 0.6);
    m = Math.min(m, Math.hypot(x - ax - ux * s, y - ay - uy * s) - g);
  }
  return m;
}
export default pintura(W * 8, H, (gx, y) => {
  const q = Math.min(7, Math.floor(gx / W)), x = gx - q * W, f = QUADROS[q];
  let d = 1e9;
  if (y < PE * f.ate + 3) f.t.forEach((t, i) => { d = Math.min(d, dist(x, y, t, i > 0, f.corte, q + i)); });
  const halo = d;
  // Estouro no pé: lascas que abrem em leque, achatadas como no chão.
  if (f.pe) for (let i = 0; i < 9; i++) {
    const a = Math.PI * (1.04 + 0.115 * i) + (h(i + q) - 0.5) * 0.2, L = (34 + h(i * 5 + 2) * 34) * f.pe;
    const px = x - 80, py = (y - PE) * 1.25, s = px * Math.cos(a) + py * Math.sin(a), l = Math.abs(-px * Math.sin(a) + py * Math.cos(a));
    if (s > 3 && s < L) d = Math.min(d, l - 5 * f.pe * (1 - s / L));
  }
  const px = Math.hypot((x - 80) / 2.6, y - PE);
  if (f.pe) d = Math.min(d, px - 10 * f.pe);
  if (d >= 0) d = Math.min(halo, f.pe ? px - 10 * f.pe : 1e9);
  // O topo se perde no escuro e o quadro 0 afina na ponta, sem corte reto.
  const borda = Math.max(0, Math.min(1, x / 10, (W - x) / 10, (H - y) / 10)), topo = Math.min(1, y / 70);
  const ponta = f.ate < 1 ? Math.min(1, Math.max(0, (PE * f.ate - y) / 40)) : 1, some = (q < 5 ? 1 : 1 - (q - 4) * 0.15) * topo * ponta;
  let c: Cor = NADA;
  if (d < -2.2) c = CLARO;
  else if (d < 0) c = mistura(CLARO, MEIO, (d + 2.2) / 2.2);
  else if (d < 14 && y > 0) c = com(AURA, 0.34 * (1 - d / 14) ** 2.4);
  return com(c, c[3] * some * (d < 0 ? 1 : borda));
}, 2);
