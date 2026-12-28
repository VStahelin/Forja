import { createJobs, body } from './runtime/jobs.mjs';
import { randomUUID } from 'node:crypto';
import { createReadStream } from 'node:fs';
import { createServer } from 'node:http';
import { lstat, mkdir, readdir } from 'node:fs/promises';
import { join } from 'node:path';
import { pipeline } from 'node:stream/promises';
import { fileURLToPath } from 'node:url';
import { portas } from './ambiente.mjs';
import { rotaDeProjetos } from './projetos/http.mjs';
import { liberar, registro } from './projetos/servico.mjs';
import { createEngines } from './engines.mjs';
import { createOperations } from './operacoes.mjs';
import { rotaDoCatalogo } from './catalogo/http.mjs';
import { createCatalog } from './catalogo/store.mjs';
import { execute as kanban } from './kanban.mjs';
import { audioState } from './audio.mjs';
import { estadoDoPainel, gerarNoPainel, liberarOperacao, listarImagens } from './imagem.mjs';
import { describePaths, getCategories, httpError, importFile, importPath, listLibrary, moveImport, readMetadata, serveMedia } from './library.mjs';
import { forge3d, idPattern, launch, library, projects, raizUnica } from './workspace.mjs';

const ui = fileURLToPath(new URL('./ui/', import.meta.url)), estudio = fileURLToPath(new URL('./estudio/', import.meta.url));
const files = {
  '/estudio/': [join(estudio, 'index.html'), 'text/html'],
  '/estudio/app.js': [join(estudio, 'app.js'), 'text/javascript'],
  '/estudio/arte.js': [join(estudio, 'arte.js'), 'text/javascript'],
  '/estudio/operacoes.js': [join(estudio, 'operacoes.js'), 'text/javascript'],
  '/estudio/ui.js': [join(estudio, 'ui.js'), 'text/javascript'],
  '/estudio/cena3d.js': [join(estudio, 'cena3d.js'), 'text/javascript'],
  '/estudio/paineis3d.js': [join(estudio, 'paineis3d.js'), 'text/javascript'],
  '/estudio/midia.js': [join(estudio, 'midia.js'), 'text/javascript'],
  '/estudio/bancada2d.js': [join(estudio, 'bancada2d.js'), 'text/javascript'],
  '/estudio/tocador.js': [join(estudio, 'tocador.js'), 'text/javascript'],
  '/estudio/musica.js': [join(estudio, 'musica.js'), 'text/javascript'],
  '/estudio/estilo.css': [join(estudio, 'estilo.css'), 'text/css'],
  '/kanban.js': [join(ui, 'kanban.js'), 'text/javascript'],
  '/kanban.css': [join(ui, 'kanban.css'), 'text/css'],
  '/vendor/markdown-it.min.js': [join(ui, '../../node_modules/markdown-it/dist/markdown-it.min.js'), 'text/javascript'],
  // Painel anterior, mantido enquanto o novo se firma.
  '/antigo/': [join(ui, 'index.html'), 'text/html'],
  '/app.js': [join(ui, 'app.js'), 'text/javascript'],
  '/styles.css': [join(ui, 'styles.css'), 'text/css'],
  '/model.js': [join(ui, 'model.js'), 'text/javascript'],
  '/media-tools.js': [join(ui, 'media-tools.js'), 'text/javascript'],
  '/animations.js': [join(ui, 'animations.js'), 'text/javascript'],
  '/audio.js': [join(ui, 'audio.js'), 'text/javascript'],
  '/images.js': [join(ui, 'images.js'), 'text/javascript'],
  '/images.css': [join(ui, 'images.css'), 'text/css'],
  '/vendor/three.min.js': [join(forge3d, 'Tools/viewer/vendor/three.min.js'), 'text/javascript'],
  '/vendor/GLTFLoader.js': [join(forge3d, 'Tools/viewer/vendor/GLTFLoader.js'), 'text/javascript'],
  '/vendor/OrbitControls.js': [join(forge3d, 'Tools/viewer/vendor/OrbitControls.js'), 'text/javascript'],
  '/vendor/scene_setup.js': [join(forge3d, 'Tools/viewer/js/scene_setup.js'), 'text/javascript'],
  '/vendor/bbmodel_parser.js': [join(forge3d, 'Tools/viewer/js/bbmodel_parser.js'), 'text/javascript'],
  '/vendor/animation_player.js': [join(forge3d, 'Tools/viewer/js/animation_player.js'), 'text/javascript'],
  '/vendor/asset_loader.js': [join(forge3d, 'Tools/viewer/js/asset_loader.js'), 'text/javascript'],
};
for (const name of ['rig_document', 'rig_overlay', 'reference_plane', 'model_details']) files[`/vendor/${name}.js`] = [join(forge3d, `Tools/viewer/js/${name}.js`), 'text/javascript'];
const started = Date.now();
const operations = createOperations();
// Módulos do painel anterior que o front novo ainda monta.
for (const name of ['kanban.js', 'kanban.css', 'styles.css', 'images.css', 'images.js', 'audio.js', 'animations.js', 'media-tools.js', 'model.js']) files['/legacy/' + name] = files['/' + name];
const running = new Set();
const children = new Set();
const engines = createEngines();

function json(response, value, status = 200) {
  response.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  response.end(JSON.stringify(value));
}

// O índice acompanha o acervo em segundo plano. Uma falha dele não impede o uso do painel.
const catalog = createCatalog({ library });
const warn = error => console.error('Catálogo: ' + error.message);
async function announced(event, action) {
  const id = randomUUID();
  await catalog.notify({ id, ...event }).catch(warn);
  const result = await action();
  await catalog.notify({ id: id + '-fim', ...event }).catch(warn);
  return result;
}

// Muda quando a Forja é atualizada: a tela aberta oferece recarregar.
async function version() {
  const stamps = await Promise.all(Object.values(files).map(async ([path]) => (await lstat(path)).mtimeMs));
  return [started, ...stamps].join(':');
}
// Caminhos tocados no acervo, numerados. Cada tela pergunta o que mudou desde a última resposta.
const changes = {
  n: 0, log: [], lost: 0,
  add(name) {
    this.n++;
    if (name === null) { this.lost = this.n; this.log = []; return; }
    if (/(?:^|[\\/])\./.test(name)) return;
    this.log = this.log.filter(item => item.name !== name);
    this.log.push({ name, n: this.n });
    if (this.log.length > 2000) this.lost = this.log.shift().n;
  },
  async since(value) {
    const from = Number(value), n = this.n, mark = started + '.' + n, all = { mark, all: true };
    const [origin, last] = String(value ?? '').split('.').map(Number);
    if (value === null || !Number.isFinite(from)) return { mark, changed: [], removed: [] };
    if (origin !== started || last < this.lost) return all;
    const names = this.log.filter(item => item.n > last).map(item => item.name);
    return names.length ? { mark, ...(await describePaths(names) ?? { all: true }) } : { mark, changed: [], removed: [] };
  },
};
const { job, run } = createJobs({ children, getOrigin: engines.origem });

// Uma geração por vez: cada chamada é paga, e um clique repetido não pode cobrar duas.
async function generateImage(input) {
  if (running.has('image')) throw httpError(409, 'Já existe uma imagem sendo gerada. Espere terminar.');
  running.add('image');
  try { return await gerarNoPainel(input); } finally { running.delete('image'); }
}

async function activeProjects() {
  const [folders, records] = await Promise.all([readdir(projects, { withFileTypes: true }).catch(error => { if (error.code === 'ENOENT') return []; throw error; }), registro.list()]);
  const archived = new Set(records.filter(item => item.state === 'archived').map(item => item.projectId));
  return folders.filter(entry => entry.isDirectory() && idPattern.test(entry.name) && !archived.has(entry.name)).map(entry => entry.name).sort();
}
async function list2d() {
  const two = await run('2d', ['list', '--json']);
  if (!two.ok) throw new Error(two.stderr || 'O catálogo 2D está indisponível.');
  return JSON.parse(two.stdout).projects;
}
async function list3d(origin) {
  const res = await fetch(origin + '/api/catalog', { signal: AbortSignal.timeout(10000) });
  if (!res.ok) throw new Error('O catálogo 3D está indisponível.');
  return (await res.json()).projects;
}
// Sobe só o motor pedido. Sem engine, mantém a resposta completa de antes, com os dois.
async function workbench(engine) {
  if (engine !== null && !['2d', '3d'].includes(engine)) throw httpError(400, 'Motor inválido.');
  const usa = nome => engine === null || engine === nome;
  const [two, three] = await Promise.all([usa('2d') && engines.origem('2d'), usa('3d') && engines.origem('3d')]);
  const [names, twos, threes] = await Promise.all([activeProjects(), two && engine === null ? list2d() : [], three ? list3d(three) : []]);
  return { origins: { ...(two && { '2d': two }), ...(three && { '3d': three }) }, projects: names, two: twos, three: threes };
}

const server = createServer(async (request, response) => {
  try {
    const port = server.address().port;
    const hosts = new Set([`127.0.0.1:${port}`, `localhost:${port}`]);
    if (!hosts.has(request.headers.host)) throw httpError(403, 'Abra a forja por localhost.');
    const method = request.method;
    if (!['GET', 'HEAD'].includes(method) && request.headers.origin && request.headers.origin !== `http://${request.headers.host}`) {
      throw httpError(403, 'Origem da operação inválida.');
    }
    const url = new URL(request.url, `http://127.0.0.1:${port}`);
    if (method === 'GET' && url.pathname === '/api/health') return json(response, { app: 'asset-forge-workspace' });
    if (method === 'GET' && url.pathname === '/api/version') {
      return json(response, { version: await version() });
    }
    if (method === 'GET' && url.pathname === '/api/v1/changes') return json(response, { ...await changes.since(url.searchParams.get('desde')), version: await version() });
    if (method === 'GET' && url.pathname === '/api/library') {
      const [categories, entries] = await Promise.all([getCategories(), listLibrary({ support: url.searchParams.get('apoio') === '1' })]);
      return json(response, { categories, entries });
    }
    if (method === 'GET' && url.pathname === '/api/metadata') return json(response, await readMetadata(url.searchParams.get('path')));
    if (method === 'GET' && url.pathname === '/api/workbench') return json(response, await workbench(url.searchParams.get('engine')));
    // O # do endereço segue junto no redirecionamento, então links antigos como /#3d continuam valendo.
    if (method === 'GET' && ['/', '/estudio'].includes(url.pathname)) { response.writeHead(302, { Location: '/estudio/' + url.search }); return response.end(); }
    // paid diz se há chave para gerar imagem de verdade. A confirmação continua por pedido.
    if (method === 'GET' && url.pathname === '/api/capabilities') return json(response, { editable: true, paid: estadoDoPainel().pronta, acervo: library });
    if (method === 'GET' && url.pathname === '/api/v1/operations') return json(response, { items: operations.list() });
    if (method === 'GET' && url.pathname === '/api/v1/engines') return json(response, await engines.estado());
    if (method === 'GET' && url.pathname === '/api/v1/shell') return json(response, { projects: await activeProjects(), engines: await engines.estado() });
    if (method === 'POST' && url.pathname === '/api/kanban') {
      const { action, ...args } = await body(request);
      return json(response, await kanban(action, args));
    }
    const consulta = await rotaDoCatalogo(method, url, catalog);
    if (consulta) return json(response, consulta);
    const projeto = await rotaDeProjetos(method, url, () => body(request));
    if (projeto) return json(response, projeto.value, projeto.status);
    if (method === 'GET' && url.pathname === '/api/audio') return json(response, await audioState(url.searchParams.get('project')));
    if (method === 'GET' && url.pathname === '/api/images') {
      const project = url.searchParams.get('project');
      return json(response, { ...estadoDoPainel(), gerando: running.has('image'), imagens: project ? listarImagens(project) : [] });
    }
    if (method === 'POST' && url.pathname === '/api/images') {
      const input = await body(request, 60 * 1024 * 1024);
      return json(response, await operations.track({ project: input.jogo, engine: 'imagens', action: 'gerar', asset: input.nome }, () => generateImage(input)), 201);
    }
    if (method === 'POST' && url.pathname === '/api/images/release') return json(response, liberarOperacao((await body(request)).operationId));
    if (method === 'POST' && url.pathname === '/api/job') {
      const input = await body(request);
      return json(response, await operations.track(input, () => job(input)));
    }
    if (method === 'PUT' && url.pathname === '/api/import') {
      raizUnica();
      const path = url.searchParams.get('path'), project = url.searchParams.get('project');
      if (project !== null) await liberar(project);
      return json(response, await announced({ to: importPath(path, project) }, () => importFile(path, request, project)), 201);
    }
    if (method === 'POST' && url.pathname === '/api/move') {
      raizUnica();
      const { from, to, project } = await body(request);
      if (project !== undefined) await liberar(project);
      return json(response, await announced({ from: importPath(from, project), to: importPath(to, project) }, () => moveImport(from, to, project)));
    }
    if (['GET', 'HEAD'].includes(method) && url.pathname.startsWith('/media/')) {
      if (request.headers.origin === engines.atual('3d')) {
        response.setHeader('Access-Control-Allow-Origin', engines.atual('3d'));
        response.setHeader('Vary', 'Origin');
      }
      let path;
      try { path = decodeURIComponent(url.pathname.slice('/media/'.length)); }
      catch { throw httpError(400, 'Caminho inválido.'); }
      return await serveMedia(path, request, response, url.searchParams.has('download'));
    }
    if (['GET', 'HEAD'].includes(method) && Object.hasOwn(files, url.pathname)) {
      const [path, mime] = files[url.pathname];
      const info = await lstat(path);
      response.writeHead(200, { 'Content-Type': mime + '; charset=utf-8', 'Content-Length': info.size, 'Cache-Control': 'no-cache' });
      if (method === 'HEAD') return response.end();
      return await pipeline(createReadStream(path), response);
    }
    throw httpError(404, 'Página não encontrada.');
  } catch (error) {
    if (!response.headersSent && !response.destroyed) json(response, { error: error.message, ...(error.code && { code: error.code }), ...(error.operationId && { operationId: error.operationId }) }, error.status || 500);
    else response.destroy();
  }
});

await mkdir(library, { recursive: true });
const watcher = catalog.watch({ onError: warn, onEvent: name => changes.add(name) });
const port = Number(process.env.FORGE_PORT ?? portas.painel);
server.on('error', async error => {
  console.error(error.message);
  await engines.close();
  await watcher.close();
  process.exitCode = 1;
});
server.listen(port, '127.0.0.1', () => console.log(`Forja e biblioteca em http://127.0.0.1:${server.address().port}/`));

let closing = false;
async function stop() {
  if (closing) return;
  closing = true;
  server.close();
  for (const child of children) child.kill();
  await engines.close();
  await watcher.close();
}
process.on('SIGINT', stop);
process.on('SIGTERM', stop);
if (process.connected) process.on('disconnect', stop);
