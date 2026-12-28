// Pré-carregado em cada suíte. Se o inicializador cair ou cancelar, encerra a suíte e tudo o que ela abriu.
import {spawnSync} from 'node:child_process'
if(process.channel){
 process.channel.unref()
 process.once('disconnect',()=>{
  if(process.platform==='win32')spawnSync('taskkill',['/T','/F','/PID',String(process.pid)],{windowsHide:true,stdio:'ignore'})
  process.exit(130)
 })
 process.channel.unref()
}
