// UI-02 a UI-07: front novo ligado ao painel de verdade, com biblioteca sintética e Google falso.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {join} from 'node:path';
import {painel,sessao} from '../runtime/apoio.mjs';
import {fixtures,repo} from '../runtime/session.mjs';
import {file} from '../catalogo/apoio.mjs';
import {acervo} from './acervo.mjs';

const {chromium}=createRequire(join(repo,'forja-2d/package.json'))('playwright');
async function cenario(t,preparar){
  const run=await sessao(t,'UI');await fixtures(run);await acervo(run.library);await preparar?.(run);
  const http=await painel(run),browser=await chromium.launch({args:['--enable-unsafe-swiftshader'],...(run.env.FORGE_BROWSER&&{executablePath:run.env.FORGE_BROWSER})});
  run.aoSair.unshift(()=>browser.close());
  const contexto=await browser.newContext({viewport:{width:1366,height:768}}),problemas=[];
  async function abrir(hash=''){
    const page=await contexto.newPage();page.setDefaultTimeout(12000);
    page.on('pageerror',e=>problemas.push(e.message));
    const f=q=>page.locator('[data-do="'+q+'"]').first();
    await page.goto(http.origin+'/estudio/'+hash);
    return Object.assign(page,{faz:q=>f(q).click(),el:f,titulo:async(texto)=>{await page.waitForFunction(x=>document.querySelector('h1')?.textContent===x,texto);},hash:()=>page.evaluate(()=>location.hash)});
  }
  return {run,http,abrir,problemas,contexto};
}

test('UI-06 identidade própria, sem depender do acervo',{timeout:60000},async t=>{
  const {abrir,http,problemas}=await cenario(t),page=await abrir();
  await page.titulo('Projetos');
  assert.match(await page.title(),/A Forja$/);
  await page.locator('.brand svg').waitFor();
  assert.equal(await page.locator('.brand img').count(),0);
  for(const [area,titulo] of [['projects','Projetos'],['library','Biblioteca'],['sprite','Forja 2D'],['cube','Forja 3D'],['music','Music'],['image','Imagens'],['board','Kanban']]){
    if(area==='library')await page.faz('project:medieval-runner');else await page.faz('nav:'+area);
    await page.titulo(titulo);
    assert.doesNotMatch(await page.innerText('body'),/forge.assets|forja de assets|réplica|worktree/i,titulo);
    for(const nome of await page.locator('button:visible').evaluateAll(l=>l.map(b=>(b.getAttribute('aria-label')||b.textContent).trim())))assert.ok(nome,'botão sem nome em '+titulo);
  }
  // Nomes técnicos seguem valendo para quem já usa.
  assert.equal((await http('GET','/api/health')).body.app,'asset-forge-workspace');
  assert.deepEqual(problemas,[]);
});

test('UI-07 endereço, janelas, links antigos, rascunho e comando em segundo plano',{timeout:120000},async t=>{
  const partitura='from musica import Musica\nm = Musica("Longa", bpm=60, compassos=24, tom="d dorico", tags="teste")\nm.trilha("harpa", "harpa", camada="base").toca(1, "'+'d4:1 a4 f4 a4 | '.repeat(24)+'")\n';
  const {abrir,http,problemas}=await cenario(t,run=>file(run.library,'generated/projects/medieval-runner/audio/source/longa.py',partitura));
  const a=await abrir('#/p/medieval-runner/biblioteca?q=item_1&tipo=2d');
  await a.titulo('Biblioteca');
  assert.equal(await a.inputValue('#search'),'item_1');
  assert.match(await a.innerText('.counter'),/^10 /);
  // Outra janela em outro projeto não muda a primeira.
  const b=await abrir('#/p/penumbra/3d');await b.titulo('Forja 3D');
  await a.reload();await a.titulo('Biblioteca');
  assert.match(await a.innerText('.switch'),/Medieval Runner/);assert.match(await b.innerText('.switch'),/Penumbra/);
  // Voltar e avançar devolvem filtro e arquivo.
  await a.locator('.tile').nth(3).click();
  const aberto=await a.hash();assert.match(aberto,/arquivo=/);
  await a.faz('nav:music');await a.titulo('Music');
  await a.goBack();await a.titulo('Biblioteca');assert.equal(await a.hash(),aberto);assert.equal(await a.inputValue('#search'),'item_1');
  await a.goForward();await a.titulo('Music');
  // Links do painel anterior.
  for(const [hash,titulo] of [['#2d','Forja 2D'],['#3d','Forja 3D'],['#audio','Music'],['#imagens','Imagens'],['#projetos','Kanban'],['#kanban','Kanban']]){
    await a.evaluate(h=>{location.hash=h;},hash);await a.titulo(titulo);
    assert.match(await a.hash(),/^#\/p\/medieval-runner\//);
  }
  const c=await (async()=>{const p=await abrir('#3d');await p.titulo('Projetos');await p.faz('project:penumbra');await p.titulo('Forja 3D');return p;})();
  assert.match(await c.hash(),/^#\/p\/penumbra\/3d/);
  const d=await abrir('#/p/nao-existe/2d');await d.titulo('Projetos');await d.getByText('nao-existe não está disponível').waitFor();
  // Rascunho de janela sobrevive a fechar e recarregar, e só some quando descartado.
  await a.faz('nav:projects');await a.faz('lab:project');
  await a.fill('[name=projectId]','meu-jogo');await a.fill('[name=name]','Meu Jogo');
  await a.keyboard.press('Escape');await a.reload();await a.titulo('Projetos');
  await a.faz('lab:project');assert.equal(await a.inputValue('[name=name]'),'Meu Jogo');
  await a.click('#labForm button[type=submit]');await a.titulo('Projetos');
  await a.locator('[data-do="project:meu-jogo"]').waitFor();
  assert.equal((await http('GET','/api/v1/projects/meu-jogo')).body.name,'Meu Jogo');
  await a.faz('lab:project');assert.equal(await a.inputValue('[name=name]'),'');await a.keyboard.press('Escape');
  // Comando segue com o dono de quando começou, mesmo depois de trocar de projeto e recarregar.
  await a.faz('project:medieval-runner');await a.faz('nav:music');await a.titulo('Music');
  await a.faz('lab:job');await a.selectOption('[name=action]','tocar');await a.fill('[name=asset]','longa');
  await a.click('#labForm button[type=submit]');
  await a.locator('.ops',{hasText:'Operações 1'}).waitFor();
  await a.faz('close');await a.faz('switch');await a.faz('switchTo:penumbra');
  await a.reload();await a.titulo('Music');assert.match(await a.innerText('.switch'),/Penumbra/);
  await a.locator('#notice',{hasText:/Medieval Runner · Music · tocar · longa/}).waitFor({timeout:60000});
  await a.faz('ops');assert.match(await a.innerText('.log[data-state=done]'),/Medieval Runner · Music · tocar · longa/);
  const {items}=(await http('GET','/api/v1/operations')).body;
  assert.deepEqual(items.map(o=>[o.project,o.state]),[['medieval-runner','done']]);
  assert.deepEqual(problemas,[]);
});
