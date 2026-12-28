// UI-02 a UI-07: front novo ligado ao painel de verdade, com biblioteca sintética e Google falso.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {join} from 'node:path';
import {painel,sessao} from '../runtime/apoio.mjs';
import {fixtures,repo} from '../runtime/session.mjs';
import {file} from '../catalogo/apoio.mjs';
import {readFile} from 'node:fs/promises';
import {acervo,png} from './acervo.mjs';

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

test('UI-02 biblioteca: amostras localizáveis, importar, mover, baixar e prévias',{timeout:150000},async t=>{
  const {amostras}=JSON.parse(await readFile(join(repo,'docs/a-forja/testes/amostras.json'),'utf8'));
  const tga=Buffer.alloc(18+16*4);tga[2]=2;tga.writeUInt16LE(4,12);tga.writeUInt16LE(4,14);tga[16]=32;tga.fill(200,18);
  const {abrir,http,run,problemas}=await cenario(t,async run=>{
    // Mesmos caminhos do acervo real, com conteúdo gerado aqui.
    for(const a of Object.values(amostras))await file(run.library,a.path,a.path.endsWith('.tga')?tga:a.path.endsWith('/3d/project.json')?JSON.stringify({id:a.path.split('/')[2],assets:{}}):'amostra '+a.path).catch(e=>{if(e.code!=='EEXIST')throw e;});
    for(const n of ['01','02','03'])await file(run.library,'Smokes/leve/f'+n+'.png',png(8,[200,200,200]));
    await file(run.library,'VFX/pacote/brilho_2x2.tga',tga);await file(run.library,'Masks/m/circulo.png',png(8,[255,255,255]));
    await file(run.library,'FX/x/cena.tscn','[gd_scene format=3]\n[ext_resource type="Texture2D" path="res://x/fogo.png" id="1"]\n');
  });
  const existentes=new Set((await http('GET','/api/library?apoio=1')).body.entries.map(e=>e.path)),page=await abrir('#/p/medieval-runner/biblioteca');
  await page.titulo('Biblioteca');
  // Regra 5 aprovada: travas e arquivos ocultos não vêm.
  const fora=p=>/(^|\/)\.[^/]*$/.test(p),excluidas=[];
  const faltam=[];
  for(const [caso,{path}] of Object.entries(amostras)){
    if(fora(path)){excluidas.push(path.split('/').at(-1));assert.ok(!existentes.has(path),path);continue;}
    if(!existentes.has(path)){faltam.push('fora da listagem: '+caso);continue;}
    const dono=/^generated\/projects\/([^/]+)/.exec(path)?.[1]??'medieval-runner',comum=!path.startsWith('generated/');
    const nome=path.split('/').at(-1);
    const alvo=`#/p/${dono}/biblioteca?q=${encodeURIComponent(nome)}&auxiliares=1${comum?'&origem=comuns':''}`;
    await page.evaluate(h=>{location.hash=h;},alvo);
    const achou=await page.waitForFunction(([p,n])=>document.querySelector('#search')?.value===n&&[...document.querySelectorAll('.tile')].some(b=>b.title===p),[path,nome],{timeout:4000}).then(()=>true,()=>false);
    if(!achou)faltam.push(caso+' → '+path);
  }
  assert.deepEqual(faltam,[]);assert.deepEqual(excluidas.sort(),['.editorconfig','.forge-project.lock','.forge-project.lock','.forge-project.lock']);assert.ok(Object.keys(amostras).length>20);
  // Apoio é só leitura e não entra na resposta que o painel atual já usa.
  const receita=Object.values(amostras).find(a=>/\/perfil\//.test(a.path)).path;
  assert.ok(!(await http('GET','/api/library')).body.entries.some(e=>e.support||e.path===receita));
  assert.equal((await fetch(http.origin+'/media/'+receita)).status,200);
  assert.notEqual((await http('POST','/api/move',{from:receita,to:'Text/x.md'})).status,200);
  assert.equal((await fetch(http.origin+'/api/import?'+new URLSearchParams({path:receita}),{method:'PUT',body:'x'})).status,403);
  // Filtros combinados chegam ao mesmo arquivo sem busca por nome.
  await page.evaluate(()=>{location.hash='#/p/medieval-runner/biblioteca?origem=comuns&categoria=VFX&pasta=VFX%2Fpacote&formato=tga';});
  await page.waitForFunction(()=>document.querySelector('.counter')?.textContent==='1 arquivos'||document.querySelector('.counter')?.textContent==='1 arquivo');
  await page.locator('#effect canvas').waitFor();
  assert.match(await page.innerText('.details'),/4 em 2 × 2/);
  await page.evaluate(()=>{location.hash='#/p/medieval-runner/biblioteca?origem=comuns&categoria=Smokes&pasta=Smokes%2Fleve';});
  await page.waitForFunction(()=>/f0[123]\.png/.test(document.querySelector('.details h2')?.textContent));
  await page.locator('#effect canvas').waitFor();
  await page.evaluate(()=>{location.hash='#/p/medieval-runner/biblioteca?origem=comuns&categoria=Masks&pasta=Masks%2Fm';});
  await page.faz('backdrop');assert.equal(await page.locator('.big').getAttribute('data-back'),'1');
  await page.evaluate(()=>{location.hash='#/p/medieval-runner/biblioteca?origem=comuns&auxiliares=1&q=cena.tscn';});
  await page.getByText('Dependências').click();await page.getByText('res://x/fogo.png',{exact:true}).waitFor();
  // Importar no projeto: fica privado, não sobrescreve e pode mudar de lugar.
  await page.evaluate(()=>{location.hash='#/p/penumbra/biblioteca';});
  await page.waitForFunction(()=>/Penumbra/.test(document.querySelector('.switch').textContent));
  const importar=async nomes=>{
    await page.faz('lab:import');await page.fill('[name=folder]','pacote');
    await page.setInputFiles('[name=files]',nomes.map(name=>({name,mimeType:'image/png',buffer:name.endsWith('.png')?png(16,[10,200,90]):Buffer.from('CC0')})));
    await page.click('#labForm button[type=submit]');
  };
  await importar(['telha.png','LICENCA.txt']);
  await page.locator('#notice',{hasText:'2 arquivos importados'}).waitFor();
  const privado=join(run.library,'generated/projects/penumbra/imports/Textures/pacote/');
  assert.equal(await readFile(privado+'LICENCA.txt','utf8'),'CC0');
  await importar(['telha.png','nova.png']);
  await page.locator('#labForm [role=alert]',{hasText:/1 de 2 importados.*telha\.png/}).waitFor();
  await page.faz('close');await page.faz('refresh');
  await page.fill('#search','nova.png');await page.locator('.tile',{hasText:'nova.png'}).click();
  const baixar=page.waitForEvent('download');await page.getByText('Baixar',{exact:true}).click();
  assert.equal((await baixar).suggestedFilename(),'nova.png');
  await page.faz('lab:move');await page.fill('[name=to]','Textures/pacote/telha.png');await page.click('#labForm button[type=submit]');
  await page.locator('#labForm [role=alert]',{hasText:'Já existe'}).waitFor();
  await page.fill('[name=to]','Textures/muro/nova.png');await page.click('#labForm button[type=submit]');
  await page.locator('#notice',{hasText:'Caminho atualizado'}).waitFor();
  assert.ok((await readFile(join(run.library,'generated/projects/penumbra/imports/Textures/muro/nova.png'))).length>50);
  // O servidor recusa escapar do projeto, e projeto arquivado não recebe nada.
  const put=async q=>(await fetch(http.origin+'/api/import?'+new URLSearchParams(q),{method:'PUT',body:'x'})).status;
  assert.equal(await put({project:'penumbra',path:'../../2d/x.png'}),400);assert.equal(await put({project:'../penumbra',path:'Textures/x.png'}),400);
  assert.equal(await put({path:'generated/projects/penumbra/imports/Textures/x.png'}),403);
  const {revision}=(await http('PATCH','/api/v1/projects/penumbra',{name:'Penumbra',revision:0})).body;
  assert.equal((await http('PATCH','/api/v1/projects/penumbra',{state:'archived',revision})).status,200);
  assert.equal(await put({project:'penumbra',path:'Textures/x.png'}),409);
  assert.deepEqual(problemas,[]);
});
