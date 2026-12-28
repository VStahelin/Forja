import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdir, readFile, readdir, unlink, symlink, writeFile} from 'node:fs/promises';
import {join,dirname} from 'node:path';
import {session} from '../runtime/session.mjs';
import {spawnSync} from 'node:child_process';
import {rename,lstat} from 'node:fs/promises';
import {createRegistry} from './index.mjs';
import {inventory,compare} from './inventario.mjs';
import {createMigration} from './migracao.mjs';
import {hash} from './files.mjs';

async function fixture(t){
  const run=await session('PRO');
  const root=join(run.dir,'fixtures');
  // A junction sai antes, mesmo se o teste falhar: a coleta recusa links.
  t.after(async()=>{await unlink(join(root,'library/atalho')).catch(()=>{});await run.finish();});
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

test('PRO-03 dependência quebrada e dois projetos com o mesmo comum',async t=>{
  const {registry,library}=await fixture(t);
  for(const projectId of ['a','b'])await registry.create({projectId});
  const model=refs=>Buffer.from(JSON.stringify({buffers:refs.map(uri=>({uri}))}));
  const base={scope:'common',category:'Models',path:'pack/a.gltf',license:'Exemplo'};
  await assert.rejects(registry.importFile({...base,bytes:model(['a.bin'])}),{code:'MISSING_DEPENDENCY'});
  for(const uri of ['../../../fora.bin','C:/fora.bin','http://fora/a.bin'])
    await assert.rejects(registry.importFile({...base,bytes:model([uri])}),{code:'EXTERNAL_REFERENCE'});
  await assert.rejects(readFile(join(library,'Models/pack/a.gltf')),{code:'ENOENT'});
  const bin=await registry.importFile({...base,path:'pack/a.bin',bytes:Buffer.from('bin')});
  const item=await registry.importFile({...base,bytes:model(['a.bin'])});
  for(const id of ['a','b'])assert.equal((await registry.reference(id,{assetId:item.assetId})).assetId,item.assetId);
  await assert.rejects(registry.copyCommon('a',{assetId:item.assetId}),{code:'MISSING_DEPENDENCY'});
  await registry.copyCommon('a',{assetId:bin.assetId});
  await registry.copyCommon('a',{assetId:item.assetId});
  assert.equal(hash(await readFile(join(library,'Models/pack/a.gltf'))),item.digest);
  await unlink(join(library,'Models/pack/a.bin'));
  await assert.rejects(registry.reference('b',{assetId:item.assetId}),{code:'MISSING_DEPENDENCY'});
});

// Acervo antigo sintético: projeto 3D com manifesto, música com camada, comum licenciado e auxiliares.
const P='generated/projects/jogo/';
const old={
  'Textures/pack/LICENSE.txt':'CC0','Textures/pack/pedra.png':'pedra',
  [P+'3d/project.json']:JSON.stringify({id:'jogo',assets:{caixa:{model:'assets/caixa/model.bbmodel',variants:{a:{path:'assets/caixa/t.png'}}}}}),
  [P+'3d/assets/caixa/model.bbmodel']:'{}',[P+'3d/assets/caixa/t.png']:'pedra',
  [P+'3d/scripts/caixa/generate_model.py']:'print(1)\r\n',
  [P+'audio/assets/tema/tema.json']:JSON.stringify({camadas:['base']}),[P+'audio/assets/tema/tema.ogg']:'ogg',[P+'audio/assets/tema/tema__base.ogg']:'base',
};
const fill=async(root,files)=>{for(const [path,value] of Object.entries(files))await fixtureFile(root,path,value);};
const digests=async root=>Object.fromEntries((await inventory(root)).files.map(f=>[f.path,f.digest]));

test('PRO-04 inventário determinístico por caminho e SHA-256',async t=>{
  const {root,library,game,target}=await fixture(t);
  await fill(library,{...old,[P+'3d/assets/caixa/t.png.bak']:'antes','generated/solto.txt':'x','.env':'segredo','node_modules/a.js':'x',
    'Models/quebrado.gltf':JSON.stringify({buffers:[{uri:'falta.bin'}],images:[{uri:'file:///c:/x.png'}]}),
    'generated/projects/troca/3d/project.json':'{"id":"outro"}'});
  await symlink(game,join(library,'atalho'),'junction');
  const one=await inventory(library),two=await inventory(library);
  assert.deepEqual(one,two);
  const by=new Map(one.files.map(f=>[f.path,f]));
  assert.equal(by.get('Textures/pack/pedra.png').digest,hash('pedra'));
  const roles=Object.fromEntries(one.files.map(f=>[f.path,f.role]));
  assert.deepEqual([roles['Textures/pack/LICENSE.txt'],roles['Textures/pack/pedra.png'],roles[P+'3d/project.json'],roles[P+'3d/assets/caixa/t.png'],
    roles[P+'3d/assets/caixa/t.png.bak'],roles[P+'3d/scripts/caixa/generate_model.py']],['license','common','manifest','product','backup','source']);
  assert.deepEqual(by.get('Models/quebrado.gltf').issues.sort(),['CHECK_LICENSE','EXTERNAL_REFERENCE','MISSING_REFERENCE']);
  assert.deepEqual(by.get('generated/solto.txt').issues,['UNKNOWN_OWNER','CHECK_LICENSE']);
  assert.deepEqual(by.get('generated/projects/troca/3d/project.json').issues,['DIVERGENT_ID']);
  assert.deepEqual(by.get(P+'3d/project.json').issues,[]);
  assert.deepEqual(one.excluded.map(e=>[e.path,e.reason]),[['.env','PRIVATE_OR_TEMP'],['atalho','LINK'],['node_modules','PRIVATE_OR_TEMP']]);
  assert.deepEqual(one.duplicates.map(d=>d.paths),[[P+'3d/assets/caixa/t.png','Textures/pack/pedra.png'].sort()]);
  await unlink(join(library,'atalho'));
  await fill(target,{...old,'Textures/pack/pedra.png':'outra',[P+'3d/scripts/caixa/generate_model.py']:'print(1)\n','so-aqui/a.txt':'x'});
  await unlink(join(target,P,'audio/assets/tema/tema.ogg'));
  const states=Object.fromEntries(compare(one,await inventory(target)).map(r=>[r.path,r.state]));
  assert.deepEqual([states['Textures/pack/LICENSE.txt'],states['Textures/pack/pedra.png'],states[P+'3d/scripts/caixa/generate_model.py'],states[P+'audio/assets/tema/tema.ogg'],states['so-aqui/a.txt']],
    ['same','changed','line-endings','source-only','target-only']);
  await assert.rejects(inventory(join(root,'ausente')),{code:'OFFLINE'});
});

test('PRO-05 ensaio incremental, interrupção em cada passo, retomada e volta',{timeout:60000},async t=>{
  const {root,library}=await fixture(t);
  await fill(library,old);
  const legacy=join(root,'antiga');
  await fill(legacy,{'source/_theme.ts':'tema','assets/icone.png':'icone'});
  const sources=[{name:'atual',root:library},{name:'forja-2d/projects/jogo',root:legacy,prefix:P+'2d'}];
  const lab=async(name,extra={})=>{
    const target=join(root,name),state=join(root,name+'-estado');
    await mkdir(target);await mkdir(state);await fixtureFile(target,'Outros/local.txt','do destino');
    return {target,state,m:createMigration({sources,target,state,...extra})};
  };
  const origin=await digests(library);
  const a=await lab('ra'),b=await lab('rb');
  const plan=await a.m.plan();
  assert.equal(plan.planId,(await a.m.plan()).planId);
  assert.equal(plan.planId,(await b.m.plan()).planId);
  assert.deepEqual([await readdir(a.state),await readdir(a.target)],[[],['Outros']]);
  assert.deepEqual(plan.counts,{copy:Object.keys(old).length+2,'target-only':1});
  const initial=await digests(a.target);
  // Queda em cada item, antes e depois de publicar. A retomada termina e o resultado é igual ao ensaio sem queda.
  const total=plan.counts.copy;
  let step=0;
  const stopAt=(event,index)=>{let n=0;return e=>{if(e===event&&n++===index)throw Error('queda');};};
  await assert.rejects(a.m.apply(plan,{hook:stopAt('before',0)}),/queda/);
  await assert.rejects(a.m.apply(plan),{code:'OPERATION_PENDING'});
  assert.equal((await a.m.readiness()).ready,false);
  for(;step<total-1;step++)await assert.rejects(a.m.resume({hook:stopAt(step%2?'before':'published',step%2?step+1:0)}),/queda/);
  assert.equal((await a.m.resume()).planId,plan.planId);
  await b.m.apply(plan);
  const migrated=await digests(a.target);
  assert.deepEqual(migrated,await digests(b.target));
  assert.deepEqual(migrated,{...origin,...initial,[P+'2d/source/_theme.ts']:hash('tema'),[P+'2d/assets/icone.png']:hash('icone')});
  assert.equal(await a.m.resolveAlias('forja-2d/projects/jogo/assets/icone.png'),P+'2d/assets/icone.png');
  assert.deepEqual(await a.m.readiness(),{ready:true,reasons:[],planId:(await a.m.plan()).planId});

  // Segundo lote só com o que mudou.
  await fixtureFile(library,P+'3d/assets/caixa/t.png','nova');
  await fixtureFile(library,P+'3d/assets/caixa/extra.png','extra');
  const second=await a.m.plan();
  assert.deepEqual(second.items.filter(i=>['copy','update'].includes(i.action)).map(i=>[i.path,i.action]),[[P+'3d/assets/caixa/extra.png','copy'],[P+'3d/assets/caixa/t.png','update']]);
  await a.m.apply(second);
  await assert.rejects(a.m.revert(plan.planId),{code:'NOT_LATEST'});
  // Volta interrompida e retomada, até os hashes de antes do lote.
  await assert.rejects(a.m.revert(second.planId,{hook:stopAt('reverting',1)}),/queda/);
  assert.deepEqual((await a.m.resume()).preserved,[]);
  assert.deepEqual(await digests(a.target),migrated);
  assert.equal((await a.m.plan()).planId,second.planId);
  // Edição posterior no destino sobrevive à volta, com cópia no registro.
  await a.m.apply(await a.m.plan());
  await fixtureFile(a.target,P+'3d/assets/caixa/t.png','editada no destino');
  const back=await a.m.revert(second.planId);
  assert.deepEqual([back.preserved,back.reverted],[[P+'3d/assets/caixa/t.png'],[P+'3d/assets/caixa/extra.png']]);
  assert.equal(await readFile(join(a.target,P,'3d/assets/caixa/t.png'),'utf8'),'editada no destino');
  assert.equal(await readFile(join(a.state,'operacoes',second.planId,'posterior',hash('editada no destino').slice(0,12),P,'3d/assets/caixa/t.png'),'utf8'),'editada no destino');
  // Volta completa do primeiro lote na outra réplica, inclusive as pastas criadas.
  await b.m.revert(plan.planId);
  assert.deepEqual(await digests(b.target),initial);
  assert.deepEqual(await readdir(b.target),['Outros']);
  assert.equal(await b.m.resolveAlias('forja-2d/projects/jogo/assets/icone.png'),null);

  // Processo encerrado à força: outro processo assume a trava vencida e termina.
  const c=await lab('rc',{stale:2000});
  const script=`import {createMigration} from ${JSON.stringify(new URL('./migracao.mjs',import.meta.url).href)};
    const m=createMigration(${JSON.stringify({sources,target:c.target,state:c.state,stale:2000})});let n=0;
    await m.apply(await m.plan(),{hook:e=>{if(e==='published'&&++n===3)process.kill(process.pid,'SIGKILL')}});`;
  assert.notEqual(spawnSync(process.execPath,['--input-type=module','-e',script],{windowsHide:true}).status,0);
  assert.equal(Object.keys(await digests(c.target)).length,1+3);
  await assert.rejects(c.m.resume(),{code:'BUSY'});
  // proper-lockfile arredonda a data da trava para o segundo seguinte: ela vence entre 2 e 3 s depois da queda.
  await new Promise(r=>setTimeout(r,3300));
  await c.m.resume();
  assert.equal((await c.m.readiness()).ready,true);
  assert.deepEqual((await readdir(c.target,{recursive:true})).filter(n=>n.includes('.forja-migracao')),[]);
});

test('PRO-06 mudanças concorrentes, instáveis e repetidas',async t=>{
  const {root,library,target}=await fixture(t);
  await fill(library,old);
  const state=join(root,'estado');await mkdir(state);
  const m=createMigration({sources:[{name:'atual',root:library}],target,state});
  const action=async path=>{const i=(await m.plan()).items.find(i=>i.path===path);return [i.action,i.blocked];};
  const png='Textures/pack/pedra.png',model=P+'3d/assets/caixa/model.bbmodel',manifest=P+'3d/project.json';
  // Destino já ocupado com outro conteúdo, sem base comum: conflito, nunca data ou ordem.
  await fixtureFile(target,png,'do destino');
  assert.deepEqual(await action(png),['conflict',[]]);
  let plan=await m.plan();
  await m.apply(plan);
  assert.equal(await readFile(join(target,png),'utf8'),'do destino');
  assert.ok(!(await m.readiness()).ready);
  await unlink(join(target,png));await m.apply(await m.plan());
  assert.ok((await m.readiness()).ready);
  // Iguais continuam nos dois caminhos, cada um com o próprio papel.
  const repeated=(await m.plan()).duplicates;
  assert.deepEqual(repeated.map(d=>[d.paths,d.roles]),[[[png,P+'3d/assets/caixa/t.png'].sort(),['common','product']]]);
  for(const path of repeated[0].paths)assert.ok((await lstat(join(target,path))).isFile()&&(await lstat(join(library,path))).isFile());
  // Só o destino mudou, depois os dois, depois remoção e renomeio na origem.
  await fixtureFile(target,png,'destino');
  assert.equal((await action(png))[0],'target-changed');
  await fixtureFile(library,png,'origem');
  assert.equal((await action(png))[0],'conflict');
  await fixtureFile(target,png,'origem');
  assert.equal((await action(png))[0],'same');
  await rename(join(library,model),join(library,model+'2'));
  await fixtureFile(library,manifest,old[manifest]+' ');
  assert.equal((await action(model))[0],'source-removed');
  assert.deepEqual(await action(manifest),['update',['BLOCKED_DEPENDENCY']]);
  assert.ok((await m.readiness()).reasons.some(r=>r.path===model));
  await rename(join(library,model+'2'),join(library,model));
  // Plano vencido, origem e destino alterados entre o plano e a publicação.
  plan=await m.plan();
  await fixtureFile(library,manifest,old[manifest]+'  ');
  await assert.rejects(m.apply(plan),{code:'STALE_PLAN'});
  plan=await m.plan();
  await assert.rejects(m.apply(plan,{hook:async e=>{if(e==='before')await fixtureFile(library,manifest,old[manifest]);}}),{code:'SOURCE_CHANGED'});
  assert.equal(await readFile(join(target,manifest),'utf8'),old[manifest]);
  await m.revert(plan.planId);
  await fixtureFile(library,manifest,old[manifest]+' ');
  plan=await m.plan();
  await assert.rejects(m.apply(plan,{hook:async e=>{if(e==='before')await fixtureFile(target,manifest,'{"id":"jogo","x":1}');}}),{code:'TARGET_CHANGED'});
  assert.deepEqual((await m.revert(plan.planId)).preserved,[manifest]);
  assert.equal(await readFile(join(target,manifest),'utf8'),'{"id":"jogo","x":1}');
  // Arquivo que muda durante a leitura não entra no plano nem libera a troca.
  let n=0;
  const reading=await m.readiness({afterRead:async rel=>{if(rel===png)await fixtureFile(library,png,'instável'+n++);}});
  assert.ok(reading.reasons.some(r=>r.path===png&&r.reason==='unstable'));
  // Sem licença, sem dono e colisão ficam parados. Só licença e backup aceitam decisão explícita.
  await fill(library,{'Models/sem.glb':'x','generated/solto.txt':'x','Sounds/A.ogg':'x'});
  await fixtureFile(target,'Sounds/a.ogg','y');
  const items=Object.fromEntries((await m.plan()).items.map(i=>[i.path,i.blocked]));
  assert.deepEqual([items['Models/sem.glb'],items['generated/solto.txt'],items['Sounds/A.ogg']],[['CHECK_LICENSE'],['CHECK_LICENSE','UNKNOWN_OWNER'],['AMBIGUOUS_PATH','CHECK_LICENSE']]);
  assert.deepEqual((await m.plan({accept:['CHECK_LICENSE']})).items.find(i=>i.path==='Models/sem.glb').blocked,[]);
  await assert.rejects(m.plan({accept:['UNKNOWN_OWNER']}),{code:'INVALID_INPUT'});
  assert.throws(()=>createMigration({sources:[{name:'x',root:library}],target:join(library,'dentro'),state}),{code:'OVERLAP'});
});
