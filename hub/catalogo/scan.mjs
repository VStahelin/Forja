import { createHash } from 'node:crypto';
import { lstat, open, readdir, realpath } from 'node:fs/promises';
import { join, posix } from 'node:path';
import { error, normalize } from './contract.mjs';

const images=/^(png|jpg|jpeg|gif|webp|avif|tga|bmp)$/;
const models=/^(glb|gltf|fbx|obj|bbmodel|blend|stl|dae|usd|usdz)$/;
const audio=/^(ogg|mp3|flac|wav|m4a)$/;
const projectId=/^[a-z0-9][a-z0-9_-]{0,79}$/;
const metadataLimit=4*1024*1024;
const safeString=s=>typeof s==='string' && s.length>0 && s.length<=160 && !/[\x00-\x1f\\/]|[a-z]:|api[_-]?key|bearer\s|;base64/i.test(s);
const safeSegment=s=>s&&!s.startsWith('.')&&!/[<>:"\\|?*\x00-\x1f]|[ .]$/.test(s)&&
  !/^(con|prn|aux|nul|com[0-9]|lpt[0-9]|node_modules|temp|__pycache__)(?:\.|$)/i.test(s);
export const safePath=p=>typeof p==='string'&&p.length<=1000&&p.split('/').every(safeSegment);
const format=path=>posix.extname(path).slice(1).toLowerCase();
const stem=path=>posix.basename(path,posix.extname(path));
const stamp=stat=>[stat.size,stat.mtimeMs,stat.ctimeMs,stat.ino].join(':');
export const hash=value=>createHash('sha256').update(value).digest('hex');
const key=(owner,path)=>JSON.stringify([owner,path]);

function kind(path,ext){
 if(models.test(ext))return /(?:^|\/)animations?\//i.test(path)?'animation':'model';
 if(audio.test(ext))return 'audio';
 if(images.test(ext))return 'image';
 if(/^(tscn|tres|gdshader|anim)$/.test(ext))return 'fx';
 return 'other';
}
// Quem já foi medido por esta versão não é aberto de novo.
const medida=2,mediveis=/^(ogg|jpe?g|tga)$/;
function metadata(buffer,ext,fim=buffer){
 if(ext==='ogg'){
   // Taxa no primeiro pacote e posição da última página.
   const vorbis=buffer.subarray(0,200).indexOf('\x01vorbis','latin1'),opus=buffer.subarray(0,200).indexOf('OpusHead','latin1');
   const rate=vorbis>0?buffer.readUInt32LE(vorbis+12):opus>0?48000:0,page=fim.lastIndexOf('OggS','latin1');
   if(!rate||page<0||page+14>fim.length)return {};
   const last=Number(fim.readBigInt64LE(page+6))-(opus>0?buffer.readUInt16LE(opus+10):0);
   return last>0?{duration:last/rate}:{};
 }
 if(ext==='tga'&&buffer.length>=18){
   const wide=buffer.readUInt16LE(12),high=buffer.readUInt16LE(14);
   return wide&&high?{dimensions:[wide,high]}:{};
 }
 if(/^jpe?g$/.test(ext)&&buffer.length>4&&buffer.readUInt16BE(0)===0xffd8){
   for(let i=2;i+9<buffer.length&&buffer[i]===0xff;i+=2+buffer.readUInt16BE(i+2)){
     const mark=buffer[i+1];
     if(mark>=0xc0&&mark<=0xcf&&![0xc4,0xc8,0xcc].includes(mark))return {dimensions:[buffer.readUInt16BE(i+7),buffer.readUInt16BE(i+5)]};
   }
 }
 if(ext==='png'&&buffer.length>=24&&buffer.toString('ascii',1,4)==='PNG'){
   return {dimensions:[buffer.readUInt32BE(16),buffer.readUInt32BE(20)]};
 }
 if(ext==='wav'&&buffer.length>=44&&buffer.toString('ascii',0,4)==='RIFF'&&buffer.toString('ascii',8,12)==='WAVE'){
   let rate=0;
   for(let i=12;i+8<=buffer.length;){
     const name=buffer.toString('ascii',i,i+4),bytes=buffer.readUInt32LE(i+4);
     if(name==='fmt '&&i+20<=buffer.length)rate=buffer.readUInt32LE(i+16);
     if(name==='data'&&rate)return {duration:bytes/rate};
     i+=8+bytes+(bytes%2);
   }
 }
 return {};
}

// Lê em paralelo com limite fixo. Só o processo de sincronização abre os arquivos.
async function inspect(entry,prior,verify){
 const before=await lstat(entry.full);
 if(!before.isFile())throw error('LIBRARY_UNAVAILABLE');
 const signature=stamp(before);
 const json=['json','gltf'].includes(format(entry.path))&&before.size<=metadataLimit;
 if(!verify&&!json&&prior?.stamp===signature&&(prior.medida===medida||!mediveis.test(format(entry.path)))){
   const {role,...reused}=prior;
   entry.file=reused;
   return;
 }
 const handle=await open(entry.full,'r');
 try {
  if(stamp(await handle.stat())!==signature)throw error('LIBRARY_UNAVAILABLE');
  let head=Buffer.alloc(0),tail,digest;
  if(before.size<=65536||json){
    head=await handle.readFile();
    digest=hash(head);
  }else{
    const h=createHash('sha256');
    for await(const chunk of handle.createReadStream({autoClose:false})){
      if(!head.length)head=chunk;
      tail=tail&&chunk.length<65536?Buffer.concat([tail,chunk]):chunk;
      h.update(chunk);
    }
    digest=h.digest('hex');
  }
  if(stamp(await handle.stat())!==signature||stamp(await lstat(entry.full))!==signature)throw error('LIBRARY_UNAVAILABLE');
  entry.file={path:entry.path,stamp:signature,size:before.size,digest,...metadata(head,format(entry.path),tail),...(mediveis.test(format(entry.path))?{medida}:{})};
  if(json){
   try{entry.data=JSON.parse(head.toString('utf8').replace(/^\uFEFF/,''))}
   catch{entry.data=null}
  }
 }finally{await handle.close()}
}

function admit(path,directory){
 const [root,part,owner,engine,folder]=path.split('/');
 if(root==='.forja')return part===undefined||part==='common'||part==='library.json';
 if(root!=='generated')return path.includes('/')||directory;
 if(part===undefined)return directory;
 if(part!=='projects')return false;
 if(owner===undefined)return directory;
 if(!projectId.test(owner))return false;
 if(!engine)return directory;
 if(['projeto.json','imports','catalogo'].includes(engine))return true;
 if(!['2d','3d','audio'].includes(engine))return false;
 return !folder||['assets','source','scripts','project.json'].includes(folder);
}

async function collect(root){
 const entries=[],ids=[],skipped={links:0,invalid:0};
 async function walk(prefix){
  const full=join(root,prefix);
  if((await realpath(full))!==full)throw error('LIBRARY_CONFLICT');
  const before=await lstat(full);
  if(!before.isDirectory())throw error('LIBRARY_UNAVAILABLE');
  for(const item of await readdir(full,{withFileTypes:true})){
   const name=item.name,path=prefix?prefix+'/'+name:name;
   if(item.isSymbolicLink()){skipped.links++;continue}
   if(path!=='.forja'&&!safeSegment(name)){skipped.invalid++;continue}
   if(!admit(path,item.isDirectory()))continue;
   if(item.isDirectory()){
    if(prefix==='generated/projects')ids.push(name);
    await walk(path);
   }else if(item.isFile()){
    const owner=path.startsWith('generated/projects/')?path.split('/')[2]:null;
    const rel=owner?path.split('/').slice(3).join('/'):path;
    if(rel.length>1000){skipped.invalid++;continue}
    entries.push({owner,path:rel,full:join(root,path)});
   }
  }
  if(stamp(await lstat(full))!==stamp(before))throw error('LIBRARY_UNAVAILABLE');
 }
 await walk('');
 entries.sort((a,b)=>a.full<b.full?-1:a.full>b.full?1:0);
 return {entries,ids:ids.sort(),skipped};
}

function descriptors(files,owner){
 const map=new Map();
 for(const entry of files.values()){
  if(!entry.path.startsWith(owner?'catalogo/':'.forja/common/'))continue;
  const data=entry.data;
  if(!data||entry.path.startsWith('catalogo/referencias/'))continue;
  if(!projectId.test(data.assetId)||typeof data.assetId!=='string'||data.projectId!==owner||!safePath(data.path))continue;
  if(map.has(data.path))throw error('LIBRARY_CONFLICT');
  map.set(data.path,data);
 }
 return map;
}
function associate(files,owner,namespace,aliases){
 const records=descriptors(files,owner);
 const groups=new Map(),claimed=new Set(),reserved=new Map([...aliases].map(([k,v])=>[v,k]));
 // Uma peça nova no caminho antigo de outra, já renomeada, não pode herdar o ID dela.
 function fresh(path){
  const own=key(owner,path);
  for(let n=0;;n++){
   const id='a_'+hash(namespace+own+(n?':'+n:'')).slice(0,32);
   if(!reserved.has(id)||reserved.get(id)===own)return id;
  }
 }
 function main(path,label,engine){
  if(!files.has(path)||claimed.has(path))return;
  const entry=files.get(path),record=records.get(path),ext=format(path);
  const id=record?.assetId||aliases.get(key(owner,path))||fresh(path);
  const asset={id,owner,engine,name:safeString(label)?label:stem(path),main:path,format:ext,kind:kind(path,ext),
   digest:entry.file.digest,license:null,tags:[],files:[],status:'ready'};
  for(const k of ['dimensions','duration'])if(entry.file[k]!=null)asset[k]=entry.file[k];
  if(asset.kind==='other')asset.status='pending';
  if(record?.digest&&record.digest!==asset.digest)asset.status='conflict';
  const tags=new Set();
  function link(target,role){
    if(!files.has(target)||claimed.has(target)&&role!=='dependency')return;
    const {file,data}=files.get(target);
    if(asset.files.some(f=>f.path===target))return;
    asset.files.push({...file,role});
    if(role==='source')asset.sourceRef=target;
    if(role==='recipe'||role==='sheet'||role==='main'&&record)extract(role==='main'?record:data);
    claimed.add(target);
  }
  function extract(data){
   const license=data?.license??data?.licenca;
   if(!asset.license&&safeString(license))asset.license=license;
   if(Array.isArray(data?.tags))for(const t of data.tags.slice(0,20))if(safeString(t))tags.add(t);
   asset.tags=[...tags];
  }
  link(path,'main');
  groups.set(path,{asset,link});
  return link;
 }

 // O manifesto prevalece sobre a proximidade dos arquivos.
 if(owner){
  const manifest=files.get('3d/project.json')?.data;
  if(manifest?.id&&manifest.id!==owner)throw error('LIBRARY_CONFLICT');
  for(const [name,model] of Object.entries(manifest?.assets||{})){
   if(!safePath(model?.model)||!model.model.startsWith('assets/'))continue;
   const link=main('3d/'+model.model,name,'3d');
   if(!link)continue;
   for(const variant of Object.values(model.variants||{})){
    if(safePath(variant?.path)&&variant.path.startsWith('assets/'))link('3d/'+variant.path,'texture');
   }
   if(safePath(model.scripts)&&model.scripts.startsWith('scripts/')){
    const prefix='3d/'+model.scripts+'/';
    link(prefix+'generate_model.py','source');
    for(const script of ['generate_uv.py','generate_texture.py','generate_animation.py','exports.json'])link(prefix+script,'recipe');
    const targets=files.get(prefix+'exports.json')?.data?.targets;
    if(Array.isArray(targets))for(const t of targets)if(safePath(t?.output))link('3d/assets/'+t.output,'export');
   }
  }
  for(const path of files.keys()){
   if(path.startsWith('2d/assets/')&&images.test(format(path))){
    const link=main(path,stem(path),'2d');
    if(!link)continue;
    const base=path.slice(0,-posix.extname(path).length);
    link(base+'.json','recipe');
    link('2d/source/'+base.slice('2d/assets/'.length)+'.ts','source');
   }
   if(path.startsWith('audio/assets/')&&audio.test(format(path))&&posix.basename(posix.dirname(path))===stem(path)){
    const link=main(path,stem(path),'audio');
    if(!link)continue;
    const base=path.slice(0,-posix.extname(path).length);
    link('audio/source/'+stem(path)+'.py','source');
    link(base+'.json','sheet');link(base+'.notas.json','notes');link(base+'.mid','midi');
   }
  }
  for(const path of files.keys()){
   if(!path.startsWith('audio/assets/')||!audio.test(format(path)))continue;
   const dir=posix.dirname(path),name=posix.basename(dir);
   if(stem(path).startsWith(name+'__'))for(const ext of ['ogg','wav','mp3','flac','m4a'])groups.get(dir+'/'+name+'.'+ext)?.link(path,'layer');
  }
 }
 for(const [path,entry] of files){
  if(format(path)!=='gltf'||!eligible(path))continue;
  const link=main(path,stem(path),engineOf(path));
  if(!link)continue;
  for(const list of [entry.data?.buffers,entry.data?.images])if(Array.isArray(list))for(const ref of list){
    if(safePath(ref?.uri))link(posix.join(posix.dirname(path),ref.uri),'dependency');
  }
 }
 function eligible(path){
  if(!owner)return !path.startsWith('.forja/');
  return /^(?:imports\/|(?:2d|3d|audio)\/assets\/)/.test(path);
 }
 function engineOf(path){return !owner||path.startsWith('imports/')?'import':path.split('/')[0]}
 for(const path of files.keys()){
  if(!eligible(path)||claimed.has(path))continue;
  if(path.endsWith('.bak')&&groups.has(path.slice(0,-4)))groups.get(path.slice(0,-4)).link(path,'backup');
  else main(path,stem(path),engineOf(path));
 }
 return [...groups.values()].map(g=>g.asset);
}

export async function scan(root,prior,events,verify){
 const {entries,ids,skipped}=await collect(root);
 const owners=new Map([null,...ids].map(id=>[id,new Map()]));
 const priorFiles=new Map(),aliases=new Map(prior?.aliases||[]);
 for(const a of prior?.assets||[])for(const file of a.files)priorFiles.set(key(a.owner,file.path),file);
 let next=0;
 const workers=Array.from({length:12},async()=>{
   while(next<entries.length){
    const e=entries[next++];
    await inspect(e,priorFiles.get(key(e.owner,e.path)),verify);
   }
 });
 const complete=await Promise.allSettled(workers);
 for(const worker of complete)if(worker.status==='rejected')throw worker.reason;
 for(const e of entries)owners.get(e.owner)?.set(e.path,e);
 const libraryId=owners.get(null).get('.forja/library.json')?.data?.libraryId||null;
 if(prior?.libraryId&&prior.libraryId!==libraryId)throw error('LIBRARY_CONFLICT');
 const namespace=prior?.namespace||libraryId||hash(prior?.place??root);
 const projects=ids.map(projectId=>{
   const entry=owners.get(projectId).get('projeto.json'),data=entry?.data;
   if(entry&&data?.projectId!==projectId)throw error('LIBRARY_CONFLICT');
   return {projectId,name:safeString(data?.name)?data.name:projectId,state:data?.state==='archived'?'archived':data?'active':'legacy'};
 }).sort((a,b)=>normalize(a.name).localeCompare(normalize(b.name),'pt-BR')||a.projectId.localeCompare(b.projectId));
 for(const {owner,from,to} of events){
  if(!from||!to)continue;
  // O aviso pode ser de um arquivo ou de uma pasta inteira.
  for(const old of prior?.assets||[]){
   if(old.owner!==owner||(old.main!==from&&!old.main.startsWith(from+'/')))continue;
   const target=to+old.main.slice(from.length);
   if(!owners.get(owner)?.has(target)||owners.get(owner).has(old.main))continue;
   aliases.delete(key(owner,old.main));aliases.set(key(owner,target),old.id);
  }
 }
 const assets=[...owners].flatMap(([owner,files])=>associate(files,owner,namespace,aliases));
 return {libraryId,namespace,projects,assets,aliases:[...aliases],skipped,files:entries.length};
}
