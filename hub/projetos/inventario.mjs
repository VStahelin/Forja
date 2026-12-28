import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {readdir, open} from 'node:fs/promises';
import {join, posix} from 'node:path';
import {rootAt,info,segment,fail,hash} from './files.mjs';

const order=(a,b)=>a<b?-1:a>b?1:0;
const volatileName=/^(?:node_modules|\.runtime|\.git|__pycache__|\.godot|temp|\.cache|\.export-.*|\.adopt-.*)$/i;
const auxiliary=/\.(?:pyc|lock|log|bak)$/i;
const privateName=/^(?:\.env(?:\..*)?|google-ai-studio\.env|\.forja-audio\.jsonl)$/i;
const licenseName=/^(?:licen[sc]e|copyright|licen[cç]a)(?:[. ].*)?$/i;

function gitFiles(root) {
  const states=new Map();
  for(const [state,flags] of [['tracked',['--cached']],['new',['--others','--exclude-standard']],['ignored',['--others','--ignored','--exclude-standard']]]){
    const proc=spawnSync('git',['--no-optional-locks','-C',root,'ls-files','-z',...flags,'--','.'],{windowsHide:true,maxBuffer:32*1024*1024,encoding:'utf8'});
    if(proc.status!==0)return new Map();
    for(const path of proc.stdout.split('\0'))if(path)states.set(path,state);
  }
  return states;
}

function classify(path){
  const parts=path.split('/');
  const local=parts[0]==='generated'&&parts[1]==='projects'&&/^[a-z0-9][a-z0-9_-]{0,79}$/.test(parts[2]??'');
  const owner=local?parts[2]:null;
  const engine=local?parts[3]:null;
  const basename=parts.at(-1);
  let role='common';
  if(local){
    if(engine==='imports')role='import';
    else if(engine==='perfil')role='profile';
    else if(engine==='catalogo'||basename==='projeto.json'||basename==='project.json')role='manifest';
    else if(['source','scripts'].includes(parts[4]))role='source';
    else if(parts[4]==='assets')role='product';
    else role='support';
  }
  if(licenseName.test(basename))role='license';
  if(auxiliary.test(basename))role='backup';
  if(path.startsWith('.forja/common/'))role='manifest';
  const visible=(local?parts[4]==='assets'&&['2d','3d','audio'].includes(engine):!path.startsWith('generated/')&&parts.length>1)&&!parts.some(p=>p.startsWith('.'));
  return {owner,role,visible};
}

export function relations(path,data){
  const refs=[],issues=[];
  if(!data)return {refs,issues};
  const ext=posix.extname(path).toLowerCase();
  if(ext!=='.gltf'&&ext!=='.json')return {refs,issues};
  const base=posix.dirname(path);
  const add=uri=>{
    if(typeof uri!=='string'||uri.startsWith('data:'))return;
    let file;
    try{file=decodeURIComponent(uri);}catch{issues.push('INVALID_REFERENCE');return;}
    const resolved=posix.normalize(posix.join(base,file));
    if(/^([\\/]|[a-z]+:)/i.test(file)||file.includes('\\')||resolved.startsWith('../')||resolved==='..'){
      issues.push('EXTERNAL_REFERENCE');return;
    }
    refs.push(resolved);
  };
  try{
    const document=JSON.parse(data.toString('utf8'));
    if(ext==='.gltf'){
      for(const entry of [...(document.buffers??[]),...(document.images??[])])add(entry.uri);
    }else if(path.endsWith('/3d/project.json')){
      if(document.id!==path.split('/')[2])issues.push('DIVERGENT_ID');
      for(const entry of Object.values(document.assets??{})){
        add(entry.model);
        for (const v of Object.values(entry.variants??{}))add(v.path);
      }
    }else if(path.endsWith('/projeto.json')&&document.projectId!==path.split('/')[2])issues.push('DIVERGENT_ID');
    else if(path.includes('/audio/assets/')&&Array.isArray(document.camadas)){
      const stem=posix.basename(path,'.json');
      for(const layer of document.camadas)add(stem+'__'+layer+'.ogg');
    }
  }catch{issues.push('INVALID_METADATA');}
  return {refs,issues};
}

// Uma leitura de cada vez evita carregar o acervo em memória ou ultrapassar o limite de descritores.
async function fingerprint(path,rel,hook){
  for(let i=0;i<2;i++){
    const before=await info(path);
    if(!before?.isFile())return null;
    const reader=await open(path,'r');
    const digest=createHash('sha256');
    const text=before.size<=8*1024*1024 && /\.(?:py|ts|js|mjs|txt|json|bbmodel|gltf|md|tscn|tres)$/i.test(rel);
    const chunks=[];
    try{
      for await(const chunk of reader.createReadStream({autoClose:false})){
        digest.update(chunk);
        if(text)chunks.push(chunk);
      }
    }finally{await reader.close();}
    if(hook)await hook(rel,i);
    const after=await info(path);
    if(!after?.isFile()||before.size!==after.size||before.ino!==after.ino||
       before.mtimeMs!==after.mtimeMs||before.ctimeMs!==after.ctimeMs)continue;
    const data=text?Buffer.concat(chunks):null;
    return {size:after.size,mtimeMs:after.mtimeMs,digest:digest.digest('hex'),
      normalized:data?hash(data.toString('utf8').replaceAll('\r\n','\n')):null,...relations(rel,data)};
  }
  return null;
}

// prefix situa uma raiz antiga no destino dela, por exemplo generated/projects/penumbra/2d/.
export async function inventory(root,{git=false,afterRead,prefix:start=''}={}){
  if(!await rootAt(root))fail('OFFLINE','Raiz de inventário ausente.',503);
  const files=[],excluded=[],unstable=[];
  const gitState=git?gitFiles(root):new Map();
  const folded=new Map();
  async function walk(dir,prefix){
    const children=await readdir(dir,{withFileTypes:true});
    children.sort((a,b)=>order(a.name,b.name));
    for(const entry of children){
      const path=prefix+entry.name,abs=join(dir,entry.name);
      let reason=entry.isSymbolicLink()?'LINK':null;
      if(volatileName.test(entry.name)||privateName.test(entry.name))reason='PRIVATE_OR_TEMP';
      if(path==='.forja/library.json'||entry.name.startsWith('.forja-'))reason='LOCAL_STATE';
      try{segment(entry.name,true);}catch{reason='INVALID_PATH';}
      if(reason){excluded.push({path,reason});continue;}
      if(entry.isDirectory()){
        if(!await rootAt(abs)){unstable.push(path);continue;}
        await walk(abs,path+'/');
      }else if(entry.isFile()){
        const result=await fingerprint(abs,path,afterRead).catch(error=>{
          if(['ENOENT','EACCES','EBUSY','EPERM'].includes(error.code))return null;
          throw error;
        });
        if(!result){unstable.push(path);continue;}
        const file={path,...classify(path),...result,git:gitState.get(path.slice(start.length))??'unknown'};
        const key=path.normalize('NFKC').toLowerCase();
        if(folded.has(key)){
          file.issues.push('AMBIGUOUS_PATH');
          folded.get(key).issues.push('AMBIGUOUS_PATH');
        }
        if(path.startsWith('generated/')&&!file.owner)file.issues.push('UNKNOWN_OWNER');
        if(file.role==='backup')file.issues.push('REVIEW_BACKUP');
        folded.set(key,file);
        files.push(file);
      }else excluded.push({path,reason:'SPECIAL'});
    }
  }
  await walk(root,start);
  const paths=new Set(files.map(f=>f.path));
  const packages=new Set(files.filter(f=>f.role==='license').map(f=>posix.dirname(f.path)));
  const groups=new Map();
  for(const file of files){
    for(const ref of file.refs)if(!paths.has(ref))file.issues.push('MISSING_REFERENCE');
    if(file.role==='common'||file.role==='import'){
      let dir=posix.dirname(file.path);
      while(!packages.has(dir)&&dir!=='.')dir=posix.dirname(dir);
      if(!packages.has(dir))file.issues.push('CHECK_LICENSE');
    }
    if(!groups.has(file.digest))groups.set(file.digest,[]);
    groups.get(file.digest).push(file.path);
  }
  const duplicates=[...groups].filter(([,paths])=>paths.length>1).map(([digest,paths])=>({digest,paths}));
  return {schema:1,files,excluded,unstable,duplicates,counts:{files:files.length,distinct:groups.size,visible:files.filter(f=>f.visible).length}};
}

export function compare(source,target){
  const left=new Map(source.files.map(f=>[f.path,f]));
  const right=new Map(target.files.map(f=>[f.path,f]));
  const rows=[];
  for(const path of [...new Set([...left.keys(),...right.keys()])].sort()){
    const a=left.get(path),b=right.get(path);
    const state=!a?'target-only':!b?'source-only':a.digest===b.digest?'same':
      a.normalized&&a.normalized===b.normalized?'line-endings':'changed';
    rows.push({path,state,source:a?.digest??null,target:b?.digest??null});
  }
  return rows;
}
