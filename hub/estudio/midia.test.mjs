// UI-04: Music e Imagens no front novo, com um Google falso. Nenhuma chamada real.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {once} from 'node:events';
import {existsSync} from 'node:fs';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {file} from '../catalogo/apoio.mjs';
import {png} from './acervo.mjs';
import {cenario} from './cenario.mjs';

const partitura='from musica import Musica\nm = Musica("Tema", bpm=120, compassos=2, tom="d dorico", tags="teste")\nm.trilha("harpa", "harpa", camada="base").toca(1, "d4:1 a4 f4 a4 | d4 a4 f4 a4")\nm.trilha("adufe", "adufe", camada="ritmo").toca(1, "d4:1 a4 f4 a4 | d4 a4 f4 a4")\n';

test('UI-04 imagem: valor confirmado, dono do pedido, rascunho e envio incerto',{timeout:120000},async t=>{
  const pedidos=[];let modo='ok',soltar;
  const google=createServer(async(req,res)=>{
    let corpo='';for await(const c of req)corpo+=c;pedidos.push(JSON.parse(corpo));
    if(modo==='cai')return req.socket.destroy();
    if(modo==='espera')await new Promise(r=>{soltar=r;});
    res.writeHead(200,{'Content-Type':'application/json'});
    res.end(JSON.stringify({status:'completed',usage:null,steps:[{type:'model_output',content:[{type:'image',data:png(8,[200,30,30]).toString('base64')}]}]}));
  });
  google.listen(0,'127.0.0.1');await once(google,'listening');
  t.after(()=>{google.closeAllConnections();google.close();});
  const {abrir,run,problemas}=await cenario(t,async run=>{
    run.env.FORJA_GOOGLE_TESTE='http://127.0.0.1:'+google.address().port;
    await writeFile(run.env.FORJA_GOOGLE_ENV,'GEMINI_API_KEY=chave-falsa\n');
  });
  const pasta=id=>join(run.library,'generated/projects',id,'2d/assets/ia');
  const page=await abrir('#/p/medieval-runner/imagens');await page.titulo('Imagens');
  await page.faz('panel:imagens');
  const texto=page.getByLabel('O que gerar'),gerar=page.getByRole('button',{name:/^Gerar imagem/}),sim=page.getByRole('button',{name:'Confirmar e gerar'});
  await texto.fill('espada curta');await page.getByLabel('Pasta e nome').fill('espada');
  // O clique em gerar só pergunta. Mudar o pedido desfaz a pergunta.
  await gerar.dblclick();
  await page.getByRole('alertdialog',{name:'Confirmar cobrança'}).getByText(/medieval-runner.*US\$ 0,064/).waitFor();
  assert.equal(pedidos.length,0);
  await page.locator('[name=size]').selectOption('4K');assert.equal(await sim.isVisible(),false);
  await gerar.click();await page.getByRole('alertdialog').getByText(/US\$ 0,143/).waitFor();
  await page.getByRole('button',{name:'Cancelar'}).click();assert.equal(pedidos.length,0);
  await page.locator('[name=size]').selectOption('1K');
  // Trocar de projeto derruba a pergunta e o rascunho fica com quem escreveu.
  await gerar.click();await page.faz('switch');await page.faz('switchTo:penumbra');
  if(!await page.locator('#mounted').count())await page.faz('panel:imagens');
  await texto.waitFor();assert.deepEqual([await texto.inputValue(),await sim.isVisible(),pedidos.length],['',false,0]);
  await page.faz('switch');await page.faz('switchTo:medieval-runner');
  if(!await page.locator('#mounted').count())await page.faz('panel:imagens');
  await page.waitForFunction(()=>document.querySelector('#mounted')?.shadowRoot?.querySelector('[name=prompt]')?.value==='espada curta');
  // Resultado tardio fica no projeto de quem pediu.
  modo='espera';await gerar.click();await sim.click();
  await page.getByRole('button',{name:'Gerando…'}).waitFor();
  for(let i=0;i<100&&!soltar;i++)await new Promise(r=>setTimeout(r,50));
  await page.faz('switch');await page.faz('switchTo:penumbra');soltar();
  await page.locator('#notice',{hasText:/medieval.runner/i}).waitFor({timeout:20000});
  for(let i=0;i<100&&!existsSync(join(pasta('medieval-runner'),'espada.png'));i++)await new Promise(r=>setTimeout(r,50));
  assert.ok(existsSync(join(pasta('medieval-runner'),'espada.png')));assert.ok(!existsSync(pasta('penumbra')));
  assert.equal(pedidos.length,1);
  // A galeria traz a imagem nova sem pedir para atualizar.
  await page.faz('switch');await page.faz('switchTo:medieval-runner');if(await page.locator('#mounted').count())await page.faz('panel:');
  await page.locator('.tile',{hasText:'espada.png'}).waitFor();
  // Sem resposta: sair, voltar e repetir não envia de novo até liberar.
  modo='cai';await page.faz('panel:imagens');await texto.fill('escudo');await page.getByLabel('Pasta e nome').fill('escudo');
  await gerar.click();await sim.click();
  const liberar=page.getByRole('button',{name:/liberar/});await liberar.waitFor();assert.equal(pedidos.length,2);
  await page.reload();await liberar.waitFor();
  modo='ok';await gerar.click();await sim.click();await page.getByRole('button',{name:/^Gerar imagem/}).waitFor();await liberar.waitFor();
  assert.equal(pedidos.length,2);
  await liberar.click();await gerar.click();await sim.click();
  await page.locator('.im-info strong',{hasText:'escudo'}).waitFor();assert.equal(pedidos.length,3);
  assert.deepEqual(problemas,[]);
});

test('UI-04 música: gerar, camadas, andamento e parar ao trocar de projeto',{timeout:120000},async t=>{
  const {abrir,contexto,problemas}=await cenario(t,run=>file(run.library,'generated/projects/medieval-runner/audio/source/marcha.py',partitura));
  await contexto.addInitScript(()=>{window.fechados=0;const C=window.AudioContext;window.AudioContext=class extends C{close(){window.fechados++;return super.close();}};});
  const page=await abrir('#/p/medieval-runner/music?painel=audio');await page.titulo('Music');
  await page.locator('.af-card .af-name',{hasText:'marcha'}).click();
  await page.getByRole('button',{name:'Gerar de novo'}).click();
  await page.locator('.af-steps',{hasText:'passou'}).waitFor({timeout:60000});
  await page.locator('.af-hero [data-play-audio]').click();
  await page.locator('.af-bar[data-playing]').waitFor();
  const camada=page.locator('.af-layers [data-layer=ritmo]');await camada.click();assert.equal(await camada.getAttribute('aria-pressed'),'false');
  await page.waitForFunction(()=>parseFloat(document.querySelector('#mounted').shadowRoot.querySelector('.af-cursor').style.left)>5);
  await page.faz('switch');await page.faz('switchTo:penumbra');await page.titulo('Music');
  assert.equal(await page.evaluate(()=>window.fechados),1);
  // Prévia simples: também para, e a peça do outro projeto não fica aberta.
  await page.faz('switch');await page.faz('switchTo:medieval-runner');if(await page.locator('#mounted').count())await page.faz('panel:');
  await page.locator('.tile',{hasText:'tema.wav'}).first().click();
  await page.locator('audio').evaluate(a=>{window.tocando=a;a.muted=true;return a.play();});
  await page.faz('switch');await page.faz('switchTo:penumbra');
  assert.equal(await page.evaluate(()=>window.tocando.paused),true);
  assert.doesNotMatch(await page.innerText('#main'),/tema|marcha/);
  assert.deepEqual(problemas,[]);
});
