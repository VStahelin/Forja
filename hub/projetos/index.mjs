import {randomUUID} from 'node:crypto';
import {readFile, readdir} from 'node:fs/promises';
import {join} from 'node:path';
import {posix} from 'node:path';
import {lugar,proprio} from '../ambiente.mjs';
import {relations} from './inventario.mjs';
import {hash, fail, segment, checkPath, disjoint, info, rootAt, safe, json, write, put, locked, validateId} from './files.mjs';

const generated='generated/projects';
const engines=['2d','3d','audio'];
const projectRoot=id=>generated+'/'+validateId(id);
const projectFile=id=>projectRoot(id)+'/projeto.json';
const normalize=s=>s.normalize('NFKC').toLowerCase();
const assetPath=id=>{
  if (typeof id!=='string'||!/^a_[a-f0-9-]{36}$/.test(id))fail('INVALID_ASSET','ID de peça inválido.');
  return '.forja/common/'+id+'.json';
};
const conflict=(message)=>fail('CONFLICT',message,409);
function label(value){
  if(typeof value!=='string'||!value.trim()||value.length>120||/[\u0000-\u001f]/.test(value))fail('INVALID_NAME','Nome inválido.');
  return value.trim();
}
function shape(input,keys){
  if(!input||typeof input!=='object'||Array.isArray(input)||Object.keys(input).some(key=>!keys.includes(key)))fail('INVALID_INPUT','Parâmetros inválidos.');
}
function validateEngines(value){
  if(!Array.isArray(value)||value.some(v=>!engines.includes(v))||new Set(value).size!==value.length)fail('INVALID_ENGINES','Lista de geradores inválida.');
  return value;
}
function validRecord(record,id){
  if(!record||record.projectId!==id||record.schema!==1||!['active','archived'].includes(record.state)||
     !Number.isSafeInteger(record.revision)||record.revision<1)conflict('Registro de projeto divergente.');
  validateEngines(record.engines);
  label(record.name);
  if (!Array.isArray(record.aliases??[]))conflict('Aliases inválidos.');
  for (const alias of record.aliases??[])validateId(alias);
  return record;
}
async function dirs(root,folder){
  if(!await rootAt(root))return [];
  const p=await safe(root,folder);
  return await info(p)?readdir(p,{withFileTypes:true}):[];
}

export function createRegistry({library,home,boards:boardDir=join(home,'kanban')}){
  proprio(library);proprio(home);
  disjoint(library,home);
  const base=async()=>{if(!await rootAt(library))fail('OFFLINE','Biblioteca indisponível.',503);};
  async function identity(create){
    await base();
    let data=await json(library,'.forja/library.json');
    if(!data&&create){
      data={schema:1,libraryId:randomUUID()};
      await put(library,'.forja/library.json',data);
    }
    if(!data)return null;
    if(data.schema!==1||typeof data.libraryId!=='string'||!/^[a-z0-9_-]{1,100}$/i.test(data.libraryId))conflict('Identidade da biblioteca inválida.');
    const binding='bibliotecas/'+data.libraryId+'.json';
    const owner=await json(home,binding);
    const place=lugar(library,home);
    if(owner&&![place,library].includes(owner.root))conflict('Esta identidade já pertence a outra biblioteca.');
    if(!owner&&create)await put(home,binding,{root:place});
    return data.libraryId;
  }

  async function inspect(id,exists,hasBoard,libraryId){
    const dir=projectRoot(id);
    const record=exists?await json(library,projectFile(id)):null;
    const manifest=exists?await json(library,dir+'/3d/project.json'):null;
    if(manifest&&manifest.id!==id)conflict('Manifesto 3D divergente.');
    const available=[];
    if(exists){
      if((await info(await safe(library,dir+'/2d/source/_theme.ts')))?.isFile())available.push('2d');
      if(manifest)available.push('3d');
      if((await info(await safe(library,dir+'/audio/source')))?.isDirectory())available.push('audio');
    }
    const board=hasBoard?await json(home,'associacoes/'+id+'.json'):null;
    if(board&&board.libraryId!==libraryId)conflict('Quadro associado a outra biblioteca.');
    const found=record?validRecord(record,id):{schema:1,projectId:id,name:id,revision:0,state:exists?'legacy':'planning',engines:available,aliases:[]};
    return {...found,available,hasBoard,libraryId};
  }

  async function list(){
    const libraryId=await identity(false);
    const folders=await dirs(library,generated);
    const boards=(await readdir(boardDir,{withFileTypes:true}).catch(e=>{if(e.code==='ENOENT')return [];throw e;})).filter(f=>f.isFile()&&/^[a-z0-9][a-z0-9_-]{0,79}\.json$/.test(f.name)).map(f=>f.name.slice(0,-5));
    const ids=new Set(boards);
    const collisions=new Set();
    for(const f of folders){
      const id=normalize(f.name);
      if(!/^[a-z0-9][a-z0-9_-]{0,79}$/.test(id))continue;
      if(f.name!==id||!f.isDirectory())collisions.add(id);
      ids.add(id);
    }
    const result=[];
    for(const id of [...ids].sort()){
      try{
        if(collisions.has(id))conflict('Colisão de identificadores.');
        result.push(await inspect(id,folders.some(f=>f.name===id),boards.includes(id),libraryId));
      }catch(error){
        if(!error.status)throw error;
        result.push({schema:1,projectId:id,name:id,state:'conflict',revision:0,engines:[],available:[],reason:error.code});
      }
    }
    const aliases=new Map();
    for(const item of result){
      for(const key of [item.projectId,...(item.aliases??[])]){
        if(aliases.has(key)){
          const other=aliases.get(key);
          item.state=other.state='conflict';
          item.reason=other.reason='AMBIGUOUS_ALIAS';
        }else aliases.set(key,item);
      }
    }
    return result;
  }
  async function get(id){
    validateId(id);
    const item=(await list()).find(r=>r.projectId===id);
    if(!item)fail('NOT_FOUND','Projeto inexistente.',404);
    return item;
  }
  async function assertWritable(id){
    const item=await get(id);
    if(!['active','legacy'].includes(item.state))conflict('Projeto indisponível para escrita.');
    return item;
  }
  async function transact(action){
    await base();
    return locked(library,'.forja/registro.lock',async()=>{
      const libraryId=await identity(true);
      return action(libraryId);
    });
  }

  // O log é externo e registra apenas parâmetros de controle e resultado da operação.
  async function mutate(id,input,create,linkDir=null){
    validateId(id);
    if(input.operationId!==undefined&&(typeof input.operationId!=='string'||!/^[\w-]{1,100}$/.test(input.operationId)))fail('INVALID_OPERATION','Operação inválida.');
    const fingerprint=hash(JSON.stringify([id,create,linkDir,Object.keys(input).sort().map(k=>[k,input[k]])]));
    return transact(async libraryId=>{
      const opFile='operacoes/'+libraryId+'/'+input.operationId+'.json';
      if(input.operationId){
        const last=await json(home,opFile);
        if(last){
          if(last.fingerprint!==fingerprint)conflict('Identificador reutilizado por outro pedido.');
          return last.record;
        }
      }
      const records=await list();
      const current=records.find(r=>r.projectId===id);
      if(records.some(r=>r.aliases?.includes(id)))conflict('ID reservado por alias.');
      if(create&&current&&current.state!=='planning')conflict('ID já existente.');
      if(!create&&!current)fail('NOT_FOUND','Projeto inexistente.',404);
      if(current?.state==='conflict')conflict('Corrija o conflito antes de alterar o registro.');
      if(!create&&(!Number.isSafeInteger(input.revision)||input.revision!==current.revision))conflict('O projeto mudou. Atualize o registro.');
      if(current?.state==='archived'&&input.state!=='active')conflict('Restaure o projeto antes de editar.');
      const record=validRecord({
        schema:1,projectId:id,name:label(input.name??current?.name??id),revision:(current?.revision??0)+1,
        state:input.state??'active',engines:input.engines??current?.engines??[],aliases:current?.aliases??[],
      },id);
      if(current?.hasBoard){
        const owner='associacoes/'+id+'.json';
        const previous=await json(home,owner);
        if(!previous)await put(home,owner,{libraryId,projectId:id});
        else if(previous.libraryId!==libraryId)conflict('O quadro já pertence a outra biblioteca.');
      }
      const pointer='vinculos/'+libraryId+'/'+id+'.json';
      if(linkDir){
        const target=await rootAt(linkDir);
        if(!target)fail('INVALID_GAME','Pasta de jogo inexistente.',404);
        disjoint(library,home,target);
        await put(home,pointer,{projectId:id,dir:target,revision:record.revision},true);
      }else if(current?.state==='archived'){
        const bound=await json(home,pointer);
        if(bound&&!await rootAt(bound.dir))conflict('Pasta do jogo indisponível.');
      }
      await put(library,projectFile(id),record,Boolean(current?.revision));
      const stored=await get(id);
      if(input.operationId)await put(home,opFile,{fingerprint,record:stored});
      return stored;
    });
  }
  async function create(input){
    shape(input,['projectId','name','operationId']);
    return mutate(input.projectId,input,true);
  }
  async function update(id,input){
    shape(input,['name','engines','revision','state','operationId']);
    return mutate(id,input,false);
  }
  async function link(id,input){
    shape(input,['revision','dir','operationId']);
    if(typeof input.dir!=='string'||!input.dir)fail('INVALID_GAME','Pasta de jogo inválida.');
    disjoint(library,home,input.dir);
    return mutate(id,input,false,input.dir);
  }

  // Um glTF só entra depois dos arquivos que ele usa, para nunca publicar uma peça quebrada.
  async function dependencies(path,bytes){
    if(posix.extname(path).toLowerCase()!=='.gltf')return;
    const {refs,issues}=relations(path,bytes);
    if(issues.length)fail(issues[0],'Referência externa ou inválida no modelo.',409);
    for(const ref of refs){
      checkPath(ref);
      if(!(await info(await safe(library,ref)))?.isFile())fail('MISSING_DEPENDENCY','Importe antes a dependência '+posix.basename(ref)+'.',409);
    }
  }
  async function publish({projectId,scope,category,path,bytes,license=null},origin){
    if(scope==='common'?projectId!==undefined:scope!==undefined||!projectId)fail('INVALID_SCOPE','Escolha um projeto ou escopo comum.');
    segment(category);
    if(['generated','temp','node_modules'].includes(normalize(category)))fail('INVALID_CATEGORY','Categoria reservada.');
    checkPath(path);
    if(!Buffer.isBuffer(bytes)||!bytes.length)fail('INVALID_BYTES','Forneça o arquivo em bytes.');
    if(license!==null)license=label(license);
    if(projectId)await assertWritable(projectId);
    const rel=(projectId?'imports/':'')+category+'/'+path;
    const dir=projectId?projectRoot(projectId)+'/':'';
    const assetId='a_'+randomUUID();
    const record={schema:1,assetId,projectId:projectId??null,path:rel,version:1,digest:hash(bytes),license,...(origin?{origin}:{})};
    const receipt=projectId?dir+'catalogo/'+assetId+'.json':assetPath(assetId);
    await safe(library,receipt);
    await dependencies(dir+rel,bytes);
    await write(library,dir+rel,bytes);
    await put(library,receipt,record);
    return record;
  }
  async function importFile(input){
    shape(input,['projectId','scope','category','path','bytes','license']);
    return transact(()=>publish(input));
  }
  async function useCommon(id,input,copy){
    shape(input,['assetId']);
    return transact(async()=>{
      await assertWritable(id);
      const file=await json(library,assetPath(input.assetId));
      if(!file||file.assetId!==input.assetId||file.projectId!==null)fail('NOT_FOUND','Arquivo comum inexistente.',404);
      const [category,...parts]=checkPath(file.path).split('/');
      if(['generated','temp','node_modules'].includes(normalize(category)))fail('INVALID_CATEGORY','Categoria reservada.');
      const bytes=await readFile(await safe(library,file.path));
      if(hash(bytes)!==file.digest)conflict('O arquivo comum mudou.');
      const {assetId,version,digest,license}=file;
      await dependencies(file.path,bytes);
      if(copy)return publish({projectId:id,category,path:parts.join('/'),bytes,license},{assetId,version,digest});
      const record={schema:1,projectId:id,assetId,version,digest,license};
      const pointer=projectRoot(id)+'/catalogo/referencias/'+assetId+'.json';
      const found=await json(library,pointer);
      if(found&&found.digest!==digest)conflict('Versão da referência divergente.');
      if(!found)await put(library,pointer,record);
      return record;
    });
  }
  return {list,get,assertWritable,create,update,link,importFile,
    reference:(id,input)=>useCommon(id,input,false),
    copyCommon:(id,input)=>useCommon(id,input,true),
  };
}
