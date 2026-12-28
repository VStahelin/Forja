// O serviço 2D atende o painel: aviso no endereço dele, catálogo com mudanças e remoções, e sandbox que não recarrega sozinho.
import assert from 'node:assert/strict';
import { mkdir, rm, utimes, writeFile } from 'node:fs/promises';
import { resolve, sep } from 'node:path';
import { createServer } from 'vite';
import { chromium } from 'playwright';

const root = resolve('.'), fixture = resolve(root, '.runtime', `viewer-test-${process.pid}`), project = resolve(fixture, 'teste/2d');
process.env.FORGE_PROJECTS_ROOT = fixture;
for (const folder of ['assets/ui', 'source']) await mkdir(resolve(project, folder), { recursive: true });
await mkdir(resolve(project, 'sandboxes/cena'), { recursive: true });
const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"><rect width="16" height="16" fill="red"/></svg>';
for (const name of ['a', 'ui/b']) await writeFile(resolve(project, 'assets', name + '.svg'), svg);
await writeFile(resolve(project, 'sandboxes/cena/entry.js'), 'window.testVersion=1;');
await writeFile(resolve(project, 'sandboxes/cena/index.html'), '<title>Cena</title><script type="module" src="./entry.js"></script>');
const server = await createServer({ root, server: { host: '127.0.0.1', port: 0, strictPort: false }, logLevel: 'silent' });
await server.listen();
const origin = `http://127.0.0.1:${(server.httpServer!.address() as { port: number }).port}`;
const browser = await chromium.launch();
try {
  for (const path of ['/', '/viewer/']) {
    const page = await (await fetch(origin + path, { headers: { Accept: 'text/html' } })).text();
    assert.match(page, /abre no painel/);
    assert.doesNotMatch(page, /main\.ts|workspace-embed/);
  }
  const catalog = async () => (await fetch(origin + '/api/catalog?project=teste')).json() as Promise<any>;
  const first = await catalog();
  assert.deepEqual(first.assets.map((item: any) => item.subpath), ['a.svg', 'ui/b.svg']);
  assert.deepEqual(first.projects[0].sandboxes, ['cena']);
  assert.equal(await (await fetch(origin + first.assets[0].url)).text(), svg);
  const later = new Date(Date.now() + 5000);
  await utimes(resolve(project, 'assets/a.svg'), later, later);
  const second = await catalog();
  assert.notEqual(second.revision, first.revision);
  await rm(resolve(project, 'assets/ui/b.svg'));
  assert.deepEqual((await catalog()).assets.map((item: any) => item.subpath), ['a.svg']);

  const sandbox = await browser.newPage(), errors: string[] = [];
  sandbox.on('pageerror', error => errors.push(error.message));
  await sandbox.goto(origin + '/projects/teste/sandboxes/cena/');
  await sandbox.waitForFunction(() => (window as any).testVersion === 1);
  await writeFile(resolve(project, 'sandboxes/cena/entry.js'), 'window.testVersion=2;');
  await sandbox.waitForTimeout(500);
  assert.equal(await sandbox.evaluate(() => (window as any).testVersion), 1);
  await sandbox.reload();
  await sandbox.waitForFunction(() => (window as any).testVersion === 2);
  assert.deepEqual(errors, []);
  console.log('Serviço 2D: aviso, catálogo, remoção e sandbox isolado.');
} finally {
  await browser.close(); await server.close();
  assert.ok(fixture.startsWith(resolve(root, '.runtime') + sep));
  await rm(fixture, { recursive: true, force: true });
}
