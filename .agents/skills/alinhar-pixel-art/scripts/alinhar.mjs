#!/usr/bin/env node
// Alinha pixel art de IA (ou textura procedural) numa grade real, com a paleta do jogo.
// Motor: spritefusion-pixel-snapper (MIT, Hugo Duprez), compilado para WASM. Funciona só com Node 20+.
import { readFileSync, writeFileSync, mkdirSync, readdirSync, statSync, existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve, extname, basename } from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = dirname(fileURLToPath(import.meta.url));
const { process_image } = createRequire(import.meta.url)('./snapper/spritefusion_pixel_snapper.cjs');
const raiz = resolve(aqui, '../../../..');

const uso = `Uso: npm run alinhar -- <entrada.png|.jpg|pasta> <saída.png|pasta> [opções]
  --jogo <id>        usa a paleta de generated/projects/<id>/perfil/regras.json
  --papeis a,b       só as cores com esses papéis (ex.: pedra_fria,pedra_quente)
  --paleta hex,hex   paleta direta, no lugar de --jogo
  --cores <n>        sem paleta: reduz para n cores (padrão 16)
  --pixel <n>        tamanho do pixel na entrada; sem isso, detecta sozinho
  --forcar           grava por cima da saída`;

const args = process.argv.slice(2);
const op = {}, livres = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--forcar') op.forcar = true;
  else if (args[i].startsWith('--')) op[args[i].slice(2)] = args[++i];
  else livres.push(args[i]);
}
const sair = (msg) => { console.error(msg); process.exit(2); };
const conhecidas = ['jogo', 'papeis', 'paleta', 'cores', 'pixel', 'forcar'];
for (const k in op) if (!conhecidas.includes(k) || op[k] === undefined) sair(`Opção inválida: --${k}\n${uso}`);
if (livres.length !== 2) sair(uso);
const [entrada, saida] = livres.map((p) => resolve(p));
if (!existsSync(entrada)) sair(`Não achei ${entrada}`);
if (entrada === saida) sair('A saída precisa ser outro caminho. O original fica como está.');

let paleta = op.paleta?.replaceAll('#', '');
if (op.jogo) {
  const arq = join(raiz, 'Assets Libary/generated/projects', op.jogo, 'perfil/regras.json');
  if (!existsSync(arq)) sair(`Sem perfil: ${arq}`);
  const papeis = op.papeis?.split(',');
  const todas = JSON.parse(readFileSync(arq, 'utf8')).paleta;
  for (const p of papeis ?? []) if (!todas.some((c) => c.papel === p))
    sair(`Papel desconhecido: ${p}. Existem: ${[...new Set(todas.map((c) => c.papel))].join(', ')}`);
  const cores = todas.filter((c) => !papeis || papeis.includes(c.papel));
  paleta = [...new Set(cores.map((c) => c.hex.replace('#', '').toLowerCase()))].join(',');
} else if (op.papeis) sair('--papeis precisa de --jogo');

const num = (v) => { if (v === undefined) return undefined; const n = Number(v); if (!(n > 0)) sair(`Número inválido: ${v}`); return n; };
const cores = num(op.cores) ?? 16, pixel = num(op.pixel);
const emLote = statSync(entrada).isDirectory();
const lista = emLote
  ? readdirSync(entrada).filter((f) => /\.(png|jpe?g)$/i.test(f)).map((f) => [join(entrada, f), join(saida, basename(f, extname(f)) + '.png')])
  : [[entrada, saida]];
let falhas = 0;
for (const [de, para] of lista) {
  if (existsSync(para) && !op.forcar) { console.error(`Já existe: ${para} (use --forcar)`); falhas++; continue; }
  try {
    const png = Buffer.from(process_image(readFileSync(de), cores, pixel, paleta));
    mkdirSync(dirname(para), { recursive: true });
    writeFileSync(para, png);
    console.log(`${basename(de)} -> ${para} (${png.readUInt32BE(16)}x${png.readUInt32BE(20)} px)`);
  } catch (e) { console.error(`${basename(de)}: ${e.message ?? e}`); falhas++; }
}
process.exit(falhas ? 1 : 0);
