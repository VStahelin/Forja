// UI-03: visualizadores e comandos 2D e 3D dentro do front novo.
import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';
import {file} from '../catalogo/apoio.mjs';
import {registro3d} from './acervo.mjs';
import {cenario} from './cenario.mjs';

const P='generated/projects/';
const pecas=async run=>{
  await file(run.library,P+'medieval-runner/3d/project.json',registro3d('medieval-runner',['char_inimigo_breu_01']));
  await file(run.library,P+'penumbra/3d/project.json',registro3d('penumbra',['lampiao']));
  // O visualizador 2D só lista projetos com pasta de receitas.
  await file(run.library,P+'medieval-runner/2d/source/_theme.ts','export {}');
};

const quadro=async page=>{
  const f=page.locator('#mounted iframe');await f.waitFor({state:'visible',timeout:40000});
  return (await f.elementHandle()).contentFrame();
};
const seletor=q=>q.locator('#project-select').evaluate(s=>({visivel:!!s.offsetParent,opcoes:[...s.options].map(o=>o.value).filter(Boolean)}));

test('UI-03 visualizador preso ao projeto, na peça aberta, com rig e clipes',{timeout:180000},async t=>{
  const {abrir,problemas}=await cenario(t,pecas),page=await abrir('#/p/medieval-runner/3d');await page.titulo('Forja 3D');
  await page.locator('.tile').first().click();
  await page.faz('panel:viewer');
  const tres=await quadro(page);
  await tres.waitForFunction(()=>window.__VIEWER_READY__,null,{timeout:30000});
  assert.match(tres.url(),/asset=char_inimigo_breu_01/);
  assert.deepEqual(await seletor(tres),{visivel:false,opcoes:['medieval-runner']});
  assert.doesNotMatch(await tres.locator('body').innerText(),/penumbra|removido/i);
  await tres.locator('#clip-list',{hasText:'Idle'}).waitFor({state:'attached'});
  // O botão principal precisa contrastar com o próprio fundo dentro do front novo.
  const contraste=await tres.locator('#animation-play').evaluate(b=>{const c=getComputedStyle(b),l=v=>v.match(/[\d.]+/g).slice(0,3).map(x=>(x/=255)<=.03928?x/12.92:((x+.055)/1.055)**2.4).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0),[a,z]=[l(c.color),l(c.backgroundColor)].sort((x,y)=>y-x);return (a+.05)/(z+.05);});
  assert.ok(contraste>=4.5,'Reproduzir ilegível: '+contraste.toFixed(1));
  await tres.locator('[data-inspector-tab=rig]').click();
  await tres.locator('#rig-tree',{hasText:'raiz'}).waitFor();
  // Outro projeto, outro visualizador, sem sobra do anterior.
  await page.faz('switch');await page.faz('switchTo:penumbra');
  if(!await page.locator('#mounted').count())await page.faz('panel:viewer');
  const outro=await quadro(page);await outro.waitForFunction(()=>window.__VIEWER_READY__,null,{timeout:30000});
  assert.deepEqual(await seletor(outro),{visivel:false,opcoes:['penumbra']});
  assert.doesNotMatch(await outro.locator('body').innerText(),/medieval|breu/i);
  // 2D: peça aberta, um projeto só, e a seleção guardada de um não vaza para o outro.
  const dois=await abrir('#/p/medieval-runner/2d');await dois.titulo('Forja 2D');
  await dois.locator('.tile').first().click();await dois.faz('panel:viewer');
  const q2=await quadro(dois);
  assert.match(new URL(q2.url()).searchParams.get('asset'),/^itens\/item_/);
  await q2.locator('.inspector-container').waitFor();
  assert.deepEqual(await seletor(q2),{visivel:false,opcoes:['medieval-runner']});
  await dois.faz('switch');await dois.faz('switchTo:penumbra');
  if(!await dois.locator('#mounted').count())await dois.faz('panel:viewer');
  assert.doesNotMatch(await (await quadro(dois)).locator('body').innerText(),/medieval|item_/i);
  assert.deepEqual(problemas,[]);
});

test('UI-03 frame que não confirma o projeto nunca aparece',{timeout:90000},async t=>{
  const {abrir,contexto}=await cenario(t,pecas);let modo='outro';
  await contexto.route(u=>u.searchParams.has('studioNonce'),r=>r.fulfill({contentType:'text/html',body:`<script>
    const p=new URLSearchParams(location.search),m=(type,x)=>parent.postMessage({type,v:1,project:p.get('project'),nonce:p.get('studioNonce'),...x},p.get('studioOrigin'));
    ${modo==='outro'?"m('ready',{project:'penumbra'});m('acknowledged',{nonce:'errado'});m('acknowledged',{v:2})":"m('failed',{error:'Abriu outro projeto.'})"}</script>`}));
  const page=await abrir('#/p/medieval-runner/3d?painel=viewer');
  await page.getByText('Confirmando projeto').waitFor({timeout:30000});await delay(1000);
  assert.equal(await page.locator('#mounted iframe').isVisible(),false);
  modo='falha';await page.reload();
  await page.locator('#mounted [role=alert]',{hasText:'Abriu outro projeto.'}).waitFor({timeout:30000});
  assert.equal(await page.locator('#mounted iframe').count(),0);
  await contexto.unrouteAll();await page.getByRole('button',{name:'Tentar de novo'}).click();
  await quadro(page);
});

test('UI-03 queda de um motor não derruba o resto, e comandos 2D pela tela',{timeout:240000},async t=>{
  const {abrir,http,run,problemas}=await cenario(t,run=>file(run.library,P+'medieval-runner/3d/project.json',registro3d('medieval-runner',['char_inimigo_breu_01']))),page=await abrir('#/p/medieval-runner/3d?painel=viewer');
  const origem=new URL((await quadro(page)).url()).origin;
  process.kill((await (await fetch(origem+'/api/health')).json()).processId);
  for(let i=0;i<100&&(await http('GET','/api/v1/engines')).body['3d'].state!=='falhou';i++)await delay(50);
  await page.faz('nav:library');await page.titulo('Biblioteca');assert.ok(await page.locator('.tile').count()>5);
  await page.faz('nav:sprite');await page.titulo('Forja 2D');await page.faz('panel:viewer');await quadro(page);
  await page.faz('nav:cube');await page.titulo('Forja 3D');
  if(!await page.locator('#mounted').count())await page.faz('panel:viewer');
  assert.notEqual(new URL((await quadro(page)).url()).origin,origem);
  // Projeto sem motor 3D diz o que fazer, em vez de erro.
  const sem=await abrir('#/p/penumbra/3d?painel=viewer');
  await (await quadro(sem)).getByText('O motor 3D ainda não está ativo').waitFor();
  // Receita nova, conferência e exportação, com a peça aparecendo depois de atualizar.
  await page.faz('nav:sprite');await page.titulo('Forja 2D');if(await page.locator('#mounted').count())await page.faz('panel:');
  const comando=async(acao,peca)=>{
    await page.faz('lab:job');await page.selectOption('[name=action]',acao);if(peca)await page.fill('[name=asset]',peca);
    await page.click('#labForm button[type=submit]');
    await page.locator('#labForm [role=alert]').filter({hasText:/^(?!\s*$|Em andamento)/}).waitFor({timeout:60000});
    const texto=await page.innerText('#labForm [role=alert]');await page.faz('close');return texto;
  };
  if(!existsSync(join(run.library,'generated/projects/medieval-runner/2d/source')))assert.match(await comando('init'),/Concluído/);
  assert.match(await comando('create','icones/teste'),/Concluído/);
  assert.match(await comando('check'),/Concluído/);
  assert.match(await comando('export','icones/teste'),/Concluído/);
  assert.ok(existsSync(join(run.library,'generated/projects/medieval-runner/2d/assets/icones/teste.png')));
  assert.doesNotMatch(await comando('export','icones/nao_existe'),/Concluído/);
  await page.faz('refresh');await page.fill('#search','icones/teste');
  await page.locator('.tile',{hasText:'teste.png'}).waitFor();
  assert.deepEqual(problemas,[]);
});
