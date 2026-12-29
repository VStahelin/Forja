// Fonte ElevenLabs de ponta a ponta com um servidor falso: login, geração, espera, falhas e tela. Nenhuma chamada real, nenhum crédito.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash, randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { existsSync } from 'node:fs';
import { readFile, readdir, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StreamableHTTPServerTransport } from '@modelcontextprotocol/sdk/server/streamableHttp.js';
import { CallToolRequestSchema, ListToolsRequestSchema } from '@modelcontextprotocol/sdk/types.js';
import { connect, file } from './catalogo/apoio.mjs';
import { painel, sessao, terminal } from './runtime/apoio.mjs';

const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=', 'base64');
const jpg = Buffer.concat([Buffer.from('ffd8ffe0', 'hex'), Buffer.alloc(40, 1)]);
const cliente = 'https://forja.example/oauth/elevenlabs.json';

async function falso() {
  const g = { modo: 'ok', creditos: 120, comReferencia: 150, arquivo: png, vence: 3600, gerados: [], estimados: 0, consultas: 0, subidas: [], logins: [], renovacoes: 0, chamadas: 0 };
  const acessos = new Set(), codigos = new Map();
  let origem;
  const emitir = () => { const access_token = 'acesso-secreto-' + randomUUID(), refresh_token = 'renova-secreto-' + randomUUID(); acessos.add(access_token); g.renova = refresh_token; g.acesso = access_token; return { access_token, refresh_token, token_type: 'Bearer', expires_in: g.vence }; };
  const objeto = (properties, required) => ({ type: 'object', properties: Object.fromEntries(properties.map((p) => [p, {}])), required });
  const ferramentas = [
    { name: 'creative_generate_image', inputSchema: objeto(['prompt'], ['prompt']) },
    { name: 'creative_create_flow', inputSchema: objeto(['name'], []) },
    { name: 'creative_create_asset_upload', get inputSchema() { return objeto(['file_name', 'mime_type', 'size_bytes', ...(g.modo === 'campo-novo' ? ['segredo_novo'] : [])], ['file_name', 'mime_type', ...(g.modo === 'campo-novo' ? ['segredo_novo'] : [])]); } },
    { name: 'creative_finalize_asset_upload', inputSchema: objeto(['asset_id', 'flow_id'], ['asset_id', 'flow_id']) },
  ];
  const executar = {
    creative_create_flow: () => ({ flow_id: 'flow-ref' }),
    creative_create_asset_upload: (a) => ({ asset_id: 'asset-' + a.file_name, upload_url: origem + '/subir/' + a.file_name, headers: { 'Content-Type': a.mime_type } }),
    creative_finalize_asset_upload: (a) => { assert.equal(a.flow_id, 'flow-ref'); return { node_id: 'no-' + a.asset_id }; },
    creative_generate_image: (a) => {
      if (a.estimate_only) { g.estimados++; return g.modo === 'sem-custo' ? { ok: true } : { estimate: { total_credits: a.connect_from ? g.comReferencia : g.creditos }, credits_remaining: 9999 }; }
      g.gerados.push(a);
      if (g.modo === 'erro-ao-gerar') throw new Error('falha interna com ' + g.acesso);
      return { flow_id: a.flow_id ?? 'flow-1', node_id: 'n', session_ids: ['s1'], url: 'https://elevenlabs.io/app/flows/flow-1' };
    },
    creative_get_flow_run_status: (a) => {
      assert.deepEqual(a.session_ids, ['s1']);
      g.consultas++;
      if (g.modo === 'nunca') return { all_completed: false, has_failures: false, poll_after_seconds: 0.05 };
      if (g.modo === 'falhou') return { all_completed: false, has_failures: true };
      if (g.modo === 'consulta-cai' && g.consultas % 3) throw new Error('instável');
      return g.consultas % 3 ? { all_completed: false, has_failures: false, poll_after_seconds: 0.05 } : { all_completed: true, has_failures: false, generations: [{ generation_id: 'g1', status: 'completed' }] };
    },
    creative_get_generations: (a) => { assert.deepEqual(a.generation_ids, ['g1']); return { generations: [{ id: 'g1', width: 640, height: 480, full_res_url: origem + '/arquivo' }] }; },
  };
  const servidor = createServer(async (req, res) => {
    const url = new URL(req.url, origem), json = (v, s = 200, h = {}) => { res.writeHead(s, { 'Content-Type': 'application/json', ...h }); res.end(JSON.stringify(v)); };
    if (url.pathname.startsWith('/.well-known/oauth-protected-resource')) return json({ resource: origem + '/mcp', authorization_servers: [origem], scopes_supported: ['flows', 'image_video_generation', 'convai_write'] });
    if (url.pathname === '/.well-known/oauth-authorization-server') return json({ issuer: origem, authorization_endpoint: origem + '/autorizar', token_endpoint: origem + '/token', response_types_supported: ['code'], grant_types_supported: ['authorization_code', 'refresh_token'], code_challenge_methods_supported: ['S256'], token_endpoint_auth_methods_supported: ['none'], authorization_response_iss_parameter_supported: true, client_id_metadata_document_supported: true });
    if (url.pathname === '/autorizar') {
      const p = Object.fromEntries(url.searchParams), code = randomUUID();
      g.logins.push(p);
      codigos.set(code, p);
      res.writeHead(302, { Location: p.redirect_uri + '?' + new URLSearchParams({ code, state: p.state, iss: origem }) });
      return res.end();
    }
    if (url.pathname === '/token') {
      let corpo = ''; for await (const c of req) corpo += c;
      const p = Object.fromEntries(new URLSearchParams(corpo));
      if (p.client_id !== cliente) return json({ error: 'invalid_client' }, 401);
      if (p.grant_type === 'refresh_token') { if (g.modo === 'expulso' || p.refresh_token !== g.renova) return json({ error: 'invalid_grant' }, 400); g.renovacoes++; return json(emitir()); }
      const pedido = codigos.get(p.code);
      codigos.delete(p.code);
      if (!pedido || createHash('sha256').update(p.code_verifier).digest('base64url') !== pedido.code_challenge || pedido.redirect_uri !== p.redirect_uri) return json({ error: 'invalid_grant' }, 400);
      return json(emitir());
    }
    // Links de arquivo não podem receber o acesso.
    if (url.pathname === '/arquivo') { assert.equal(req.headers.authorization, undefined); res.writeHead(200); return res.end(g.arquivo); }
    if (url.pathname.startsWith('/subir/')) { assert.equal(req.headers.authorization, undefined); const partes = []; for await (const c of req) partes.push(c); g.subidas.push(Buffer.concat(partes)); res.writeHead(200); return res.end(); }
    if (url.pathname !== '/mcp') return json({}, 404);
    g.chamadas++;
    if (!acessos.has(req.headers.authorization?.slice(7))) return json({ detail: 'token' }, 401, { 'WWW-Authenticate': `Bearer resource_metadata="${origem}/.well-known/oauth-protected-resource"` });
    if (req.method !== 'POST') return json({}, 405);
    let corpo = ''; for await (const c of req) corpo += c;
    const mensagem = JSON.parse(corpo), gera = mensagem.params?.name === 'creative_generate_image' && !mensagem.params.arguments.estimate_only;
    if (gera && g.modo === '402') { g.gerados.push(null); return json({ detail: 'sem créditos' }, 402); }
    if (gera && g.modo === 'cai') { g.gerados.push(null); return req.socket.destroy(); }
    const mcp = new Server({ name: 'falso', version: '1' }, { capabilities: { tools: {} } }), via = new StreamableHTTPServerTransport({ sessionIdGenerator: undefined });
    mcp.setRequestHandler(ListToolsRequestSchema, () => ({ tools: ferramentas.map((f) => ({ name: f.name, inputSchema: f.inputSchema })) }));
    mcp.setRequestHandler(CallToolRequestSchema, ({ params }) => {
      try { return { content: [{ type: 'text', text: JSON.stringify(executar[params.name](params.arguments)) }] }; }
      catch (e) { return { isError: true, content: [{ type: 'text', text: e.message }] }; }
    });
    await mcp.connect(via);
    await via.handleRequest(req, res, mensagem);
  });
  servidor.listen(0, '127.0.0.1');
  await once(servidor, 'listening');
  origem = 'http://127.0.0.1:' + servidor.address().port;
  return Object.assign(g, { origem, expirar: () => acessos.clear(), fechar: () => { servidor.closeAllConnections(); servidor.close(); } });
}
async function cenario(t) {
  const run = await sessao(t, 'imagem-elevenlabs'), g = await falso();
  run.aoSair.push(g.fechar);
  Object.assign(run.env, { FORJA_ELEVENLABS_TESTE: g.origem, FORJA_ELEVENLABS_CLIENTE: cliente, FORJA_ELEVENLABS_ESPERA: '2500' });
  await file(run.library, 'generated/projects/jogo/2d/source/_theme.ts', 'ts');
  const http = await painel(run);
  return { run, g, http, pasta: join(run.library, 'generated/projects/jogo/2d/assets/ia'), acesso: join(run.home, 'registro/elevenlabs.json'),
    entrar: async () => { const { status, body } = await http('POST', '/api/images/login', {}); assert.equal(status, 200, JSON.stringify(body)); return fetch(body.url); },
    gerar: (d) => http('POST', '/api/images', { fonte: 'elevenlabs', jogo: 'jogo', prompt: 'uma poção com segredo-do-prompt', nome: 'pocao', maximo_creditos: 120, ...d }) };
}

test('sem o endereço da Forja: nada é conectado', { timeout: 60000 }, async (t) => {
  const { run, g } = await cenario(t);
  const http = await painel(run, { ...run.env, FORJA_ELEVENLABS_CLIENTE: '' });
  const { elevenlabs } = (await http('GET', '/api/images')).body;
  assert.deepEqual([elevenlabs.ligado, elevenlabs.conectado], [false, false]);
  for (const [caminho, corpo] of [['/api/images/login', {}], ['/api/images/estimate', {}], ['/api/images', { fonte: 'elevenlabs', jogo: 'jogo', prompt: 'x' }]]) {
    const r = await http('POST', caminho, corpo);
    assert.deepEqual([r.status, r.body.code], [409, 'DESLIGADO'], caminho);
  }
  assert.equal(g.chamadas + g.logins.length, 0);
});

test('login: PKCE, escopos, estado falso, renovação e acesso vencido', { timeout: 60000 }, async (t) => {
  const { g, http, entrar, gerar, acesso } = await cenario(t);
  assert.equal((await gerar()).body.code, 'LOGIN');
  // Volta sem pedido, ou com estado de outro, não grava acesso.
  assert.equal((await fetch(http.origin + '/oauth/elevenlabs?code=x&state=y')).status, 400);
  const { body } = await http('POST', '/api/images/login', {});
  assert.equal((await fetch(http.origin + '/oauth/elevenlabs?code=x&state=y')).status, 400);
  const estado = new URL(body.url).searchParams.get('state');
  assert.equal((await fetch(http.origin + '/oauth/elevenlabs?' + new URLSearchParams({ code: 'x', state: estado, iss: 'https://outro.example' }))).status, 400);
  assert.ok(!existsSync(acesso));
  const volta = await entrar();
  assert.deepEqual([volta.status, await volta.text()], [200, 'Pronto, a Forja entrou no ElevenLabs. Pode fechar esta aba.']);
  const p = g.logins.at(-1);
  assert.deepEqual([p.client_id, p.code_challenge_method, p.scope, p.redirect_uri], [cliente, 'S256', 'flows image_video_generation', http.origin + '/oauth/elevenlabs']);
  const estadoAtual = await http('GET', '/api/images');
  assert.equal(estadoAtual.body.elevenlabs.conectado, true);
  assert.ok(!JSON.stringify(estadoAtual.body).includes('secreto'));
  // O acesso venceu: renova sozinho. Recusado: pede login, sem gerar.
  g.expirar();
  assert.equal((await http('POST', '/api/images/estimate', { tamanho: '2K' })).body.creditos, 120);
  assert.equal(g.renovacoes, 1);
  g.expirar(); g.modo = 'expulso';
  const fora = await gerar();
  assert.deepEqual([fora.status, fora.body.code], [401, 'LOGIN']);
  assert.equal(g.gerados.length, 0);
  assert.equal((await http('GET', '/api/images')).body.elevenlabs.conectado, false);
});

test('geração: espera, receita, limite, referência, formato e repetição', { timeout: 60000 }, async (t) => {
  const { run, g, http, entrar, gerar, pasta } = await cenario(t);
  await entrar();
  const feita = await gerar({ operationId: 'operacao-1', transparente: true });
  assert.equal(feita.status, 201, JSON.stringify(feita.body));
  assert.deepEqual([feita.body.nome, feita.body.custo_creditos, g.consultas], ['pocao', 120, 3]);
  assert.deepEqual(g.gerados[0], { prompt: 'uma poção com segredo-do-prompt', model_id: 'gemini-nano-banana-3', model_parameters: { aspect_ratio: '1:1', resolution: '1K', background: 'transparent' }, generations_count: 1 });
  assert.deepEqual(await readFile(join(pasta, 'pocao.png')), png);
  const receita = JSON.parse(await readFile(join(pasta, 'pocao.json'), 'utf8'));
  assert.deepEqual([receita.fonte, receita.modelo, receita.estimativa_creditos, receita.fluxo], ['elevenlabs', 'gemini-nano-banana-3', 120, 'https://elevenlabs.io/app/flows/flow-1']);
  assert.equal((await gerar({ operationId: 'operacao-1', transparente: true })).body.repetida, true);
  // Com referência fica mais caro que o confirmado: para antes de gerar.
  const imagens = [{ nome: 'ref.png', mime: 'image/png', data: png.toString('base64') }];
  const caro = await gerar({ imagens });
  assert.deepEqual([caro.status, caro.body.code], [409, 'ESTIMATE_CHANGED']);
  assert.match(caro.body.error, /de 150 créditos/);
  assert.equal(g.gerados.length, 1);
  g.arquivo = jpg;
  const comRef = await gerar({ imagens, maximo_creditos: 150 });
  assert.equal(comRef.status, 201, JSON.stringify(comRef.body));
  assert.deepEqual([g.gerados[1].flow_id, g.gerados[1].connect_from, g.subidas.at(-1)], ['flow-ref', ['no-asset-ref.png'], png]);
  // Outro formato mantém os bytes, ganha número e aparece na lista.
  assert.deepEqual([comRef.body.nome, comRef.body.largura, comRef.body.altura], ['pocao_2', 640, 480]);
  assert.deepEqual(await readFile(join(pasta, 'pocao_2.jpg')), jpg);
  const lista = (await http('GET', '/api/images?project=jogo')).body.imagens;
  assert.deepEqual(lista.map((i) => [i.nome, i.extensao, i.fonte, i.custo_creditos]).sort(), [['pocao', 'png', 'elevenlabs', 120], ['pocao_2', 'jpg', 'elevenlabs', 150]]);
  // Opção que o modelo não tem, esquema de envio novo e custo desconhecido param antes de gastar.
  for (const ruim of [{ tamanho: '9K' }, { modelo: 'flux-3-image', transparente: true }, { modelo: 'bytedance-seedream-5.5', tamanho: '4K' }, { modelo: 'inventado' }, { fonte: 'outra' }]) assert.equal((await gerar(ruim)).status, 400, JSON.stringify(ruim));
  g.modo = 'campo-novo';
  assert.match((await gerar({ imagens })).body.error, /segredo_novo/);
  g.modo = 'sem-custo';
  assert.match((await gerar({ nome: 'x' })).body.error, /não informou quantos créditos/);
  assert.equal(g.gerados.length, 2);
  // MCP e terminal usam o mesmo caminho. Sem --gerar, só simula.
  g.modo = 'ok'; g.arquivo = png;
  const { call } = await connect(t, run);
  assert.equal((await call('imagem_estimar', { fonte: 'elevenlabs', quantidade: 3 })).structuredContent.total_creditos, 360);
  assert.equal((await call('imagem_gerar', { fonte: 'elevenlabs', jogo: 'jogo', prompt: 'mcp', nome: 'mcp', maximo_creditos: 120 })).structuredContent.custo_creditos, 120);
  assert.ok((await call('imagem_estimar', { tamanho: '3K' })).isError);
  const simulado = await terminal(run.env, 'hub/imagem.mjs', 'jogo', 'cli', 'teste', '--fonte', 'elevenlabs', '--modelo', 'flux-3-image');
  assert.match(simulado.out, /cerca de 120 créditos[\s\S]*Nada foi gerado nem gasto/);
  assert.equal(g.gerados.length, 3);
  assert.match((await terminal(run.env, 'hub/imagem.mjs', 'jogo', 'cli', 'teste', '--fonte', 'elevenlabs', '--maximo-creditos', '50', '--gerar')).err, /de 120 créditos/);
  const cli = await terminal(run.env, 'hub/imagem.mjs', 'jogo', 'cli', 'teste', '--fonte', 'elevenlabs', '--gerar');
  assert.match(cli.out, /gastou cerca de 120 créditos/, cli.err);
  assert.equal(g.gerados.length, 4);
});

test('falhas depois de pedir: nunca repete sozinho e nada secreto vaza', { timeout: 90000 }, async (t) => {
  const { run, g, http, entrar, gerar, pasta } = await cenario(t);
  await entrar();
  for (const modo of ['erro-ao-gerar', 'cai', 'nunca']) {
    g.modo = modo;
    const antes = g.gerados.length, r = await gerar({ nome: modo, operationId: 'incerta-' + modo });
    assert.deepEqual([r.status, r.body.code], [504, 'UNCERTAIN'], modo + JSON.stringify(r.body));
    assert.match(r.body.error, /ElevenLabs/);
    assert.ok(!/Google|aistudio|secreto/.test(r.body.error), r.body.error);
    g.modo = 'ok';
    assert.equal((await gerar({ nome: modo, operationId: 'segunda-' + modo })).body.code, 'UNCERTAIN');
    assert.equal(g.gerados.length, antes + 1, modo);
  }
  const { pendentes } = (await http('GET', '/api/images')).body;
  assert.equal(pendentes.length, 3);
  assert.deepEqual([pendentes.find((p) => p.nome === 'nunca').fluxo, pendentes[0].fonte], ['https://elevenlabs.io/app/flows/flow-1', 'elevenlabs']);
  // Terminou sem imagem ou foi recusada: encerra sem prender o próximo pedido.
  g.modo = 'falhou';
  assert.match((await gerar({ nome: 'f' })).body.error, /terminou sem imagem/);
  g.modo = '402';
  assert.match((await gerar({ nome: 'r' })).body.error, /recusou o pedido/);
  assert.equal((await http('GET', '/api/images')).body.pendentes.length, 3);
  // Consulta instável só repete a leitura.
  g.modo = 'consulta-cai'; g.consultas = 0;
  const antes = g.gerados.length;
  assert.equal((await gerar({ nome: 'instavel' })).status, 201);
  assert.equal(g.gerados.length, antes + 1);
  assert.deepEqual((await readdir(pasta)).sort(), ['instavel.json', 'instavel.png']);
  const diario = join(run.home, 'registro/imagens');
  for (const n of await readdir(diario)) { const s = await readFile(join(diario, n), 'utf8'); assert.ok(!s.includes('secreto-') && !s.includes('segredo-do-prompt'), n); }
});

test('tela: troca de fonte, login pelo botão, custo e geração', { timeout: 120000 }, async (t) => {
  const { run, g, http } = await cenario(t);
  await writeFile(run.env.FORJA_GOOGLE_ENV, 'GEMINI_API_KEY=chave-falsa\n');
  const { chromium } = createRequire(new URL('../forja-2d/package.json', import.meta.url))('playwright');
  const navegador = await chromium.launch({ headless: true, ...(process.env.FORGE_BROWSER ? { executablePath: process.env.FORGE_BROWSER } : {}) });
  run.aoSair.unshift(() => navegador.close());
  const contexto = await navegador.newContext({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 2 }), erros = [];
  contexto.setDefaultTimeout(8000);
  const abrir = async (origem) => { const p = await contexto.newPage(); p.on('pageerror', (e) => erros.push(e.message)); await p.goto(origem + '/#/p/jogo/imagens'); await p.getByLabel('O que gerar').waitFor(); return p; };
  const foto = async (p, nome) => { if (process.env.FORJA_FOTOS) await p.screenshot({ path: join(process.env.FORJA_FOTOS, nome + '.png') }); };
  const fonte = (p, nome) => p.getByRole('group', { name: 'Fonte da imagem' }).getByRole('button', { name: nome, exact: true });
  // Como está hoje: sem o endereço da Forja, o botão fica parado.
  const desligada = await painel(run, { ...run.env, FORJA_ELEVENLABS_CLIENTE: '' }), parada = await abrir(desligada.origin);
  await parada.getByLabel('O que gerar').fill('Poção vermelha em frasco redondo, pixel art');
  await foto(parada, 'imagens-google');
  await fonte(parada, 'ElevenLabs').click();
  assert.ok(await parada.getByRole('button', { name: 'ElevenLabs ainda não ligado' }).isDisabled());
  assert.ok(await parada.locator('form').getByRole('button', { name: 'Gerar imagem' }).isDisabled());
  await foto(parada, 'imagens-elevenlabs-desligado');
  assert.equal(g.logins.length, 0);
  await parada.close();

  const page = await abrir(http.origin);
  assert.equal(await fonte(page, 'Google').getAttribute('aria-pressed'), 'true');
  await page.getByLabel('O que gerar').fill('Poção vermelha em frasco redondo, pixel art');
  await page.getByRole('button', { name: /^Gerar imagem · até US\$ 0,064/ }).waitFor();
  await fonte(page, 'ElevenLabs').click();
  assert.equal(await page.getByLabel('O que gerar').inputValue(), 'Poção vermelha em frasco redondo, pixel art');
  await page.getByRole('button', { name: 'Entrar com ElevenLabs' }).click();
  const gerar = page.getByRole('button', { name: 'Gerar imagem · 120 créditos' });
  await gerar.waitFor();
  await page.locator('[name=model]').selectOption('bytedance-seedream-5.5');
  await gerar.waitFor();
  assert.deepEqual(await page.locator('[name=size] option').allTextContents(), ['1K', '1.5K', '2K', '3K']);
  await page.locator('[name=model]').selectOption('flux-3-image');
  await gerar.waitFor();
  assert.ok(await page.getByLabel('Fundo transparente').isDisabled());
  if (process.env.FORJA_FOTOS) { await page.waitForTimeout(5000); await page.locator('.custo').scrollIntoViewIfNeeded(); await gerar.scrollIntoViewIfNeeded(); }
  await foto(page, 'imagens-elevenlabs-conectado');
  await page.getByLabel('Imagens de referência').setInputFiles({ name: 'ref.png', mimeType: 'image/png', buffer: png });
  await page.locator('.referencias li').waitFor();
  await gerar.click();
  await page.getByText('do seu plano do ElevenLabs.', { exact: false }).first().waitFor();
  const sim = page.getByRole('button', { name: 'Confirmar e gerar' });
  await sim.click();
  // A referência encareceu: o valor novo pede outra confirmação.
  const novo = page.getByRole('button', { name: 'Gerar imagem · 150 créditos' });
  await novo.waitFor();
  assert.equal(g.gerados.length, 0);
  await novo.click();
  await sim.click();
  await page.getByText('Gastou cerca de 150 créditos.').waitFor();
  assert.equal(g.gerados.length, 1);
  assert.deepEqual(erros, []);
});
