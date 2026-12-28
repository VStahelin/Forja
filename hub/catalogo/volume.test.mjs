import test from 'node:test';
import assert from 'node:assert/strict';
import {cpus} from 'node:os';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createCatalog} from './store.mjs';
import {connect,setup} from './apoio.mjs';

// Registra toda operação de arquivo do servidor que toque o acervo.
const spy=`import fs from 'node:fs';import {syncBuiltinESMExports} from 'node:module';import {resolve} from 'node:path';
const log=process.env.CAT_SPY,root=resolve(process.env.ASSET_LIBRARY_ROOT).toLowerCase(),append=fs.appendFileSync;
for(const target of [fs,fs.promises])for(const name of Object.keys(target)){
  const original=target[name];
  if(typeof original!=='function'||/^[A-Z_]/.test(name))continue;
  target[name]=Object.assign(function(...args){
    if(typeof args[0]==='string'&&resolve(args[0]).toLowerCase().startsWith(root))append(log,name+' '+args[0]+'\\n');
    return original.apply(this,args);
  },original);
}
syncBuiltinESMExports();
fs.existsSync(process.env.ASSET_LIBRARY_ROOT);append(log,'pronto\\n');`;

test('CAT-06 20 mil arquivos, consultas quentes sem tocar o acervo',{timeout:150000},async t=>{
  const {run,library,home}=await setup(t,'CAT-06');
  let total=0;
  await Promise.all(Array.from({length:200},async(_,d)=>{
    const dir=join(library,d<150?'generated/projects/projeto-'+d%5+'/2d/assets/lote'+d:'Textures/pacote'+d);
    await mkdir(dir,{recursive:true});
    for(let i=0;i<100;i++){await writeFile(join(dir,`peca_${d%2?'guerreiro':'breu'}_${d}_${i}.png`),d+'-'+i);total++;}
  }));
  assert.equal(total,20000);
  const catalog=createCatalog({library,home});
  let start=performance.now();
  const built=await catalog.sync();
  const build=performance.now()-start;
  assert.equal(built.assets,20000);
  start=performance.now();
  assert.equal((await catalog.sync()).changed,false);
  const idle=performance.now()-start;
  const preload=join(run.dir,'espiao.mjs'),log=join(run.dir,'espiao.log');
  await writeFile(preload,spy);
  const {call}=await connect(t,run,{env:{CAT_SPY:log},args:['--import',pathToFileURL(preload).href]});
  const queries=[
    ['projeto_listar',{q:'projeto'}],
    ['asset_listar',{projectId:'projeto-1',kind:'image',limit:30}],
    ['asset_buscar',{projectId:'projeto-2',any:['guerreiro','breu'],limit:30}],
    ['asset_buscar',{projectId:'projeto-3',includeCommon:true,any:['pacote','breu 150'],limit:30}],
  ];
  const id=(await call('asset_listar',{projectId:'projeto-1',limit:1})).structuredContent.items[0].id;
  queries.push(['asset_detalhar',{projectId:'projeto-1',ids:[id],fields:['main','files','tags','license']}]);
  for(const q of queries)await call(...q);
  const warm=(await readFile(log,'utf8')).split('\n').filter(Boolean);
  assert.ok(warm[0].startsWith('existsSync')&&warm.includes('pronto'),'O registro precisa funcionar');
  const times=[];let bytes=0;
  for(let i=0;i<100;i++){
    const at=performance.now(),r=await call(...queries[i%queries.length]);
    times.push(performance.now()-at);
    assert.ok(!r.isError&&r.structuredContent.items.length>0);
    bytes=Math.max(bytes,Buffer.byteLength(JSON.stringify(r)));
  }
  times.sort((a,b)=>a-b);
  const after=(await readFile(log,'utf8')).split('\n').filter(Boolean);
  assert.deepEqual(after.slice(warm.length),[]);
  console.log('Medição CAT-06',JSON.stringify({maquina:cpus()[0].model.trim(),node:process.version,indexar_ms:Math.round(build),reconferir_ms:Math.round(idle),p50_ms:+times[49].toFixed(2),p95_ms:+times[94].toFixed(2),maior_resposta_bytes:bytes}));
  assert.ok(times[94]<=150,'p95 '+times[94]);
  assert.ok(bytes<=16*1024,'bytes '+bytes);
});
