// MOT-01 a MOT-04: supervisão dos motores (tarefa 4.1).
import test from 'node:test';
import assert from 'node:assert/strict';
import {setTimeout as delay} from 'node:timers/promises';
import {join} from 'node:path';
import {createEngines} from './engines.mjs';
import {painel,sessao,terminal} from './runtime/apoio.mjs';
import {file} from './catalogo/apoio.mjs';

const vivo=pid=>{try{process.kill(pid,0);return true;}catch(e){if(e.code==='ESRCH')return false;throw e;}};
const some=async(pid,ms=8000)=>{for(const fim=Date.now()+ms;Date.now()<fim;await delay(50))if(!vivo(pid))return true;return false;};
const pid3d=async origin=>(await (await fetch(origin+'/api/health')).json()).processId;

test('MOT-01 biblioteca, projetos e índice abrem sem Python e sem Vite',{timeout:60000},async t=>{
  const run=await sessao(t,'MOT');
  await file(run.library,'Textures/a.png','png');
  await file(run.library,'generated/projects/jogo/2d/source/_theme.ts','ts');
  const http=await painel(run,{...run.env,FORGE_PYTHON:join(run.dir,'sem-python.exe')});
  assert.equal((await http('GET','/api/library')).body.entries.length,1);
  const shell=(await http('GET','/api/v1/shell')).body;
  assert.deepEqual([shell.projects,shell.engines['2d'].state,shell.engines['3d'].state],[['jogo'],'parado','parado']);
  assert.equal((await http('GET','/api/v1/projects/jogo')).body.state,'legacy');
  assert.equal((await http('POST','/api/kanban',{action:'list'})).status,200);
  // A falta do Python só atinge o 3D, com o motivo.
  const tres=await http('GET','/api/workbench?engine=3d');
  assert.deepEqual([tres.status,tres.body.code],[503,'ENGINE_DOWN']);
  const estado=(await http('GET','/api/v1/engines')).body;
  assert.deepEqual([estado['3d'].state,estado['2d'].state],['falhou','parado']);
  assert.equal((await http('GET','/api/library')).status,200);
  const dois=await http('GET','/api/workbench?engine=2d');
  assert.equal(dois.status,200);assert.deepEqual(Object.keys(dois.body.origins),['2d']);
});

test('MOT-02 um motor por vez, queda e nova subida',{timeout:60000},async t=>{
  const run=await sessao(t,'MOT'),http=await painel(run);
  const abre=()=>http('GET','/api/workbench?engine=3d').then(r=>{assert.equal(r.status,200,JSON.stringify(r.body));return r.body.origins['3d'];});
  const origens=await Promise.all([abre(),abre(),abre()]);
  assert.equal(new Set(origens).size,1);
  assert.equal((await http('GET','/api/v1/engines')).body['2d'].state,'parado');
  const pid=await pid3d(origens[0]);
  process.kill(pid);assert.ok(await some(pid));
  for(let i=0;i<60&&(await http('GET','/api/v1/engines')).body['3d'].state!=='falhou';i++)await delay(50);
  const nova=await abre();
  assert.notEqual(await pid3d(nova),pid);
  assert.equal((await http('GET','/api/v1/engines')).body['3d'].healthy,true);
});

test('MOT-03 fechar ou derrubar um painel não deixa filhos nem afeta o outro',{timeout:90000},async t=>{
  const run=await sessao(t,'MOT'),outra=await sessao(t,'MOT');
  const [a,b,c]=await Promise.all([painel(run),painel(outra),painel(outra)]);
  const origem=async http=>(await http('GET','/api/workbench')).body.origins;
  const [oa,ob,oc]=await Promise.all([a,b,c].map(origem)),[pa,pb,pc]=await Promise.all([oa,ob,oc].map(o=>pid3d(o['3d'])));
  assert.equal(new Set([pa,pb,pc]).size,3);
  a.child.disconnect();await a.fim;
  assert.ok(await some(pa),'fechado');
  await assert.rejects(fetch(oa['2d']+'/api/health'));
  // Queda brusca: o painel não tem chance de encerrar nada.
  c.child.kill('SIGKILL');await c.fim;
  assert.ok(await some(pc),'derrubado');
  assert.ok(vivo(pb));
  assert.equal((await fetch(ob['2d']+'/api/health')).status,200);
  assert.equal((await b('GET','/api/v1/engines')).body['3d'].healthy,true);
});

test('MOT-04 limite de falhas, fechamento durante a subida e motor inválido',async()=>{
  let vezes=0;
  const quebrado=createEngines({iniciar:{'2d':async()=>{vezes++;throw Error('sem dependência');}}});
  for(let i=0;i<5;i++)await assert.rejects(quebrado.origem('2d'),{status:503,code:'ENGINE_DOWN'});
  assert.equal(vezes,3);
  await assert.rejects(quebrado.origem('4d'),{status:400});
  let fechou=0,solta;
  const lento=createEngines({iniciar:{'2d':()=>new Promise(ok=>{solta=()=>ok({origin:'http://x',close:async()=>{fechou++;},saude:async()=>{}});})}});
  const pedido=assert.rejects(lento.origem('2d'),{status:503}),fim=lento.close();
  solta();await Promise.all([pedido,fim]);
  assert.equal(fechou,1);
  await assert.rejects(lento.origem('2d'),{code:'CLOSING'});
});
test('MOT-05 abrir de novo na mesma porta reaproveita o painel aberto',{timeout:60000},async t=>{
  const run=await sessao(t,'MOT'),http=await painel(run),porta=new URL(http.origin).port;
  const r=await terminal({...run.env,FORGE_PORT:porta},'hub/server.mjs');
  assert.equal(r.code,0,r.err);assert.match(r.out,new RegExp('já está aberta em http://127\\.0\\.0\\.1:'+porta));
  assert.equal((await http('GET','/api/health')).status,200);
});
