#!/usr/bin/env node
// Ferramentas de apoio: conferir e inspecionar GLB, comparar prints e gerar som. Nenhuma altera o arquivo de entrada.
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { basename, dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const aqui = dirname(fileURLToPath(import.meta.url)), raiz = resolve(aqui, '..');
const require = createRequire(import.meta.url);
const sair = (msg, codigo = 2) => { console.error(msg); process.exit(codigo); };
const usos = {
  'validar-glb': 'npm run validar-glb -- <arquivo.glb | pasta> [outro ...] [--json]',
  'inspecionar-glb': 'npm run inspecionar-glb -- <arquivo.glb>',
  'comparar-prints': 'npm run comparar-prints -- <antes.png> <depois.png> <diferenca.png> [--tolerancia 0.1]',
  'gerar-som': 'npm run gerar-som -- <som.json | modelo> <saida.wav> [--forcar]\n  modelos: pickupCoin, laserShoot, explosion, powerUp, hitHurt, jump, blipSelect, synth, tone, click',
};
const [acao, ...args] = process.argv.slice(2);
if (!usos[acao]) sair('Uso:\n' + Object.values(usos).join('\n'));
const uso = 'Uso: ' + usos[acao];

const permitidas = { 'validar-glb': ['json'], 'comparar-prints': ['tolerancia'], 'gerar-som': ['forcar'], 'inspecionar-glb': [] }[acao];
const op = {}, livres = [];
for (let i = 0; i < args.length; i++) {
  if (!args[i].startsWith('--')) { livres.push(args[i]); continue; }
  const k = args[i].slice(2);
  if (!permitidas.includes(k)) sair(`Opção inválida: --${k}\n${uso}`);
  op[k] = k === 'tolerancia' ? args[++i] : true;
}
const entrada = (p) => { const r = resolve(p); if (!existsSync(r)) sair(`Não achei ${r}`); return r; };
const destino = (p, ...entradas) => {
  const r = resolve(p);
  if (entradas.includes(r)) sair('A saída precisa ser outro caminho. O original fica como está.');
  mkdirSync(dirname(r), { recursive: true });
  return r;
};

if (acao === 'validar-glb') {
  if (!livres.length) sair(uso);
  const { validateBytes } = require('gltf-validator');
  const relatorios = [];
  const arquivos = livres.map(entrada).flatMap((p) => (statSync(p).isDirectory() ? readdirSync(p).filter((f) => /\.glb$/i.test(f)).map((f) => join(p, f)) : [p]));
  if (!arquivos.length) sair('Nenhum .glb encontrado.');
  for (const arquivo of arquivos) {
    let r;
    try { r = await validateBytes(new Uint8Array(readFileSync(arquivo)), { uri: basename(arquivo), maxIssues: 0 }); }
    catch (e) { r = { uri: basename(arquivo), issues: { numErrors: 1, numWarnings: 0, messages: [{ code: 'ARQUIVO_INVALIDO', message: String(e.message ?? e), severity: 0 }] } }; }
    relatorios.push(r);
    if (op.json) continue;
    const { numErrors, numWarnings, messages } = r.issues;
    console.log(`${numErrors ? 'FALHOU' : 'OK    '} ${basename(arquivo)} · ${numErrors} erros · ${numWarnings} avisos`);
    // Severidade 0 é erro e 1 é aviso. Repetições do mesmo código viram uma linha.
    const grupos = new Map();
    for (const m of messages.filter((x) => x.severity < 2)) {
      const g = grupos.get(m.code) ?? { ...m, n: 0 };
      g.n++; grupos.set(m.code, g);
    }
    for (const g of [...grupos.values()].sort((a, b) => a.severity - b.severity))
      console.log(`       ${g.severity ? 'aviso' : 'erro '} ${g.code} (${g.n}×): ${g.message}${g.pointer ? ` em ${g.pointer}` : ''}`);
  }
  if (op.json) console.log(JSON.stringify(relatorios, null, 2));
  process.exitCode = relatorios.some((r) => r.issues.numErrors) ? 1 : 0;
} else if (acao === 'inspecionar-glb') {
  if (livres.length !== 1) sair(uso);
  const arquivo = entrada(livres[0]);
  const python = process.env.FORGE_PYTHON || (process.platform === 'win32' ? 'py' : 'python3.12');
  const versao = basename(python).toLowerCase().replace(/\.exe$/, '') === 'py' ? ['-3.12'] : [];
  const passos = [
    [process.execPath, [join(raiz, 'node_modules/@gltf-transform/cli/bin/cli.js'), 'inspect', arquivo, '--format', process.stdout.isTTY ? 'pretty' : 'md']],
    [python, [...versao, join(aqui, 'medir-glb.py'), arquivo]],
  ];
  for (const [cmd, a] of passos) {
    const r = spawnSync(cmd, a, { stdio: 'inherit', windowsHide: true, env: { ...process.env, PYTHONUTF8: '1' } });
    if (r.error) sair(r.error.message, 1);
    if (r.status) process.exitCode = 1;
  }
} else if (acao === 'comparar-prints') {
  if (livres.length !== 3) sair(uso);
  const [antes, depois] = livres.slice(0, 2).map(entrada);
  const saida = destino(livres[2], antes, depois);
  const threshold = op.tolerancia === undefined ? 0.1 : Number(op.tolerancia);
  if (!(threshold >= 0 && threshold <= 1)) sair('--tolerancia vai de 0 a 1');
  const r = await require('odiff-bin').compare(antes, depois, saida, { threshold, failOnLayoutDiff: true });
  if (r.match) console.log('IGUAIS');
  else if (r.reason === 'layout-diff') console.log('DIFERENTES: os prints têm tamanhos diferentes. Sem imagem de diferença.');
  else console.log(`DIFERENTES: ${r.diffCount} pixels (${r.diffPercentage.toFixed(2)}%). Veja ${saida}`);
  process.exitCode = r.match ? 0 : 1;
} else {
  if (livres.length !== 2 || extname(livres[1]).toLowerCase() !== '.wav') sair(uso);
  const { sfxr } = require('jsfxr');
  const modelos = ['pickupCoin', 'laserShoot', 'explosion', 'powerUp', 'hitHurt', 'jump', 'blipSelect', 'synth', 'tone', 'click'];
  const deModelo = modelos.includes(livres[0]);
  if (!deModelo && extname(livres[0]).toLowerCase() !== '.json') sair(uso);
  const receita = deModelo ? null : entrada(livres[0]);
  const saida = destino(livres[1]);
  const receitaNova = saida.replace(/\.wav$/i, '.json');
  for (const f of deModelo ? [saida, receitaNova] : [saida]) if (existsSync(f) && !op.forcar) sair(`Já existe ${f}. Use --forcar para gravar por cima.`);
  let som;
  // O modelo sorteia os valores, então a receita fica ao lado do WAV para repetir o mesmo som.
  if (deModelo) som = JSON.parse(JSON.stringify({ ...sfxr.generate(livres[0]), sample_rate: 44100, sample_size: 16 }));
  else { try { som = JSON.parse(readFileSync(receita, 'utf8')); } catch (e) { sair(`JSON inválido em ${receita}: ${e.message}`); } }
  if (typeof som?.p_base_freq !== 'number') sair('O JSON não parece um som do jsfxr. Copie com o botão "serialize" de https://sfxr.me');
  const wav = Buffer.from(sfxr.toWave(som).dataURI.split(',')[1], 'base64');
  // Lê o próprio WAV: canais, taxa e bits ficam no cabeçalho de 44 bytes.
  const canais = wav.readUInt16LE(22), taxa = wav.readUInt32LE(24), bits = wav.readUInt16LE(34), dados = wav.subarray(44);
  const passo = bits / 8;
  let pico = 0;
  for (let i = 0; i + passo <= dados.length; i += passo) pico = Math.max(pico, bits === 8 ? Math.abs(dados[i] - 128) / 128 : Math.abs(dados.readInt16LE(i)) / 32768);
  const segundos = dados.length / passo / canais / taxa;
  if (!segundos || pico < 0.001) sair('O som saiu vazio ou mudo. Nada foi gravado.', 1);
  writeFileSync(saida, wav);
  if (deModelo) writeFileSync(receitaNova, JSON.stringify(som, null, 2) + '\n');
  console.log(`${basename(saida)} · ${segundos.toFixed(2)} s · ${taxa} Hz · ${bits} bits · pico ${(pico * 100).toFixed(0)}%${deModelo ? `\nReceita: ${receitaNova}` : ''}`);
}
