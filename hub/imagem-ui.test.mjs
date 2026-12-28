// Aba Imagens e MCP de ponta a ponta com um Google falso. Não usa a chave real nem gasta crédito.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync } from 'node:fs';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { forge2d, library, root } from './workspace.mjs';

const { chromium } = createRequire(join(forge2d, 'package.json'))('playwright');
const chave = 'chave-de-teste-123';
const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=', 'base64');
const pedidos = [];
let falhar = false;
const google = createServer(async (req, res) => {
  let texto = '';
  for await (const parte of req) texto += parte;
  assert.equal(req.headers['x-goog-api-key'], chave);
  pedidos.push(JSON.parse(texto));
  await new Promise((r) => setTimeout(r, 600));
  res.writeHead(falhar ? 429 : 200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(falhar ? { error: { message: `Quota exceeded for ${chave}` } }
    : { status: 'completed', usage: { total_input_tokens: 54, total_output_tokens: 1120, output_tokens_by_modality: [{ modality: 'image', tokens: 1120 }], total_thought_tokens: 516 }, steps: [{ type: 'model_output', content: [{ type: 'image', mime_type: 'image/png', data: png.toString('base64') }] }] }));
});
google.listen(0, '127.0.0.1');
await once(google, 'listening');

const tmp = await mkdtemp(join(tmpdir(), 'forja-imagens-'));
const acervo = join(tmp, 'lib'), projetos = join(acervo, 'generated', 'projects');
for (const id of ['jogo-a', 'jogo-b']) await mkdir(join(projetos, id), { recursive: true });
await writeFile(join(tmp, 'chave.env'), `GEMINI_API_KEY=${chave}\n`);
const env = { ...process.env, ASSET_LIBRARY_ROOT: acervo, FORGE_PORT: '0', FORJA_GOOGLE_ENV: join(tmp, 'chave.env'), FORJA_GOOGLE_TESTE: `http://127.0.0.1:${google.address().port}` };
delete env.GEMINI_API_KEY;
const child = spawn(process.execPath, ['hub/server.mjs'], { cwd: root, windowsHide: true, stdio: ['ignore', 'pipe', 'inherit', 'ipc'], env });
const exit = once(child, 'exit');
let browser;
try {
  const url = await new Promise((yes, no) => {
    const timer = setTimeout(() => no(Error('Servidor indisponível')), 30000);
    child.stdout.on('data', (b) => { const o = String(b).match(/http:\/\/127.0.0.1:\d+/)?.[0]; if (o) { clearTimeout(timer); yes(o); } });
  });
  const enviar = (dados) => fetch(url + '/api/images', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(dados) });
  for (const ruim of [{ jogo: 'nao-existe', prompt: 'x' }, { jogo: '../fora', prompt: 'x' }, { jogo: 'jogo-a', prompt: ' ' }, { jogo: 'jogo-a', prompt: 'x', tamanho: '9K' }])
    assert.equal((await enviar(ruim)).status, 400);
  assert.equal(pedidos.length, 0);

  browser = await chromium.launch({ headless: true, ...(process.env.FORGE_BROWSER ? { executablePath: process.env.FORGE_BROWSER } : {}) });
  const page = await browser.newPage({ viewport: { width: 1400, height: 900 } });
  const erros = [];
  page.on('pageerror', (e) => erros.push(e.message));
  page.setDefaultTimeout(8000);
  const foto = async (nome) => { if (process.env.IM_SHOTS) await page.screenshot({ path: join(process.env.IM_SHOTS, nome + '.png') }); };
  await page.goto(url + '/#/p/jogo-b/imagens');
  await page.getByLabel('O que gerar').fill('Espada curta, pixel art');
  await page.getByLabel('Pasta e nome').fill('Ícones/Espada Curta');
  await page.getByLabel('Fundo transparente').check();
  // A cobrança aparece antes de gerar, e a estimativa acompanha tamanho e referências.
  await page.getByText('Cada imagem é cobrada na sua conta').waitFor();
  const custo = page.locator('.custo strong');
  assert.match(await custo.textContent(), /US\$ 0,038 a 0,064/);
  await page.locator('[name=size]').selectOption('4K');
  assert.match(await custo.textContent(), /US\$ 0,117 a 0,143/);
  await page.locator('[name=size]').selectOption('1K');
  await page.getByLabel('Imagens de referência').setInputFiles({ name: 'ref.png', mimeType: 'image/png', buffer: png });
  await page.locator('.referencias li').waitFor();
  assert.match(await custo.textContent(), /US\$ 0,039 a 0,065/);
  await foto('imagens-antes');
  const gerar = page.getByRole('button', { name: /^Gerar imagem ·/ }), sim = page.getByRole('button', { name: 'Confirmar e gerar' });
  await gerar.click();
  assert.equal(pedidos.length, 0);
  await sim.click();
  await page.getByRole('button', { name: 'Gerando…' }).waitFor();
  assert.equal((await enviar({ jogo: 'jogo-a', prompt: 'x' })).status, 409);
  await page.getByText('icones/espada_curta salva em jogo-b. Custou cerca de US$ 0,038.').waitFor();
  await page.locator('.details h2', { hasText: 'espada_curta.png' }).waitFor({ state: 'attached' });
  const pasta = join(projetos, 'jogo-b/2d/assets/ia/icones');
  assert.deepEqual(await readFile(join(pasta, 'espada_curta.png')), png);
  assert.ok(!existsSync(join(projetos, 'jogo-a/2d')));
  assert.equal(pedidos[0].response_format.background, 'transparent');
  assert.equal(pedidos[0].input[0].data, png.toString('base64'));
  const receita = await readFile(join(pasta, 'espada_curta.json'), 'utf8');
  assert.equal(JSON.parse(receita).prompt, 'Espada curta, pixel art');
  assert.ok(!receita.includes(chave));
  await foto('imagens');

  // Mesmo nome ganha número. A falha aparece sem a chave e não grava nada.
  await page.locator('[data-aba=gerar]').click();
  await gerar.click();
  await sim.click();
  await page.getByText('icones/espada_curta_2 salva em jogo-b.').waitFor();
  falhar = true;
  await page.locator('[data-aba=gerar]').click();
  await gerar.click();
  await sim.click();
  const aviso = page.locator('.avisosPedido [role=alert]');
  await aviso.waitFor();
  assert.match(await aviso.textContent(), /429/);
  assert.ok(!(await page.content()).includes(chave));
  assert.ok(!existsSync(join(pasta, 'espada_curta_3.png')));

  // A imagem também aparece na biblioteca, e trocar de projeto troca a lista.
  await page.goto(url + '/#/p/jogo-a/imagens');
  await page.getByText('Nenhuma imagem neste projeto ainda').waitFor();
  const acervoAtual = await (await fetch(url + '/api/library')).json();
  assert.ok(acervoAtual.entries.some((e) => e.project === 'jogo-b' && e.name === 'espada_curta.png'));
  // Terminal, passando pelo npm de verdade: comando cortado na quebra de linha não pode cobrar.
  falhar = false;
  const npm = process.env.npm_execpath;
  assert.ok(npm, 'Rode com npm run imagem:testar.');
  const terminal = async (...args) => {
    const filho = spawn(process.execPath, [npm, 'run', '-s', 'imagem', '--', 'jogo-a', ...args], { cwd: root, windowsHide: true, env });
    let texto = '';
    for (const canal of [filho.stdout, filho.stderr]) canal.on('data', (b) => { texto += b; });
    await once(filho, 'close');
    return texto;
  };
  const linhas = 'linha um\nlinha dois', arquivoPrompt = join(tmp, 'prompt.txt');
  await writeFile(arquivoPrompt, linhas);
  const jaPedidos = pedidos.length;
  const [simulado, semGerar] = await Promise.all([terminal('cli/a', linhas, '--simular'), terminal('cli/b', linhas)]);
  for (const texto of [simulado, semGerar]) assert.match(texto, /Nada foi enviado nem cobrado/);
  assert.equal(pedidos.length, jaPedidos);
  await terminal('cli/c', linhas, '--gerar');
  for (const p of pedidos.slice(jaPedidos)) assert.equal(p.input.at(-1).text, linhas);
  if (process.platform === 'win32') assert.equal(pedidos.length, jaPedidos);
  const gerado = await terminal('cli/d', '--prompt-arquivo', arquivoPrompt, '--gerar');
  assert.match(gerado, /custou cerca de US\$ 0,038/);
  assert.equal(pedidos.at(-1).input.at(-1).text, linhas);
  await rm(join(projetos, 'jogo-a/2d/assets/ia/cli'), { recursive: true });

  // MCP: mesmos arquivos, sem o painel. Dois pedidos juntos com o mesmo nome guardam as duas imagens.
  const mcp = new Client({ name: 'teste', version: '1.0.0' });
  await mcp.connect(new StdioClientTransport({ command: process.execPath, args: [join(root, 'hub/kanban-mcp.mjs')], env }));
  try {
    const chamar = (name, args) => mcp.callTool({ name, arguments: args });
    const pedido = { jogo: 'jogo-a', prompt: 'poção', nome: 'pocao', transparente: true, referencias: [join(pasta, 'espada_curta.png')] };
    const feitas = await Promise.all([chamar('imagem_gerar', pedido), chamar('imagem_gerar', pedido)]);
    assert.deepEqual(feitas.map((f) => f.structuredContent?.nome).sort(), ['pocao', 'pocao_2'], JSON.stringify(feitas));
    for (const f of feitas) assert.deepEqual(await readFile(f.structuredContent.arquivo), png);
    assert.equal(pedidos.at(-1).input[0].type, 'image');
    const lista = await chamar('imagem_listar', { jogo: 'jogo-a' });
    assert.equal(lista.structuredContent.imagens.length, 2);
    const antes = pedidos.length;
    const estimativa = await chamar('imagem_estimar', { tamanho: '2K', quantidade: 10 });
    assert.deepEqual(estimativa.structuredContent.total_usd, { minimo: 0.544, maximo: 0.804 });
    assert.equal(lista.structuredContent.imagens[0].custo_usd, 0.0376);
    assert.match((await mcp.listTools()).tools.find((t) => t.name === 'imagem_gerar').description, /^PAGO POR USO/);
    for (const ruim of [{ ...pedido, jogo: 'nao-existe' }, { ...pedido, referencias: ['x.png'] }, { ...pedido, tamanho: '9K' }])
      assert.ok((await chamar('imagem_gerar', ruim)).isError);
    assert.equal(pedidos.length, antes);
    falhar = true;
    const erro = await chamar('imagem_gerar', pedido);
    assert.ok(erro.isError && /429/.test(erro.content[0].text) && !JSON.stringify(erro).includes(chave));
  } finally { await mcp.close(); }
  await page.setViewportSize({ width: 390, height: 844 });
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  await foto('imagens-celular');
  assert.deepEqual(erros, []);
  console.log('Aba Imagens e MCP OK.');
} finally {
  await browser?.close();
  if (child.connected) child.disconnect();
  await exit;
  google.close();
  await rm(tmp, { recursive: true, force: true });
}
