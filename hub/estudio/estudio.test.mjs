// Executar na raiz. Perfil de navegador efêmero, servidor filho e porta aleatória.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { once } from 'node:events';
import { acervo } from './acervo.mjs';
import { session } from '../runtime/session.mjs';
const require = createRequire(new URL('../../forja-2d/package.json', import.meta.url));
const { chromium } = require('playwright');
// Sempre com acervo sintético em pasta própria, também quando roda fora de suite.mjs.
const run = await session('estudio');
const amostras = await acervo(run.library);
const child = spawn(process.execPath, [fileURLToPath(new URL('./server.mjs', import.meta.url))], {
  windowsHide: true,
  env: run.env,
  stdio: ['ignore', 'pipe', 'inherit'],
});
let browser;
try {
  const [line] = await once(child.stdout, 'data', { signal: AbortSignal.timeout(10000) });
  const origin = new URL(line.toString().match(/http:\/\/127\.0\.0\.1:\d+/)[0]).origin;
  const response = await fetch(origin + '/api/library');
  assert.equal(response.status, 200);
  const data = await response.json();
  assert.deepEqual(data.entries.map((f) => f.path).sort(), [...amostras].sort());
  assert.ok(data.ids.includes('medieval-runner') && data.ids.includes('penumbra'));
  for (const path of ['/api/job', '/api/images', '/api/kanban', '/api/import']) {
    assert.equal((await fetch(origin + path, { method: 'POST' })).status, 405);
  }
  assert.equal((await fetch(origin + '/api/kanban')).status, 404);
  assert.equal((await fetch(origin + '/api/metadata?path=..%2Fpackage.json')).status, 400);
  assert.equal(
    (await fetch(origin + '/api/library', { headers: { Origin: 'http://invalid.test' } })).status,
    403,
  );
  const file = data.entries.find((f) => f.preview === 'audio');
  const range = await fetch(origin + file.url, { headers: { Range: 'bytes=0-9' } });
  assert.equal(range.status, 206);
  assert.equal((await range.arrayBuffer()).byteLength, 10);
  browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });
  page.setDefaultTimeout(15000);
  const problems = [];
  page.on('pageerror', (e) => problems.push(e.message));
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url());
    if (
      (url.origin === origin && route.request().method() === 'GET') ||
      ['file:', 'data:', 'blob:'].includes(url.protocol)
    )
      return route.continue();
    problems.push('Requisição inesperada: ' + url.origin);
    return route.abort();
  });
  const el = (a) => page.locator('[data-do="' + a + '"]').first();
  const click = (a) => el(a).click();
  const search = (q) => page.fill('#search', q);
  const switchTo = async (id) => {
    await click('switch');
    await click('switchTo:' + id);
  };
  await page.goto(origin);
  // Sem endereço nem visita anterior, a escolha do projeto é de quem abriu.
  await page.waitForSelector('[data-do="project:medieval-runner"]');
  assert.equal(await page.innerText('h1'), 'Projetos');
  await click('area:medieval-runner:sprite');
  await page.hover('.palco2d canvas');
  await page.waitForFunction(() => document.querySelector('.stagefoot').textContent.includes('#'));
  const zoom = async () => parseInt(await el('zoom').innerText());
  await click('zoom');
  const ajustado = await zoom();
  await click('minus');
  assert.ok(Math.abs((await zoom()) - ajustado / 2) <= 1, `${ajustado} → ${await zoom()}`);
  await click('checker');
  assert.equal(await page.getAttribute('.palco2d', 'data-fundo'), 'escuro');
  await click('nav:library');
  await page.evaluate(() => { const l = document.querySelector('.files'); l.scrollTop = l.scrollHeight; });
  await page.waitForFunction(() => document.querySelector('.range').textContent.startsWith('Fim da lista'));
  await click('filters');
  await page.check('#aux');
  await page.uncheck('#aux');
  await page.selectOption('#source', 'common');
  assert.match(await page.innerText('.details .sub'), /Comum/);
  await page.selectOption('#source', 'own');
  await search('uma_vila_medieval');
  await click('favorite');
  await click('starOnly');
  assert.equal(await page.locator('.tile').count(), 1);
  await click('open');
  assert.equal(await page.innerText('h1'), 'Imagens');
  await click('estimate');
  await page.fill('textarea', 'Somente teste');
  await page.click('form button');
  await click('nav:board');
  await click('card:new');
  await page.fill('[name=title]', 'Revisão local');
  await page.selectOption('[name=status]', '1');
  await page.click('form button');
  assert.equal(await page.locator('.boards section:nth-child(2) .ticket').count(), 1);
  await switchTo('penumbra');
  assert.equal(await page.locator('.ticket').count(), 0);
  await switchTo('medieval-runner');
  assert.equal(await page.locator('.ticket').count(), 1);
  await click('nav:music');
  // O tocador novo não usa a tag audio: a onda prova a leitura, e tocar prova o som.
  await page.waitForSelector('.signal.loaded');
  await page.locator('#music .tocarFaixa').first().click();
  await page.waitForSelector('#tocador[data-tocando]');
  await click('nav:cube');
  await search('char_inimigo_breu_01 model.bbmodel');
  await page.waitForSelector('#model canvas');
  await page.waitForSelector('.tempo');
  await page.click('.clipes [aria-label="Tocar Idle"]');
  await page.waitForFunction(() => Number(document.querySelector('.tempo input').value) > 0.05);
  await page.click('[data-aba=hierarquia]');
  await page.waitForSelector('.arvore .no');
  await click('compact');
  await click('inspect');
  assert.equal(await page.locator('.inspect').count(), 0);
  await click('inspect');
  await click('compact');
  await click('nav:library');
  assert.equal(await page.inputValue('#search'), 'uma_vila_medieval');
  await search('item-inexistente-999');
  await page.waitForSelector('.empty');
  await click('clear');
  await click('ops');
  await click('error');
  await page.waitForSelector('.empty');
  await click('refresh');
  await page.waitForSelector('.tiles');
  for (const width of [1440, 1280, 1024, 768, 390, 360]) {
    await page.setViewportSize({ width, height: 800 });
    assert.ok(await page.evaluate(() => document.body.scrollWidth <= innerWidth));
  }
  await page.locator('.tile').first().click();
  await page.waitForSelector('.inspect');
  await click('open');
  await page.waitForSelector('.stage');
  await click('return');
  await page.waitForSelector('.collection');
  await page.goto(new URL('./index.html', import.meta.url).href);
  await page.waitForSelector('.tile');
  assert.equal(await page.locator('.tile').count(), 12);
  await page.setViewportSize({ width: 1280, height: 720 });
  await switchTo('caderno');
  await page.waitForSelector('.empty');
  await click('common');
  assert.equal(await page.locator('.tile').count(), 4);
  assert.deepEqual(problems, []);
  console.log('OK · ' + data.entries.length + ' arquivos, sete áreas, seis larguras e modo offline');
} finally {
  await browser?.close();
  const fim = child.exitCode === null && once(child, 'exit');
  child.kill();
  await fim;
  await run.finish();
}
