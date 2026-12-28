// O mesmo projeto visto e alterado pelo painel, pelo terminal e pelo MCP, com os geradores reais e dados sintéticos.
import test from 'node:test';
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {existsSync} from 'node:fs';
import {mkdir,readFile,readdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {connect} from '../catalogo/apoio.mjs';
import {repo,session} from '../runtime/session.mjs';
import {escolherRaiz} from '../workspace.mjs';
import {inventory} from './inventario.mjs';

async function terminal(env,script,...args){
  const child=spawn(process.execPath,[script,...args],{cwd:repo,env,windowsHide:true,stdio:['ignore','pipe','pipe']});
  let out='',err='';child.stdout.on('data',c=>out+=c);child.stderr.on('data',c=>err+=c);
  const [code]=await once(child,'close');
  return {code,out,err,json:()=>JSON.parse(out)};
}
// Encerra os processos antes de recolher a pasta: no Windows, um processo vivo impede a remoção.
async function sessao(t){
  const run=await session('PRO');run.aoSair=[];
  t.after(async()=>{for(const fim of run.aoSair)await fim();await run.finish();});
  return run;
}
async function painel(run,env=run.env){
  const child=spawn(process.execPath,['hub/server.mjs'],{cwd:repo,env,windowsHide:true,stdio:['ignore','pipe','pipe','ipc']}),fim=once(child,'exit');
  run.aoSair.push(async()=>{if(child.connected)child.disconnect();await fim;});
  let text='';for(const c of [child.stdout,child.stderr])c.on('data',d=>text+=d);
  for(let i=0;i<400&&!/em (http:\S+)\//.test(text)&&child.exitCode===null;i++)await new Promise(r=>setTimeout(r,75));
  const origin=/em (http:\S+)\//.exec(text)?.[1];
  assert.ok(origin,text);
  return async(method,path,body)=>{
    const r=await fetch(origin+path,{method,...(body&&{headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})});
    return {status:r.status,body:await r.json()};
  };
}

test('PRO-07 mesmo registro no painel, no terminal e no MCP',{timeout:120000},async t=>{
  const run=await sessao(t);
  const http=await painel(run),{call,data}=await connect(t,run),cli=(...a)=>terminal(run.env,'hub/projetos/cli.mjs',...a);
  const V='/api/v1/projects';
  // Criar repetido não duplica, e outro pedido com o mesmo ID é recusado.
  const pedido={projectId:'jogo',name:'Jogo Um',operationId:'op-1'};
  const novo=await http('POST',V,pedido);
  assert.equal(novo.status,201);
  assert.deepEqual((await http('POST',V,pedido)).body,novo.body);
  assert.equal((await http('POST',V,{...pedido,operationId:'op-2'})).status,409);
  assert.ok((await call('projeto_criar',{projeto:'jogo'})).isError);
  assert.equal((await cli('criar','jogo')).code,1);
  assert.equal((await cli('criar','terminal','--nome','Do terminal')).code,0);
  await data('projeto_criar',{projeto:'agente',nome:'Do agente'});
  const iguais=async id=>{
    const [a,b,c]=await Promise.all([http('GET',V+'/'+id).then(r=>r.body),cli('ver',id).then(r=>r.json()),data('projeto_abrir',{projeto:id})]);
    assert.deepEqual(a,b);assert.deepEqual(a,c);return a;
  };
  for(const id of ['jogo','terminal','agente'])assert.equal((await iguais(id)).projectId,id);
  // Prévia sem escrita, ativação por motor e repetição sem efeito.
  const previa=await data('projeto_ativar',{projeto:'jogo',revision:1,motor:'3d',peca:'caixa',simular:true});
  assert.deepEqual([previa.ready,previa.collisions],[true,[]]);
  assert.ok(!existsSync(join(run.library,'generated/projects/jogo/3d')));
  assert.equal((await http('POST',V+'/jogo/engines',{engine:'2d',revision:9})).status,409);
  assert.deepEqual((await http('POST',V+'/jogo/engines',{engine:'2d',revision:1})).body.engines,['2d']);
  assert.equal((await http('POST',V+'/jogo/engines',{engine:'2d',revision:1})).body.changed,false);
  let r=(await iguais('jogo')).revision;
  assert.deepEqual((await data('projeto_ativar',{projeto:'jogo',revision:r,motor:'3d',peca:'caixa'})).engines,['2d','3d']);
  assert.equal((await cli('ativar','jogo','audio','--peca','tema')).code,0);
  let item=await iguais('jogo');
  assert.deepEqual([item.engines,item.available],[['2d','3d','audio'],['2d','3d','audio']]);
  // Colisão: a partitura já existe em pasta que ainda não é um motor 3D ou 2D pronto.
  const base=join(run.library,'generated/projects/agente');
  await mkdir(join(base,'3d/scripts/caixa'),{recursive:true});await writeFile(join(base,'3d/scripts/caixa/meu.py'),'meu');
  assert.equal((await cli('ativar','agente','3d','--peca','caixa')).code,1);
  assert.equal(await readFile(join(base,'3d/scripts/caixa/meu.py'),'utf8'),'meu');
  // Só imagens de IA na pasta não impedem ativar o 2D.
  await mkdir(join(base,'2d/assets/ia'),{recursive:true});await writeFile(join(base,'2d/assets/ia/a.png'),'png');
  assert.equal((await cli('ativar','agente','2d')).code,0);
  assert.equal(await readFile(join(base,'2d/assets/ia/a.png'),'utf8'),'png');
  // Vínculo com o jogo aparece nas três entradas.
  assert.equal((await cli('vincular','jogo',run.env.FORJA_TEST_GAME)).code,0);
  assert.equal((await iguais('jogo')).game,run.env.FORJA_TEST_GAME);
  assert.equal((await cli('vincular','jogo',repo)).code,1);
  // Revisão vencida falha em todas.
  for(const velha of [(await http('PATCH',V+'/jogo',{name:'X',revision:1})).status===409,(await call('projeto_alterar',{projeto:'jogo',nome:'X',revision:1})).isError,(await cli('editar','jogo','--nome','X','--revisao','1')).code===1])assert.ok(velha);
  // Arquivar preserva os dados e impede gerações nas três entradas e nos geradores chamados pelo terminal.
  const antes=await inventory(run.library);
  item=(await data('projeto_alterar',{projeto:'jogo',revision:(await iguais('jogo')).revision,estado:'archived'}));
  for(const job of [{engine:'2d',action:'create',asset:'x',mode:'pixel'},{engine:'3d',action:'model',asset:'caixa'},{engine:'audio',action:'novo',asset:'outra'}]){
    const refused=await http('POST','/api/job',{project:'jogo',...job});
    assert.equal(refused.status,409);assert.match(refused.body.error,/arquivado/);
  }
  const caminho=join(run.library,'generated/projects/jogo/3d');
  for(const args of [['2d','new-asset','jogo','x'],['3d','model','jogo','--asset','caixa'],['3d','raw','model',caminho,'--asset','caixa'],['audio','novo','jogo','outra'],['audio','criar','click',join(run.library,'generated/projects/jogo/audio/assets/x.wav')]]){
    const refused=await terminal(run.env,'hub/cli.mjs',...args);
    assert.equal(refused.code,1,args.join(' '));assert.match(refused.err,/arquivado/);
  }
  const imagem=await terminal(run.env,'hub/imagem.mjs','jogo','x','teste','--gerar');
  assert.notEqual(imagem.code,0);assert.match(imagem.err,/arquivado/);
  assert.ok((await call('projeto_ativar',{projeto:'jogo',revision:item.revision,motor:'2d'})).isError);
  const estado=await terminal(run.env,'hub/cli.mjs','3d','status','jogo','--asset','caixa');
  assert.doesNotMatch(estado.err,/arquivado/);assert.match(estado.out,/\[model\] MISSING/);
  assert.ok(!(await http('GET','/api/workbench')).body.projects.includes('jogo'));
  const semRegistro=f=>f.files.filter(x=>!x.path.endsWith('projeto.json')).map(x=>[x.path,x.digest]);
  assert.deepEqual(semRegistro(await inventory(run.library)),semRegistro(antes));
  assert.equal((await cli('restaurar','jogo')).code,0);
  assert.equal((await http('POST','/api/job',{project:'jogo',engine:'2d',action:'create',asset:'x',mode:'pixel'})).body.ok,true);
  // Lista paginada.
  const um=(await http('GET',V+'?limit=2')).body,dois=(await http('GET',V+'?limit=2&cursor='+um.next)).body;
  assert.deepEqual([...um.items,...dois.items].map(p=>p.projectId),['agente','jogo','terminal']);
  assert.equal(dois.next,null);
  assert.equal((await http('GET',V+'?limit=0')).status,400);
  assert.equal((await http('GET',V+'/nao-existe')).status,404);
});

test('PRO-08 duas pastas de acervo bloqueiam toda escrita',{timeout:60000},async t=>{
  const run=await sessao(t);
  const pasta=join(run.dir,'tmp/duas');
  assert.deepEqual(escolherRaiz(pasta),{library:join(pasta,'Assets Libary'),duplicada:false});
  for(const nome of ['Assets Library','Assets Libary'])await mkdir(join(pasta,nome,'generated/projects/jogo/2d/source'),{recursive:true});
  assert.deepEqual(escolherRaiz(pasta),{library:join(pasta,'Assets Library'),duplicada:true});
  assert.equal(escolherRaiz(pasta,join(pasta,'Assets Libary')).duplicada,false);
  const {ASSET_LIBRARY_ROOT:_,...env}={...run.env,FORJA_ACERVO_BASE:pasta},antes=await readdir(pasta,{recursive:true});
  const http=await painel(run,env),{call}=await connect(t,{env}),recusa=/duas bibliotecas/;
  const depois=await readdir(pasta,{recursive:true});
  for(const [method,path,body] of [['POST','/api/v1/projects',{projectId:'novo'}],['PATCH','/api/v1/projects/jogo',{name:'X',revision:0}],['POST','/api/job',{engine:'2d',project:'novo',action:'init'}]]){
    const r=await http(method,path,body);assert.equal(r.status,409);assert.match(r.body.error,recusa);
  }
  const envio=await http('PUT','/api/import?path=Textures/a.png',{});assert.match(envio.body.error,recusa);
  assert.match((await call('projeto_criar',{projeto:'novo'})).content[0].text,recusa);
  assert.match((await terminal(env,'hub/projetos/cli.mjs','criar','novo')).err,recusa);
  assert.match((await terminal(env,'hub/cli.mjs','2d','new-project','novo')).err,recusa);
  assert.equal((await terminal(env,'hub/projetos/cli.mjs','listar')).json()[0].projectId,'jogo');
  assert.deepEqual(await readdir(pasta,{recursive:true}),depois);assert.deepEqual(depois,antes);
});

test('PRO-09 terminal e MCP ao mesmo tempo no mesmo projeto',{timeout:60000},async t=>{
  const run=await sessao(t);
  const {call,data}=await connect(t,run);
  await data('projeto_criar',{projeto:'jogo'});
  const [a,b]=await Promise.all([terminal(run.env,'hub/projetos/cli.mjs','ativar','jogo','3d','--peca','um','--revisao','1'),call('projeto_ativar',{projeto:'jogo',revision:1,motor:'3d',peca:'dois'})]);
  const ok=[a.code===0,!b.isError];
  assert.ok(ok.some(Boolean),a.err+JSON.stringify(b));
  const item=await data('projeto_abrir',{projeto:'jogo'});
  assert.deepEqual(item.engines,['3d']);
  const manifesto=JSON.parse(await readFile(join(run.library,'generated/projects/jogo/3d/project.json'),'utf8'));
  assert.equal(Object.keys(manifesto.assets).length,1);
  // Nenhuma trava fica para trás.
  const pasta=join(run.dir,'home/registro/travas');
  assert.ok((await readdir(pasta,{recursive:true})).every(n=>!n.endsWith('.lock')));
});
