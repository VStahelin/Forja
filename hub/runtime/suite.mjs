import {session,fixtures,repo} from './session.mjs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {join} from 'node:path'
import {readFile} from 'node:fs/promises'
// O front inteiro numa vez, ou em três partes que podem rodar ao mesmo tempo.
const telas=[['brilho','rolagem','ordem','replica'],['bancadas','dois','tres','rig','musica'],['tipos','midia','quadro','paridade']]
const front=partes=>['--test','--test-concurrency=1',...partes.flat().map(n=>'hub/estudio/'+n+'.test.mjs')]
const suites={
 front:front(telas),'front-1':front([telas[0]]),'front-2':front([telas[1]]),'front-3':front([telas[2]]),
 hub:['hub/test.mjs'],
 quadro:['--test','hub/kanban.test.mjs'],
 'quadro-ui':['--test','hub/estudio/quadro.test.mjs'],
 imagem:['--test','hub/imagem.test.mjs'],
 'imagem-ui':['hub/imagem-ui.test.mjs'],
 'imagem-elevenlabs':['--test','hub/elevenlabs.test.mjs'],
 audio:['hub/cli.mjs','audio','testar'],
 estudio:['hub/estudio/estudio.test.mjs'],
 'gerador-2d':['hub/runtime/geradores.mjs','2d'],
 'gerador-3d':['hub/runtime/geradores.mjs','3d'],
 projetos:['--test','--test-concurrency=1','hub/ambiente.test.mjs','hub/projetos/projetos.test.mjs','hub/projetos/entradas.test.mjs'],
 catalogo:['--test','--test-concurrency=1','hub/catalogo/catalogo.test.mjs','hub/catalogo/http.test.mjs','hub/catalogo/volume.test.mjs'],
 motores:['--test','--test-concurrency=1','hub/engines.test.mjs','hub/execucao.test.mjs','hub/imagem-operacoes.test.mjs','hub/conectores.test.mjs'],
 integracao:['--test','hub/runtime/integration.test.mjs'],
 descarte:['--test','hub/runtime/descarte.test.mjs'],
 rede:['--test','hub/runtime/rede/rede.test.mjs'],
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
  // Tentativa recusada também reprova: a suíte não pode depender da rede.
  const attempts=await readFile(join(run.dir,'logs/rede.log'),'utf8').catch(e=>{if(e.code!=='ENOENT')throw e;return ''})
  if(attempts){process.exitCode=1;console.log('Tentativas de rede externa recusadas em '+name+':\n'+attempts.trimEnd())}
  console.log('Resultado',name,code)
 }finally{await run.finish()}
}
