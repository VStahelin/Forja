// Índice persistente do catálogo. Consultas leem só a última revisão completa e nunca abrem o acervo.
// <casa>/<chave>/ guarda atual.json (ponteiro), rev-N.json, identidade.json, estado.json e eventos/.
import {randomBytes,randomUUID} from 'node:crypto';
import {watch as observe} from 'node:fs';
import {lstat,mkdir,open,readFile,readdir,realpath,rename,rm} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';
import lockfile from 'proper-lockfile';
import {catalogoHome,lugar,proprio} from '../ambiente.mjs';
import {error,parse,prepare,querySnapshot} from './contract.mjs';
import {hash,safePath,scan} from './scan.mjs';

const none=e=>{if(e.code!=='ENOENT')throw e;return null;};
const owned=v=>v===null||(typeof v==='string'&&/^[a-z0-9][a-z0-9_-]{0,79}$/.test(v));
const minute=60000;

async function save(path,text){
  const stage=path+'.'+randomUUID()+'.tmp',file=await open(stage,'wx');
  try{await file.writeFile(text);await file.sync();}finally{await file.close();}
  try{
    // Antivírus e leitores podem segurar o destino por instantes no Windows.
    for(let i=0;;i++)try{await rename(stage,path);break;}catch(e){if(i>20||!['EPERM','EACCES','EBUSY'].includes(e.code))throw e;await delay(25);}
  }finally{await rm(stage,{force:true});}
}
const load=async path=>{const text=await readFile(path,'utf8').catch(none);return text===null?null:JSON.parse(text);};

export function createCatalog({library,home=catalogoHome(),maxAge=15*minute,stale=20000}){
  const root=resolve(library),place=lugar(library,proprio(home)),dir=join(home,hash(process.platform==='win32'?place.toLowerCase():place).slice(0,24)),events=join(dir,'eventos');
  const at=name=>join(dir,name);
  let cached=null;

  async function version(entry){
    if(!entry||!/^rev-\d+-[a-f0-9]{8}\.json$/.test(entry.file))return null;
    const text=await readFile(at(entry.file),'utf8').catch(none);
    return text!==null&&hash(text)===entry.digest?JSON.parse(text):null;
  }
  // Última revisão íntegra. Se a atual estiver danificada, usa a anterior e avisa.
  async function current(){
    const text=await readFile(at('atual.json'),'utf8').catch(none);
    if(text===null)return null;
    if(cached?.pointer===text)return cached;
    let pointer;
    try{pointer=JSON.parse(text);}catch{return null;}
    const main=await version(pointer.current),snapshot=main??await version(pointer.previous);
    if(!snapshot)return null;
    return cached={pointer:text,entries:pointer,snapshot:prepare(snapshot),damaged:!main};
  }
  const pendingEvents=async()=>(await readdir(events).catch(none)??[]).filter(n=>/^[\w-]{1,100}\.json$/.test(n)).sort();

  async function status(){
    const found=await current().catch(e=>{if(e.code==='LIBRARY_CONFLICT')return null;throw e;});
    if(!found)return {available:false,rev:null,syncedAt:null,reason:'INDEX_UNAVAILABLE'};
    const state=await load(at('estado.json')).catch(()=>({reason:'STATE_UNREADABLE'}));
    const syncedAt=state?.syncedAt??found.snapshot.syncedAt;
    const reason=found.damaged?'INDEX_DAMAGED':state?.reason??((await pendingEvents()).length?'PENDING_CHANGES'
      :Date.now()-Date.parse(syncedAt)>maxAge?'SYNC_OLD':null);
    return {available:true,rev:found.snapshot.rev,syncedAt,reason,found};
  }
  async function query(tool,args){
    const a=parse(tool,args??{}),s=await status();
    if(!s.available)throw error('INDEX_UNAVAILABLE');
    return querySnapshot({...s.found.snapshot,syncedAt:s.syncedAt},tool,a,s.reason);
  }

  // Medidas de cada arquivo, com o tamanho de quando foi lido: [bytes, largura, altura, segundos].
  async function medidas(){
    const s=await status();
    if(!s.available)throw error('INDEX_UNAVAILABLE');
    const itens={};
    for(const {asset} of s.found.snapshot.rows)for(const f of asset.files)
      if(f.dimensions||f.duration)itens[(asset.owner?'generated/projects/'+asset.owner+'/':'')+f.path]=[f.size,f.dimensions?.[0]??0,f.dimensions?.[1]??0,f.duration??0];
    return {rev:s.rev,itens};
  }

  // Intenção durável de uma escrita. Repetir o mesmo id não tem efeito.
  async function notify({id=randomUUID(),owner=null,from=null,to=null}={}){
    if(!/^[\w-]{1,100}$/.test(id)||!owned(owner)||[from,to].some(p=>p!==null&&!safePath(p)))throw error('INVALID_INPUT');
    await mkdir(events,{recursive:true});
    if(await lstat(join(events,id+'.json')).catch(none))return id;
    await save(join(events,id+'.json'),JSON.stringify({id,owner,from,to,at:Date.now()}));
    return id;
  }
  async function mark(reason){
    const old=await load(at('estado.json')).catch(()=>null);
    await save(at('estado.json'),JSON.stringify({...old,reason}));
  }

  async function sync({verify=false,hook}={}){
    await mkdir(events,{recursive:true});
    let release;
    try{release=await lockfile.lock(dir,{lockfilePath:at('indice.lock'),stale,update:Math.floor(stale/4),retries:{retries:20,minTimeout:100,maxTimeout:250}});}
    catch(e){if(e.code==='ELOCKED')throw error('BUSY');throw e;}
    try{return await update(verify,hook);}finally{await release().catch(e=>{if(e.code!=='ERELEASED'&&e.code!=='ENOTACQUIRED')throw e;});}
  }
  async function update(verify,hook){
    const found=await current().catch(()=>null),prior=found?.snapshot??null;
    const identity=await load(at('identidade.json')).catch(()=>null)??{};
    const files=await pendingEvents(),pending=[];
    for(const name of files){
      const e=await load(join(events,name)).catch(()=>null);
      if(e&&owned(e.owner))pending.push({name,...e});
    }
    pending.sort((a,b)=>a.at-b.at||(a.name<b.name?-1:1));
    // Renomeio externo já percebido e agora confirmado por um evento.
    const aliases=new Map(identity.aliases??prior?.aliases??[]),key=(o,p)=>JSON.stringify([o,p]);
    let renames=prior?.renames??[];
    for(const e of pending){
      const match=renames.find(r=>r.owner===e.owner&&r.from===e.from&&r.to===e.to);
      if(match){aliases.set(key(e.owner,e.to),match.id);renames=renames.filter(r=>r!==match);}
    }
    const base={...(prior??{assets:[]}),namespace:identity.namespace??prior?.namespace,libraryId:identity.libraryId??prior?.libraryId,aliases:[...aliases],place};
    let result;
    try{
      const real=await realpath(root).catch(none);
      if(!real)throw error('LIBRARY_UNAVAILABLE');
      for(let i=0;;i++)try{result=await scan(real,base,pending,verify);break;}catch(e){
        // Um arquivo mudou no meio da leitura. Tenta de novo antes de declarar indisponível.
        if(i>=4||!['LIBRARY_UNAVAILABLE','ENOENT','EBUSY'].includes(e.code))throw e;
        await delay(150*(i+1));
      }
      if(!result.files&&prior?.assets.length)throw error('LIBRARY_UNAVAILABLE');
    }catch(e){
      await mark(e.code==='LIBRARY_CONFLICT'?'LIBRARY_CONFLICT':'LIBRARY_OFFLINE');
      throw e.code==='LIBRARY_CONFLICT'?e:error('LIBRARY_UNAVAILABLE',prior?.rev);
    }
    // Peça que sumiu e outra igual que surgiu, sem evento: pode ser renomeio. Fica pendente até alguém confirmar.
    const now=new Set(result.assets.map(a=>key(a.owner,a.main))),before=new Set((prior?.assets??[]).map(a=>key(a.owner,a.main)));
    const live=new Set(result.assets.map(a=>a.id));
    renames=renames.filter(r=>now.has(key(r.owner,r.to))&&!now.has(key(r.owner,r.from)));
    for(const lost of prior?.assets??[])if(!live.has(lost.id)&&!now.has(key(lost.owner,lost.main)))
      for(const a of result.assets)if(a.owner===lost.owner&&a.digest===lost.digest&&!before.has(key(a.owner,a.main)))
        renames.push({owner:a.owner,from:lost.main,to:a.main,id:lost.id});
    const doubtful=new Set(renames.map(r=>key(r.owner,r.to)));
    for(const a of result.assets)if(doubtful.has(key(a.owner,a.main))&&a.status==='ready')a.status='pending';

    const syncedAt=new Date().toISOString();
    const content=hash(JSON.stringify([result.projects,result.libraryId,renames,result.assets.map(a=>({...a,files:a.files.map(({stamp,...f})=>f)}))]));
    const changed=!prior||found.damaged||content!==prior.content;
    const rev=(prior?.rev??identity.rev??0)+(changed?1:0);
    // Identidades vêm antes da revisão: nenhuma consulta vê um ID que uma reconstrução perderia.
    const secret=identity.secret??randomBytes(24).toString('hex');
    await save(at('identidade.json'),JSON.stringify({schema:1,namespace:result.namespace,libraryId:result.libraryId,aliases:result.aliases,secret,rev}));
    const text=JSON.stringify({schema:1,...result,renames,rev,syncedAt,content,secret});
    const entry={file:'rev-'+rev+'-'+hash(text).slice(0,8)+'.json',digest:hash(text)};
    await save(at(entry.file),text);
    await hook?.('written');
    const previous=found&&!found.damaged?found.entries.current:found?.entries.previous??null;
    await save(at('atual.json'),JSON.stringify({schema:1,current:entry,previous}));
    await hook?.('switched');
    await save(at('estado.json'),JSON.stringify({reason:null,syncedAt}));
    for(const e of pending)await rm(join(events,e.name),{force:true});
    const keep=new Set([entry.file,previous?.file]);
    for(const name of await readdir(dir))if((/^rev-/.test(name)&&!keep.has(name))||name.endsWith('.tmp'))await rm(at(name),{force:true}).catch(()=>{});
    return {rev,changed,projects:result.projects.length,assets:result.assets.length,files:result.files,skipped:result.skipped,renames:renames.length,syncedAt};
  }

  // Acompanha edições externas. Evento perdido ou erro do observador vira conferência completa do conteúdo.
  function watch({debounce=400,interval=5*minute,verifyEvery=12,onSync=()=>{},onError=()=>{},onEvent=()=>{}}={}){
    let timer=null,running=null,again=false,full=false,closed=false,watcher=null,ticks=0;
    async function run(){
      if(running){again=true;return running;}
      running=(async()=>{
        do{
          again=false;
          const verify=full;full=false;
          try{onSync(await sync({verify}));}catch(e){full||=verify;onError(e);}
        }while(again&&!closed);
      })().finally(()=>{running=null;});
      return running;
    }
    const soon=()=>{if(closed)return;clearTimeout(timer);timer=setTimeout(run,debounce);};
    function attach(){
      if(closed||watcher)return;
      try{
        watcher=observe(root,{recursive:true},(_,name)=>{onEvent(name);if(name===null)full=true;soon();});
        watcher.on('error',lose);
      }catch(e){onError(e);}
    }
    function lose(e){
      onEvent(null);
      watcher?.close();watcher=null;full=true;
      if(e)onError(e);
      if(!closed)mark('EVENTS_LOST').catch(()=>{}).then(soon);
    }
    const periodic=setInterval(()=>{
      if(!watcher){full=true;attach();}
      if(++ticks%verifyEvery===0)full=true;
      soon();
    },interval);
    periodic.unref();
    attach();
    const ready=run();
    return {ready,lose,idle:async()=>{await delay(debounce+50);while(running)await running;},
      close:async()=>{closed=true;clearInterval(periodic);clearTimeout(timer);watcher?.close();await running;}};
  }
  return {dir,query,medidas,status,notify,sync,watch};
}
