import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdir, readFile, readdir, unlink, symlink, writeFile} from 'node:fs/promises';
import {join,dirname} from 'node:path';
import {session} from '../runtime/session.mjs';
import {createRegistry} from './index.mjs';

async function fixture(t){
  const run=await session('PRO');
  t.after(()=>run.finish());
  const root=join(run.dir,'fixtures');
  await mkdir(root);
  const library=join(root,'library'),home=join(root,'home'),game=join(root,'game'),target=join(root,'target');
  await Promise.all([library,home,game,target].map(p=>mkdir(p)));
  return {root,library,home,game,target,registry:createRegistry({library,home})};
}
async function fixtureFile(base,path,value){
  const file=join(base,path);
  await mkdir(dirname(file),{recursive:true});
  await writeFile(file,value);
}
test('PRO-01 registro, legado, revisão, arquivo e restauração',async t=>{
  const {library,home,registry}=await fixture(t);
  await fixtureFile(library,'generated/projects/legado/2d/source/_theme.ts','');
  await fixtureFile(library,'generated/projects/arte/2d/assets/ia/item.png','sem gerador');
  await fixtureFile(home,'kanban/planejado.json','não ler o conteúdo');
  const before=await readdir(library,{recursive:true});
  const rows=await registry.list();
  assert.deepEqual(rows.map(r=>[r.projectId,r.state,r.available]),[['arte','legacy',[]],['legado','legacy',['2d']],['planejado','planning',[]]]);
  assert.deepEqual(await readdir(library,{recursive:true}),before);
  const req={projectId:'jogo',name:'Jogo',operationId:'inicio'};
  const created=await registry.create(req);
  assert.deepEqual(created,await registry.create(req));
  await assert.rejects(registry.create({...req,name:'Outro'}),{status:409});
  await assert.rejects(registry.update('jogo',{name:'Outro',revision:0}),{status:409});
  assert.equal((await registry.update('legado',{revision:0,name:'Meu legado'})).state,'active');
  const archived=await registry.update('jogo',{revision:1,state:'archived'});
  await assert.rejects(registry.assertWritable('jogo'),{status:409});
  assert.equal((await registry.update('jogo',{revision:archived.revision,state:'active'})).revision,3);
  assert.equal((await registry.create({projectId:'planejado'})).hasBoard,true);
  assert.equal(await readFile(join(home,'kanban/planejado.json'),'utf8'),'não ler o conteúdo');
});
test('PRO-02 conflitos, caminhos e concorrência',async t=>{
  const {home,library,game,registry}=await fixture(t);
  for(const projectId of ['CON','con','a/b','..','NÃO','é','A','a:b']){
    await assert.rejects(registry.create({projectId}),{status:400});
  }
  await fixtureFile(library,'generated/projects/Outro/3d/project.json','{}');
  await fixtureFile(library,'generated/projects/falso/3d/project.json','{"id":"erro"}');
  await assert.rejects(registry.create({projectId:'outro'}),{status:409});
  await assert.rejects(registry.assertWritable('falso'),{status:409});
  await registry.create({projectId:'teste'});
  const clients=[registry,createRegistry({home,library})];
  const result=await Promise.allSettled(clients.map((r,i)=>r.update('teste',{revision:1,name:'Opção '+i})));
  assert.equal(result.filter(r=>r.status==='fulfilled').length,1);
  assert.equal(result.find(r=>r.status==='rejected').reason.status,409);
  await symlink(game,join(library,'Textures'),'junction');
  try{
    await assert.rejects(registry.importFile({scope:'common',category:'Textures',path:'a.png',bytes:Buffer.from('dados')}),{status:403});
  }finally{await unlink(join(library,'Textures'));}
  assert.deepEqual(await readdir(game),[]);
});
test('PRO-03 importação por escopo, vínculo, referência e cópia independente',async t=>{
  const {registry,library,game}=await fixture(t);
  await registry.create({projectId:'jogo'});
  await registry.create({projectId:'jogo2'});
  await registry.link('jogo',{revision:1,dir:game});
  assert.deepEqual(await readdir(game),[]);
  const request={scope:'common',category:'Models',path:'pack/a.glb',license:'Exemplo',bytes:Buffer.from('abc')};
  for(const path of ['../fora','C:/out','a\\fora','x./f','a//f']){
    await assert.rejects(registry.importFile({...request,path}),{status:400});
  }
  await assert.rejects(registry.importFile({...request,projectId:'jogo'}),{status:400});
  const item=await registry.importFile(request);
  await assert.rejects(registry.importFile(request),{status:409});
  const ref=await registry.reference('jogo',{assetId:item.assetId});
  assert.equal(ref.digest,item.digest);
  const copy=await registry.copyCommon('jogo2',{assetId:item.assetId});
  assert.notEqual(copy.assetId,item.assetId);
  assert.deepEqual(copy.origin,{assetId:item.assetId,version:1,digest:item.digest});
  assert.equal(copy.license,request.license);
  await writeFile(join(library,'generated/projects/jogo2',copy.path),'edição local');
  assert.equal(await readFile(join(library,item.path),'utf8'),'abc');
  await writeFile(join(library,item.path),'edição externa');
  await assert.rejects(registry.reference('jogo',{assetId:item.assetId}),{status:409});
});
