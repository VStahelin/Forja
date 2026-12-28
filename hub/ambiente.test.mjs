// Separação entre esta Forja e qualquer outra. A outra dos testes é sintética, e os caminhos reais só são comparados.
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { once } from 'node:events';
import { existsSync } from 'node:fs';
import { mkdir, readFile, readdir, symlink, unlink, writeFile, stat } from 'node:fs/promises';
import { createServer } from 'node:net';
import { userInfo } from 'node:os';
import { join, resolve } from 'node:path';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { inventory } from './projetos/inventario.mjs';
import { session } from './runtime/session.mjs';
import { conferirArgumentos, dados, deOutra, lugar, kanbanHome, catalogoHome, chaveGoogle, portas, proprio, root } from './ambiente.mjs';

test('AMB-01 padrões sem nenhuma variável ficam nesta pasta e recusam outra Forja', async t => {
  const run = await session('AMB'); t.after(() => run.finish());
  const guardadas = Object.keys(process.env).filter(k => /^(FORJA_|FORGE_|ASSET_|ESTUDIO_)/.test(k)).map(k => [k, process.env[k]]);
  for (const [k] of guardadas) delete process.env[k];
  try {
    for (const path of [kanbanHome(), catalogoHome(), chaveGoogle()]) assert.ok(path.startsWith(join(root, '.dados')), path);
    assert.equal(dados, join(root, '.dados'));
  } finally { for (const [k, v] of guardadas) process.env[k] = v; }
  const casa = userInfo().homedir, original = join(run.dir, 'tmp/outra forja');
  for (const pasta of ['hub', 'forja-2d', 'forja-3d', 'Assets Libary']) await mkdir(join(original, pasta), { recursive: true });
  await writeFile(join(original, 'hub/workspace.mjs'), '');
  for (const path of [join(casa, '.forja/kanban'), join(casa, '.forja/novo/x.json'), join(casa, '.codex/worktrees/1328/x'), join(original, 'Assets Libary'), join(original, 'nada/../Assets Libary/x')]) {
    assert.ok(deOutra(path), path);
    assert.throws(() => proprio(path), { code: 'DADOS_DE_OUTRA' });
  }
  if (process.platform === 'win32') assert.ok(deOutra(join(casa, '.FORJA/Kanban').toUpperCase()));
  for (const path of [casa, resolve(root, '..'), root]) assert.throws(() => proprio(path), { code: 'DADOS_DE_OUTRA' });
  for (const path of [join(casa, '.forja-outra'), original + '-copia', join(root, 'Assets Libary')]) assert.ok(!deOutra(path));
  assert.equal(lugar(join(root, 'Assets Libary'), dados), './Assets Libary');
  for (const arg of [join(original, 'x.wav'), '--out-dir=' + join(original, 'x')]) assert.throws(() => conferirArgumentos([arg], root), { code: 'DADOS_DE_OUTRA' });
  conferirArgumentos(['export', 'icones/chave', '--gap=8', 'https://exemplo.test/a', '| d4 a4 / f4 |'], root);
  for (const porta of [8780, 5174, 5173, 5199, 8080, 8765, 8796]) assert.ok(!Object.values(portas).includes(porta));
});

test('AMB-02 painel, CLI e MCP recusam o quadro e o acervo de outra Forja', { timeout: 60000 }, async t => {
  const run = await session('AMB'), falsa = join(run.dir, 'original'), acervo = join(falsa, 'Assets Libary'), quadros = join(falsa, '.forja/kanban');
  const atalho = join(run.dir, 'tmp/atalho');
  t.after(async () => { await unlink(atalho).catch(() => {}); await run.finish(); });
  await mkdir(join(acervo, 'generated/projects/jogo'), { recursive: true });
  await mkdir(quadros, { recursive: true });
  await writeFile(join(quadros, 'jogo.json'), '{"quadro":"da original"}');
  await writeFile(join(acervo, 'generated/projects/jogo/peca.txt'), 'da original');
  await symlink(falsa, atalho, 'junction');
  const antes = await inventory(falsa), env = { ...run.env, FORJA_PROTEGIDAS: JSON.stringify([falsa]) };
  const casos = [{ ASSET_LIBRARY_ROOT: acervo }, { FORJA_KANBAN_HOME: quadros }, { ASSET_LIBRARY_ROOT: join(atalho, 'Assets Libary') }, { FORJA_KANBAN_HOME: join(atalho, '.forja/kanban') }, { ASSET_LIBRARY_ROOT: run.dir }];
  await Promise.all(casos.flatMap(extra => [['hub/server.mjs'], ['hub/kanban-mcp.mjs'], ['hub/kanban.mjs', 'jogo', run.env.FORJA_TEST_GAME],
    ...(extra.ASSET_LIBRARY_ROOT ? [['hub/cli.mjs', '2d', 'new-project', 'novo', '--style'], ['hub/catalogo/cli.mjs', 'sincronizar']] : [])].map(async args => {
    const child = spawn(process.execPath, args, { cwd: root, env: { ...env, ...extra }, windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] });
    let texto = ''; for (const canal of [child.stdout, child.stderr]) canal.on('data', c => { texto += c; });
    const [code] = await once(child, 'close');
    assert.notEqual(code, 0, args.join(' '));
    assert.match(texto, /não usa os dados de outra instalação/, args.join(' ') + JSON.stringify(extra));
  })));
  // Com raízes próprias, um destino da original no argumento também é recusado.
  for (const args of [['3d', 'raw', 'project', 'init', join(acervo, 'x')], ['2d', 'export', 'jogo', '--out-dir=' + acervo], ['audio', 'editar', 'a.wav', join(atalho, 'b.wav')]]) {
    const r = spawnSync(process.execPath, ['hub/cli.mjs', ...args], { cwd: root, env, encoding: 'utf8', windowsHide: true });
    assert.equal(r.status, 1); assert.match(r.stderr, /não usa os dados/);
  }
  assert.deepEqual(await inventory(falsa), antes);
});

test('AMB-03 backup do jogo feito por outra instalação não é sobrescrito', async t => {
  const run = await session('AMB');
  const client = new Client({ name: 'amb', version: '1.0.0' });
  t.after(async () => { await client.close(); await run.finish(); });
  const jogo = run.env.FORJA_TEST_GAME, arquivo = join(jogo, 'docs/planejamento/kanban-jogo.json');
  assert.equal(spawnSync(process.execPath, ['hub/kanban.mjs', 'jogo', jogo], { cwd: root, env: run.env, windowsHide: true }).status, 0);
  await client.connect(new StdioClientTransport({ command: process.execPath, args: [join(root, 'hub/kanban-mcp.mjs')], env: run.env }));
  const chamar = (acao, args) => client.callTool({ name: 'kanban_' + acao, arguments: { project: 'jogo', ...args } });
  await chamar('create', { revision: 0, card: { title: 'Meu' } });
  const card = { id: 1, title: 'Da original', type: 'task', parent: null, description: '', assignee: '', priority: 'normal', status: 'todo', archived: false, created: '2026-01-01T00:00:00.000Z', updated: '2026-01-01T00:00:00.000Z', comments: [] };
  const alheio = JSON.stringify({ format: 1, project: 'jogo', revision: 9, next: 2, cards: [card] });
  await mkdir(join(jogo, 'docs/planejamento'), { recursive: true });
  await writeFile(arquivo, alheio);
  const recusado = await chamar('backup', { revision: 1 });
  assert.match(recusado.content[0].text, /outra instalação/);
  assert.equal(await readFile(arquivo, 'utf8'), alheio);
  const { board } = (await chamar('restore', { revision: 1, confirm: true })).structuredContent;
  assert.equal(board.cards[0].title, 'Da original');
  assert.ok(!(await chamar('backup', { revision: board.revision })).isError);
  const salvo = (await chamar('update', { revision: board.revision, id: 1, patch: { title: 'Outro' } })).structuredContent.board.revision;
  assert.ok(!(await chamar('backup', { revision: salvo })).isError);
});

// Nome, tamanho e data dos quadros desta instalação, que nenhum teste pode tocar.
const quadrosDaqui = async () => { const p = join(root, '.dados/kanban'); return existsSync(p) ? Promise.all((await readdir(p)).sort().map(async n => { const s = await stat(join(p, n)); return [n, s.size, s.mtimeMs]; })) : null; };

test('AMB-04 painel com as portas padrão convive com outra instalação', { timeout: 60000 }, async t => {
  const run = await session('AMB'), ocupadas = [], antes = await quadrosDaqui();
  t.after(async () => { for (const s of ocupadas) s.close(); await run.finish(); });
  // Se a original estiver aberta, as portas dela já estão ocupadas. Senão, o teste as ocupa.
  for (const porta of [8780, 5174]) {
    const s = createServer();
    await new Promise(ok => { s.once('error', ok); s.listen(porta, '127.0.0.1', () => { ocupadas.push(s); ok(); }); });
  }
  const { FORGE_PORT: _, ...env } = run.env;
  const child = spawn(process.execPath, ['hub/server.mjs'], { cwd: root, env, windowsHide: true, stdio: ['ignore', 'pipe', 'pipe', 'ipc'] });
  const fim = once(child, 'exit');
  let texto = ''; for (const canal of [child.stdout, child.stderr]) canal.on('data', c => { texto += c; });
  for (let i = 0; i < 300 && !/em http/.test(texto); i++) await new Promise(r => setTimeout(r, 100));
  try {
    assert.match(texto, new RegExp(`em http://127\\.0\\.0\\.1:${portas.painel}/`));
    const { origins } = await (await fetch(`http://127.0.0.1:${portas.painel}/api/workbench`)).json();
    // O Vite passa para a próxima porta livre quando outra janela desta instalação já usa a padrão.
    const vite = Number(new URL(origins['2d']).port);
    assert.ok(vite >= portas.vite && vite < portas.vite + 10, String(vite));
  } finally { if (child.connected) child.disconnect(); await fim; }
  assert.deepEqual(await quadrosDaqui(), antes);
});
