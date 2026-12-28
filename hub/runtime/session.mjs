import { randomUUID } from 'node:crypto'
import { join,resolve,dirname,delimiter } from 'node:path'
import { fileURLToPath } from 'node:url'
import { mkdir, lstat, readFile, realpath, writeFile, readdir, rm, rmdir, unlink, utimes, rename } from 'node:fs/promises'
import { existsSync } from 'node:fs'
import { proteger } from './rede/rede.cjs'
export const repo=fileURLToPath(new URL('../../',import.meta.url))
export const base=resolve(repo,'temp')
const uuid=/^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/
const day=86400000
const missing=e=>{if(e.code!=='ENOENT')throw e}
async function directory(path){
 const stat=await lstat(path)
 if(!stat.isDirectory()||stat.isSymbolicLink()||await realpath(path)!==path)throw Error('Diretório redirecionado ou inválido')
 return stat
}
async function checkTree(dir){
 await directory(dir)
 let size=0
 for(const name of await readdir(dir)){
  const path=join(dir,name), info=await lstat(path)
  if(info.isSymbolicLink()||(!info.isDirectory()&&!info.isFile()))throw Error('Entrada especial impede a coleta')
  size+=info.isDirectory()?await checkTree(path):info.size
 }
 return size
}
function alive(pid){
 try{process.kill(pid,0);return true}catch(e){return e.code!=='ESRCH'}
}
async function inspect(id,token){
 if(!uuid.test(id))throw Error('Identificador inválido')
 await directory(base)
 const dir=join(base,id),stat=await directory(dir)
 const marker=join(dir,'owner.json')
 if(!(await lstat(marker)).isFile())throw Error('Marcador inválido')
 const m=JSON.parse(await readFile(marker,'utf8'))
 if(m.schema!==1||m.id!==id||m.dir!==dir||!uuid.test(m.nonce)||!Number.isSafeInteger(m.pid)||m.pid<=0||!Number.isSafeInteger(m.started)||typeof m.suite!=='string')throw Error('Proprietário desconhecido')
 const beat=await lstat(join(dir,'heartbeat'))
 const age=Date.now()-Math.max(m.started,beat.mtimeMs)
 const own=token===m.nonce&&m.pid===process.pid
 if(!own){
  // Queda abrupta deixa o lease para trás. Ele só vale como vencido se for do próprio dono, sem processo e sem sinal há 24 h.
  if(age<day||alive(m.pid))throw Error('Execução ativa, recente ou com lease')
  const lease=join(dir,'lease.lock'),info=await lstat(lease).catch(missing)
  if(info&&(!info.isFile()||await readFile(lease,'utf8')!==m.nonce))throw Error('Lease de outro dono')
 }
 return {dir,id,ino:stat.ino,age,pid:m.pid,suite:m.suite,bytes:await checkTree(dir)}
}
// Termina uma coleta interrompida depois da quarentena. O registro foi gravado antes do rename, com o alvo já verificado.
export async function resume(id,{apply=false}={}){
 if(!uuid.test(id))throw Error('Identificador inválido')
 await directory(base)
 const lock=join(base,'.collect-'+id)
 await directory(lock)
 const plan=join(lock,'plano.json'),names=await readdir(lock)
 if(names.some(n=>!['plano.json','verified'].includes(n)))throw Error('Conteúdo desconhecido na quarentena')
 const m=names.includes('plano.json')?JSON.parse(await readFile(plan,'utf8')):null
 if(!m&&names.length)throw Error('Quarentena sem registro')
 if(m?(m.id!==id||!Number.isSafeInteger(m.pid)||alive(m.pid)):Date.now()-(await lstat(lock)).mtimeMs<day)throw Error('Coleta ativa ou desconhecida')
 const target=join(lock,'verified'),moved=names.includes('verified'),bytes=moved?await checkTree(target):0
 if(moved&&(await directory(target)).ino!==m.ino)throw Error('Alvo não confere')
 const result={id,bytes,resumed:true}
 if(!apply)return result
 await rm(target,{recursive:true,force:true,maxRetries:3,retryDelay:150})
 await rm(plan,{force:true});await rmdir(lock)
 return result
}
export async function collect(id,{apply=false,token}={}){
 const before=await inspect(id,token)
 if(!apply)return before
 const lock=join(base,'.collect-'+id)
 await mkdir(lock).catch(e=>{throw e.code==='EEXIST'?Error('Coleta em andamento ou interrompida'):e})
 const plan=join(lock,'plano.json')
 try{
  const now=await inspect(id,token)
  if(now.ino!==before.ino)throw Error('Alvo substituído')
  await writeFile(plan,JSON.stringify({id,ino:now.ino,pid:process.pid}),{flag:'wx'})
  const quarantine=join(lock,'verified')
  await rename(now.dir,quarantine)
  if((await directory(quarantine)).ino!==before.ino)throw Error('Alvo não confere')
  await checkTree(quarantine)
  await rm(quarantine,{recursive:true,maxRetries:3,retryDelay:150})
  return now
 }finally{
  if(!(await readdir(lock)).includes('verified')){await rm(plan,{force:true});await rmdir(lock)}
 }
}
export async function session(suite){
 await mkdir(base,{recursive:true});await directory(base)
 const id=randomUUID(),dir=join(base,id),nonce=randomUUID()
 await mkdir(dir,{mode:0o700})
 const m={schema:1,id,dir,nonce,pid:process.pid,started:Date.now(),suite}
 await writeFile(join(dir,'owner.json'),JSON.stringify(m),{flag:'wx',mode:0o600})
 const lease=join(dir,'lease.lock'),beat=join(dir,'heartbeat')
 await writeFile(lease,nonce,{flag:'wx'});await writeFile(beat,'')
 const timer=setInterval(()=>utimes(beat,new Date(),new Date()).catch(()=>{}),30000);timer.unref()
 for(const rel of ['library/generated/projects','home/kanban','game','cache','browser','tmp','reports','logs','renders','instruments'])await mkdir(join(dir,rel),{recursive:true})
 const home=join(dir,'home'),library=join(dir,'library'),tmp=join(dir,'tmp'),cache=join(dir,'cache')
 const env={}
 for(const [k,v] of Object.entries(process.env))if(/^(path|pathext|systemroot|windir|comspec|systemdrive|processor_architecture|number_of_processors|lang|forg[e]_(browser|python)|playwright_browsers_path|programfiles.*|programdata|os|ci)$/i.test(k))env[k]=v
 const profile=process.env.USERPROFILE
 if(profile&&process.platform==='win32'){
  const local=join(profile,'AppData/Local')
  const python=join(local,'Programs/Python/Python312/python.exe')
  if(existsSync(python))env.FORGE_PYTHON??=python
  const site=join(profile,'AppData/Roaming/Python/Python312/site-packages')
  if(existsSync(site))env.PYTHONPATH=site
  env.PLAYWRIGHT_BROWSERS_PATH??=join(local,'ms-playwright')
 }
 // Sessão dentro de sessão: o perfil já é falso, então os pacotes do Python vêm da sessão de fora.
 if(process.env.FORJA_RUN&&process.env.PYTHONPATH)env.PYTHONPATH=process.env.PYTHONPATH
 Object.assign(env,{
  FORJA_RUN:dir,ASSET_LIBRARY_ROOT:library,FORGE_PROJECTS_ROOT:join(library,'generated/projects'),FORGE_INSTRUMENTOS:join(dir,'instruments'),
  FORJA_KANBAN_HOME:join(home,'kanban'),FORJA_REGISTRO_HOME:join(home,'registro'),FORJA_CATALOG_HOME:join(home,'catalog'),FORJA_GOOGLE_ENV:join(home,'fake.env'),FORJA_GOOGLE_TESTE:'http://127.0.0.1:1',
  HOME:home,USERPROFILE:home,APPDATA:join(home,'roaming'),LOCALAPPDATA:join(home,'local'),TEMP:tmp,TMP:tmp,TMPDIR:tmp,XDG_CACHE_HOME:cache,NUMBA_CACHE_DIR:join(cache,'numba'),
  PYTHONDONTWRITEBYTECODE:'1',PYTHONUTF8:'1',FORGE_PORT:'0',ESTUDIO_PORT:'0',FORJA_RUNTIME:join(dir,'cache'),npm_config_cache:join(cache,'npm'),FORJA_TEST_GAME:join(dir,'game')
 })
 // O npm que acompanha o Node, para suítes que passam pelo terminal. O caminho herdado sai com o resto do ambiente.
 const npm=[process.env.npm_execpath,join(dirname(process.execPath),'node_modules/npm/bin/npm-cli.js'),join(dirname(process.execPath),'../lib/node_modules/npm/bin/npm-cli.js')].find(p=>p&&existsSync(p))
 if(npm)env.npm_execpath=npm
 Object.assign(env,proteger(env))
 let finished=false
 return {dir,id,library,home,env,
  async finish({retain=false}={}){
   if(finished)return
   clearInterval(timer)
   await directory(base);await directory(dir)
   if(await readFile(lease,'utf8')!==nonce)throw Error('Lease mudou')
   await unlink(lease)
   finished=true
   if(!retain)await collect(id,{apply:true,token:nonce})
  }}
}
// A inicialização ocorre antes de qualquer módulo que resolva diretórios.
export function install(env){
 for(const k of Object.keys(process.env))delete process.env[k]
 Object.assign(process.env,env)
}
export async function fixtures(run){
 // Amostras técnicas curtas com ataque e decaimento para as suítes de áudio.
 for(const [name,art] of [['harpa','normal'],['flauta_doce_tenor','normal'],['adufe','grave']]){
  const dir=join(run.env.FORGE_INSTRUMENTOS,name)
  await mkdir(dir,{recursive:true})
  const length=22050,buf=Buffer.alloc(44+length*2)
  buf.write('RIFF');buf.writeUInt32LE(buf.length-8,4);buf.write('WAVEfmt ',8);buf.writeUInt32LE(16,16)
  buf.writeUInt16LE(1,20);buf.writeUInt16LE(1,22);buf.writeUInt32LE(44100,24);buf.writeUInt32LE(88200,28)
  buf.writeUInt16LE(2,32);buf.writeUInt16LE(16,34);buf.write('data',36);buf.writeUInt32LE(length*2,40)
  for(let i=0;i<length;i++)buf.writeInt16LE(Math.round(10000*Math.sin(i*(art==='grave'?0.012:0.0373))*Math.exp(-i/4000)),44+i*2)
  await writeFile(join(dir,'sample.wav'),buf)
  await writeFile(join(dir,'instrumento.json'),JSON.stringify({tipo:art==='grave'?'percussao':'pincado',soltura:0.4,articulacoes:{[art]:[{arq:'sample.wav',midi:60,forca:0.7}]}}))
 }
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [, , id,flag]=process.argv
 const apply=flag==='--aplicar'
 if(id)console.log(id.startsWith('.collect-')?await resume(id.slice(9),{apply}):await collect(id,{apply}))
 else for(const entry of await readdir(base).catch(missing)||[]){
  try{console.log(entry.startsWith('.collect-')?await resume(entry.slice(9)):await collect(entry))}catch(e){console.log(entry,e.message)}
 }
}
