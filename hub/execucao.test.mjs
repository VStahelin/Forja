// EXE-01 a EXE-04: geradores pelo painel e pelo terminal com as mesmas regras (tarefa 4.2).
import test from 'node:test';
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {existsSync} from 'node:fs';
import {readFile,readdir,stat,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';
import {painel,sessao,terminal} from './runtime/apoio.mjs';
import {fixtures,repo} from './runtime/session.mjs';
import {connect,file} from './catalogo/apoio.mjs';
import {createCatalog} from './catalogo/store.mjs';

const partitura=(camadas=2)=>`from musica import Musica
m = Musica("Tema", bpm=120, compassos=2, tom="d dorico", tags="teste")
m.trilha("harpa", "harpa", camada="base").toca(1, "d4:1 a4 f4 a4 | d4 a4 f4 a4 |")
`+(camadas>1?'m.trilha("flauta", "flauta_doce_tenor", camada="melodia").toca(1, "a4:2 g4 | f4 d4 |")\n':'');
const forge=(run,...a)=>terminal(run.env,'hub/cli.mjs',...a);
const certo=r=>assert.equal(r.code,0,r.out+r.err);
const lixo=async dir=>(await readdir(dir,{recursive:true})).filter(n=>/\.tmp$|\.export-|\.tocar-/.test(n));

test('EXE-01 formatos e lugares iguais pelo painel e pelo terminal',{timeout:150000},async t=>{
  const run=await sessao(t,'EXE');await fixtures(run);
  const http=await painel(run),jogo=join(run.library,'generated/projects/jogo');
  const job=async(engine,action,extra)=>{const r=await http('POST','/api/job',{engine,action,project:'jogo',...extra});assert.ok(r.body.ok,action+JSON.stringify(r.body));};
  await job('2d','init');await job('2d','create',{asset:'icones/chave',mode:'pixel',size:'16x16'});
  const receita=join(jogo,'2d/source/icones/chave.ts'),texto=await readFile(receita,'utf8');
  await writeFile(receita,texto.replace('pc.render(ctx);','pc.render(ctx);\n    ctx.fillStyle = "#9fd18b";\n    ctx.fillRect(4, 4, 8, 8);'));
  await job('3d','init',{asset:'caixa',mode:'box'});
  for(const etapa of ['model','uv','texture','animation'])await job('3d',etapa,{asset:'caixa'});
  await file(run.library,'generated/projects/jogo/audio/source/tema.py',partitura());
  const saidas={'2d/assets/icones/chave.png':[137,80,78,71],'2d/assets/icones/chave.jpg':[255,216,255],'3d/assets/caixa/exports/caixa.glb':[103,108,84,70],'3d/assets/caixa/exports/caixa.bbmodel':[123],
    '3d/assets/caixa/exports/caixa.png':[137,80,78,71],'audio/assets/tema/tema.ogg':[79,103,103,83],'audio/assets/tema/tema__base.ogg':[79,103,103,83],'audio/assets/tema/tema.mid':[77,84,104,100],'audio/assets/tema/tema.json':[123]};
  await job('2d','export',{asset:'icones/chave'});await job('2d','export',{asset:'icones/chave',format:'jpeg'});
  for(const format of ['glb','bbmodel','png'])await job('3d','export',{asset:'caixa',format});
  await job('audio','tocar',{asset:'tema'});
  const ler=async()=>{const o={};for(const [p,magia] of Object.entries(saidas)){const b=await readFile(join(jogo,p));assert.deepEqual([...b.subarray(0,magia.length)],magia,p);o[p]=b;}return o;};
  const doPainel=await ler();
  // O terminal grava nos mesmos lugares. Imagem e modelo saem idênticos.
  certo(await forge(run,'2d','export','jogo','icones/chave'));
  const exportar=(format,...mais)=>forge(run,'3d','export','jogo','--asset','caixa','--format',format,'--output','caixa/exports/caixa.'+format,...mais);
  // O 3D só troca um arquivo pronto com pedido explícito.
  assert.match((await exportar('glb')).out,/--overwrite/);
  for(const format of ['glb','bbmodel','png'])certo(await exportar(format,'--overwrite'));
  certo(await forge(run,'audio','tocar','jogo','tema'));
  const doTerminal=await ler();
  for(const p of ['2d/assets/icones/chave.png','3d/assets/caixa/exports/caixa.glb','3d/assets/caixa/exports/caixa.png'])assert.ok(doPainel[p].equals(doTerminal[p]),p);
  // Camada retirada da partitura sai do disco.
  await writeFile(join(jogo,'audio/source/tema.py'),partitura(1));
  await job('audio','tocar',{asset:'tema'});
  assert.ok(!existsSync(join(jogo,'audio/assets/tema/tema__melodia.ogg')));
  assert.deepEqual(await lixo(jogo),[]);
  // O índice recebe o que foi feito nas duas entradas, com a peça completa.
  const catalogo=createCatalog({library:run.library,home:run.env.FORJA_CATALOG_HOME});
  await catalogo.sync();
  const {items}=(await http('GET','/api/v1/assets?projectId=jogo&limit=30')).body;
  assert.deepEqual([...new Set(items.map(i=>i.engine))].sort(),['2d','3d','audio']);
});

test('EXE-02 painel, terminal e MCP ao mesmo tempo',{timeout:120000},async t=>{
  const run=await sessao(t,'EXE');await fixtures(run);
  const http=await painel(run),{call}=await connect(t,run);
  for(const id of ['jogo','outro']){
    certo(await forge(run,'3d','init',id,'--asset','caixa','--mode','box'));
    await file(run.library,'generated/projects/'+id+'/audio/source/tema.py',partitura());
  }
  // Mesmo motor e projeto: um passa e os outros são recusados sem escrever.
  const model=()=>http('POST','/api/job',{engine:'3d',project:'jogo',action:'model',asset:'caixa'});
  const mesmos=await Promise.all([model(),model(),forge(run,'3d','model','jogo','--asset','caixa'),forge(run,'3d','model','jogo','--asset','caixa')]);
  const ok=mesmos.filter(r=>r.body?r.body.ok:r.code===0),nao=mesmos.filter(r=>!ok.includes(r));
  assert.ok(ok.length>=1&&nao.length>=1,JSON.stringify(mesmos));
  for(const r of nao)assert.match(r.body?.error??r.err,/Já existe uma operação/);
  // Projetos e motores diferentes não esperam um pelo outro.
  const livres=await Promise.all([forge(run,'3d','model','outro','--asset','caixa'),forge(run,'audio','tocar','jogo','tema'),http('POST','/api/job',{engine:'3d',project:'jogo',action:'model',asset:'caixa'})]);
  certo(livres[0]);certo(livres[1]);assert.ok(livres[2].body.ok);
  // Criar a mesma receita nos dois lados nunca apaga a primeira.
  assert.ok(!(await call('projeto_ativar',{projeto:'outro',revision:0,motor:'2d'})).isError);
  const criar=()=>http('POST','/api/job',{engine:'2d',project:'outro',action:'create',asset:'x',mode:'pixel'});
  assert.ok((await criar()).body.ok);
  const receita=join(run.library,'generated/projects/outro/2d/source/x.ts');
  await writeFile(receita,'// meu trabalho\n'+await readFile(receita,'utf8'));
  assert.equal((await criar()).body.ok,false);
  assert.notEqual((await forge(run,'2d','new-asset','outro','x')).code,0);
  assert.match(await readFile(receita,'utf8'),/^\/\/ meu trabalho/);
});

test('EXE-03 queda no meio preserva a versão anterior e a trava vence sozinha',{timeout:120000},async t=>{
  const run=await sessao(t,'EXE');await fixtures(run);
  await file(run.library,'generated/projects/jogo/audio/source/tema.py',partitura());
  certo(await forge(run,'audio','tocar','jogo','tema'));
  const pasta=join(run.library,'generated/projects/jogo/audio/assets/tema'),nomes=(await readdir(pasta)).sort();
  const antes=await Promise.all(nomes.map(n=>readFile(join(pasta,n))));
  const child=spawn(process.execPath,['hub/cli.mjs','audio','tocar','jogo','tema'],{cwd:repo,env:run.env,windowsHide:true,stdio:'ignore'}),fim=once(child,'exit');
  for(let i=0;i<400&&!(await readdir(pasta)).some(n=>n.startsWith('.tocar-'));i++)await delay(25);
  assert.ok((await readdir(pasta)).some(n=>n.startsWith('.tocar-')),'pegou no meio');
  child.kill('SIGKILL');await fim;
  assert.match((await forge(run,'audio','tocar','jogo','tema')).err,/Já existe uma operação/);
  for(const [i,n] of nomes.entries())assert.ok((await readFile(join(pasta,n))).length>0&&(antes[i].length>0),n);
  let r;for(let i=0;i<30&&(r=await forge(run,'audio','tocar','jogo','tema')).code!==0;i++)await delay(1000);
  certo(r);
  assert.ok((await stat(join(pasta,'tema.ogg'))).size>1000);
});

test('EXE-04 partitura quebrada não mexe na música pronta',{timeout:60000},async t=>{
  const run=await sessao(t,'EXE');await fixtures(run);
  await file(run.library,'generated/projects/jogo/audio/source/tema.py',partitura());
  certo(await forge(run,'audio','tocar','jogo','tema'));
  const pasta=join(run.library,'generated/projects/jogo/audio/assets/tema'),ler=async()=>Promise.all((await readdir(pasta)).sort().map(async n=>[n,(await readFile(join(pasta,n))).toString('base64')]));
  const antes=await ler();
  await file(run.library,'generated/projects/jogo/audio/source/tema.py',partitura().replace('harpa", "harpa','harpa", "nao_existe'));
  assert.notEqual((await forge(run,'audio','tocar','jogo','tema')).code,0);
  assert.deepEqual(await ler(),antes);
});
