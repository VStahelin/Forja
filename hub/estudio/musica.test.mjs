// UI-12: Forja Music nativa. Palco, camadas, geração, filtros e tocador do rodapé.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {file} from '../catalogo/apoio.mjs';
import {cenario} from './cenario.mjs';

const P='generated/projects/medieval-runner/audio/';
const partitura='from musica import Musica\nm = Musica("Marcha dos Mortos", bpm=120, compassos=2, tom="d dorico", tags="teste, sombria")\nm.trilha("harpa", "harpa", camada="base").toca(1, "d4:1 a4 f4 a4 | d4 a4 f4 a4")\nm.trilha("adufe", "adufe", camada="ritmo").toca(1, "d4:1 a4 f4 a4 | d4 a4 f4 a4")\n';
const ate=async(page,f,m)=>{for(let i=0;i<200;i++){if(await f())return;await page.waitForTimeout(50);}assert.fail(m);};
// Conta fontes soando e contextos fechados.
const espiar=()=>{window.fechados=0;window.fontes=new Set();const C=window.AudioContext;window.AudioContext=class extends C{close(){window.fechados++;return super.close();}createBufferSource(){const f=super.createBufferSource(),ini=f.start,fim=f.stop;f.start=(...a)=>{window.fontes.add(f);return ini.apply(f,a);};f.stop=(...a)=>{window.fontes.delete(f);return fim.apply(f,a);};return f;}};};

test('UI-12 partitura, geração, camadas, cursor e troca de projeto',{timeout:120000},async t=>{
  const {abrir,run,contexto,problemas}=await cenario(t,run=>file(run.library,P+'source/marcha.py',partitura));await contexto.addInitScript(espiar);
  const page=await abrir('#/p/medieval-runner/music?musica=medieval-runner%2Fmarcha&painel=audio');await page.titulo('Music');
  const aba=n=>page.locator('[data-aba='+n+']').click(),painel=page.locator('.painel'),rodape=page.locator('#tocador');
  assert.equal(await page.locator('iframe').count(),0);assert.equal(await page.el('panel:audio').count(),0);
  // Só a partitura existe: o selo diz e a tela já abre em Gerar.
  await page.locator('.tile[aria-pressed=true] .selo',{hasText:'só partitura'}).waitFor();
  await aba('partitura');assert.match(await painel.innerText(),/Marcha dos Mortos/);await aba('gerar');
  await painel.getByRole('button',{name:'Gerar música'}).click();await page.locator('.etapas .fazendo').waitFor({timeout:20000});
  await page.locator('.etapas',{hasText:'passou'}).waitFor({timeout:60000});assert.ok(existsSync(join(run.library,P+'assets/marcha/marcha.ogg')));
  // A música é uma peça só na lista, com o título da ficha.
  const linha=page.locator('.tile',{hasText:'Marcha dos Mortos'});assert.equal(await linha.count(),1);assert.equal(await page.locator('.tile',{hasText:'marcha__'}).count(),0);
  assert.equal(await page.locator('.tile .capa').count()>0,true);
  await aba('ficha');for(const x of [/120 bpm/,/d dorico/,/LUFS/,/harpa/])assert.match(await painel.innerText(),x);
  const [midi]=await Promise.all([page.waitForEvent('download'),painel.getByRole('link',{name:'MIDI'}).click()]);assert.equal(midi.suggestedFilename(),'marcha.mid');
  // Toca as duas camadas juntas, com cursor na partitura.
  assert.equal(await page.locator('.trilha').count(),2);await page.locator('.tocarFaixa').click();await page.locator('#tocador[data-tocando]').waitFor();
  assert.equal(await page.evaluate(()=>window.fontes.size),2);
  await page.waitForFunction(()=>parseFloat(document.querySelector('.cursor').style.left)>5);
  await aba('camadas');await page.getByRole('switch',{name:'ritmo'}).uncheck();await page.locator('.trilha.muda[data-camada=ritmo]').waitFor();
  await painel.locator('[data-camada=ritmo]').getByRole('button',{name:'Só esta'}).click();assert.equal(await page.getByRole('switch',{name:'base'}).isChecked(),false);
  await painel.getByRole('button',{name:'Ligar todas'}).click();assert.equal(await page.locator('.trilha.muda').count(),0);
  // Continua ao trocar de peça e de área. Repetir, posição e volume ficam no rodapé.
  await rodape.getByLabel('Repetir').click();assert.equal(await rodape.getByLabel('Repetir').getAttribute('aria-pressed'),'true');
  await page.faz('nav:sprite');await page.titulo('Forja 2D');assert.ok(await page.evaluate(()=>window.fontes.size)===2&&await page.locator('#tocador[data-tocando]').isVisible());
  await rodape.getByLabel('Pausar').click();await rodape.getByLabel('Posição da faixa').fill('500');assert.match(await rodape.locator('.posicao').innerText(),/0:0[12]/);
  await rodape.getByLabel('Volume').fill('0.3');await rodape.locator('.agora').click();await page.titulo('Music');await page.locator('.faixaTopo h2',{hasText:'Marcha dos Mortos'}).waitFor();
  // Partitura mexida depois do áudio avisa sozinha.
  await file(run.library,P+'source/marcha.py',partitura+'# mudou\n');await page.locator('.tile .selo',{hasText:'partitura mudou'}).waitFor({timeout:15000});
  await page.faz('ops');assert.match(await page.innerText('#modal'),/Gerações de áudio[\s\S]*marcha/i);await page.faz('close');
  // Trocar de projeto para o som e não deixa nada do outro na tela.
  await rodape.getByLabel('Continuar').click();await page.faz('switch');await page.faz('switchTo:penumbra');await page.titulo('Music');
  assert.equal(await page.evaluate(()=>window.fechados),1);assert.equal(await rodape.isVisible(),false);assert.doesNotMatch(await page.innerText('#main'),/marcha/i);
  await page.reload();await page.titulo('Music');assert.equal(await page.locator('#tocador input[aria-label=Volume]').inputValue(),'0.3');
  assert.match(await readFile(join(run.library,P+'assets/marcha/marcha.json'),'utf8'),/Marcha dos Mortos/);
  assert.deepEqual(problemas,[]);
});

test('UI-12 tipos, etiquetas, tocar na linha, fila e Biblioteca',{timeout:90000},async t=>{
  const wav=await import('./acervo.mjs').then(m=>m.wav(1,.05));
  const ficha=(titulo,tipo,mais={})=>JSON.stringify({titulo,tipo,segundos:1,...mais});
  const {abrir,contexto,problemas}=await cenario(t,async run=>{
    for(const [n,f] of [['um',ficha('Primeira','musica',{tags:['noite'],origem:'suno',pedido:'um tema calmo',plano:'Pro',licenca:'Uso comercial',pode_vender:true})],['dois',ficha('Segunda','musica')],['fala',ficha('Fala do rei','voz',{origem:'elevenlabs',voz:'Rei'})]]){
      await file(run.library,P+`assets/${n}/${n}.wav`,wav);await file(run.library,P+`assets/${n}/${n}.json`,f);
    }
    await file(run.library,'Voices/Male/Greeting/ola_1_joao.wav',wav);await file(run.library,'Sounds/versilian_instrumentos/harpa/c4.wav',wav);
  });
  await contexto.addInitScript(espiar);
  const page=await abrir('#/p/medieval-runner/music?q=');await page.titulo('Music');const nome=t=>page.locator('.tile',{hasText:t});
  await nome('Primeira').waitFor();await page.faz('som:voz');assert.equal(await nome('Primeira').count(),0);await nome('Fala do rei').waitFor();
  await page.faz('som:musica');await page.faz('filters');await page.faz('tag:noite');assert.equal(await nome('Segunda').count(),0);
  assert.match(await page.hash(),/etiquetas=noite/);await page.reload();await nome('Primeira').waitFor();assert.equal(await nome('Segunda').count(),0);
  assert.match(await page.locator('.painel').innerText(),/um tema calmo[\s\S]*Pro[\s\S]*Uso comercial/);
  await page.locator('[data-do="tag:noite"]').click();
  // Tocar na linha não troca a peça aberta. A fila segue sozinha para a próxima música.
  const ordem=await page.locator('.tile .caption strong').allInnerTexts();const antes=await page.hash();
  await page.locator('.par').first().locator('.tocar').click();await page.locator('#tocador .agora',{hasText:ordem[0]}).waitFor();assert.equal(await page.hash(),antes);
  await page.locator('#tocador .agora',{hasText:ordem[1]}).waitFor({timeout:8000});
  await page.getByLabel('Faixa anterior').click();await page.locator('#tocador .agora',{hasText:ordem[0]}).waitFor();
  await page.getByLabel('Parar e fechar o tocador').click();await page.locator('#tocador').waitFor({state:'hidden'});
  // Notas soltas dos instrumentos ficam fora da Music. A voz do acervo diz quem fala.
  await page.selectOption('#source','common');await page.faz('som:');assert.equal(await nome('c4').count(),0);await nome('ola_1_joao').waitFor();
  await page.faz('nav:library');await page.titulo('Biblioteca');await page.selectOption('#source','common');await page.fill('#search','ola_1');
  await nome('ola_1_joao').waitFor();await page.locator('#meta',{hasText:'joao'}).waitFor();assert.match(await page.innerText('#meta'),/Mono/);
  await page.locator('#music .signal.loaded').waitFor();await page.locator('.par .tocar').first().click();await page.locator('#tocador[data-tocando]').waitFor();
  assert.deepEqual(problemas,[]);
});
