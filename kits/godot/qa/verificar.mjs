#!/usr/bin/env node
// Confere o projeto Godot depois de uma edição: tudo abre, os testes passam e o estilo do GDScript está limpo.
// Uso: node tools/qa/verificar.mjs [--testes] [--estilo arquivo.gd ...]
// --testes roda cada .gd de run-tests/ na raiz (scripts SceneTree que terminam com quit()).
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, readdirSync } from 'node:fs';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { acharGodot, acharProjeto, versaoDoGodot, versaoDoProjeto } from './godot.mjs';

const aqui = dirname(fileURLToPath(import.meta.url));
const raiz = resolve(aqui, '../..');
const args = process.argv.slice(2);
let falhou = false, jogo, godot;

const rodar = (extra, segundos) => new Promise((ok) => {
  const p = spawn(godot, ['--headless', '--path', jogo, ...extra]);
  let log = '', estourou = false;
  p.stdout.on('data', (d) => (log += d)); p.stderr.on('data', (d) => (log += d));
  const t = setTimeout(() => { estourou = true; p.kill('SIGKILL'); }, segundos * 1000);
  p.on('error', (e) => { clearTimeout(t); ok({ log: String(e), codigo: 1, estourou }); });
  p.on('close', (codigo) => { clearTimeout(t); ok({ log, codigo, estourou }); });
});
const script = (arquivo) => ['--fixed-fps', '30', '--script', arquivo];
const erros = (log) => {
  const l = log.split(/\r?\n/), r = [];
  l.forEach((x, i) => { if (/SCRIPT ERROR|SHADER ERROR|Parse Error/.test(x)) r.push(`${x.trim()} ${(l[i + 1] ?? '').trim()}`); });
  return [...new Set(r)];
};

if (args.includes('--estilo')) {
  const arquivos = args.slice(args.indexOf('--estilo') + 1).filter((a) => !a.startsWith('--'));
  if (!arquivos.length) { console.error('Informe os arquivos depois de --estilo'); process.exit(2); }
  const win = process.platform === 'win32';
  const tem = (c, a) => spawnSync(c, [...a, '--version'], { shell: win }).status === 0;
  const opcoes = [['gdlint', []], ['python', ['-m', 'gdtoolkit.linter']], ['uvx', ['--from', 'gdtoolkit==4.8.0', 'gdlint']]];
  const [cmd, pre] = opcoes.find(([c, a]) => tem(c, a)) ?? [];
  if (!cmd) { console.log('Estilo: não rodou. Instale com: python -m pip install --user gdtoolkit==4.8.0'); falhou = true; }
  else falhou = spawnSync(cmd, [...pre, ...arquivos.map((a) => (win ? `"${resolve(a)}"` : resolve(a)))], { stdio: 'inherit', shell: win, cwd: aqui }).status !== 0;
} else {
  try {
    jogo = acharProjeto(raiz);
    const quer = versaoDoProjeto(jogo);
    godot = acharGodot(quer);
    const tem = versaoDoGodot(godot);
    if (!tem) throw new Error(`O Godot não respondeu a --version: ${godot}`);
    // Abrir com outra versão pode converter arquivos do projeto, então para aqui.
    if (quer && tem !== quer) throw new Error(`O projeto é do Godot ${quer} e achei o ${tem}. Defina GODOT_PATH com o ${quer}.`);
  } catch (e) { console.error(e.message); process.exit(2); }
  // Sem .godot/ as classes, imagens e extensões ainda não foram registradas.
  if (!existsSync(join(jogo, '.godot'))) {
    console.log('Primeira vez: importando o projeto');
    const i = await rodar(['--import'], 300);
    if (i.codigo !== 0 || i.estourou) { console.log('FALHOU importar o projeto\n' + i.log.slice(-1500)); process.exit(1); }
  }
  const r = await rodar(script(join(aqui, 'carregar_tudo.gd')), 120);
  const ruins = r.log.split(/\r?\n/).filter((x) => x.startsWith('NAO_ABRE'));
  const total = /^CARREGADOS (\d+)/m.exec(r.log)?.[1];
  const e = erros(r.log);
  const ok = r.codigo === 0 && !e.length && !r.estourou && total !== undefined;
  console.log(`${ok ? 'OK    ' : 'FALHOU'} abrir scripts, cenas e shaders (${total ?? '?'} arquivos)${r.estourou ? ' (não terminou em 120 s)' : ''}`);
  [...ruins, ...e].slice(0, 20).forEach((x) => console.log('       ' + x));
  falhou = !ok;
  if (args.includes('--testes')) {
    const pasta = join(raiz, 'run-tests');
    const t = existsSync(pasta) ? readdirSync(pasta).filter((f) => f.endsWith('.gd')) : [];
    if (!t.length) console.log('Testes: nenhum .gd em run-tests/');
    await Promise.all(t.map(async (f) => {
      const x = await rodar(script(join(pasta, f)), 90), er = erros(x.log);
      const bom = !er.length && !x.estourou && x.codigo === 0;
      console.log(`${bom ? 'OK    ' : 'FALHOU'} ${f}${x.estourou ? ' (não terminou em 90 s)' : ''}`);
      er.slice(0, 5).forEach((l) => console.log('       ' + l));
      falhou ||= !bom;
    }));
  }
}
process.exit(falhou ? 1 : 0);
