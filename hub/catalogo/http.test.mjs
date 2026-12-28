import test from 'node:test';
import assert from 'node:assert/strict';
import {painel,sessao} from '../runtime/apoio.mjs';
import {connect,file} from './apoio.mjs';
import {comparar} from './comparar.mjs';
import {createCatalog} from './store.mjs';

const P='generated/projects/jogo/';
const antigos={
  'Models/kit/caixa.glb':'glb','Models/kit/cena.gltf':JSON.stringify({buffers:[{uri:'cena.bin'}],images:[{uri:'pedra.png'}]}),
  'Models/kit/cena.bin':'bin','Models/kit/pedra.png':'png','Models/kit/pedra.png.bak':'bak','Sounds/clique.wav':'wav','FX/fogo_4x4.png':'png','Textures/LICENCA.txt':'CC0',
  [P+'2d/assets/icones/chave.png']:'png',[P+'2d/assets/ia/breu.png']:'png',[P+'2d/assets/ia/breu.json']:'{"licenca":"própria"}',
  [P+'3d/assets/caixa/model.bbmodel']:'{}',[P+'3d/assets/caixa/texture.png']:'png',[P+'3d/assets/caixa/caixa.glb']:'glb',
  [P+'audio/assets/tema/tema.ogg']:'ogg',[P+'audio/assets/tema/tema.json']:'{}',[P+'audio/assets/tema/tema.mid']:'mid',
  'generated/projects/outro/2d/assets/porta.png':'png',[P+'imports/Textures/ref.png']:'png',
};
const soNoIndice={
  [P+'2d/source/icones/chave.ts']:'ts',[P+'2d/source/_theme.ts']:'ts',[P+'3d/scripts/caixa/generate_model.py']:'py',[P+'audio/source/tema.py']:'py',
  [P+'3d/project.json']:JSON.stringify({id:'jogo',assets:{caixa:{model:'assets/caixa/model.bbmodel',scripts:'scripts/caixa',variants:{a:{path:'assets/caixa/texture.png'}}}}}),
};

test('CAT-07 consultas por HTTP iguais às do MCP e à leitura antiga',{timeout:90000},async t=>{
  const run=await sessao(t,'CAT');
  for(const [path,value] of Object.entries({...antigos,...soNoIndice}))await file(run.library,path,value);
  for(let i=0;i<33;i++)await file(run.library,P+'audio/assets/tema/tema__c'+i+'.ogg','c'+i);
  for(let i=0;i<41;i++)await file(run.library,'Textures/pedra_'+String(i).padStart(2,'0')+'.png','p'+i);
  const catalogo=createCatalog({library:run.library,home:run.env.FORJA_CATALOG_HOME});
  await catalogo.sync();
  const http=await painel(run),{data}=await connect(t,run);
  const ler=async path=>{const r=await http('GET',path);assert.equal(r.status,200,path+JSON.stringify(r.body));return r.body;};
  assert.equal((await ler('/api/v1/catalog')).available,true);

  // Mesma resposta nas duas entradas.
  for(const [path,tool,input] of [
    ['/api/v1/assets?projectId=jogo&limit=3','asset_listar',{projectId:'jogo',limit:3}],
    ['/api/v1/assets?projectId=jogo&includeCommon=true&kind=image','asset_listar',{projectId:'jogo',includeCommon:true,kind:'image'}],
    ['/api/v1/assets?scope=common&any=caixa&any=clique','asset_buscar',{scope:'common',any:['caixa','clique']}],
  ])assert.deepEqual((await ler(path)).items,(await data(tool,input)).items);
  const chave=(await ler('/api/v1/assets?projectId=jogo&any=chave')).items[0];
  const [ficha]=(await ler('/api/v1/assets/details?projectId=jogo&fields=files&fields=main&id='+chave.id)).items;
  assert.deepEqual([ficha.main,ficha.files.map(f=>f.role)],['2d/assets/icones/chave.png',['main','source']]);

  // Paginação sem repetir nem pular. Mudança no índice invalida o cursor.
  const vistos=[];let cursor=null,pagina;
  do{pagina=await ler('/api/v1/assets?scope=common&format=png&limit=7'+(cursor?'&cursor='+cursor:''));vistos.push(...pagina.items.map(i=>i.name));cursor=pagina.next;}while(cursor);
  assert.equal(vistos.length,new Set(vistos).size);
  assert.deepEqual(vistos.filter(n=>n.startsWith('pedra_')).length,41);
  const {next}=await ler('/api/v1/assets?scope=common&limit=7');

  // Todos os arquivos da leitura antiga aparecem, com o mesmo dono e tamanho.
  const result=await comparar(ler);
  assert.deepEqual([result.faltam,result.divergentes,result.repetidos],[[],[],[]]);
  assert.equal(result.arquivos,Object.keys(antigos).length+33+41);
  assert.equal(result.papeis.layer,33);
  assert.deepEqual(result.extras.map(e=>e.path),Object.keys(soNoIndice).filter(p=>!/_theme|project\.json/.test(p)).sort());

  for(const [query,status] of [['?projectId=jogo&scope=common',400],['',400],['?projectId=jogo&limit=0',400],['?projectId=jogo&limit=x',400],['?projectId=jogo&x=1',400],
    ['?projectId=jogo&includeCommon=1',400],['?projectId=../x',400],['?projectId=jogo&projectId=outro',400],['?scope=common&cursor=a.b',409]])
    assert.equal((await http('GET','/api/v1/assets'+query)).status,status,query);
  assert.equal((await http('POST','/api/v1/assets',{})).status,405);
  await file(run.library,'Models/novo.glb','novo');await catalogo.sync();
  assert.equal((await http('GET','/api/v1/assets?scope=common&limit=7&cursor='+next)).body.code,'CURSOR_STALE');
});
