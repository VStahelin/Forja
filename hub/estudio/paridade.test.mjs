// UI-10: todas as áreas e painéis em três larguras e com zoom de 200%, com falhas de leitura.
import test from 'node:test';
import assert from 'node:assert/strict';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {file} from '../catalogo/apoio.mjs';
import {glb,registro3d,xadrez} from './acervo.mjs';
import {cenario} from './cenario.mjs';

const P='generated/projects/medieval-runner/';
const partitura='from musica import Musica\nm = Musica("Marcha", bpm=120, compassos=2, tom="d dorico", tags="teste")\nm.trilha("harpa", "harpa", camada="base").toca(1, "d4:1 a4 f4 a4")\n';
const telas=[['projetos','#/projetos'],...['biblioteca','2d','3d','music','imagens','kanban','biblioteca?tipo=fx','biblioteca?tipo=rigs','imagens?aba=receita','imagens?aba=gerar'].map(a=>[a.replace(/\?\w+=/,'-'),'#/p/medieval-runner/'+a])];
const formatos=[['1280',{viewport:{width:1280,height:800}}],['768',{viewport:{width:768,height:1024},hasTouch:true}],['360',{viewport:{width:360,height:740},hasTouch:true,isMobile:true}],['zoom200',{viewport:{width:640,height:400}}]];

// Roda na página: sobra lateral, contraste e alvo de toque, inclusive dentro dos painéis.
function auditar({toque}){
  const falhas=[],vistos=new Set(),nota=t=>{if(!vistos.has(t)){vistos.add(t);falhas.push(t);}};
  if(document.documentElement.scrollWidth>innerWidth+1)nota('sobra lateral: '+document.documentElement.scrollWidth);
  const cor=s=>{const m=s.match(/[\d.]+/g)?.map(Number)||[0,0,0,0];return [m[0],m[1],m[2],m[3]??1];};
  const lum=c=>{const [r,g,b]=c.map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4;});return .2126*r+.7152*g+.0722*b;};
  const pai=e=>e.parentElement||e.getRootNode().host;
  const fundo=e=>{const pilha=[];for(let n=e;n;n=pai(n)){const s=getComputedStyle(n);if(s.backgroundImage!=='none')return null;const c=cor(s.backgroundColor);if(c[3]){pilha.push(c);if(c[3]===1)break;}}
    let b=[16,17,21];for(const c of pilha.reverse())b=b.map((v,i)=>v*(1-c[3])+c[i]*c[3]);return b;};
  const todos=raiz=>[...raiz.querySelectorAll('*')].flatMap(e=>[e,...(e.shadowRoot?todos(e.shadowRoot):[])]);
  for(const e of todos(document)){
    if(!e.checkVisibility?.({checkOpacity:true,checkVisibilityCSS:true})||e.closest('svg')||e.closest('.skip'))continue;
    const r=e.getBoundingClientRect(),s=getComputedStyle(e);if(!r.width||!r.height)continue;
    const texto=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.data.trim()).join('');
    if(texto&&!e.matches(':disabled,:disabled *,option,script,style')){
      const b=fundo(e);
      if(b){const f=cor(s.color),c=[0,1,2].map(i=>b[i]*(1-f[3])+f[i]*f[3]),[x,y]=[lum(c),lum(b)].sort((p,q)=>q-p),razao=(x+.05)/(y+.05),grande=parseFloat(s.fontSize)>=24||parseFloat(s.fontSize)>=18.6&&+s.fontWeight>=700;
        if(razao<(grande?3:4.5))nota(`contraste ${razao.toFixed(2)}: ${e.localName}.${e.className} "${texto.slice(0,30)}"`);}
    }
    if(e.matches('button,select,input:not([type=range],[type=checkbox],[type=file]),summary,a[href]')&&!e.closest('p,.kb-md')){
      if(!(e.getAttribute('aria-label')||e.title||e.textContent.trim()||e.labels?.length||e.placeholder))nota('sem nome: '+e.outerHTML.slice(0,90));
      const a=(e.localName==='input'&&e.closest('label')||e).getBoundingClientRect(); // o rótulo em volta também recebe o toque
      if(toque&&(a.height<43.5||a.width<43.5))nota(`alvo ${Math.round(a.width)}x${Math.round(a.height)}: ${e.localName}.${e.className} "${(e.getAttribute('aria-label')||e.textContent.trim()).slice(0,26)}"`);
    }
  }
  return falhas;
}

test('UI-10 áreas e painéis em três larguras e zoom de 200%',{timeout:420000},async t=>{
  const {http,contexto,problemas}=await cenario(t,async run=>{
    await file(run.library,P+'3d/project.json',registro3d('medieval-runner',['char_inimigo_breu_01']));
    await file(run.library,P+'2d/source/_theme.ts','export {}');
    await file(run.library,P+'2d/assets/fx/fogo.png',xadrez(16,[255,0,0],[0,0,255]));
    await file(run.library,P+'2d/assets/fx/fogo.json',JSON.stringify({meta:{fps:8},frames:Object.fromEntries([0,1,2,3].map(i=>['frame_'+i,{x:i%2*8,y:i>1?8:0,width:8,height:8}]))}));
    await file(run.library,P+'audio/source/marcha.py',partitura);
    await file(run.library,'Animations/Pacote/Godot/base.glb',glb(xadrez(8,[200,150,90],[90,60,40]),['Walk','Idle']));await file(run.library,'Animations/Pacote/Unity/base.fbx',Buffer.from('fbx'));
    await file(run.library,'FX/Pacote/Raios/effects/raio.tscn','[gd_scene format=3]\n[sub_resource type="SphereMesh" id="s"]\nradius = 0.4\n[node name="Nucleo" type="MeshInstance3D"]\nmesh = SubResource("s")\n');
    await writeFile(run.env.FORJA_GOOGLE_ENV,'GEMINI_API_KEY=chave-falsa\n');
  });
  let revision=(await http('POST','/api/kanban',{action:'read',project:'medieval-runner'})).body.board.revision;
  for(const card of [{title:'Vila',type:'epic'},{title:'Taverna',parent:1,status:'doing',priority:'high',assignee:'Lia'},{title:'Telhado',type:'subtask',parent:2,status:'done'}])
    revision=(await http('POST','/api/kanban',{action:'create',project:'medieval-runner',revision,card})).body.board.revision;
  const falhas=[];
  for(const [nome,opcoes] of formatos){
    const c=await contexto.browser().newContext(opcoes),page=await c.newPage();page.on('pageerror',e=>problemas.push(nome+': '+e.message));
    for(const [tela,hash] of telas){
      await page.goto(http.origin+'/estudio/'+hash);await page.reload();
      if(/kanban/.test(hash))await page.locator('.kb-card').first().waitFor({timeout:20000});
      else await page.locator('#main .toolbar').first().waitFor();
      if(/aba=/.test(hash)){if(!await page.locator('.abas').isVisible())await page.locator('[data-do=inspect]').first().click();await page.locator(/gerar/.test(hash)?'.pedidoImagem':'.pedidoTexto').waitFor();}
      await page.waitForTimeout(400);
      if(process.env.UI_CAPTURAS)await page.screenshot({path:join(process.env.UI_CAPTURAS,nome+'-'+tela+'.png')});
      for(const f of await page.evaluate(auditar,{toque:!!opcoes.hasTouch}))falhas.push(`${nome} ${tela}: ${f}`);
    }
    // Card aberto e card novo, com os formulários à vista.
    await page.goto(http.origin+'/estudio/#/p/medieval-runner/kanban');await page.locator('.kb-card .kb-open').first().click();await page.locator('.kb-blank').click();await page.locator('[data-draft=comment]').click();await page.locator('[data-draft=child]').click();
    if(process.env.UI_CAPTURAS)await page.screenshot({path:join(process.env.UI_CAPTURAS,nome+'-card.png')});
    for(const f of await page.evaluate(auditar,{toque:!!opcoes.hasTouch}))falhas.push(`${nome} card: ${f}`);
    await page.locator('.kb-top [data-close]').click();await page.locator('.kb-tools [data-new]').click();
    for(const f of await page.evaluate(auditar,{toque:!!opcoes.hasTouch}))falhas.push(`${nome} card novo: ${f}`);
    // As oito abas do 3D, com o inspetor aberto.
    await page.goto(http.origin+'/estudio/#/p/medieval-runner/3d?arquivo='+encodeURIComponent(P+'3d/assets/char_inimigo_breu_01/model.bbmodel'));await page.reload();
    await page.locator('.tempo').waitFor({state:'attached',timeout:40000});
    if(!await page.locator('.abas').isVisible())await page.locator('[data-do=inspect]').first().click();
    // A cena é recolocada logo depois de abrir o inspetor.
    await page.locator('.cena').waitFor({state:'visible',timeout:5000}).catch(()=>assert.fail(nome+': o palco some com o inspetor aberto'));
    for(const aba of await page.locator('.abas button').evaluateAll(b=>b.map(x=>x.dataset.aba))){
      await page.locator('[data-aba='+aba+']').click();await page.waitForTimeout(150);
      if(process.env.UI_CAPTURAS)await page.screenshot({path:join(process.env.UI_CAPTURAS,nome+'-3d-'+aba+'.png')});
      for(const f of await page.evaluate(auditar,{toque:!!opcoes.hasTouch}))falhas.push(`${nome} 3d ${aba}: ${f}`);
    }
    // As abas da Music, com o tocador aberto.
    await page.goto(http.origin+'/estudio/#/p/medieval-runner/music?musica=marcha');await page.reload();
    await page.locator('.faixaTopo').waitFor({state:'attached'});
    await page.locator('.par .tocar').first().click();await page.locator('#tocador').waitFor();
    if(!await page.locator('.abas').isVisible())await page.locator('[data-do=inspect]').first().click();
    await page.locator('.palcoMusica .faixaTopo').waitFor({state:'visible',timeout:5000}).catch(()=>assert.fail(nome+': o palco da Music some com o inspetor aberto'));
    for(const aba of await page.locator('.abas button').evaluateAll(b=>b.map(x=>x.dataset.aba))){
      await page.locator('[data-aba='+aba+']').click();await page.waitForTimeout(150);
      if(process.env.UI_CAPTURAS)await page.screenshot({path:join(process.env.UI_CAPTURAS,nome+'-music-'+aba+'.png')});
      for(const f of await page.evaluate(auditar,{toque:!!opcoes.hasTouch}))falhas.push(`${nome} music ${aba}: ${f}`);
    }
    // As abas do 2D, com quadros e pastas à vista.
    await page.goto(http.origin+'/estudio/#/p/medieval-runner/2d?arquivo='+encodeURIComponent(P+'2d/assets/fx/fogo.png'));await page.reload();
    await page.locator('.prancha canvas').waitFor({state:'attached'});
    if(await page.locator('[data-do=folders]').first().isVisible())await page.locator('[data-do=folders]').first().click();
    for(const f of await page.evaluate(auditar,{toque:!!opcoes.hasTouch}))falhas.push(`${nome} 2d pastas: ${f}`);
    if(!await page.locator('.abas').isVisible())await page.locator('[data-do=inspect]').first().click();
    await page.locator('.prancha canvas').waitFor({state:'attached'});assert.ok(await page.locator('.palco2d').isVisible(),nome+': o palco 2D some com o inspetor aberto');
    for(const aba of await page.locator('.abas button').evaluateAll(b=>b.map(x=>x.dataset.aba))){
      await page.locator('[data-aba='+aba+']').click();await page.waitForTimeout(150);
      if(process.env.UI_CAPTURAS)await page.screenshot({path:join(process.env.UI_CAPTURAS,nome+'-2d-'+aba+'.png')});
      for(const f of await page.evaluate(auditar,{toque:!!opcoes.hasTouch}))falhas.push(`${nome} 2d ${aba}: ${f}`);
    }
    await c.close();
  }
  assert.deepEqual(problemas,[]);
  assert.deepEqual(falhas,[]);
});

test('UI-10 foco volta ao fechar e falhas têm saída',{timeout:120000},async t=>{
  const {http,contexto,problemas}=await cenario(t),page=await contexto.newPage();page.on('pageerror',e=>problemas.push(e.message));
  // Catálogo fora do ar: aviso e nova tentativa.
  await page.route('**/api/library*',r=>r.fulfill({status:503,body:'{}'}));
  await page.goto(http.origin+'/#/p/medieval-runner/biblioteca');
  await page.getByText('Catálogo indisponível').waitFor();await page.unroute('**/api/library*');
  await page.locator('#main [data-do=refresh]').click();await page.locator('#main .tiles').waitFor();
  // Quadro fora do ar: a mensagem aparece no lugar do painel, e o resto da Forja continua.
  await page.route('**/api/kanban',r=>r.fulfill({status:500,contentType:'application/json',body:'{"error":"Quadro indisponível no teste"}'}));
  await page.goto(http.origin+'/#/p/medieval-runner/kanban');await page.reload();
  await page.getByText('Quadro indisponível no teste').waitFor();await page.unroute('**/api/kanban');
  // Diálogo: foco entra, Escape fecha e devolve ao botão. O foco aparece no teclado.
  await page.goto(http.origin+'/#/projetos');await page.reload();
  const novo=page.locator('[data-do="lab:project"]');await novo.focus();await page.keyboard.press('Enter');
  await page.locator('#modal[open]').waitFor();
  assert.ok(await page.evaluate(()=>document.querySelector('#modal').contains(document.activeElement)));
  await page.keyboard.press('Escape');await page.locator('#modal[open]').waitFor({state:'detached'});
  assert.equal(await page.evaluate(()=>document.activeElement.dataset.do),'lab:project');
  await page.keyboard.press('Tab');await page.keyboard.press('Shift+Tab');
  assert.notEqual(await novo.evaluate(e=>getComputedStyle(e).outlineStyle),'none');
  // Movimento reduzido: nada anima.
  await page.emulateMedia({reducedMotion:'reduce'});
  assert.equal(await page.evaluate(()=>document.getAnimations().filter(a=>a.playState==='running').length),0);
  assert.deepEqual(problemas,[]);
});
