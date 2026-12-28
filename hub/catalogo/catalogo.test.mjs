import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {readFile,readdir,rename,rm,stat,symlink,unlink,utimes,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';
import {createRegistry} from '../projetos/index.mjs';
import {createCatalog} from './store.mjs';
import {connect,file,setup} from './apoio.mjs';

const P='generated/projects/jogo/';
const png=Buffer.alloc(24);png.write('\x89PNG\r\n\x1a\n',0,'latin1');png.writeUInt32BE(16,16);png.writeUInt32BE(32,20);
async function acervo(library){
  const files={
    [P+'projeto.json']:JSON.stringify({schema:1,projectId:'jogo',name:'Jogo Épico',revision:1,state:'active',engines:['2d','3d','audio'],aliases:[]}),
    [P+'3d/project.json']:JSON.stringify({id:'jogo',assets:{guerreiro:{model:'assets/guerreiro/model.bbmodel',scripts:'scripts/guerreiro',variants:{base:{path:'assets/guerreiro/textura.png'}}}}}),
    [P+'3d/assets/guerreiro/model.bbmodel']:'{"modelo":1}',[P+'3d/assets/guerreiro/textura.png']:png,
    [P+'3d/scripts/guerreiro/generate_model.py']:'segredo_no_codigo = 1',
    [P+'3d/scripts/guerreiro/exports.json']:JSON.stringify({targets:[{output:'guerreiro.glb'}]}),[P+'3d/assets/guerreiro.glb']:'glTF',
    [P+'2d/assets/icones/poção.png']:png,[P+'2d/assets/icones/poção.json']:JSON.stringify({prompt:'texto secreto do prompt',tags:['Item','cura'],licenca:'Própria'}),
    [P+'2d/assets/ia/breu.png']:Buffer.concat([png,Buffer.from('b')]),
    [P+'audio/assets/tema/tema.ogg']:'ogg',[P+'audio/assets/tema/tema__base.ogg']:'camada',[P+'audio/assets/tema/tema.json']:JSON.stringify({tags:['calma'],licenca:'CC0'}),
    [P+'audio/source/tema.py']:'x',[P+'perfil/perfil.md']:'privado',
    'generated/projects/outro/2d/assets/breu.png':Buffer.concat([png,Buffer.from('c')]),
    'Textures/a/pedra.png':png,'Textures/b/pedra.png':png,'Models/arvore.glb':'arvore','.env':'CHAVE=1',
  };
  for(const [path,value] of Object.entries(files))await file(library,path,value);
}
const own={projectId:'jogo'};
const all=async(catalog,args,tool='asset_listar')=>{
  const items=[];let cursor;
  do{const r=await catalog.query(tool,{...args,...(cursor?{cursor}:{})});items.push(...r.items);cursor=r.next;}while(cursor);
  return items;
};

test('CAT-01 índice persistente, papéis e IDs que sobrevivem à reconstrução',async t=>{
  const {library,home}=await setup(t,'CAT');
  await acervo(library);
  const registry=createRegistry({library,home:join(home,'..','registro')});
  const imported=await registry.importFile({projectId:'jogo',category:'Models',path:'kit/bau.glb',license:'CC-BY',bytes:Buffer.from('bau')});
  const catalog=createCatalog({library,home});
  await assert.rejects(catalog.query('projeto_listar',{}),{code:'INDEX_UNAVAILABLE'});
  const first=await catalog.sync();
  assert.deepEqual([first.rev,first.projects],[1,2]);
  const items=await all(catalog,own);
  assert.deepEqual(items.map(i=>[i.name,i.engine,i.kind]),[['bau','import','model'],['breu','2d','image'],['guerreiro','3d','model'],['poção','2d','image'],['tema','audio','audio']]);
  const id=Object.fromEntries(items.map(i=>[i.name,i.id]));
  assert.equal(id.bau,imported.assetId);
  const detail=async(name,fields)=>(await catalog.query('asset_detalhar',{...own,ids:[id[name]],fields})).items[0];
  const roles=async name=>(await detail(name,['files'])).files.map(f=>f.role);
  assert.deepEqual(await roles('guerreiro'),['main','texture','source','recipe','export']);
  assert.deepEqual((await roles('tema')).sort(),['layer','main','sheet','source']);
  assert.deepEqual(await detail('poção',['dimensions','tags','license','main']),{id:id.poção,dimensions:[16,32],tags:['Item','cura'],license:'Própria',main:'2d/assets/icones/poção.png'});
  assert.equal((await detail('bau',['license'])).license,'CC-BY');
  assert.equal((await detail('breu',['license'])).license,null);
  // Bytes iguais em pacotes diferentes continuam sendo duas peças.
  const stones=(await all(catalog,{scope:'common'})).filter(i=>i.name==='pedra');
  assert.equal(new Set(stones.map(s=>s.id)).size,2);
  // Renomeio registrado preserva o ID, e uma peça nova no nome antigo recebe outro.
  await rename(join(library,P,'2d/assets/ia/breu.png'),join(library,P,'2d/assets/ia/trevas.png'));
  await catalog.notify({owner:'jogo',from:'2d/assets/ia/breu.png',to:'2d/assets/ia/trevas.png'});
  await catalog.sync();
  await file(library,P+'2d/assets/ia/breu.png','nova');
  await catalog.sync();
  // Pasta movida inteira.
  const stone=(await all(catalog,{scope:'common'})).find(i=>i.name==='arvore').id;
  await rename(join(library,'Models'),join(library,'Modelos'));
  await catalog.notify({from:'Models',to:'Modelos'});await catalog.sync();
  assert.equal((await all(catalog,{scope:'common'})).find(i=>i.name==='arvore').id,stone);
  const names=async c=>Object.fromEntries((await all(c,own)).map(i=>[i.name,i.id]));
  const renamed=await names(catalog);
  assert.equal(renamed.trevas,id.breu);
  assert.notEqual(renamed.breu,id.breu);
  // Reconstrução sem nenhuma revisão guardada.
  for(const name of await readdir(catalog.dir))if(/^(rev-|atual)/.test(name))await rm(join(catalog.dir,name));
  const again=createCatalog({library,home});
  await assert.rejects(again.query('projeto_listar',{}),{code:'INDEX_UNAVAILABLE'});
  await again.sync();
  assert.deepEqual(await names(again),renamed);
});

test('CAT-02 filtros, busca por X ou Y, paginação e cursor',async t=>{
  const {library,home}=await setup(t,'CAT');
  await acervo(library);
  const catalog=createCatalog({library,home});await catalog.sync();
  const names=async(tool,args)=>(await catalog.query(tool,args)).items.map(i=>i.name);
  assert.deepEqual(await names('projeto_listar',{q:'epico'}),['Jogo Épico']);
  assert.deepEqual(await names('asset_buscar',{...own,any:['guerreiro','breu']}),['breu','guerreiro']);
  assert.deepEqual(await names('asset_buscar',{...own,any:['POCAO']}),['poção']);
  assert.deepEqual(await names('asset_buscar',{...own,any:['cura item']}),['poção']);
  assert.deepEqual(await names('asset_buscar',{...own,any:['nada']}),[]);
  assert.deepEqual(await names('asset_listar',{...own,engine:'audio',tag:'CALMA'}),['tema']);
  assert.deepEqual(await names('asset_listar',{...own,format:'png',kind:'image',status:'ready'}),['breu','poção']);
  assert.deepEqual([...new Set((await all(catalog,{...own,includeCommon:true,limit:2})).map(i=>i.owner))].sort(),['jogo',null].sort());
  const paged=await all(catalog,{...own,limit:1}),whole=await all(catalog,{...own,limit:30});
  assert.deepEqual(paged,whole);
  const page=await catalog.query('asset_listar',{...own,limit:1});
  await assert.rejects(catalog.query('asset_listar',{...own,limit:2,cursor:page.next}),{code:'CURSOR_STALE'});
  await assert.rejects(catalog.query('asset_listar',{projectId:'outro',limit:1,cursor:page.next}),{code:'CURSOR_STALE'});
  await file(library,'Models/novo.glb','novo');await catalog.sync();
  await assert.rejects(catalog.query('asset_listar',{...own,limit:1,cursor:page.next}),{code:'CURSOR_STALE',rev:2});
});

test('CAT-03 eventos, edição externa, queda, acervo fora do ar e índice danificado',{timeout:60000},async t=>{
  const {library,home}=await setup(t,'CAT');
  await acervo(library);
  const options={library,home,stale:2000},catalog=createCatalog(options);
  await catalog.sync();
  const find=async term=>(await catalog.query('asset_buscar',{...own,any:[term]})).items.map(i=>i.name);
  assert.equal((await catalog.sync()).changed,false);
  assert.equal((await catalog.status()).rev,1);
  // Uma escrita avisada deixa o índice incerto até entrar. Repetir o aviso não muda nada.
  await file(library,P+'2d/assets/um.png',png);
  for(let i=0;i<2;i++)await catalog.notify({id:'op-1',owner:'jogo',to:'2d/assets/um.png'});
  let r=await catalog.query('asset_listar',own);
  assert.deepEqual([r.rev,r.fresh,r.reason],[1,false,'PENDING_CHANGES']);
  await assert.rejects(catalog.query('asset_listar',{...own,requireFresh:true}),{code:'INDEX_STALE'});
  // Queda antes e depois da troca de revisão: a leitura vê sempre uma revisão completa.
  await assert.rejects(catalog.sync({hook:e=>{if(e==='written')throw Error('queda');}}),/queda/);
  assert.deepEqual([(await catalog.status()).rev,await find('um')],[1,[]]);
  await assert.rejects(catalog.sync({hook:e=>{if(e==='switched')throw Error('queda');}}),/queda/);
  assert.deepEqual([(await catalog.status()).rev,await find('um')],[2,['um']]);
  await catalog.sync();
  assert.deepEqual([(await catalog.status()).rev,(await catalog.status()).reason],[2,null]);
  // Processo encerrado à força com a trava na mão.
  await file(library,P+'2d/assets/dois.png',png);
  const script=`import {createCatalog} from ${JSON.stringify(new URL('./store.mjs',import.meta.url).href)};
    await createCatalog(${JSON.stringify(options)}).sync({hook:()=>process.kill(process.pid,'SIGKILL')});`;
  assert.notEqual(spawnSync(process.execPath,['--input-type=module','-e',script],{windowsHide:true}).status,0);
  assert.equal((await catalog.status()).rev,2);
  assert.equal((await catalog.sync()).rev,3);
  assert.deepEqual(await find('dois'),['dois']);
  assert.ok(!(await readdir(catalog.dir)).some(n=>n.endsWith('.tmp')));
  // Renomeio externo sem aviso fica pendente e só herda o ID depois de confirmado.
  const breu=(await catalog.query('asset_buscar',{...own,any:['breu']})).items[0].id;
  await rename(join(library,P,'2d/assets/ia/breu.png'),join(library,P,'2d/assets/ia/sombra.png'));
  assert.equal((await catalog.sync()).renames,1);
  let shade=(await catalog.query('asset_listar',{...own,status:'pending'})).items;
  assert.deepEqual(shade.map(i=>i.name),['sombra']);assert.notEqual(shade[0].id,breu);
  assert.equal((await catalog.sync()).changed,false);
  await catalog.notify({owner:'jogo',from:'2d/assets/ia/breu.png',to:'2d/assets/ia/sombra.png'});
  await catalog.sync();
  shade=(await catalog.query('asset_buscar',{...own,any:['sombra'],status:'ready'})).items;
  assert.equal(shade[0].id,breu);
  // Acervo fora do ar: nada some, e o motivo aparece.
  const before=await all(catalog,own),rev=(await catalog.status()).rev;
  await rename(library,library+'-fora');
  await assert.rejects(catalog.sync(),{code:'LIBRARY_UNAVAILABLE'});
  r=await catalog.query('asset_listar',own);
  assert.deepEqual([r.rev,r.fresh,r.reason],[rev,false,'LIBRARY_OFFLINE']);
  assert.deepEqual(await all(catalog,own),before);
  await rename(library+'-fora',library);
  await catalog.sync();
  assert.equal((await catalog.query('asset_listar',own)).fresh,true);
  // Revisão danificada: usa a anterior, avisa e reconstrói na próxima sincronização.
  await file(library,P+'2d/assets/tres.png',png);await catalog.sync();
  const {current:entry}=JSON.parse(await readFile(join(catalog.dir,'atual.json'),'utf8'));
  await writeFile(join(catalog.dir,entry.file),'{"quebrado":');
  const fresh=createCatalog(options);
  assert.equal((await fresh.query('asset_listar',own)).reason,'INDEX_DAMAGED');
  await fresh.sync();
  assert.deepEqual((await fresh.query('asset_buscar',{...own,any:['tres'],requireFresh:true})).items.map(i=>i.name),['tres']);
  // Sincronização antiga demais também é incerta.
  assert.equal((await createCatalog({...options,maxAge:0}).status()).reason,'SYNC_OLD');
});

test('CAT-03 observador, perda de eventos e conteúdo trocado com a mesma data',{timeout:60000},async t=>{
  const {library,home}=await setup(t,'CAT');
  await acervo(library);
  const catalog=createCatalog({library,home}),errors=[];
  const watcher=catalog.watch({debounce:100,interval:600000,onError:e=>errors.push(e.message)});
  try{
    await watcher.ready;
    const seen=async term=>{for(let i=0;i<100;i++,await delay(100)){const r=await catalog.query('asset_buscar',{...own,any:[term]});if(r.items.length&&r.fresh)return true;}return false;};
    await file(library,P+'2d/assets/viva.png',png);
    assert.ok(await seen('viva'));
    await watcher.idle();
    watcher.lose();
    for(let i=0;i<50&&(await catalog.status()).reason!=='EVENTS_LOST';i++)await delay(5);
    await file(library,P+'2d/assets/perdida.png',png);
    assert.ok(await seen('perdida'));
    assert.equal((await catalog.status()).reason,null);
    await watcher.idle();
    // Mesmo tamanho e mesma data de modificação, com outro conteúdo.
    const target=join(library,P+'2d/assets/viva.png'),{mtime}=await stat(target);
    const digest=async()=>{const [{id}]=(await catalog.query('asset_buscar',{...own,any:['viva']})).items;return (await catalog.query('asset_detalhar',{...own,ids:[id],fields:['digest']})).items[0].digest;};
    const before=await digest(),changed=Buffer.from(png);changed[23]=33;
    await writeFile(target,changed);await utimes(target,mtime,mtime);
    await catalog.sync({verify:true});
    assert.notEqual(await digest(),before);
  }finally{await watcher.close();}
  assert.deepEqual(errors,[]);
});

test('CAT-04 links, escopo cruzado, entrada inválida e dados privados',async t=>{
  const {run,library,home}=await setup(t,'CAT');
  await acervo(library);
  await file(run.env.FORJA_TEST_GAME,'fora.png',png);
  await symlink(run.env.FORJA_TEST_GAME,join(library,'Textures/atalho'),'junction');
  try{
    const catalog=createCatalog({library,home});
    assert.equal((await catalog.sync()).skipped.links,1);
    const common=await all(catalog,{scope:'common'});
    assert.ok(!common.some(i=>i.name==='fora'));
    const other=(await all(catalog,{projectId:'outro'}))[0].id;
    assert.deepEqual((await catalog.query('asset_detalhar',{...own,ids:[other,'a_inexistente']})).items,[{id:other,code:'NOT_FOUND'},{id:'a_inexistente',code:'NOT_FOUND'}]);
    assert.equal((await catalog.query('asset_detalhar',{...own,ids:[common[0].id]})).items[0].code,'NOT_FOUND');
    for(const [tool,args] of [['asset_listar',{}],['asset_listar',{...own,scope:'common'}],['asset_listar',{...own,limit:31}],['asset_listar',{...own,sql:'1'}],
      ['asset_listar',{projectId:'../x'}],['asset_buscar',{...own,any:[]}],['asset_buscar',{...own,any:['a','b','c','d','e','f']}],['asset_detalhar',{...own,ids:[other,other]}],['outra',{}]])
      await assert.rejects(catalog.query(tool,args),{code:'INVALID_INPUT'});
    await assert.rejects(catalog.notify({owner:'jogo',to:'../fora.png'}),{code:'INVALID_INPUT'});
    // Nem o índice guarda prompt, código, chave, perfil ou caminho da máquina.
    const pointer=JSON.parse(await readFile(join(catalog.dir,'atual.json'),'utf8'));
    const stored=await readFile(join(catalog.dir,pointer.current.file),'utf8');
    for(const secret of ['texto secreto','segredo_no_codigo','CHAVE','perfil.md',JSON.stringify(library).slice(1,-1),'base64'])assert.ok(!stored.includes(secret),secret);
  }finally{await unlink(join(library,'Textures/atalho'));}
});

test('CAT-05 quatro ferramentas pelo MCP, sem painel',{timeout:60000},async t=>{
  const {run,library,home}=await setup(t,'CAT');
  await acervo(library);
  const {client,call,data}=await connect(t,run);
  const tools=Object.fromEntries((await client.listTools()).tools.map(x=>[x.name,x]));
  for(const name of ['projeto_listar','asset_listar','asset_buscar','asset_detalhar']){
    assert.equal(tools[name].annotations.readOnlyHint,true);
    assert.equal(tools[name].inputSchema.additionalProperties,false);
  }
  const failure=async(name,args)=>{const r=await call(name,args);assert.equal(r.isError,true);return r.structuredContent;};
  assert.deepEqual(await failure('projeto_listar',{}),{v:1,code:'INDEX_UNAVAILABLE',retryable:true});
  const catalog=createCatalog({library,home});await catalog.sync();
  // Sequência do contrato: projeto, busca por X ou Y e detalhe.
  const project=(await data('projeto_listar',{q:'jogo',limit:2})).items[0].projectId;
  const found=await data('asset_buscar',{projectId:project,any:['guerreiro','breu'],limit:4});
  assert.deepEqual(found.items.map(i=>i.name),['breu','guerreiro']);
  assert.equal(found.fresh,true);
  const detail=await data('asset_detalhar',{projectId:project,ids:found.items.map(i=>i.id),fields:['main','license']});
  assert.deepEqual(detail.items.map(i=>[i.main,i.license]),[['2d/assets/ia/breu.png',null],['3d/assets/guerreiro/model.bbmodel',null]]);
  const raw=await call('asset_listar',{projectId:project,limit:1});
  assert.equal(raw.content[0].text,'1 resultado(s) · revisão 1');
  for(const args of [{projectId:project,extra:1},{},{projectId:project,scope:'common'},undefined])assert.equal((await failure('asset_listar',args)).code,'INVALID_INPUT');
  await file(library,'Models/novo.glb','novo');await catalog.sync();
  assert.deepEqual(await failure('asset_listar',{projectId:project,limit:1,cursor:raw.structuredContent.next}),{v:1,code:'CURSOR_STALE',retryable:true,rev:2});
  // Muitos arquivos em uma peça continuam por filesCursor, sem repetir.
  for(let i=0;i<25;i++)await file(library,P+'audio/assets/tema/tema__c'+i+'.ogg','c'+i);
  await catalog.sync();
  const tema=(await data('asset_buscar',{projectId:project,any:['tema']})).items[0].id;
  const paths=[];let filesCursor;
  do{const row=(await data('asset_detalhar',{projectId:project,ids:[tema],fields:['files'],...(filesCursor?{filesCursor}:{})})).items[0];
    assert.ok(row.files.length<=10);paths.push(...row.files.map(f=>f.path));filesCursor=row.nextFiles;}while(filesCursor);
  assert.deepEqual([paths.length,new Set(paths).size],[29,29]);
  await rename(library,library+'-fora');
  try{
    await assert.rejects(catalog.sync(),{code:'LIBRARY_UNAVAILABLE'});
    const offline=await data('asset_listar',{projectId:project});
    assert.deepEqual([offline.fresh,offline.reason],[false,'LIBRARY_OFFLINE']);
    assert.equal((await failure('asset_listar',{projectId:project,requireFresh:true})).code,'INDEX_STALE');
  }finally{await rename(library+'-fora',library);}
});
