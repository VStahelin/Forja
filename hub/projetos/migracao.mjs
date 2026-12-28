// Migração incremental por três vias, com diário, retomada e volta. A origem nunca é gravada.
// Base é o último lote conferido, origem é a instalação em uso e destino é a nova biblioteca.
import {createHash} from 'node:crypto';
import {createReadStream} from 'node:fs';
import {appendFile,copyFile,link,mkdir,open,rename,rmdir,unlink,constants} from 'node:fs/promises';
import {dirname,join,posix} from 'node:path';
import lockfile from 'proper-lockfile';
import {proprio} from '../ambiente.mjs';
import {checkPath,disjoint,fail,hash,info,json,put,rootAt,safe} from './files.mjs';
import {inventory} from './inventario.mjs';

const order=(a,b)=>a<b?-1:a>b?1:0;
const fold=path=>path.normalize('NFKC').toLowerCase();
const writes=['copy','update'];
// Só estas pendências podem ser aceitas por decisão explícita de quem pediu a migração.
const acceptable=['CHECK_LICENSE','REVIEW_BACKUP'];
const conflict=(code,message)=>fail(code,message,409);

async function digestOf(path){
  const st=await info(path);
  if(!st)return null;
  if(!st.isFile())conflict('NOT_A_FILE','O caminho não é um arquivo.');
  const h=createHash('sha256');
  for await(const chunk of createReadStream(path))h.update(chunk);
  return h.digest('hex');
}

export function createMigration({sources,target,state,stale=10000}){
  if(!Array.isArray(sources)||!sources.length)fail('INVALID_ROOT','Informe ao menos uma origem.');
  proprio(target);proprio(state);
  disjoint(target,state,...sources.map(s=>s.root));
  for(const {name,prefix=''} of sources){
    if(typeof name!=='string'||!/^[\w-]+(?:\/[\w-]+)*$/.test(name))fail('INVALID_SOURCE','Nome de origem inválido.');
    if(prefix)checkPath(prefix);
  }
  if(new Set(sources.map(s=>s.name)).size!==sources.length)fail('INVALID_SOURCE','Origens repetidas.');

  const operation=id=>{
    if(typeof id!=='string'||!/^[a-f0-9]{64}$/.test(id))fail('INVALID_OPERATION','Operação inválida.');
    return 'operacoes/'+id+'/';
  };
  const readBase=async()=>(await json(state,'base.json'))??{schema:1,files:{}};

  // Só leitura. O mesmo conteúdo produz o mesmo planId, em qualquer pasta ou data.
  async function plan({accept=[],afterRead}={}){
    if(accept.some(code=>!acceptable.includes(code)))fail('INVALID_INPUT','Esta pendência exige correção, não aceite.');
    const base=await readBase();
    const incoming=new Map(),aliases={},excluded=[],unstable=[];
    for(const source of sources){
      const prefix=source.prefix?source.prefix+'/':'';
      const found=await inventory(source.root,{prefix,afterRead});
      for(const e of found.excluded)excluded.push({source:source.name,...e});
      for(const path of found.unstable)unstable.push({source:source.name,path});
      for(const file of found.files){
        const old=source.name+'/'+file.path.slice(prefix.length);
        if(source.prefix)aliases[old]=file.path;
        const other=incoming.get(file.path);
        if(!other)incoming.set(file.path,{...file,issues:[...file.issues],source:source.name});
        else if(other.digest!==file.digest)other.issues.push('SOURCE_CONFLICT');
      }
    }
    // A referência pode estar em outra origem ou já no destino.
    const current=await inventory(target),there=new Map(current.files.map(f=>[f.path,f]));
    for(const path of current.unstable)unstable.push({source:'destino',path});
    for(const e of current.excluded)excluded.push({source:'destino',...e});
    const folded=new Map(current.files.map(f=>[fold(f.path),f.path])),folders=new Set();
    for(const path of [...there.keys(),...incoming.keys()])for(let d=posix.dirname(path);d!=='.';d=posix.dirname(d))folders.add(fold(d));
    const items=[];
    for(const path of [...new Set([...Object.keys(base.files),...incoming.keys(),...there.keys()])].sort(order)){
      const o=incoming.get(path),d=there.get(path),b=base.files[path]??null;
      const issues=new Set(o?.issues);
      if(o?.refs.every(r=>incoming.has(r)||there.has(r)))issues.delete('MISSING_REFERENCE');
      let action;
      if(!o)action=b?(d?'source-removed':'both-removed'):'target-only';
      else if(!d)action=b?'target-removed':'copy';
      else if(o.digest===d.digest)action='same';
      else if(d.digest===b)action='update';
      else if(o.digest===b)action='target-changed';
      else action='conflict';
      if(o&&!d&&folded.has(fold(path)))issues.add('AMBIGUOUS_PATH');
      if(o&&folders.has(fold(path)))issues.add('PATH_COLLISION');
      if(o)for(let dir=posix.dirname(path);dir!=='.';dir=posix.dirname(dir))if(folded.has(fold(dir)))issues.add('PATH_COLLISION');
      const pending=[...issues].filter(i=>!accept.includes(i)).sort();
      items.push({path,action,source:o?.source??null,digest:o?.digest??null,target:d?.digest??null,base:b,size:o?.size??null,
        owner:(o??d)?.owner??null,role:(o??d)?.role??null,refs:o?.refs??[],issues:[...issues].sort(),
        blocked:writes.includes(action)?pending:[]});
    }
    // Um item parado também segura quem depende dele.
    const stopped=new Set(items.filter(i=>i.blocked.length||['conflict','source-removed','target-removed','target-changed'].includes(i.action)).map(i=>i.path));
    for(const u of unstable)stopped.add(u.path);
    for(let changed=true;changed;){
      changed=false;
      for(const item of items)if(writes.includes(item.action)&&!stopped.has(item.path)&&item.refs.some(r=>stopped.has(r))){
        item.blocked.push('BLOCKED_DEPENDENCY');stopped.add(item.path);changed=true;
      }
    }
    const byDigest=new Map();
    for(const [path,file] of incoming)byDigest.set(file.digest,[...(byDigest.get(file.digest)??[]),path].sort(order));
    // Iguais ficam só no relatório: papéis e licenças podem ser diferentes.
    const duplicates=[...byDigest].filter(([,p])=>p.length>1).map(([digest,paths])=>({digest,paths,roles:paths.map(p=>incoming.get(p).role)})).sort((a,b)=>order(a.digest,b.digest));
    const sort=list=>list.sort((a,b)=>order(a.source+'/'+a.path,b.source+'/'+b.path));
    const body={schema:1,accept:[...accept].sort(),items,aliases:Object.fromEntries(Object.entries(aliases).sort(([a],[b])=>order(a,b))),
      excluded:sort(excluded),unstable:sort(unstable),duplicates};
    const counts={};
    for(const i of items){const k=i.blocked.length?'blocked':i.action;counts[k]=(counts[k]??0)+1;}
    return {...body,counts,planId:hash(JSON.stringify(body))};
  }

  // A troca só pode ser considerada quando não resta nada a copiar, revisar ou reler.
  async function readiness(options){
    const p=await plan(options),reasons=[];
    for(const i of p.items)if(!['same','target-only','both-removed'].includes(i.action))reasons.push({path:i.path,reason:i.blocked[0]??i.action});
    for(const u of p.unstable)reasons.push({path:u.path,reason:'unstable'});
    for(const e of p.excluded)if(['LINK','INVALID_PATH','SPECIAL'].includes(e.reason))reasons.push({path:e.path,reason:e.reason});
    const open=(await pointer())?.planId;
    if(open)reasons.push({path:null,reason:'operation-pending'});
    return {ready:!reasons.length,reasons,planId:p.planId};
  }

  const pointer=()=>json(state,'pendente.json');
  async function exclusive(action){
    if(!await rootAt(target))fail('OFFLINE','Destino indisponível.',503);
    await rootAt(state,true);
    let release;
    try{release=await lockfile.lock(state,{lockfilePath:join(state,'migracao.lock'),stale,update:Math.floor(stale/2),retries:0});}
    catch(e){if(e.code==='ELOCKED')fail('BUSY','Outra migração está em andamento.',423);throw e;}
    try{return await action();}finally{await release();}
  }

  // Copia para um estágio ao lado do destino, confere o hash e só então publica.
  async function publish(from,root,path,expected,previous,stageName){
    const to=await safe(root,path,{parents:true}),stage=join(dirname(to),stageName);
    await unlink(stage).catch(e=>{if(e.code!=='ENOENT')throw e;});
    try{
      await copyFile(from,stage,constants.COPYFILE_EXCL);
      const handle=await open(stage,'r+');
      try{await handle.sync();}finally{await handle.close();}
      if(await digestOf(stage)!==expected)conflict('SOURCE_CHANGED','O arquivo mudou depois do plano: '+path);
      await safe(root,path);
      if(await digestOf(to)!==previous)conflict('TARGET_CHANGED','O destino mudou depois do plano: '+path);
      if(previous!==null)await rename(stage,to);
      else try{await link(stage,to);}catch(e){
        if(e.code==='EEXIST')conflict('TARGET_CHANGED','O destino apareceu depois do plano: '+path);
        if(!['EPERM','ENOTSUP','ENOSYS'].includes(e.code))throw e;
        await copyFile(stage,to,constants.COPYFILE_EXCL);
      }
    }finally{await unlink(stage).catch(e=>{if(e.code!=='ENOENT')throw e;});}
  }
  const note=async(dir,entry)=>appendFile(await safe(state,dir+'diario.jsonl'),JSON.stringify(entry)+'\n',{flush:true});
  const stageOf=(id,n)=>'.forja-migracao-'+id.slice(0,12)+'-'+n;
  const locate=item=>{
    const {root,prefix}=sources.find(s=>s.name===item.source);
    return safe(root,prefix?item.path.slice(prefix.length+1):item.path);
  };

  async function execute(id,hook){
    const dir=operation(id),op=await json(state,dir+'plano.json');
    if(!op||op.planId!==id)conflict('INVALID_OPERATION','Plano da operação ausente ou divergente.');
    const work=op.items.filter(i=>writes.includes(i.action)&&!i.blocked.length);
    // Guarda antes o que será substituído.
    for(const [n,item] of work.entries())if(item.target){
      const saved=dir+'anterior/'+item.path;
      if(await digestOf(await safe(state,saved,{parents:true}))===item.target)continue;
      const now=await safe(target,item.path);
      if(await digestOf(now)!==item.target)conflict('TARGET_CHANGED','O destino mudou depois do plano: '+item.path);
      await publish(now,state,saved,item.target,null,stageOf(id,n));
    }
    for(const [n,item] of work.entries()){
      await hook?.('before',item);
      const place=await safe(target,item.path,{parents:true});
      await unlink(join(dirname(place),stageOf(id,n))).catch(e=>{if(e.code!=='ENOENT')throw e;});
      const now=await digestOf(place);
      if(now===item.digest)continue;
      if(now!==item.target)conflict('TARGET_CHANGED','O destino mudou depois do plano: '+item.path);
      await note(dir,{path:item.path,state:'intent'});
      await publish(await locate(item),target,item.path,item.digest,item.target,stageOf(id,n));
      await hook?.('published',item);
      await note(dir,{path:item.path,state:'done'});
    }
    for(const item of work)if(await digestOf(await safe(target,item.path))!==item.digest)conflict('TARGET_CHANGED','Conferência final divergente: '+item.path);
    const base=await readBase();
    for(const item of op.items)if((writes.includes(item.action)&&!item.blocked.length)||item.action==='same')base.files[item.path]=item.digest;
    await put(state,'base.json',base,true);
    const known=(await json(state,'aliases.json'))??{};
    const done=new Set(Object.keys(base.files));
    await put(state,'aliases.json',{...known,...Object.fromEntries(Object.entries(op.aliases).filter(([,to])=>done.has(to)))},true);
    await put(state,'ultima.json',{planId:id},true);
    await put(state,dir+'resultado.json',{state:'applied',planId:id,published:work.length},true);
    await unlink(await safe(state,'pendente.json'));
    return {planId:id,published:work.length,blocked:op.items.filter(i=>i.blocked.length).map(i=>i.path)};
  }

  async function apply(approved,{hook}={}){
    return exclusive(async()=>{
      if(await pointer())conflict('OPERATION_PENDING','Retome ou desfaça a operação interrompida.');
      const fresh=await plan({accept:approved?.accept});
      if(fresh.planId!==approved.planId)conflict('STALE_PLAN','O conteúdo mudou. Gere outro plano.');
      const dir=operation(fresh.planId);
      if(await info(await safe(state,'operacoes/'+fresh.planId)))
        // O mesmo plano pode voltar depois de uma volta. O registro anterior é guardado, nunca sobrescrito.
        for(let n=1;;n++){
          const kept=await safe(state,'operacoes/'+fresh.planId+'.'+n);
          if(!await info(kept)){await rename(await safe(state,'operacoes/'+fresh.planId),kept);break;}
        }
      const created=new Set();
      for(const i of fresh.items)if(writes.includes(i.action)&&!i.blocked.length)
        for(let d=posix.dirname(i.path);d!=='.';d=posix.dirname(d))if(!created.has(d)&&!await info(join(target,...d.split('/'))))created.add(d);
      await put(state,dir+'base.json',await readBase());
      await put(state,dir+'aliases.json',(await json(state,'aliases.json'))??{});
      await put(state,dir+'ultima.json',(await json(state,'ultima.json'))??{planId:null});
      await put(state,dir+'plano.json',{...fresh,created:[...created]});
      await put(state,'pendente.json',{planId:fresh.planId,mode:'apply'});
      return execute(fresh.planId,hook);
    });
  }
  async function resume({hook}={}){
    return exclusive(async()=>{
      const open=await pointer();
      if(!open)fail('NOT_FOUND','Não há operação interrompida.',404);
      return open.mode==='revert'?undo(open.planId,hook):execute(open.planId,hook);
    });
  }

  async function undo(id,hook){
    const dir=operation(id),op=await json(state,dir+'plano.json');
    if(!op||op.planId!==id)conflict('INVALID_OPERATION','Plano da operação ausente ou divergente.');
    const work=op.items.filter(i=>writes.includes(i.action)&&!i.blocked.length),reverted=[],preserved=[];
    for(const [n,item] of [...work.entries()].reverse()){
      await hook?.('reverting',item);
      const place=await safe(target,item.path,{parents:true});
      await unlink(join(dirname(place),stageOf(id,n))).catch(e=>{if(e.code!=='ENOENT')throw e;});
      const now=await digestOf(place);
      if(now===item.target){reverted.push(item.path);continue;}
      if(now!==item.digest){
        // Edição posterior: fica onde está, com uma cópia no registro, para decisão manual.
        if(now){
          const kept=dir+'posterior/'+now.slice(0,12)+'/'+item.path;
          if(await digestOf(await safe(state,kept,{parents:true}))!==now)await publish(place,state,kept,now,null,stageOf(id,n));
        }
        preserved.push(item.path);continue;
      }
      if(item.target)await publish(await safe(state,dir+'anterior/'+item.path),target,item.path,item.target,item.digest,stageOf(id,n));
      else{
        const kept=dir+'retirado/'+item.path;
        if(await digestOf(await safe(state,kept,{parents:true}))!==now)await publish(place,state,kept,now,null,stageOf(id,n));
        if(await digestOf(place)!==now)conflict('TARGET_CHANGED','O destino mudou durante a volta: '+item.path);
        await unlink(place);
      }
      await note(dir,{path:item.path,state:'reverted'});
      reverted.push(item.path);
    }
    for(const d of [...op.created].sort((a,b)=>b.length-a.length))await rmdir(await safe(target,d)).catch(e=>{if(!['ENOENT','ENOTEMPTY','EEXIST'].includes(e.code))throw e;});
    await put(state,'base.json',await json(state,dir+'base.json'),true);
    await put(state,'aliases.json',await json(state,dir+'aliases.json'),true);
    await put(state,'ultima.json',await json(state,dir+'ultima.json'),true);
    await put(state,dir+'resultado.json',{state:'reverted',planId:id,reverted:reverted.length,preserved},true);
    if(await pointer())await unlink(await safe(state,'pendente.json'));
    return {planId:id,reverted:reverted.sort(order),preserved:preserved.sort(order)};
  }
  // Desfaz a última operação, concluída ou interrompida.
  async function revert(id,{hook}={}){
    operation(id);
    return exclusive(async()=>{
      const open=await pointer(),result=await json(state,operation(id)+'resultado.json');
      if(open?open.planId!==id:result?.state!=='applied')conflict('INVALID_OPERATION','Esta operação não pode ser desfeita agora.');
      if(!open&&(await json(state,'ultima.json'))?.planId!==id)conflict('NOT_LATEST','Desfaça antes as operações mais recentes.');
      await put(state,'pendente.json',{planId:id,mode:'revert'},true);
      return undo(id,hook);
    });
  }
  // Caminho antigo para o atual. A tabela aponta direto ao destino, então não há cadeia nem ciclo.
  async function resolveAlias(old){
    const table=(await json(state,'aliases.json'))??{};
    return Object.hasOwn(table,old)?table[old]:null;
  }
  return {plan,apply,resume,revert,readiness,resolveAlias};
}
