// UI-11: Forja 2D nativa. Palco, quadros, textura, receita e pastas, sem o visualizador antigo.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {file} from '../catalogo/apoio.mjs';
import {png,wav,xadrez} from './acervo.mjs';
import {cenario} from './cenario.mjs';

const D='generated/projects/medieval-runner/2d/',A=D+'assets/';
const folha=JSON.stringify({meta:{mode:'strip',fps:8,animations:{andar:[1,2]}},frames:Object.fromEntries([0,1,2,3].map(i=>['frame_'+i,{x:i%2*8,y:i>1?8:0,width:8,height:8}]))});
const pecas=async run=>{
  await file(run.library,A+'fx/fogo.png',xadrez(16,[255,0,0],[0,0,255]));await file(run.library,A+'fx/fogo.json',folha);
  await file(run.library,A+'fx/claro/raio.png',png(32,[250,250,90]));
  await file(run.library,A+'fx/lisa.png',xadrez(16,[10,20,30],[10,20,30]));
};
const abrir2d=async(abrir,peca,extra='')=>{
  const page=await abrir('#/p/medieval-runner/2d?arquivo='+encodeURIComponent(A+peca)+extra);await page.titulo('Forja 2D');
  await page.locator('.prancha canvas').waitFor();await page.locator('.abas [aria-selected=true]').waitFor();
  return Object.assign(page,{aba:n=>page.locator(`[data-aba=${n}]`).click(),painel:page.locator('.painel'),palco:page.locator('.palco2d'),zoom:()=>page.el('zoom').innerText(),
    caixa:()=>page.locator('.prancha').boundingBox(),fundo:()=>page.locator('.palco2d').getAttribute('data-fundo')});
};
const ate=async(page,f,m)=>{for(let i=0;i<100;i++){if(await f())return;await page.waitForTimeout(50);}assert.fail(m);};

test('UI-11 zoom, arrasto, fundo, filtro e atalhos',{timeout:90000},async t=>{
  const {abrir,problemas}=await cenario(t,pecas),page=await abrir2d(abrir,'fx/lisa.png');
  assert.equal(await page.locator('iframe').count(),0);assert.equal(await page.el('panel:viewer').count(),0);
  await page.painel.getByRole('button',{name:'100%',exact:true}).click();assert.equal(await page.zoom(),'100%');assert.equal(Math.round((await page.caixa()).width),16);
  await page.painel.getByRole('button',{name:'800%'}).click();assert.equal(Math.round((await page.caixa()).width),128);
  await page.painel.getByLabel('Zoom').fill('10');assert.equal(await page.zoom(),'10%');
  await page.painel.getByRole('button',{name:'400%'}).click();
  // A roda amplia mantendo o ponto debaixo do ponteiro.
  const c=await page.caixa(),px=c.x+c.width/4,py=c.y+c.height/4;await page.mouse.move(px,py);await page.mouse.wheel(0,-100);
  await ate(page,async()=>await page.zoom()==='480%','a roda não ampliou');
  const d=await page.caixa();assert.ok(Math.abs((px-d.x)/d.width-.25)<.03&&Math.abs((py-d.y)/d.height-.25)<.03,'o ponto fugiu do ponteiro');
  // Medida do pixel e arrasto.
  assert.match(await page.innerText('.legenda'),/X \d+ +Y \d+.*#0A141EFF.*16 × 16 px/s);
  await page.mouse.down();await page.mouse.move(px+60,py+30,{steps:4});await page.mouse.up();
  const e=await page.caixa();assert.ok(Math.abs(e.x-d.x-60)<2&&Math.abs(e.y-d.y-30)<2);
  // Atalhos.
  await page.palco.focus();await page.keyboard.press('r');const r=await page.caixa(),p=await page.palco.boundingBox();assert.ok(Math.abs(r.x+r.width/2-p.x-p.width/2)<2);
  await page.keyboard.press('0');assert.equal(await page.zoom(),'100%');await page.keyboard.press('+');assert.equal(await page.zoom(),'125%');await page.keyboard.press('-');assert.equal(await page.zoom(),'100%');
  await page.keyboard.press('f');await ate(page,async()=>(await page.caixa()).height>p.height*.8,'não ajustou');
  await page.keyboard.press('b');await page.painel.locator('[data-valor=nitido][aria-pressed=true]').waitFor();
  await page.palco.dblclick();assert.equal(await page.zoom(),'100%');await page.palco.dblclick();assert.notEqual(await page.zoom(),'100%');
  for(const f of ['claro','preto','escuro','quadriculado']){await page.painel.locator(`[data-valor=${f}]`).click();assert.equal(await page.fundo(),f);}
  await page.faz('checker');assert.equal(await page.fundo(),'escuro');
  // Zoom, fundo e filtro voltam depois de recarregar.
  await page.painel.getByRole('button',{name:'200%'}).click();await page.reload();await page.locator('.prancha canvas').waitFor();
  await ate(page,async()=>await page.zoom()==='200%','o zoom não voltou');assert.equal(await page.fundo(),'escuro');assert.equal(await page.painel.locator('[data-valor=nitido]').getAttribute('aria-pressed'),'true');
  // Reduzida, no automático, a imagem é suavizada.
  await page.painel.locator('[data-valor=auto]').click();await page.painel.getByRole('button',{name:'50%',exact:true}).click();
  assert.equal(await page.locator('.prancha canvas').evaluate(x=>getComputedStyle(x).imageRendering),'auto');
  assert.deepEqual(problemas,[]);
});

test('UI-11 quadros, linha do tempo e textura',{timeout:90000},async t=>{
  const {abrir,problemas}=await cenario(t,pecas),page=await abrir2d(abrir,'fx/fogo.png','&aba=quadros');
  assert.equal(await page.locator('.quadros button').count(),4);assert.equal(await page.locator('.prancha canvas').evaluate(x=>x.width),8);
  assert.equal(await page.getByLabel('Quadros por segundo').inputValue(),'8');assert.match(await page.innerText('.relogio'),/^1 \/ 4/);
  await page.locator('.tempo [aria-label="Próximo quadro"]').click();assert.match(await page.innerText('.relogio'),/^2 \/ 4/);
  await page.locator('.tempo [aria-label=Tocar]').click();await ate(page,async()=>!/^2 /.test(await page.innerText('.relogio')),'não tocou');
  await page.locator('.tempo [aria-label=Pausar]').click();const parado=await page.innerText('.relogio');await page.waitForTimeout(350);assert.equal(await page.innerText('.relogio'),parado);
  await page.getByLabel('Animação').selectOption('andar');assert.equal(await page.locator('.quadros button').count(),2);assert.match(await page.innerText('.relogio'),/^1 \/ 2/);
  await page.getByLabel('Quadros por segundo').fill('90');await page.keyboard.press('Enter');assert.equal(await page.getByLabel('Quadros por segundo').inputValue(),'8','fora de 1 a 60 volta ao anterior');
  await page.getByLabel('Quadros por segundo').fill('60');await page.keyboard.press('Enter');assert.match(await page.painel.innerText(),/a 60 fps/);
  await page.painel.locator('[data-valor=uma]').click();await page.locator('.tempo [aria-label=Tocar]').click();await ate(page,async()=>/^2 \/ 2/.test(await page.innerText('.relogio')),'não terminou');
  await page.locator('.tempo [aria-label=Tocar]').waitFor();
  await page.getByRole('button',{name:'Ver folha inteira'}).click();assert.equal(await page.locator('.prancha canvas').evaluate(x=>x.width),16);
  // Folha sem quadros declarados pode ser dividida na prévia.
  await page.locator('.tile',{hasText:'lisa.png'}).click();await page.getByLabel('Colunas').fill('4');await page.getByLabel('Linhas').fill('2');await page.getByRole('button',{name:'Dividir'}).click();
  assert.equal(await page.locator('.quadros button').count(),8);
  // Repetição lado a lado.
  await page.aba('visual');await page.getByRole('switch',{name:'Repetir lado a lado'}).check();assert.match(await page.palco.evaluate(x=>getComputedStyle(x).backgroundImage),/^url/);
  assert.deepEqual(problemas,[]);
});

test('UI-11 exportar pela aba, vizinhos, disco, pastas e atualização sozinha',{timeout:180000},async t=>{
  const {abrir,http,run,problemas,contexto}=await cenario(t,pecas);await contexto.grantPermissions(['clipboard-read','clipboard-write'],{origin:http.origin});
  assert.equal((await http('POST','/api/job',{engine:'2d',action:'init',project:'medieval-runner'})).status,200);
  const r=await http('POST','/api/job',{engine:'2d',action:'create',project:'medieval-runner',asset:'icones/teste',mode:'pixel',size:'16x16'});assert.equal(r.status,200,JSON.stringify(r.body));
  assert.equal((await http('POST','/api/job',{engine:'2d',action:'export',project:'medieval-runner',asset:'icones/teste'})).status,200);
  const page=await abrir2d(abrir,'icones/teste.png','&aba=gerar'),colado=()=>page.evaluate(()=>navigator.clipboard.readText());
  await page.getByRole('button',{name:'Copiar comando'}).click();assert.equal(await colado(),'npm run forge -- 2d export medieval-runner icones/teste --format png');
  await page.getByLabel('Formato').last().selectOption('jpeg');await page.painel.getByRole('button',{name:'Exportar',exact:true}).click();
  await page.painel.getByText('Exportar concluído.').waitFor({timeout:60000});assert.ok(existsSync(join(run.library,A+'icones/teste.jpg')));
  await page.getByRole('button',{name:'Em grade'}).click();await page.painel.getByText('Folha em grade concluído.').waitFor({timeout:60000});assert.ok(existsSync(join(run.library,A+'icones/icones-grid.png')));
  await page.getByRole('button',{name:'Verificar receitas'}).click();await page.painel.getByText('Verificar concluído.').waitFor({timeout:60000});
  await page.aba('arquivo');await page.faz('copyDisk');assert.ok(existsSync(await colado()),await colado());
  // Peça nova em disco entra sozinha na lista e na pasta.
  await page.faz('folders');const arvore=page.locator('.arvore');await arvore.getByRole('button',{name:/^fx/}).first().waitFor();
  await file(run.library,A+'fx/nova.png',png(8,[1,200,1]));await page.locator('.tile',{hasText:'nova.png'}).waitFor({timeout:15000});
  await arvore.locator(`[data-do="folder:${A}fx"]`).click();await page.waitForFunction(()=>document.querySelector('.counter').textContent.startsWith('4 '));
  await page.locator('.tile',{hasText:'lisa.png'}).click();await page.locator('.prancha canvas').waitFor();await page.aba('arquivo');
  await page.locator('.vizinhos button',{hasText:'nova.png'}).click();await page.locator('#ficha h2',{hasText:'nova.png'}).waitFor();
  assert.equal(await arvore.locator(`[data-do="folder:${A}fx/claro"]`).count(),1);
  await page.faz('branches');assert.equal(await arvore.locator(`[data-do="folder:${A}fx/claro"]`).count(),0);
  await page.faz('branches');assert.equal(await arvore.locator(`[data-do="folder:${A}fx/claro"]`).count(),1);
  await page.reload();await page.locator('.arvore').waitFor();assert.match(await page.hash(),/pasta=/);
  assert.ok((await readFile(join(run.library,A+'fx/nova.png'))).length);
  assert.deepEqual(problemas,[]);
});

test('UI-11 suavização desligada por padrão e peças de todos os projetos',{timeout:60000},async t=>{
  const {abrir,problemas}=await cenario(t,async run=>{await file(run.library,'generated/projects/penumbra/2d/assets/gelo.png',xadrez(8,[90,120,200],[40,60,120]));await file(run.library,'generated/projects/penumbra/audio/assets/vento/vento.wav',wav(1,.1));});
  const page=await abrir('#/p/medieval-runner/2d');await page.titulo('Forja 2D');await page.locator('.prancha canvas').waitFor();
  const borrao=()=>page.locator('.prancha').evaluate(e=>e.style.filter);
  await page.locator('[data-aba=visual]').click();assert.equal(await borrao(),'');
  await page.locator('.painel').getByText('Suavizado',{exact:true}).click();assert.equal(await borrao(),'blur(1.2px)');
  await page.getByRole('slider',{name:'Força'}).fill('3');assert.equal(await borrao(),'blur(3px)');
  await page.locator('.painel').getByText('Automático',{exact:true}).click();assert.equal(await borrao(),'');
  // Por padrão só o projeto ativo. No escopo de todos, cada peça diz de onde é e não aceita comandos aqui.
  const gelo=page.locator('.tile',{hasText:'gelo'});assert.equal(await gelo.count(),0);
  await page.selectOption('#source','all');await gelo.waitFor();assert.match(await gelo.innerText(),/Penumbra/i);assert.match(await page.hash(),/origem=todos/);
  await gelo.click();await page.locator('.details h2',{hasText:'gelo'}).waitFor({state:'attached'});await page.locator('[data-aba=gerar]').click();
  assert.equal(await page.locator('.painel button.primary').count(),0);
  await page.locator('[data-aba=arquivo]').click();await page.faz('home');await page.waitForFunction(()=>location.hash.startsWith('#/p/penumbra/2d'));await page.locator('.details h2',{hasText:'gelo'}).waitFor({state:'attached'});
  await page.goto(page.url().replace(/#.*/,'#/p/medieval-runner/music?origem=todos'));await page.titulo('Music');await page.locator('.tile',{hasText:'vento'}).waitFor();
  await page.faz('ops');assert.match(await page.innerText('#modal'),/Músicas de referência[\s\S]*batalha[\s\S]*LUFS/i);
  assert.deepEqual(problemas,[]);
});
