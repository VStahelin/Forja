#!/usr/bin/env node
// Validador genérico da Forja (regras S).
// Lê o perfil do jogo em Assets Libary/generated/projects/<jogo>/perfil/regras.json
// e checa um .glb ou .png. Imprime só as regras que falharam, com o número medido.
//
// Uso:
//   node .agents/skills/ciclo-de-vida/scripts/validar.mjs <jogo> <arquivo> --tipo <tipo> [--json] [--perfil <regras.json>]
//   npm run validar -- <jogo> <arquivo> --tipo <tipo>
//
// Saída: código 0 se tudo passou, 1 se alguma regra falhou, 2 se o uso estiver errado.

import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const forjaRoot = path.resolve(here, '../../../..');

// ---------- argumentos ----------
const args = process.argv.slice(2);
const flags = {};
const pos = [];
for (let i = 0; i < args.length; i++) {
  if (args[i].startsWith('--')) {
    const k = args[i].slice(2);
    const v = args[i + 1] && !args[i + 1].startsWith('--') ? args[++i] : true;
    flags[k] = v;
  } else pos.push(args[i]);
}
const [jogo, arquivo] = pos;
if (!jogo || !arquivo) {
  console.error('Uso: validar <jogo> <arquivo> --tipo <tipo> [--json] [--perfil <regras.json>]');
  process.exit(2);
}

function acharBiblioteca() {
  if (process.env.ASSET_LIBRARY_ROOT) return process.env.ASSET_LIBRARY_ROOT;
  for (const n of ['Assets Libary', 'Assets Library']) {
    const p = path.join(forjaRoot, n);
    if (fs.existsSync(p)) return p;
  }
  return path.join(forjaRoot, 'Assets Libary');
}
const perfilPath = flags.perfil
  ? path.resolve(flags.perfil)
  : path.join(acharBiblioteca(), 'generated', 'projects', jogo, 'perfil', 'regras.json');
if (!fs.existsSync(perfilPath)) {
  console.error(`Perfil não encontrado: ${perfilPath}`);
  process.exit(2);
}
const perfil = JSON.parse(fs.readFileSync(perfilPath, 'utf8'));
const arqPath = path.resolve(arquivo);
if (!fs.existsSync(arqPath)) {
  console.error(`Arquivo não encontrado: ${arqPath}`);
  process.exit(2);
}
const tipo = flags.tipo || null;
const paramsTipo = tipo ? perfil.tipos?.[tipo] : null;
if (tipo && !paramsTipo) {
  console.error(`Tipo "${tipo}" não existe no perfil. Tipos: ${Object.keys(perfil.tipos || {}).join(', ')}`);
  process.exit(2);
}

// ---------- utilidades ----------
const fmt = (n, d = 0) => Number(n).toLocaleString('pt-BR', { maximumFractionDigits: d, minimumFractionDigits: d });
const hexToRgb = (h) => {
  const s = h.replace('#', '');
  return [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)];
};
const linToSrgb = (c) => (c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055);
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const lum = (rgb) => (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255;

// ---------- PNG ----------
function decodePng(buf) {
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error('não é PNG');
  let off = 8, w, h, depth, ctype, interlace, plte = null, trns = null;
  const idat = [];
  while (off < buf.length) {
    const len = buf.readUInt32BE(off);
    const type = buf.toString('ascii', off + 4, off + 8);
    const data = buf.subarray(off + 8, off + 8 + len);
    if (type === 'IHDR') { w = data.readUInt32BE(0); h = data.readUInt32BE(4); depth = data[8]; ctype = data[9]; interlace = data[12]; }
    else if (type === 'PLTE') plte = data;
    else if (type === 'tRNS') trns = data;
    else if (type === 'IDAT') idat.push(data);
    else if (type === 'IEND') break;
    off += 12 + len;
  }
  if (depth !== 8 || interlace) return { w, h, pixels: null, motivo: `PNG ${depth} bits${interlace ? ' entrelaçado' : ''} não suportado` };
  const ch = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[ctype];
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const stride = w * ch;
  const out = Buffer.alloc(h * stride);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)];
    const src = raw.subarray(y * (stride + 1) + 1, (y + 1) * (stride + 1));
    for (let x = 0; x < stride; x++) {
      const a = x >= ch ? out[y * stride + x - ch] : 0;
      const b = y > 0 ? out[(y - 1) * stride + x] : 0;
      const c = x >= ch && y > 0 ? out[(y - 1) * stride + x - ch] : 0;
      let v = src[x];
      if (f === 1) v += a;
      else if (f === 2) v += b;
      else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      out[y * stride + x] = v & 255;
    }
  }
  const pixels = []; // [r,g,b,a]
  for (let i = 0; i < w * h; i++) {
    const p = i * ch;
    if (ctype === 6) pixels.push([out[p], out[p + 1], out[p + 2], out[p + 3]]);
    else if (ctype === 2) pixels.push([out[p], out[p + 1], out[p + 2], 255]);
    else if (ctype === 0) pixels.push([out[p], out[p], out[p], 255]);
    else if (ctype === 4) pixels.push([out[p], out[p], out[p], out[p + 1]]);
    else if (ctype === 3) { const k = out[p]; pixels.push([plte[k * 3], plte[k * 3 + 1], plte[k * 3 + 2], trns && k < trns.length ? trns[k] : 255]); }
  }
  return { w, h, pixels };
}

// ---------- GLB ----------
function lerGlb(buf) {
  if (buf.toString('ascii', 0, 4) !== 'glTF') throw new Error('não é GLB');
  let off = 12, json = null, bin = null;
  while (off < buf.length) {
    const len = buf.readUInt32LE(off), type = buf.readUInt32LE(off + 4);
    const data = buf.subarray(off + 8, off + 8 + len);
    if (type === 0x4e4f534a) json = JSON.parse(data.toString('utf8'));
    else if (type === 0x004e4942) bin = data;
    off += 8 + len;
  }
  return { gltf: json, bin };
}
const I4 = () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
function mul(a, b) { // column-major 4x4
  const o = new Array(16).fill(0);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k];
  return o;
}
function trs(n) {
  if (n.matrix) return n.matrix;
  const [tx, ty, tz] = n.translation || [0, 0, 0];
  const [x, y, z, w] = n.rotation || [0, 0, 0, 1];
  const [sx, sy, sz] = n.scale || [1, 1, 1];
  return [
    (1 - 2 * (y * y + z * z)) * sx, 2 * (x * y + z * w) * sx, 2 * (x * z - y * w) * sx, 0,
    2 * (x * y - z * w) * sy, (1 - 2 * (x * x + z * z)) * sy, 2 * (y * z + x * w) * sy, 0,
    2 * (x * z + y * w) * sz, 2 * (y * z - x * w) * sz, (1 - 2 * (x * x + y * y)) * sz, 0,
    tx, ty, tz, 1,
  ];
}
const apply = (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]];

function medirGlb(gltf, bin) {
  const scene = gltf.scenes?.[gltf.scene ?? 0];
  const roots = scene ? scene.nodes : (gltf.nodes || []).map((_, i) => i);
  // Matriz de mundo de cada nó.
  const mundo = new Array((gltf.nodes || []).length);
  const ordem = [];
  const andar = (i, parent) => { mundo[i] = mul(parent, trs(gltf.nodes[i])); ordem.push(i); for (const c of gltf.nodes[i].children || []) andar(c, mundo[i]); };
  for (const r of roots) andar(r, I4());
  // Malha com skin: o glTF ignora a transformação do nó e usa as juntas.
  // Na pose de bind, junta × inversa de bind leva o vértice ao mundo; usa a primeira junta.
  const matrizSkin = (skinIdx) => {
    const sk = gltf.skins[skinIdx];
    const j0 = sk.joints[0];
    if (sk.inverseBindMatrices == null || !bin || !mundo[j0]) return mundo[j0] || I4();
    const acc = gltf.accessors[sk.inverseBindMatrices];
    const bv = gltf.bufferViews[acc.bufferView];
    const off = (bv.byteOffset || 0) + (acc.byteOffset || 0);
    const ibm = [];
    for (let k = 0; k < 16; k++) ibm.push(bin.readFloatLE(off + k * 4));
    return mul(mundo[j0], ibm);
  };
  let tri = 0;
  const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
  for (const i of ordem) {
    const n = gltf.nodes[i];
    if (n.mesh == null) continue;
    const m = n.skin != null && gltf.skins?.[n.skin] ? matrizSkin(n.skin) : mundo[i];
    for (const p of gltf.meshes[n.mesh].primitives) {
      const mode = p.mode ?? 4;
      const pos = gltf.accessors[p.attributes.POSITION];
      const count = p.indices != null ? gltf.accessors[p.indices].count : pos.count;
      if (mode === 4) tri += Math.floor(count / 3);
      else if (mode === 5 || mode === 6) tri += Math.max(0, count - 2);
      if (pos.min && pos.max) {
        for (let c = 0; c < 8; c++) {
          const q = apply(m, [c & 1 ? pos.max[0] : pos.min[0], c & 2 ? pos.max[1] : pos.min[1], c & 4 ? pos.max[2] : pos.min[2]]);
          for (let k = 0; k < 3; k++) { min[k] = Math.min(min[k], q[k]); max[k] = Math.max(max[k], q[k]); }
        }
      }
    }
  }
  const texturas = [];
  for (const [i, img] of (gltf.images || []).entries()) {
    if (img.bufferView != null && bin) {
      const bv = gltf.bufferViews[img.bufferView];
      const data = bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength);
      texturas.push({ i, nome: img.name || `imagem ${i}`, mime: img.mimeType, data });
    } else texturas.push({ i, nome: img.name || img.uri || `imagem ${i}`, mime: img.mimeType, data: null });
  }
  return { tri, min, max, materiais: gltf.materials || [], texturas };
}

// ---------- checagens ----------
const falhas = [];
const naoRodadas = [];
const passou = [];
const falha = (id, msg) => falhas.push({ id, msg });
const nr = (id, msg) => naoRodadas.push({ id, msg });

const ext = path.extname(arqPath).slice(1).toLowerCase();
const nomeArq = path.basename(arqPath);
let glb = null, png = null;
try {
  if (ext === 'glb') { const { gltf, bin } = lerGlb(fs.readFileSync(arqPath)); glb = { gltf, ...medirGlb(gltf, bin) }; }
  if (ext === 'png') png = decodePng(fs.readFileSync(arqPath));
} catch (e) { falha('FO-00', `arquivo ilegível: ${e.message}`); }

function coresDe(pixels, maxAmostras = 60000) {
  const passo = Math.max(1, Math.floor(pixels.length / maxAmostras));
  const out = [];
  for (let i = 0; i < pixels.length; i += passo) { const p = pixels[i]; if (p[3] > 8) out.push([p[0], p[1], p[2]]); }
  return out;
}
const juntar = (dst, src) => { for (const x of src) dst.push(x); };
function amostrasDeCor() {
  // PNG: os pixels. GLB: cor base de cada material + pixels das texturas embutidas.
  const out = [];
  if (png?.pixels) juntar(out, coresDe(png.pixels));
  if (glb) {
    for (const m of glb.materiais) {
      const f = m.pbrMetallicRoughness?.baseColorFactor;
      if (f && m.pbrMetallicRoughness?.baseColorTexture == null) out.push(f.slice(0, 3).map((c) => Math.round(linToSrgb(c) * 255)));
    }
    for (const t of glb.texturas) if (t.data && t.mime === 'image/png') { try { const d = decodePng(t.data); if (d.pixels) juntar(out, coresDe(d.pixels)); } catch {} }
  }
  return out;
}

const aplicaAoTipo = (r) => (!r.so_tipos || (tipo && r.so_tipos.includes(tipo))) && !(r.exceto_tipos && tipo && r.exceto_tipos.includes(tipo));
const aplicaAoFormato = (r) => !r.formatos || r.formatos.includes(ext);

for (const r of perfil.regras || []) {
  if (!aplicaAoTipo(r) || !aplicaAoFormato(r)) continue;
  const id = r.id;
  const ok = () => passou.push(id);
  switch (r.checa) {
    case 'formato': {
      const lista = (paramsTipo?.formatos) || r.permitidos;
      lista.includes(ext) ? ok() : falha(id, `formato .${ext} (permitidos: ${lista.join(', ')})`);
      break;
    }
    case 'nome': {
      const re = new RegExp(r.regex);
      re.test(nomeArq) ? ok() : falha(id, `nome "${nomeArq}" fora do padrão ${r.exemplo ? `(ex.: ${r.exemplo})` : r.regex}`);
      break;
    }
    case 'triangulos': {
      if (!glb) break;
      const faixa = paramsTipo?.triangulos;
      if (!faixa) { nr(id, 'sem --tipo, orçamento de triângulos desconhecido'); break; }
      const [lo, hi] = faixa;
      glb.tri > hi ? falha(id, `${fmt(glb.tri)} tri (máx. ${fmt(hi)})`) : glb.tri < lo ? falha(id, `${fmt(glb.tri)} tri (mín. ${fmt(lo)}: pode estar simples demais)`) : ok();
      break;
    }
    case 'altura': {
      if (!glb) break;
      const faixa = paramsTipo?.altura_m;
      if (!faixa) break;
      const h = glb.max[1] - glb.min[1];
      h < faixa[0] || h > faixa[1] ? falha(id, `altura ${fmt(h, 2)} m (esperado ${fmt(faixa[0], 2)} a ${fmt(faixa[1], 2)} m)`) : ok();
      break;
    }
    case 'grade': {
      if (!glb) break;
      const g = paramsTipo?.grade_m;
      if (!g) break;
      const tol = r.tolerancia_m ?? 0.02;
      const dims = [glb.max[0] - glb.min[0], glb.max[2] - glb.min[2]];
      // Lados finos (até meia grade, ex.: espessura de parede) ficam livres; os outros fecham em múltiplos da grade.
      const ruins = dims.filter((d) => d > g * 0.5 && Math.abs(d - Math.round(d / g) * g) > tol);
      ruins.length ? falha(id, `pegada ${dims.map((d) => fmt(d, 2)).join(' × ')} m não fecha na grade de ${g} m`) : ok();
      break;
    }
    case 'pivo_base': {
      if (!glb) break;
      const tol = r.tolerancia_m ?? 0.02;
      Math.abs(glb.min[1]) > tol ? falha(id, `base em y = ${fmt(glb.min[1], 3)} m (devia ser 0)`) : ok();
      break;
    }
    case 'pivo_centro': {
      if (!glb) break;
      if (paramsTipo?.pivo === 'canto') {
        const tol = r.tolerancia_m ?? 0.02;
        Math.abs(glb.min[0]) > tol || Math.abs(glb.min[2]) > tol ? falha(id, `pivô fora do canto da grade (mín. x ${fmt(glb.min[0], 2)}, z ${fmt(glb.min[2], 2)})`) : ok();
      } else {
        const frac = r.tolerancia_frac ?? 0.1;
        const cx = (glb.min[0] + glb.max[0]) / 2, cz = (glb.min[2] + glb.max[2]) / 2;
        const lx = (glb.max[0] - glb.min[0]) || 1, lz = (glb.max[2] - glb.min[2]) || 1;
        Math.abs(cx) > lx * frac || Math.abs(cz) > lz * frac ? falha(id, `pivô fora do centro (centro em x ${fmt(cx, 2)}, z ${fmt(cz, 2)} m)`) : ok();
      }
      break;
    }
    case 'roughness': {
      if (!glb) break;
      const ruins = glb.materiais.filter((m) => !isEmissivo(m) && (m.pbrMetallicRoughness?.roughnessFactor ?? 1) < r.min);
      ruins.length ? falha(id, `${ruins.length} material(is) brilhante(s): ${ruins.map((m) => `${m.name || '?'} ${fmt(m.pbrMetallicRoughness.roughnessFactor, 2)}`).join(', ')} (mín. ${r.min})`) : ok();
      break;
    }
    case 'metallic': {
      if (!glb) break;
      const ruins = glb.materiais.filter((m) => (m.pbrMetallicRoughness?.metallicFactor ?? 1) > r.max && m.pbrMetallicRoughness?.metallicRoughnessTexture == null);
      ruins.length ? falha(id, `${ruins.length} material(is) metálico(s) demais: ${ruins.map((m) => `${m.name || '?'} ${fmt(m.pbrMetallicRoughness?.metallicFactor ?? 1, 2)}`).join(', ')} (máx. ${r.max})`) : ok();
      break;
    }
    case 'emissivo_so_em': {
      if (!glb) break;
      const re = new RegExp(r.nomes.join('|'), 'i');
      const ruins = glb.materiais.filter((m) => isEmissivo(m) && !re.test(m.name || ''));
      ruins.length ? falha(id, `emissivo fora do permitido: ${ruins.map((m) => m.name || '?').join(', ')} (só ${r.nomes.join(', ')})`) : ok();
      break;
    }
    case 'sem_normal_map': {
      if (!glb) break;
      const ruins = glb.materiais.filter((m) => m.normalTexture);
      ruins.length ? falha(id, `normal map em: ${ruins.map((m) => m.name || '?').join(', ')}`) : ok();
      break;
    }
    case 'tamanho_textura': {
      const medidas = [];
      if (png) medidas.push({ nome: nomeArq, w: png.w, h: png.h });
      if (glb) for (const t of glb.texturas) if (t.data && t.mime === 'image/png') { try { const d = decodePng(t.data); medidas.push({ nome: t.nome, w: d.w, h: d.h }); } catch {} }
      if (png && paramsTipo?.textura_livre) { ok(); break; }
      const pot2 = (n) => (n & (n - 1)) === 0;
      const ruins = medidas.filter((m) => m.w > r.max || m.h > r.max || (r.potencia_de_2 && (!pot2(m.w) || !pot2(m.h))));
      ruins.length ? falha(id, ruins.map((m) => `${m.nome} ${m.w}×${m.h}`).join(', ') + ` (máx. ${r.max}${r.potencia_de_2 ? ', potência de 2' : ''})`) : ok();
      break;
    }
    case 'paleta': {
      const cores = amostrasDeCor();
      if (!cores.length) { nr(id, ext === 'glb' ? 'sem cor base nem textura PNG embutida (cor por vértice não é lida)' : 'sem pixels legíveis'); break; }
      const pal = perfil.paleta.map((c) => hexToRgb(c.hex ?? c));
      const tol = r.tolerancia ?? 40;
      const dentro = cores.filter((c) => pal.some((p) => dist(c, p) <= tol)).length / cores.length;
      dentro < r.fracao_min ? falha(id, `${fmt(dentro * 100)}% das cores perto da paleta (mín. ${fmt(r.fracao_min * 100)}%, tolerância ${tol})`) : ok();
      break;
    }
    case 'fracao_escura': {
      const cores = png?.pixels ? coresDe(png.pixels) : [];
      if (!cores.length) { nr(id, ext === 'png' ? 'sem pixels legíveis' : 'só para PNG'); break; }
      const esc = cores.filter((c) => lum(c) <= r.luminancia_max).length / cores.length;
      esc < r.min ? falha(id, `${fmt(esc * 100)}% da imagem é escura (mín. ${fmt(r.min * 100)}%)`) : ok();
      break;
    }
    default:
      nr(id, `checagem "${r.checa}" desconhecida pelo validador`);
  }
}
function isEmissivo(m) {
  const e = m.emissiveFactor || [0, 0, 0];
  return m.emissiveTexture != null || e.some((v) => v > 0.01) || m.extensions?.KHR_materials_emissive_strength != null;
}
if (ext === 'png' && png && !png.pixels) nr('CO', png.motivo);
if (!['glb', 'png'].includes(ext)) nr('*', `.${ext}: o validador lê só .glb e .png; regras de imagem ficam para a validação visual`);

// ---------- relatório ----------
const medidas = glb
  ? { triangulos: glb.tri, dimensoes_m: [0, 1, 2].map((k) => +(glb.max[k] - glb.min[k]).toFixed(3)), base_y: +glb.min[1].toFixed(3), materiais: glb.materiais.length, texturas: glb.texturas.length }
  : png ? { largura: png.w, altura: png.h } : {};
const rel = { jogo, perfil: perfil.versao, arquivo: nomeArq, tipo, passou: falhas.length === 0, falhas, nao_rodadas: naoRodadas, aprovadas: passou, medidas };
if (flags.json) console.log(JSON.stringify(rel, null, 2));
else {
  console.log(`${nomeArq} · ${jogo} v${perfil.versao}${tipo ? ` · ${tipo}` : ''}`);
  if (glb) console.log(`  ${fmt(glb.tri)} tri · ${rel.medidas.dimensoes_m.map((d) => fmt(d, 2)).join(' × ')} m · ${glb.materiais.length} materiais`);
  if (png) console.log(`  ${png.w} × ${png.h} px`);
  for (const f of falhas) console.log(`  ✗ ${f.id}: ${f.msg}`);
  for (const n of naoRodadas) console.log(`  · ${n.id} não rodada: ${n.msg}`);
  console.log(falhas.length ? `FALHOU em ${falhas.length} regra(s). Aprovadas: ${passou.join(', ') || 'nenhuma'}` : `PASSOU (${passou.join(', ')})`);
}
process.exit(falhas.length ? 1 : 0);
