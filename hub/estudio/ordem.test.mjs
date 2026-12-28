// UI-14: ordenar e filtrar a lista inteira, com 1.500 imagens e modelos sintéticos.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,utimes} from 'node:fs/promises';
import {join} from 'node:path';
import vm from 'node:vm';
import {cenario} from './cenario.mjs';
import {png} from './acervo.mjs';
import {file} from '../catalogo/apoio.mjs';
import {repo} from '../runtime/session.mjs';

const {ordenar,noPeriodo,naFaixa}=vm.runInNewContext(await readFile(join(repo,'hub/estudio/ordem.js'),'utf8')+';Ordem');
const lista=(itens,opcoes)=>[...ordenar(itens,{sentido:1,nome:f=>f.path,...opcoes})].map(f=>f.path);
test('ordem natural, empate estável e item sem o dado no fim',()=>{
  const nomes=['item_10','Item_2','água','Agora','item_1'].map(path=>({path}));
  assert.deepEqual(lista(nomes,{por:'name'}),['Agora','água','item_1','Item_2','item_10']);
  assert.deepEqual(lista(nomes,{por:'name',sentido:-1}),['item_10','Item_2','item_1','água','Agora']);
  const medidas=[{path:'c',v:2},{path:'x'},{path:'b',v:2},{path:'a',v:9}];
  for(const base of [medidas,[...medidas].reverse()]){
    assert.deepEqual(lista(base,{por:'size',valor:f=>f.v}),['b','c','a','x']);
    assert.deepEqual(lista(base,{por:'size',sentido:-1,valor:f=>f.v}),['a','b','c','x']);
  }
});
test('período e tamanho não deixam buraco nem contam duas vezes',()=>{
  const agora=1e12,dia=864e5;
  assert.ok(noPeriodo({mtime:agora-dia*6},'semana',agora));assert.ok(!noPeriodo({mtime:agora-dia*7},'semana',agora));
  assert.ok(noPeriodo({mtime:agora-dia*365},'antigos',agora));assert.ok(!noPeriodo({mtime:agora-dia*365},'ano',agora));
  for(const size of [0,102399,102400,1048575,1048576,10485760,1e9])assert.equal(['p','m','g','gg'].filter(id=>naFaixa({size},id)).length,1,String(size));
});

const total=1500,P='generated/projects/ordem/',dia=864e5;
test('UI-14 ordenar por tudo, filtrar, rolar até o fim e manter a peça aberta',{timeout:240000},async t=>{
  const {run,http,abrir,problemas}=await cenario(t,async run=>{
    const agora=Date.now();
    for(let i=0;i<total;i++){
      const path=P+'2d/assets/peca_'+i+'.png';
      // Largura, tamanho e data não acompanham o nome.
      await file(run.library,path,Buffer.concat([png(4+i*7%60,[i%255,90,120]),Buffer.alloc(i*331%5000)]));
      const quando=new Date(agora-(i*13%500)*dia-60000);await utimes(join(run.library,path),quando,quando);
    }
    for(const [nome,s] of [['curto',1],['longo',3],['medio',2]]){
      const dados=Buffer.alloc(44+s*8000);dados.write('RIFF');dados.writeUInt32LE(dados.length-8,4);dados.write('WAVEfmt ',8);dados.writeUInt32LE(16,16);dados.writeUInt16LE(1,20);dados.writeUInt16LE(1,22);
      dados.writeUInt32LE(8000,24);dados.writeUInt32LE(8000,28);dados.writeUInt16LE(1,32);dados.writeUInt16LE(8,34);dados.write('data',36);dados.writeUInt32LE(s*8000,40);
      await file(run.library,P+'audio/assets/'+nome+'.wav',dados);
    }
  });
  const page=await abrir('#/p/ordem/biblioteca?tipo=2d');await page.waitForSelector('.tile');
  const acervo=(await http('GET','/api/library')).body.entries.filter(e=>e.project==='ordem'&&e.format==='png');assert.equal(acervo.length,total);
  const varrer=()=>page.evaluate(async()=>{
    const vistos=[];let dobrados=0,el=document.querySelector('.files');el.scrollTop=0;
    for(;;){
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
      // A atualização automática pode trocar a lista no meio. A nova guarda a posição.
      el=document.querySelector('.files');
      const nomes=[...el.querySelectorAll('.tile')].map(n=>n.title);if(new Set(nomes).size!==nomes.length)dobrados++;
      for(const n of nomes)if(!vistos.includes(n))vistos.push(n);
      const antes=el.scrollTop;el.scrollTop+=el.clientHeight*.8;if(el.scrollTop===antes)return {vistos,dobrados};
    }
  });
  const natural=(a,b)=>Number(a.name.match(/\d+/)[0])-Number(b.name.match(/\d+/)[0]);
  const conferir=async(comparar,oque)=>{const r=await varrer();assert.equal(r.dobrados,0,oque);assert.deepEqual(r.vistos,[...acervo].sort((a,b)=>comparar(a,b)||natural(a,b)).map(e=>e.path),oque);};
  const ordenarPor=async valor=>{const antes=Date.now();await page.selectOption('#sort',valor);t.diagnostic(valor+': '+(Date.now()-antes)+' ms');assert.ok(Date.now()-antes<1500,valor);};
  await ordenarPor('name');await conferir(()=>0,'nome');
  await page.faz('invert');await conferir((a,b)=>natural(b,a),'nome ao contrário');
  await ordenarPor('recent');await conferir((a,b)=>b.mtime-a.mtime,'data');
  await ordenarPor('size');await conferir((a,b)=>b.size-a.size,'tamanho');
  await page.faz('invert');await conferir((a,b)=>a.size-b.size,'tamanho crescente');
  // A lista usa a mesma ordem da grade.
  await page.faz('list');await conferir((a,b)=>a.size-b.size,'lista');await page.faz('grid');
  // Dimensões e duração vêm do índice.
  let medidas;const minhas=()=>Object.keys(medidas.itens||{}).filter(p=>p.startsWith(P));for(let i=0;i<100;i++){medidas=(await http('GET','/api/v1/medidas')).body;if(minhas().length>=total+3)break;await page.waitForTimeout(300);}
  assert.equal(minhas().length,total+3);
  await ordenarPor('dimensions');await page.locator('.tile small',{hasText:'63 × 63'}).first().waitFor();
  await conferir((a,b)=>medidas.itens[b.path][1]-medidas.itens[a.path][1],'dimensões');
  // A peça aberta continua aberta ao reordenar.
  const alvo=page.locator('.tile[title$="/peca_'+Number((await page.locator('.tile').nth(5).getAttribute('title')).match(/peca_(\d+)/)[1])+'.png"]');await alvo.click();
  const aberta=await page.locator('#ficha h2').textContent();await ordenarPor('name');
  assert.equal(await page.locator('#ficha h2').textContent(),aberta);assert.equal(await page.locator('.tile[aria-pressed=true]').count(),1);
  // Filtros por período e tamanho, com etiqueta para tirar.
  const conta=async()=>Number((await page.locator('.counter').textContent()).replace(/\D/g,''));
  await page.faz('filters');await page.selectOption('#period','mes');
  assert.equal(await conta(),acervo.filter(e=>Date.now()-e.mtime<30*dia).length);
  await page.selectOption('#bytes','p');assert.equal(await page.locator('.chips [data-do^="unfilter:"]').count(),2);
  assert.match(await page.hash(),/periodo=mes/);await page.faz('unfilter:period');assert.equal(await conta(),total);
  await page.faz('unfilter');assert.equal(await page.locator('.chips').count(),0);
  // A escolha é de cada área e volta depois de recarregar.
  await page.evaluate(()=>{location.hash='#/p/ordem/2d';});await page.waitForSelector('.stage');assert.equal(await page.inputValue('#sort'),'visual');
  await page.evaluate(()=>{location.hash='#/p/ordem/music';});await page.locator('.tile[title$="curto.wav"]').waitFor();await page.selectOption('#sort','duration');
  await page.waitForFunction(()=>[...document.querySelectorAll('.tile')].map(n=>n.title.match(/(\w+)\.wav/)?.[1]).join()==='longo,medio,curto');
  await page.reload();await page.waitForFunction(()=>document.querySelector('#sort')?.value==='duration');
  await page.evaluate(()=>{location.hash='#/p/ordem/biblioteca?tipo=2d';});await page.waitForFunction(()=>document.querySelector('#sort')?.value==='name');
  assert.deepEqual(problemas,[]);
});
