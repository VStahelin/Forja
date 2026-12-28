import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdir, mkdtemp, readFile, rm, utimes, writeFile } from 'node:fs/promises';
import { join, sep } from 'node:path';
import { createRequire } from 'node:module';
import { forge2d, library as realLibrary, root } from './workspace.mjs';

const { chromium } = createRequire(join(forge2d, 'package.json'))('playwright');
const runtime = process.env.FORJA_RUNTIME || join(root, 'temp');
await mkdir(runtime, { recursive: true });
const instruments = process.env.FORGE_INSTRUMENTOS || join(realLibrary, 'Sounds', 'versilian_instrumentos');
const library = await mkdtemp(join(runtime, 'hub-test-'));
const child = spawn(process.execPath, ['hub/server.mjs'], {
  cwd: root,
  windowsHide: true,
  stdio: ['ignore', 'pipe', 'pipe', 'ipc'],
  env: { ...process.env, ASSET_LIBRARY_ROOT: library, FORGE_INSTRUMENTOS: instruments, FORGE_PORT: '0', PYTHONDONTWRITEBYTECODE: '1' },
});
child.stderr.pipe(process.stderr);
const exited = once(child, 'exit');
let browser;

try {
  let timeout;
  const listening = new Promise(resolve => child.stdout.on('data', chunk => {
    const url = /Forja e biblioteca em (http:\/\/127\.0\.0\.1:\d+)\//.exec(chunk.toString())?.[1];
    if (url) resolve(url);
  }));
  const neverReady = new Promise((_, reject) => { timeout = setTimeout(() => reject(new Error('Workspace startup timed out')), 30000); });
  const origin = await Promise.race([listening, neverReady, exited.then(([code]) => { throw new Error(`Workspace exited: ${code}`); })])
    .finally(() => clearTimeout(timeout));
  const request = async (path, options) => {
    const response = await fetch(origin + path, options);
    const body = await response.json();
    assert.ok(response.ok, `${path}: ${JSON.stringify(body)}`);
    return body;
  };
  const send = method => (path, body) => request(path, {
    method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  });
  const post = send('POST');
  const project = 'smoke-test';
  const job = async (engine, action, options = {}) => {
    const result = await post('/api/job', { engine, action, project, ...options });
    assert.ok(result.ok, `${engine} ${action}\n${result.stdout}\n${result.stderr}`);
  };
  const projectDir = join(library, 'generated', 'projects', project);
  await job('2d', 'init');
  await job('2d', 'create', { asset: 'icons/key', mode: 'pixel', size: '16x16' });
  const source = join(projectDir, '2d', 'source', 'icons', 'key.ts');
  const original = await readFile(source, 'utf8');
  await writeFile(source, original.replace('pc.render(ctx);', 'pc.render(ctx);\n    ctx.fillStyle = "#9fd18b";\n    ctx.fillRect(4, 4, 8, 8);'));
  await job('2d', 'check');
  await job('2d', 'export', { asset: 'icons/key' });
  const png = await readFile(join(projectDir, '2d', 'assets', 'icons', 'key.png'));
  assert.equal(png.subarray(1, 4).toString(), 'PNG');
  await job('2d', 'sandbox');

  await job('3d', 'init', { asset: 'crate', mode: 'box' });
  for (const step of ['model', 'uv', 'texture', 'animation', 'export']) await job('3d', step, { asset: 'crate' });
  const glb = await readFile(join(projectDir, '3d', 'assets', 'crate', 'exports', 'crate.glb'));
  assert.equal(glb.subarray(0, 4).toString(), 'glTF');
  // Áudio: uma partitura pequena com duas camadas, tocada com os instrumentos do acervo.
  await mkdir(join(projectDir, 'audio', 'source'), { recursive: true });
  await writeFile(join(projectDir, 'audio', 'source', 'tema.py'), `from musica import Musica
m = Musica("Tema de teste", bpm=120, compassos=2, tom="d dorico", tags="teste, calma")
m.trilha("harpa", "harpa", camada="base").toca(1, "d4:1 a4 f4 a4 | d4 a4 f4 a4 |")
m.trilha("flauta", "flauta_doce_tenor", camada="melodia").toca(1, "a4:2 g4 | f4 d4 |")
`);
  await job('audio', 'tocar', { asset: 'tema' });
  const songs = await request('/api/audio');
  assert.equal(songs.projetos[0].itens[0].camadas.length, 2);
  assert.equal(songs.historico[0].estado, 'pronto');
  const workbench = await request('/api/workbench');
  assert.deepEqual(workbench.projects, [project]);
  assert.equal(workbench.three[0].id, project);
  assert.equal(workbench.three[0].assets[0].id, 'crate');
  assert.equal(workbench.two[0].assets[0], 'icons/key.png');

  // Novos por data, últimos por nome. As cópias pertencem apenas ao acervo temporário.
  const recentImage = join(projectDir, '2d', 'assets', 'icons', 'zeta.png');
  const recentModel = join(projectDir, '3d', 'assets', 'zeta.glb');
  await writeFile(recentImage, png);
  await writeFile(recentModel, glb);
  const future = Math.floor(Date.now() / 1000) + 3600;
  await utimes(recentImage, future, future);
  await utimes(recentModel, future + 1, future + 1);
  const imported = 'Textures/Meu pacote/importada.png';
  await request('/api/import?' + new URLSearchParams({ path: imported }), { method: 'PUT', body: png });
  const duplicate = await fetch(origin + '/api/import?' + new URLSearchParams({ path: imported }), { method: 'PUT', body: png });
  assert.equal(duplicate.status, 409);
  const moved = 'Masks/Meu pacote/importada.png';
  await post('/api/move', { from: imported, to: moved });
  const catalog = (await request('/api/library')).entries;
  assert.ok(catalog[0].path.endsWith('/zeta.glb'));
  assert.ok(catalog[1].path.endsWith('/zeta.png'));
  const record = catalog.find(file => file.path === moved);
  assert.equal(record.category, 'Masks');
  assert.equal(catalog.filter(file => file.project === project).length > 2, true);
  const range = await fetch(origin + record.url, { headers: { Range: 'bytes=0-7' } });
  assert.equal(range.status, 206);
  assert.ok(Buffer.from(await range.arrayBuffer()).equals(png.subarray(0, 8)));
  // FX é uma categoria extra descoberta no disco, ausente no acervo temporário.
  await mkdir(join(library, 'FX'), { recursive: true });
  const effect = `[gd_scene format=3]
[sub_resource type="ParticleProcessMaterial" id="motion"]
direction = Vector3(0, 1, 0)
initial_velocity_min = 1.0
initial_velocity_max = 2.0
[sub_resource type="BoxMesh" id="mesh"]
size = Vector3(0.1, 0.1, 0.1)
[node name="Stage" type="Node3D"]
[node name="Burst" type="GPUParticles3D" parent="."]
amount = 12
lifetime = 0.7
one_shot = true
process_material = SubResource("motion")
draw_pass_1 = SubResource("mesh")
`;
  for (const [category, name, contents] of [['Animations', 'crate.glb', glb], ['Smokes', 'license.txt', 'fixture'],
    ['FX', 'fixture/effects/burst.tscn', effect]]) {
    await request('/api/import?' + new URLSearchParams({ path: category + '/' + name }), { method: 'PUT', body: contents });
  }
  for (let index = 0; index < 35; index++) {
    await writeFile(join(library, 'Textures', `test-${index}.png`), png);
  }
  console.log('Catálogo, importação e etapas 2D/3D concluídos.');

  browser = await chromium.launch({ headless: true, ...(process.env.FORGE_BROWSER ? { executablePath: process.env.FORGE_BROWSER } : {}) });
  const page = await browser.newPage({ viewport: { width: 1440, height: 850 } });
  page.setDefaultTimeout(10000);
  const pageErrors = [];
  page.on('pageerror', error => pageErrors.push(error.message));
  // O que os geradores fizeram de verdade abre em cada área da tela, sem nenhum quadro embutido.
  const dentro = 'generated/projects/' + project + '/';
  const ir = async (area, arquivo) => {
    await page.goto(origin + '/#/p/' + project + '/' + area + (arquivo ? '?arquivo=' + encodeURIComponent(dentro + arquivo) : ''));
    await page.reload();
    await page.locator('#main .toolbar').first().waitFor();
    assert.equal(await page.locator('iframe').count(), 0);
  };
  const primeiro = nome => page.waitForFunction(n => document.querySelector('.tile')?.title.endsWith(n), nome, { timeout: 20000 });
  await ir('biblioteca?origem=comuns');
  await page.locator('#search').fill('importada');
  await page.locator('.tile', { hasText: 'importada' }).click();
  await page.locator('.details h2', { hasText: 'importada' }).waitFor();
  await page.locator('#search').fill('');
  await page.waitForFunction(() => document.querySelectorAll('.tile').length > 15);
  // 3D: BBModel e GLB exportados, com textura, animação, rig e medidas.
  await ir('3d', '3d/assets/crate/exports/crate.glb');
  await page.locator('.cena canvas').first().waitFor();
  await page.locator('[data-aba=medidas]').click();
  await page.locator('.painel', { hasText: 'Triângulos' }).waitFor();
  await ir('3d', '3d/assets/crate/model.bbmodel');
  await page.locator('.clipes [data-clipe]').first().locator('.nome').click();
  await page.locator('.tempo [aria-label=Pausar]').waitFor();
  await page.locator('[data-aba=rig]').click();
  await page.locator('.juntas .item').first().waitFor();
  // Peça alterada fora do painel sobe para o começo da lista sozinha.
  await utimes(join(projectDir, '3d', 'assets', 'crate', 'model.bbmodel'), future + 4, future + 4);
  await primeiro('/crate/model.bbmodel');
  await ir('2d', '2d/assets/icons/key.png');
  await page.locator('.prancha canvas').waitFor();
  await page.getByText(/16 × 16/).first().waitFor();
  await utimes(join(projectDir, '2d', 'assets', 'icons', 'key.png'), future + 5, future + 5);
  await primeiro('/icons/key.png');
  await ir('biblioteca?origem=comuns&q=burst');
  await page.locator('.tile', { hasText: 'burst' }).click();
  await page.locator('.palcoFx canvas').first().waitFor();
  // Música com duas camadas de verdade.
  await ir('music');
  await page.locator('.tile', { hasText: 'Tema de teste' }).click();
  await page.locator('.tocarFaixa').click();
  await page.locator('#tocador[data-tocando]').waitFor();
  assert.equal(await page.locator('.trilha').count(), 2);
  assert.deepEqual(pageErrors, []);
  console.log('Workspace OK: peças dos geradores abertas em 3D, 2D, FX e Music..');
} finally {
  await browser?.close();
  if (child.connected) child.disconnect();
  await exited;
  if (library.startsWith(runtime + sep + 'hub-test-')) await rm(library, { recursive: true, force: true });
}
