// UI-09: rolagem sem páginas, com 1.250 modelos sintéticos.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {join} from 'node:path';
import {painel,sessao} from '../runtime/apoio.mjs';
import {repo} from '../runtime/session.mjs';
import {file} from '../catalogo/apoio.mjs';
import {acervo,bbmodel,png} from './acervo.mjs';

const {chromium}=createRequire(join(repo,'forja-2d/package.json'))('playwright');
const total=1250;
test('UI-09 rolar até o fim e voltar, sem repetir, pular nem acumular',{timeout:240000},async t=>{
  const run=await sessao(t,'UI'),P='generated/projects/';await acervo(run.library);
  const modelo=bbmodel(png(8,[150,110,80]));
  for(let i=0;i<total;i++)await file(run.library,P+'grande/3d/assets/peca_'+String(i).padStart(4,'0')+'/model.bbmodel',modelo);
  for(let i=0;i<300;i++){const n=String(i).padStart(3,'0');await file(run.library,P+'grande/2d/assets/s/s_'+n+'.png',png(8,[i%255,90,120]));await file(run.library,P+'grande/2d/assets/ia/i_'+n+'.png',png(8,[90,i%255,120]));await file(run.library,P+'grande/audio/assets/m'+n+'/m'+n+'.wav','RIFF');}
  const http=await painel(run),browser=await chromium.launch({args:['--enable-unsafe-swiftshader','--js-flags=--expose-gc'],...(run.env.FORGE_BROWSER&&{executablePath:run.env.FORGE_BROWSER})});
  run.aoSair.unshift(()=>browser.close());
  const page=await browser.newPage({viewport:{width:1366,height:768}}),erros=[];page.setDefaultTimeout(15000);page.on('pageerror',e=>erros.push(e.message));
  // Conta contextos WebGL vivos.
  await page.addInitScript(()=>{
    const vivos=window.__gl=new Set(),get=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(tipo,...r){const c=get.call(this,tipo,...r);if(c&&/webgl/.test(tipo)&&!vivos.has(c)){vivos.add(c);this.addEventListener('webglcontextlost',()=>vivos.delete(c));}return c;};
  });
  await page.goto(http.origin+'/estudio/#/p/grande/biblioteca?tipo=3d');
  await page.waitForSelector('.tile');
  const cdp=await page.context().newCDPSession(page);
  const memoria=async()=>{await cdp.send('HeapProfiler.collectGarbage');await cdp.send('Performance.enable');const {metrics}=await cdp.send('Performance.getMetrics');const m=n=>metrics.find(x=>x.name===n).value;return {mb:m('JSHeapUsedSize')/1048576,nos:m('Nodes'),gl:await page.evaluate(()=>window.__gl.size)};};
  // Rola por partes e anota cada item visível, na ordem.
  const varrer=(para='baixo')=>page.evaluate(async para=>{
    const el=document.querySelector('.files'),vistos=[],set=new Set();let maximo=0,dobrados=0;
    el.scrollTop=para==='baixo'?0:el.scrollHeight;
    for(;;){
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
      const nos=[...el.querySelectorAll('.tile')],nomes=nos.map(n=>n.title);
      maximo=Math.max(maximo,nos.length);if(new Set(nomes).size!==nomes.length)dobrados++;
      const caixa=el.getBoundingClientRect();
      const visiveis=nos.filter(n=>{const r=n.getBoundingClientRect();return r.bottom>caixa.top&&r.top<caixa.bottom;});
      if(!visiveis.length)return {erro:'tela vazia em '+el.scrollTop};
      for(const n of visiveis)if(!set.has(n.title)){set.add(n.title);vistos.push(n.title);}
      const antes=el.scrollTop;el.scrollTop+=(para==='baixo'?1:-1)*el.clientHeight*.8;
      if(el.scrollTop===antes)break;
    }
    return {vistos,maximo,dobrados,faixa:document.querySelector('.range').textContent};
  },para);
  const ordem=(await http('GET','/api/library')).body.entries.filter(e=>e.project==='grande'&&e.format==='bbmodel').map(e=>e.path);
  assert.equal(ordem.length,total);assert.equal(await page.locator('[data-do=thumbs]').isVisible(),false);
  const inicio=await varrer();
  assert.equal(inicio.erro,undefined);assert.deepEqual(inicio.vistos,ordem);assert.equal(inicio.dobrados,0);
  assert.equal(inicio.faixa,'Fim da lista · 1.250 arquivos');assert.ok(inicio.maximo<=90,'itens na página: '+inicio.maximo);
  const volta=await varrer('cima');
  assert.deepEqual([...volta.vistos].sort(),[...ordem].sort());assert.match(volta.faixa,/^1–\d+ de 1\.250$/);
  // Mais idas e voltas não fazem a memória crescer.
  const antes=await memoria();for(let i=0;i<3;i++){await varrer();await varrer('cima');}
  await page.waitForTimeout(1500);const depois=await memoria();
  t.diagnostic('Memória '+JSON.stringify({antes,depois,maximo:inicio.maximo}));
  assert.ok(depois.mb-antes.mb<25,'memória subiu '+(depois.mb-antes.mb).toFixed(1)+' MB');assert.ok(depois.nos<antes.nos*1.5+500,'nós '+antes.nos+' → '+depois.nos);
  // Miniaturas aparecem perto da tela, num contexto só. O outro é a prévia do inspetor.
  await page.waitForFunction(()=>document.querySelectorAll('.tile .thumb img').length>10);
  assert.ok(depois.gl<=2,'contextos '+depois.gl);
  // Abrir uma peça do meio e voltar.
  const rolagem=()=>page.evaluate(()=>document.querySelector('.files').scrollTop);
  await page.evaluate(()=>{document.querySelector('.files').scrollTop=9000;});await page.waitForTimeout(200);
  const meio=await page.evaluate(()=>{const el=document.querySelector('.files'),c=el.getBoundingClientRect();return [...el.querySelectorAll('.tile')].find(n=>n.getBoundingClientRect().top>c.top+20).title;});
  const peca=page.locator('.tile[title="'+meio+'"]');await peca.click();
  const lugar=await rolagem();assert.ok(Math.abs(lugar-9000)<200);
  assert.equal(await page.evaluate(()=>document.activeElement.title),meio);
  await page.locator('[data-do=open]').click();await page.waitForSelector('.stage');
  assert.equal(await page.locator('.rows .tile[aria-pressed=true]').getAttribute('title'),meio);
  await page.goBack();await page.waitForSelector('.tiles .tile');
  assert.equal(await rolagem(),lugar);assert.equal(await peca.getAttribute('aria-pressed'),'true');
  await page.reload();await peca.waitFor();
  // Trocar de peças não acumula contextos.
  for(let i=0;i<6;i++){await page.locator('.tile').nth(i+8).click();await page.waitForSelector('#model canvas');}
  assert.ok((await memoria()).gl<=2);
  // Filtro, busca e ordem voltam ao topo.
  for(const mudar of [()=>page.fill('#search','peca_'),async()=>{await page.locator('[data-do=filters]').click();await page.selectOption('#sort','name');}]){
    await page.evaluate(()=>{document.querySelector('.files').scrollTop=5000;});await page.waitForTimeout(100);await mudar();assert.equal(await rolagem(),0);
  }
  // Teclado passa do trecho carregado, vai ao fim e volta, sempre com foco na peça.
  await page.locator('.tile').first().click();
  for(let i=0;i<14;i++)await page.keyboard.press('ArrowDown');
  const colunas=await page.evaluate(()=>getComputedStyle(document.querySelector('.files')).gridTemplateColumns.split(' ').length),foco=()=>page.evaluate(()=>document.activeElement.title.match(/peca_(\d+)/)?.[1]);
  assert.equal(Number(await foco()),14*colunas);
  await page.keyboard.press('End');assert.equal(await foco(),'1249');await page.keyboard.press('ArrowLeft');assert.equal(await foco(),'1248');
  // Rolar para longe não perde o foco: a seta continua de onde estava.
  await page.evaluate(()=>{document.querySelector('.files').scrollTop=0;});await page.waitForTimeout(100);await page.keyboard.press('ArrowLeft');assert.equal(await foco(),'1247');
  // Mudar a largura mantém a peça do alto à vista.
  await page.evaluate(()=>{document.querySelector('.files').scrollTop=6000;});await page.waitForTimeout(100);
  const alto=()=>page.evaluate(()=>{const el=document.querySelector('.files'),c=el.getBoundingClientRect();return [...el.querySelectorAll('.tile')].filter(n=>n.getBoundingClientRect().bottom>c.top+15).map(n=>n.title);});
  const primeiro=(await alto())[0];await page.setViewportSize({width:1100,height:700});await page.waitForTimeout(300);
  assert.ok((await alto()).slice(0,16).includes(primeiro));
  // Miniatura que falha avisa e pode ser tentada de novo.
  await page.setViewportSize({width:1366,height:768});await page.route('**/peca_06*/model.bbmodel*',r=>r.abort());
  await page.fill('#search','peca_06');await page.locator('[data-do=thumbs]').waitFor();
  await page.unroute('**/peca_06*/model.bbmodel*');await page.locator('[data-do=thumbs]').click();
  await page.waitForFunction(()=>document.querySelectorAll('.tile .thumb img').length>10&&!document.querySelector('.tile[data-failed]')&&document.querySelector('[data-do=thumbs]').hidden);
  // Lista e colunas laterais das bancadas, também no celular.
  await page.fill('#search','');await page.locator('[data-do=list]').click();
  const linhas=await varrer();assert.equal(linhas.vistos.length,total);assert.ok(linhas.maximo<=60);
  for(const [area,n] of [['3d',total],['2d',300],['music',300],['imagens',300]]){
    await page.evaluate(h=>{location.hash=h;},'#/p/grande/'+area);await page.waitForFunction(n=>document.querySelector('.range')?.textContent.endsWith('de '+n.toLocaleString('pt-BR')),n);
    const r=await varrer();assert.equal(r.erro,undefined,area);assert.equal(r.vistos.length,n,area);assert.ok(r.maximo<=60,area+' '+r.maximo);assert.equal(r.dobrados,0,area);
  }
  await page.setViewportSize({width:390,height:800});await page.evaluate(()=>{location.hash='#/p/grande/biblioteca?tipo=3d&q=peca';});await page.waitForFunction(()=>document.querySelector('h1').textContent==='Biblioteca'&&document.querySelector('.tile'));
  const celular=await varrer();assert.equal(celular.vistos?.length,total,JSON.stringify(celular).slice(0,200));assert.ok(celular.maximo<=60);
  assert.deepEqual(erros,[]);
});
