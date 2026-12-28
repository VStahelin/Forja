// INT-01 a INT-03: painel, terminal, MCP e navegador juntos sobre a mesma biblioteca sintética.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {existsSync} from 'node:fs';
import {readFile,readdir} from 'node:fs/promises';
import {dirname,join,resolve} from 'node:path';
import {painel,sessao,terminal} from './apoio.mjs';
import {fixtures,repo} from './session.mjs';
import {connect,file} from '../catalogo/apoio.mjs';

const {chromium}=createRequire(join(repo,'forja-2d/package.json'))('playwright');
const png=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=','base64');
const partitura='from musica import Musica\nm = Musica("Tema", bpm=120, compassos=2, tom="d dorico", tags="teste")\nm.trilha("harpa", "harpa", camada="base").toca(1, "d4:1 a4 f4 a4 | d4 a4 f4 a4 |")\n';
async function cenario(t){
  const run=await sessao(t,'INT');await fixtures(run);
  await file(run.library,'generated/projects/jogo/2d/source/icones/chave.ts','ts');
  await file(run.library,'generated/projects/jogo/2d/assets/icones/chave.png',png);
  await file(run.library,'generated/projects/jogo/audio/source/tema.py',partitura);
  return run;
}
async function foto(dir){
  const r={};
  for(const f of await readdir(dir,{recursive:true,withFileTypes:true}))if(f.isFile()){const p=join(f.parentPath??f.path,f.name);r[p.slice(dir.length)]=createHash('sha256').update(await readFile(p)).digest('hex');}
  return r;
}

test('INT-01 abrir, listar projetos e consultar sem ligar motor',{timeout:60000},async t=>{
  const run=await cenario(t),antes=await foto(run.library),http=await painel(run),{data}=await connect(t,run);
  assert.equal((await terminal(run.env,'hub/catalogo/cli.mjs','sincronizar')).code,0);
  const web=(await http('GET','/api/v1/projects')).body.items.map(p=>p.projectId),mcp=(await data('projeto_listar',{})).items.map(p=>p.projectId);
  const cli=JSON.parse((await terminal(run.env,'hub/projetos/cli.mjs','listar')).out);
  assert.deepEqual([web,mcp,(cli.items??cli).map(p=>p.projectId)],[['jogo'],['jogo'],['jogo']]);
  const a=(await http('GET','/api/v1/assets?projectId=jogo&limit=30')).body.items,b=(await data('asset_listar',{projectId:'jogo',limit:30})).items;
  assert.ok(a.length>0);assert.deepEqual(a.map(x=>x.id),b.map(x=>x.id));
  for(const p of ['/api/library','/api/v1/shell','/api/images?project=jogo'])assert.equal((await http('GET',p)).status,200,p);
  const motores=(await http('GET','/api/v1/engines')).body;
  assert.deepEqual(Object.values(motores.items??motores).map(m=>m.state),['parado','parado'],JSON.stringify(motores));
  assert.deepEqual(await foto(run.library),antes,'consultar não escreve na biblioteca');
});

test('INT-02 produzir por três entradas e recusar destino de fora',{timeout:120000},async t=>{
  const run=await cenario(t),original=join(run.dir,'tmp/original');
  await file(original,'Assets Libary/nota.txt','original');
  run.env.FORJA_PROTEGIDAS=JSON.stringify([original]);
  const fora=await foto(original),http=await painel(run),{call,data}=await connect(t,run);
  // Nasce no MCP, é ativado no terminal, produz no painel e aparece no MCP.
  assert.ok(!(await call('projeto_criar',{projeto:'novo',nome:'Jogo Novo'})).isError);
  const ativar=await terminal(run.env,'hub/projetos/cli.mjs','ativar','novo','3d','--peca','caixa');
  assert.equal(ativar.code,0,ativar.out+ativar.err);
  for(const action of ['model','uv','texture']){const r=await http('POST','/api/job',{engine:'3d',project:'novo',asset:'caixa',action});assert.ok(r.body.ok,action+JSON.stringify(r.body));}
  assert.equal((await terminal(run.env,'hub/catalogo/cli.mjs','sincronizar')).code,0);
  assert.ok((await data('asset_listar',{projectId:'novo',limit:30})).items.some(i=>i.engine==='3d'));
  const quadro=await http('POST','/api/kanban',{action:'create',project:'novo',revision:0,card:{title:'Caixa'}});
  assert.equal(quadro.status,200,JSON.stringify(quadro));
  assert.equal((await data('kanban_read',{project:'novo'})).board.cards[0].title,'Caixa');
  // Saída fora da biblioteca, na original ou com ID que escapa.
  const antes=await foto(run.library);
  for(const saida of [join(original,'x.glb'),'../../../../../x.glb'])
    assert.notEqual((await terminal(run.env,'hub/cli.mjs','3d','export','novo','--asset','caixa','--format','glb','--output',saida)).code,0,saida);
  assert.notEqual((await terminal({...run.env,ASSET_LIBRARY_ROOT:join(original,'Assets Libary')},'hub/projetos/cli.mjs','criar','invasor')).code,0);
  assert.equal((await http('POST','/api/job',{engine:'2d',project:'../novo',action:'init'})).body.ok??false,false);
  assert.ok((await call('projeto_criar',{projeto:'../x',nome:'x'})).isError);
  assert.deepEqual(await foto(run.library),antes);assert.deepEqual(await foto(original),fora);
});

test('INT-03 percurso no navegador e links da documentação',{timeout:120000},async t=>{
  const run=await cenario(t),http=await painel(run);
  assert.equal((await terminal(run.env,'hub/cli.mjs','audio','tocar','jogo','tema')).code,0);
  const browser=await chromium.launch(run.env.FORGE_BROWSER?{executablePath:run.env.FORGE_BROWSER}:{});run.aoSair.unshift(()=>browser.close());
  const page=await browser.newPage({viewport:{width:1440,height:900}}),erros=[];page.setDefaultTimeout(15000);
  page.on('pageerror',e=>erros.push(e.message));
  page.on('response',r=>{if(r.status()>=500)erros.push(r.status()+' '+r.url());});
  // Endereço curto e links antigos, no front novo.
  await page.goto(http.origin);await page.locator('.registry',{hasText:'jogo'}).waitFor();
  await page.locator('[data-do="project:jogo"]').click();await page.getByText('chave',{exact:false}).first().waitFor();
  for(const [antigo,novo] of [['audio','music'],['imagens','imagens'],['projetos','kanban'],['2d','2d'],['3d','3d']]){
    await page.goto(http.origin+'/#'+antigo);await page.reload();
    await page.waitForURL(u=>u.hash.startsWith('#/p/jogo/'+novo));await page.locator('#main .toolbar').first().waitFor();
  }
  // O painel anterior segue à mão.
  await page.goto(http.origin+'/antigo/');await page.getByText('chave',{exact:false}).first().waitFor();
  for(const tela of ['music','imagens','kanban','2d','3d']){
    await page.goto(http.origin+'/antigo/#'+tela);await page.reload();
    await page.locator('#main h1, #main iframe').first().waitFor();
  }
  assert.deepEqual(erros,[]);
  // Todo link relativo dos guias da entrega aponta para algo que existe.
  const docs=['README.md','AGENTS.md',...(await readdir(join(repo,'docs/a-forja'),{recursive:true})).filter(n=>n.endsWith('.md')).map(n=>'docs/a-forja/'+n.replaceAll('\\','/'))],quebrados=[];
  for(const doc of docs)for(const [,a,b] of (await readFile(join(repo,doc),'utf8')).matchAll(/\]\((?:<([^>]+)>|([^)\s]+))\)/g)){
    const alvo=decodeURIComponent((a??b).split('#')[0]);
    // O acervo fica fora desta pasta até a migração.
    if(!alvo||/^[a-z]+:/i.test(alvo)||alvo.includes('Assets Libary'))continue;
    if(!existsSync(resolve(repo,dirname(doc),alvo)))quebrados.push(doc+' → '+alvo);
  }
  assert.deepEqual(quebrados,[]);
});
