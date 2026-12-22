/**
 * vilahub2 · materiais procedurais. Cada função devolve um Material (x, y) -> cor-base.
 * Escalas em pixels de arte da grade 960 x 540.
 */
import { type Material, hash, ruido, mix, mul, clamp01, smooth } from './_motor';
import { COR, type RGB } from './_tema';

export const liso = (cor: RGB): Material => () => cor;

/** Mancha suave entre duas cores (desgaste, umidade, pó). */
export function manchado(a: RGB, b: RGB, escala = 14, forca = 0.6, seed = 0): Material {
  return (x, y) => mix(a, b, clamp01((ruido(x + seed * 97, y, escala) - 0.35) * 2) * forca);
}

/** Aparelho de tijolo/pedra: fiadas desencontradas, junta escura, cada peça com tom próprio e aresta superior clara. */
export function aparelho(o: {
  w: number; h: number; base: RGB; clara: RGB; escura: RGB; junta?: RGB; seed?: number;
  irregular?: number; ox?: number; oy?: number; musgo?: number;
}): Material {
  const junta = o.junta ?? COR.argamassa, seed = o.seed ?? 1, irr = o.irregular ?? 0.35;
  return (x, y) => {
    const yy = y - (o.oy ?? 0), fila = Math.floor(yy / o.h), fy = yy - fila * o.h;
    // largura variável por fila
    const w = o.w * (1 + (hash(fila, 3, seed) - 0.5) * irr);
    const xx = x - (o.ox ?? 0) + (fila % 2) * w * 0.5 + hash(fila, 7, seed) * w;
    const col = Math.floor(xx / w), fx = xx - col * w;
    if (fy < 1 || fx < 1) return junta;
    const t = hash(col, fila, seed);
    let cor = t < 0.33 ? mix(o.base, o.escura, 0.5) : t < 0.8 ? o.base : mix(o.base, o.clara, 0.6);
    cor = mix(cor, o.escura, clamp01((ruido(x, y, 9) - 0.6) * 1.5));
    if (fy < 2) cor = mix(cor, o.clara, 0.55);                // aresta de cima pega a luz
    if (fy > o.h - 2) cor = mix(cor, o.escura, 0.45);        // base da peça em sombra
    if (o.musgo && ruido(x + 300, y, 16) > 1 - o.musgo) cor = mix(cor, COR.musgo, 0.55);
    return cor;
  };
}

/** Reboco com manchas e borda suja embaixo. */
export function reboco(base = COR.reboco, escuro = COR.rebocoEscuro, claro = COR.rebocoClaro, seed = 0): Material {
  return (x, y) => {
    const n = ruido(x + seed * 31, y, 10), m = ruido(x, y + seed * 17, 4);
    let cor = mix(base, claro, clamp01((n - 0.45) * 2.2) * 0.7);
    cor = mix(cor, escuro, clamp01((0.4 - n) * 2.5) * 0.8);
    if (m > 0.82) cor = mix(cor, escuro, 0.35);
    return cor;
  };
}

/** Tábuas: veios ao longo do comprimento, junta escura entre tábuas. */
export function tabuas(o: { larg: number; vertical?: boolean; base?: RGB; clara?: RGB; escura?: RGB; seed?: number }): Material {
  const base = o.base ?? COR.madeira, clara = o.clara ?? COR.madeiraClara, escura = o.escura ?? COR.madeiraEscura, s = o.seed ?? 0;
  return (x, y) => {
    const a = o.vertical ? x : y, b = o.vertical ? y : x;
    const i = Math.floor(a / o.larg), f = a - i * o.larg;
    if (f < 1) return escura;
    const t = hash(i, 11, s);
    let cor = mix(base, t > 0.5 ? clara : escura, Math.abs(t - 0.5));
    const veio = ruido(b * 0.15 + i * 40, f * 1.5, 3);
    cor = mix(cor, escura, clamp01((veio - 0.62) * 2.5) * 0.6);
    if (f < 2) cor = mix(cor, clara, 0.35);
    return cor;
  };
}

/** Viga: madeira escura com face iluminada de um lado. */
export function viga(base = COR.madeira, clara = COR.madeiraClara): Material {
  return (x, y) => mix(base, clara, clamp01((ruido(x, y * 0.3, 5) - 0.5) * 1.6) * 0.5);
}

/** Telhas em escama (telhado vermelho) em fiadas inclinadas. */
export function telhas(o: { w: number; h: number; base: RGB; clara: RGB; escura: RGB; inclina?: number; seed?: number; ox?: number; oy?: number }): Material {
  const k = o.inclina ?? 0, s = o.seed ?? 3;
  return (x, y) => {
    const yy = y - (o.oy ?? 0) - (x - (o.ox ?? 0)) * k;
    const fila = Math.floor(yy / o.h), fy = yy - fila * o.h;
    const xx = x - (o.ox ?? 0) + (fila % 2) * o.w * 0.5;
    const col = Math.floor(xx / o.w), fx = xx - col * o.w;
    const borda = Math.abs(fx - o.w / 2) / (o.w / 2);              // 0 no meio da telha, 1 na junta
    const arco = o.h - 1 - borda * borda * 2.2;                     // fundo arredondado
    const t = hash(col, fila, s);
    let cor = mix(o.base, t > 0.5 ? o.clara : o.escura, Math.abs(t - 0.5) * 1.2);
    if (fy > arco) cor = o.escura;                                   // sombra sob a telha de cima
    else if (fy < 1.5) cor = mix(cor, o.clara, 0.5);
    if (borda > 0.9) cor = mix(cor, o.escura, 0.6);
    if (ruido(x, y, 12) > 0.72) cor = mix(cor, COR.musgo, 0.35);
    return cor;
  };
}

/** Céu noturno: degradê, faixas de nuvem e estrelas. */
export function ceu(horizonte: number): Material {
  return (x, y) => {
    const t = y / horizonte;
    let cor = t < 0.5 ? mix(COR.ceuTopo, COR.ceuMeio, t * 2) : mix(COR.ceuMeio, COR.ceuHorizonte, clamp01((t - 0.5) * 2));
    // nuvens em faixas, mais claras perto do horizonte e no centro (brilho do portão)
    const faixa = ruido(x * 0.35, y * 1.6, 40) * 0.65 + ruido(x, y * 2, 14) * 0.35;
    const meio = 1 - Math.min(1, Math.abs(x - 480) / 520);
    const nv = smooth(0.52, 0.8, faixa) * (0.35 + 0.65 * t) * (0.6 + 0.4 * meio);
    cor = mix(cor, t > 0.55 ? COR.nuvemClara : COR.nuvem, nv * 0.75);
    if (t < 0.75 && hash(x, y, 77) > 0.9985) cor = mix(cor, COR.estrela, 0.7 + hash(x, y, 5) * 0.3);
    return cor;
  };
}

/**
 * Paralelepípedos da rua em perspectiva. O plano da rua converge para (vx, hy).
 * A célula é medida no plano (u, v), então as pedras crescem para perto da câmera.
 */
export function paralelepipedos(vx: number, hy: number): Material {
  return (x, y) => {
    const dy = y - hy;
    if (dy <= 0.5) return COR.pedraRua;
    const v = 4000 / dy, u = (x - vx) / dy * 40;
    const fila = Math.floor(v / 9), fv = v / 9 - fila;
    const uu = u + (fila % 2) * 7 + hash(fila, 2, 9) * 14;
    const col = Math.floor(uu / 14), fu = uu / 14 - col;
    const junta = Math.max(0.06, 2.2 / dy * 4);                       // junta com ~1 px de largura na tela
    if (fv < junta * 2.2 || fu < junta) return COR.juntaRua;
    const t = hash(col, fila, 4);
    let cor = mix(COR.pedraRua, t > 0.55 ? COR.pedraRuaClara : COR.juntaRua, Math.abs(t - 0.55) * 0.9);
    // pedra arredondada: aresta de cima clara, de baixo escura
    if (fv < 0.25) cor = mix(cor, COR.pedraRuaClara, 0.35);
    if (fv > 0.8) cor = mix(cor, COR.juntaRua, 0.4);
    cor = mix(cor, COR.terra, clamp01((ruido(x, y, 18) - 0.62) * 2) * 0.5);
    return cor;
  };
}

/** Fogo da forja: brasa embaixo, línguas de chama para cima. */
export function fogo(cx: number, base: number, alt: number, larg: number): Material {
  return (x, y) => {
    const h = (base - y) / alt, d = Math.abs(x - cx) / larg;
    const chama = h + d * 1.2 + (ruido(x * 1.4, y * 0.6, 4) - 0.5) * 0.7;
    if (chama > 1.05) return null;
    if (chama > 0.8) return COR.fogo1;
    if (chama > 0.5) return COR.fogo2;
    return mix(COR.fogo3, COR.fogo2, chama);
  };
}

export const escurece = (m: Material, k: number): Material => (x, y) => { const c = m(x, y); return c ? mul(c, k) : null; };
