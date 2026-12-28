import {session,fixtures,repo} from './session.mjs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {join} from 'node:path'
const suites={
 hub:['hub/test.mjs'],
 quadro:['--test','hub/kanban.test.mjs'],
 'quadro-ui':['hub/kanban-ui.test.mjs'],
 imagem:['--test','hub/imagem.test.mjs'],
 'imagem-ui':['hub/imagem-ui.test.mjs'],
 audio:['hub/cli.mjs','audio','testar'],
 estudio:['hub/estudio/estudio.test.mjs'],
 integracao:['--test','hub/runtime/integration.test.mjs'],
 descarte:['--test','hub/runtime/descarte.test.mjs'],
 isolamento:['--test','hub/runtime/session.test.mjs']
}
const guard=new URL('./guarda.mjs',import.meta.url).href
let active,cancelled=false
for(const signal of ['SIGINT','SIGTERM','SIGBREAK'])process.on(signal,()=>{
 cancelled=true;process.exitCode=130
 if(active?.connected)active.disconnect()
})
for(const name of process.argv.slice(2)){
 if(cancelled)break
 if(!Object.hasOwn(suites,name))throw Error('Suíte inválida')
 const run=await session(name)
 try{
  await fixtures(run)
  console.log('Executando',name,run.id)
  const child=active=spawn(process.execPath,['--import',guard,...suites[name]],{cwd:repo,env:run.env,stdio:['inherit','inherit','inherit','ipc'],windowsHide:true})
  const [code]=await once(child,'exit')
  if(code!==0)process.exitCode=1
  console.log('Resultado',name,code)
 }finally{await run.finish()}
}
