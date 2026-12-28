// Prova de descarte (docs/a-forja/isolamento.md) em uma réplica do código fora do repositório, com dados sintéticos.
// Rodar direto: node --test hub/runtime/descarte.test.mjs
import test from 'node:test'
import assert from 'node:assert/strict'
import {spawn,spawnSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {once} from 'node:events'
import {watch,existsSync} from 'node:fs'
import {cp,lstat,mkdir,mkdtemp,readFile,readdir,realpath,rm,rmdir,symlink,unlink,utimes,writeFile} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {basename,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {setTimeout as delay} from 'node:timers/promises'
import {Client} from '@modelcontextprotocol/sdk/client/index.js'
import {StdioClientTransport} from '@modelcontextprotocol/sdk/client/stdio.js'
import {repo} from './session.mjs'

const windows=process.platform==='win32'
async function tree(root,skip=()=>false){
 const out={}
 async function walk(dir,prefix){
  for(const e of await readdir(dir,{withFileTypes:true})){
   const rel=prefix+e.name
   if(skip(rel))continue
   if(e.isSymbolicLink())out[rel]='link'
   else if(e.isDirectory()){out[rel+'/']='';await walk(join(dir,e.name),rel+'/')}
   else out[rel]=createHash('sha256').update(await readFile(join(dir,e.name))).digest('hex')
  }
 }
 await walk(root,'')
 return out
}
function processes(text){
 const result=windows
  ?spawnSync('powershell.exe',['-NoProfile','-Command',`Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*${text}*' -and $_.ProcessId -ne $PID } | ForEach-Object { "$($_.ProcessId) $($_.CommandLine)" }`],{encoding:'utf8',windowsHide:true})
  :spawnSync('sh',['-c',`ps -eo pid,args | grep -F '${text}' | grep -v grep`],{encoding:'utf8'})
 return result.stdout.trim().split(/\r?\n/).filter(Boolean)
}
const until=async(check,ms,what)=>{
 for(const end=Date.now()+ms;Date.now()<end;await delay(50))if(await check())return
 throw Error('Prazo esgotado: '+what)
}

test('ISO-03 | prova de descarte em réplica',{timeout:170000},async t=>{
 const top=await realpath(await mkdtemp(join(tmpdir(),'forja-prova-')))
 const copy=join(top,'forja'),data=join(top,'dados'),library=join(data,'library'),home=join(data,'home'),game=join(data,'game')
 const links=[join(copy,'node_modules'),join(copy,'forja-2d/node_modules')],running=new Set()
 t.after(async()=>{
  for(const child of running)if(child.exitCode===null&&child.signalCode===null){child.kill();await once(child,'exit')}
  for(const link of links)if((await lstat(link).catch(()=>null))?.isSymbolicLink())await unlink(link)
  assert.ok(basename(top).startsWith('forja-prova-'))
  await rm(top,{recursive:true,force:true,maxRetries:10,retryDelay:300})
 })
 await mkdir(copy)
 for(const name of ['package.json','.gitignore'])await cp(join(repo,name),join(copy,name))
 for(const name of ['hub','forja-2d','forja-3d'])await cp(join(repo,name),join(copy,name),{recursive:true,
  filter:path=>!/[\\/](?:node_modules|projects|\.runtime|__pycache__|docs)$/.test(path)||/[\\/]hub[\\/]/.test(path)})
 await cp(join(repo,'forja-music'),join(copy,'forja-music'),{recursive:true,filter:path=>!/[\\/](?:externos|bench|docs|__pycache__)$/.test(path)})
 await symlink(join(repo,'node_modules'),links[0],'junction')
 await symlink(join(repo,'forja-2d/node_modules'),links[1],'junction')
 for(const dir of [join(library,'generated/projects'),join(home,'kanban'),game])await mkdir(dir,{recursive:true})
 for(const dir of [home,game])await writeFile(join(dir,'sentinela.txt'),'preservar')
 const git=(...args)=>{
  const r=spawnSync('git',['-C',copy,'-c','user.name=prova','-c','user.email=prova@localhost','-c','core.autocrlf=false',...args],{encoding:'utf8',windowsHide:true})
  assert.equal(r.status,0,r.stderr);return r.stdout
 }
 git('init','-q');git('add','-A');git('commit','-qm','réplica')

 const {session,collect,resume,base}=await import(pathToFileURL(join(copy,'hub/runtime/session.mjs')).href)
 assert.equal(base,join(copy,'temp'))
 // Dados persistentes de controle, abertos antes e depois pelo mesmo ambiente.
 const control=async()=>{
  const run=await session('controle')
  return {run,env:{...run.env,ASSET_LIBRARY_ROOT:library,FORGE_PROJECTS_ROOT:join(library,'generated/projects'),FORJA_KANBAN_HOME:join(home,'kanban')}}
 }
 const cli=(env,...args)=>{
  const r=spawnSync(process.execPath,['hub/cli.mjs',...args],{cwd:copy,env,encoding:'utf8',windowsHide:true})
  assert.equal(r.status,0,r.stdout+r.stderr);return r.stdout
 }
 const mcp=async(env,action,args)=>{
  const client=new Client({name:'prova',version:'1.0.0'})
  await client.connect(new StdioClientTransport({command:process.execPath,args:[join(copy,'hub/kanban-mcp.mjs')],env,cwd:copy}))
  try{const r=await client.callTool({name:'kanban_'+action,arguments:{project:'controle',...args}});assert.ok(!r.isError,JSON.stringify(r));return r.structuredContent.board}
  finally{await client.close()}
 }
 const before=await control()
 cli(before.env,'2d','new-project','controle','--style')
 cli(before.env,'2d','new-asset','controle','icones/chave','--engine','pixel','--size','16x16')
 assert.equal((await mcp(before.env,'create',{revision:0,card:{title:'Controle'}})).revision,1)
 await before.run.finish()
 const outside=()=>Promise.all([tree(copy,rel=>rel==='temp'||rel==='.git'||rel.endsWith('node_modules')),tree(data)])
 const initial=await outside(),status=git('status','--porcelain','--untracked-files=all','--ignored=no')

 // Duas suítes completas ao mesmo tempo. A primeira cai no meio de uma exportação.
 const suite=name=>{
  const child=spawn(process.execPath,['hub/runtime/suite.mjs',name],{cwd:copy,windowsHide:true,stdio:['ignore','pipe','pipe']})
  running.add(child);child.log=''
  for(const s of [child.stdout,child.stderr])s.on('data',b=>{child.log+=b})
  child.done=once(child,'exit')
  return child
 }
 const id=child=>/Executando \S+ (\S+)/.exec(child.log)?.[1]
 const a=suite('hub'),b=suite('hub')
 await until(()=>id(a)&&id(b),20000,'início das suítes')
 const dirA=join(base,id(a)),dirB=join(base,id(b))
 const exporting=new Promise((yes,no)=>{
  const watcher=watch(dirA,{recursive:true},(_,file)=>{if(file?.includes('.export-')){watcher.close();yes()}})
  a.done.then(()=>{watcher.close();no(Error('A suíte terminou sem exportar\n'+a.log))})
 })
 await exporting
 // O visualizador 3D só sobe quando pedido. Até lá, os processos da suíte são os geradores, um de cada vez.
 let alive=[]
 await until(()=>(alive=processes(id(a))).length||a.exitCode!==null,30000,'processos da suíte')
 assert.ok(alive.length,'A busca de processos precisa enxergar a suíte viva')
 a.kill('SIGKILL')
 await a.done
 await until(()=>!processes(id(a)).length,20000,'processos da suíte interrompida')
 assert.ok(existsSync(join(dirA,'lease.lock')))
 await assert.rejects(collect(id(a),{apply:true}),/recente/)
 assert.equal(b.exitCode,null)
 await assert.rejects(collect(id(b),{apply:true}),/ativa/)

 // Envelhece só o relógio da órfã. PID e lease continuam os da execução interrompida.
 const old=new Date(Date.now()-90000000),marker=join(dirA,'owner.json'),lease=join(dirA,'lease.lock')
 const owner=JSON.parse(await readFile(marker,'utf8')),valid=JSON.stringify({...owner,started:old.getTime()})
 await writeFile(marker,valid);await utimes(join(dirA,'heartbeat'),old,old)
 const orphan=await tree(dirA)
 const refuse=async(target,pattern)=>{
  await assert.rejects(collect(target,{apply:true}),pattern)
  assert.ok(!(await readdir(base)).some(n=>n.startsWith('.collect-')))
 }
 const junction=join(dirA,'tmp/atalho')
 await symlink(game,junction,'junction')
 await refuse(id(a),/especial/)
 await unlink(junction)
 const fake='00000000-0000-4000-8000-000000000001'
 await symlink(game,join(base,fake),'junction')
 await refuse(fake,/redirecionado/)
 await unlink(join(base,fake))
 for(const changed of ['{}',JSON.stringify({...owner,started:old.getTime(),dir:game}),JSON.stringify({...owner,started:old.getTime(),id:fake})]){
  await writeFile(marker,changed);await refuse(id(a),/desconhecido/)
 }
 await writeFile(marker,valid)
 await writeFile(lease,'outro');await refuse(id(a),/Lease de outro/);await writeFile(lease,owner.nonce)
 for(const bad of ['..','../dados','.runtime',data])await refuse(bad,/inválido/)
 assert.deepEqual(await tree(dirA),orphan)
 assert.equal(await readFile(join(game,'sentinela.txt'),'utf8'),'preservar')

 // Simular não muda nada. Aplicar remove só a órfã e repetir não tem efeito.
 assert.ok((await collect(id(a))).bytes>0)
 assert.deepEqual(await tree(dirA),orphan)
 await collect(id(a),{apply:true})
 assert.ok(!existsSync(dirA)&&existsSync(dirB))
 await assert.rejects(collect(id(a),{apply:true}),{code:'ENOENT'})

 // Uma coleta que cai no meio da remoção é retomada pela quarentena.
 const large=await session('coleta')
 await Promise.all(Array.from({length:40},async(_,i)=>{
  const dir=join(large.dir,'cache',String(i));await mkdir(dir)
  for(let n=0;n<100;n++)await writeFile(join(dir,n+'.txt'),'x')
 }))
 await large.finish({retain:true})
 const largeOwner=join(large.dir,'owner.json')
 await writeFile(largeOwner,JSON.stringify({...JSON.parse(await readFile(largeOwner,'utf8')),pid:owner.pid,started:old.getTime()}))
 await utimes(join(large.dir,'heartbeat'),old,old)
 const collector=spawn(process.execPath,['hub/runtime/session.mjs',large.id,'--aplicar'],{cwd:copy,windowsHide:true,stdio:'ignore'})
 running.add(collector)
 const quarantine=join(base,'.collect-'+large.id),verified=join(quarantine,'verified')
 const gone=once(collector,'exit')
 while(!existsSync(verified)&&collector.exitCode===null)await delay(1)
 collector.kill('SIGKILL');await gone
 assert.ok(existsSync(verified),'A coleta terminou antes da interrupção')
 await symlink(game,join(verified,'atalho'),'junction')
 await assert.rejects(resume(large.id,{apply:true}),/especial/)
 await unlink(join(verified,'atalho'))
 assert.ok((await resume(large.id)).resumed&&existsSync(verified))
 await resume(large.id,{apply:true})
 assert.ok(!existsSync(quarantine))

 // A outra suíte não percebeu nada. Depois dela, todo o temp da réplica sai.
 const [code]=await b.done
 assert.equal(code,0,b.log)
 assert.match(b.log,/Workspace OK/)
 assert.deepEqual(await readdir(base),[])
 await rmdir(base)

 const after=await control()
 const listed=JSON.parse(cli(after.env,'2d','list','--json')).projects
 assert.ok(JSON.stringify(listed).includes('controle'))
 const board=await mcp(after.env,'read',{})
 assert.deepEqual([board.revision,board.cards.map(c=>c.title)],[1,['Controle']])
 const panel=spawn(process.execPath,['hub/server.mjs'],{cwd:copy,env:after.env,windowsHide:true,stdio:['ignore','pipe','pipe','ipc']})
 running.add(panel);panel.done=once(panel,'exit')
 let output='';panel.stdout.on('data',c=>{output+=c})
 await until(()=>/em (http:\S+)\//.test(output),30000,'painel')
 const origin=/em (http:\S+)\//.exec(output)[1]
 assert.deepEqual((await (await fetch(origin+'/api/workbench')).json()).projects,['controle'])
 assert.equal((await fetch(origin+'/api/library')).status,200)
 panel.disconnect();await panel.done
 await after.run.finish()

 assert.deepEqual(await outside(),initial)
 assert.equal(git('status','--porcelain','--untracked-files=all','--ignored=no'),status)
 assert.match(git('check-ignore','-v','temp/prova'),/\.gitignore:\d+:\/temp\//)
 await until(()=>!processes(basename(top)).length,10000,'processos residuais: '+processes(basename(top)).join('\n'))
})
