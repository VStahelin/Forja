// Suítes próprias dos geradores 2D e 3D dentro da sessão. Cada arquivo de teste roda em processo próprio, até quatro ao mesmo tempo.
// Os testes escrevem na própria pasta do gerador, então rodam numa cópia do código dentro da sessão.
// node hub/runtime/suite.mjs gerador-2d gerador-3d
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {cp,readdir,rm,symlink,unlink} from 'node:fs/promises'
import {join} from 'node:path'
import {repo} from './session.mjs'
const [engine,only]=process.argv.slice(2),origin=join(repo,'forja-'+engine)
if(!process.env.FORJA_RUN)throw Error('Rode por hub/runtime/suite.mjs')
const cwd=join(process.env.FORJA_RUN,'tmp/forja-'+engine),modules=join(cwd,'node_modules')
await cp(origin,cwd,{recursive:true,filter:path=>!/[\\/](?:node_modules|\.runtime|__pycache__|temp|dist)$/.test(path)})
if(engine==='2d')await symlink(join(origin,'node_modules'),modules,'junction')
const names=(await readdir(join(cwd,'tests'))).filter(n=>engine==='2d'?n.endsWith('.test.ts'):/^test_.*\.py$/.test(n)).filter(n=>!only||n.includes(only)).sort()
const command=name=>engine==='2d'?[process.execPath,[join(cwd,'node_modules/tsx/dist/cli.mjs'),'tests/'+name]]
 :[process.env.FORGE_PYTHON??'python3',['-m','unittest','discover','-s','tests','-p',name]]
const env={...process.env}
// O 2D é testado no modo avulso, com projects/ na própria pasta. O modo com biblioteca central é da suíte hub.
if(engine==='2d')delete env.FORGE_PROJECTS_ROOT
// Os testes 3D leem a saída do cmd na codificação do Windows, como num terminal comum.
else delete env.PYTHONUTF8
const queue=[...names],failed=[]
if(!names.length)throw Error('Nenhum teste encontrado')
try{
await Promise.all(Array.from({length:4},async()=>{
 for(let name;(name=queue.shift());){
  const started=Date.now(),[file,args]=command(name)
  const child=spawn(file,args,{cwd,env,windowsHide:true,stdio:['ignore','pipe','pipe']})
  let text='';child.stdout.on('data',c=>text+=c);child.stderr.on('data',c=>text+=c)
  const [code]=await once(child,'close')
  if(code)failed.push(name)
  console.log(code?'FALHOU':'ok',name,((Date.now()-started)/1000).toFixed(1)+' s'+(code?'\n'+text.slice(-3000):''))
 }
}))
}finally{
 // A coleta da sessão recusa links. unlink remove só a junction, nunca as dependências.
 if(engine==='2d')await unlink(modules)
 await rm(cwd,{recursive:true,force:true,maxRetries:5,retryDelay:200})
}
console.log(`${names.length-failed.length} de ${names.length} arquivos passaram`)
if(failed.length)process.exitCode=1
