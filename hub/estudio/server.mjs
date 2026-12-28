// Entrada independente de consulta. Nunca inicia motores, MCP ou serviços pagos.
import { createServer } from 'node:http';
import { readFile, readdir, realpath } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { portas } from '../ambiente.mjs';

const here = fileURLToPath(new URL('.', import.meta.url));
const root = await realpath(resolve(here, '../..'));
const { library, projects, idPattern } = await import('../workspace.mjs');
for (const path of [library, projects]) {
  if ((await realpath(path)) !== path) throw Error('Raiz do acervo redirecionada.');
}
const { listLibrary, readMetadata, serveMedia } = await import('../library.mjs');
const files = new Map(
  ['index.html', 'app.js', 'arte.js', 'ui.js', 'cena3d.js', 'paineis3d.js', 'midia.js', 'bancada2d.js', 'tocador.js', 'musica.js', 'efeito.js', 'pedido.js', 'quadro.js', 'ordem.js', 'estilo.css'].map((name) => ['/' + name, join(here, name)]),
);
files.set('/', files.get('/index.html'));
files.set('/model.js', join(root, 'hub/ui/model.js'));
for (const name of [
  'three.min.js',
  'GLTFLoader.js',
  'OrbitControls.js',
  'bbmodel_parser.js',
  'animation_player.js',
  'asset_loader.js',
  'scene_setup.js',
  'rig_document.js',
  'rig_overlay.js',
  'reference_plane.js',
  'model_details.js',
]) {
  files.set(
    '/vendor/' + name,
    join(
      root,
      'forja-3d/Tools/viewer',
      name.includes('_')
        ? 'js'
        : 'vendor',
      name,
    ),
  );
}
let pending;
async function catalog() {
  const entries = await listLibrary();
  const ids = (await readdir(projects, { withFileTypes: true }))
    .filter((d) => d.isDirectory() && idPattern.test(d.name))
    .map((d) => d.name)
    .sort();
  return { ids, entries };
}
const server = createServer(async (req, res) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader(
    'Content-Security-Policy',
    "default-src 'none'; img-src 'self' data: blob:; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self' blob: data:; media-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
  );
  const reply = (code, value) => {
    res.writeHead(code, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify(value));
  };
  try {
    const port = server.address().port,
      host = req.headers.host;
    if (
      ![`127.0.0.1:${port}`, `localhost:${port}`].includes(host) ||
      (req.headers.origin && req.headers.origin !== 'http://' + host) ||
      req.headers['sec-fetch-site'] === 'cross-site'
    )
      return reply(403, { error: 'Origem recusada' });
    if (!['GET', 'HEAD'].includes(req.method)) return reply(405, { error: 'Somente leitura' });
    const u = new URL(req.url, 'http://' + host),
      path = u.pathname;
    if (files.has(path)) {
      const body = await readFile(files.get(path));
      res.writeHead(200, {
        'Content-Type':
          (path.endsWith('.js') ? 'text/javascript' : path.endsWith('.css') ? 'text/css' : 'text/html') +
          '; charset=utf-8',
      });
      return res.end(body);
    }
    if (path === '/api/library') {
      pending ??= catalog().finally(() => {
        pending = null;
      });
      return reply(200, await pending);
    }
    if (path === '/api/metadata') return reply(200, await readMetadata(u.searchParams.get('path')));
    if (path.startsWith('/media/'))
      return await serveMedia(decodeURIComponent(path.slice(7)), req, res, u.searchParams.has('download'));
    reply(404, { error: 'Rota indisponível' });
  } catch (err) {
    if (res.headersSent) return res.destroy();
    reply(err.status || 500, { error: 'Falha ao consultar o acervo deste worktree.' });
  }
});
server.listen(Number(process.env.ESTUDIO_PORT ?? portas.estudio), '127.0.0.1', () =>
  console.log('A Forja · http://127.0.0.1:' + server.address().port + '/'),
);
