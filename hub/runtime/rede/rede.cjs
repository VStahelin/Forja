// Bloqueio de rede dos testes. Pré-carregado por NODE_OPTIONS em todo Node da execução; sitecustomize.py faz o mesmo no Python.
// Só passa o que fica neste computador. É proteção contra saída acidental, não contra código hostil.
// É CommonJS e entra por --require porque --import termina depois do início de um worker, que escaparia do bloqueio.
'use strict'
const cp=require('node:child_process'),dgram=require('node:dgram'),dns=require('node:dns'),net=require('node:net')
const {appendFileSync}=require('node:fs'),{syncBuiltinESMExports}=require('node:module'),{basename,delimiter,join}=require('node:path')

const here=__dirname,load=`--require "${__filename.replaceAll('\\','/')}"`,dead='http://127.0.0.1:9'
const registro=process.env.FORJA_RUN&&join(process.env.FORJA_RUN,'logs/rede.log')
const local=host=>{
 const h=String(host??'localhost').toLowerCase().replace(/^\[|\]$/g,'')
 return h===''||h==='localhost'||h==='::1'||/^(?:::ffff:)?127\.\d+\.\d+\.\d+$/.test(h)
}
function refuse(kind,target){
 const file=process.env.FORJA_RUN?join(process.env.FORJA_RUN,'logs/rede.log'):registro
 if(file)try{appendFileSync(file,JSON.stringify({processo:'node',tipo:kind,destino:String(target)})+'\n')}catch{}
 return Object.assign(Error(`Rede externa bloqueada nos testes: ${kind} ${target}`),{code:'REDE_BLOQUEADA'})
}

// Ambiente que todo processo filho recebe, mesmo quando quem o abre monta um ambiente do zero.
function proteger(env){
 const out={...env},key=name=>Object.keys(out).find(k=>k.toUpperCase()===name)??name
 const options=key('NODE_OPTIONS'),python=key('PYTHONPATH')
 if(!out[options]?.includes(load))out[options]=[out[options],load].filter(Boolean).join(' ')
 if(out[python]?.split(delimiter)[0]!==here)out[python]=[here,...(out[python]??'').split(delimiter).filter(p=>p&&p!==here)].join(delimiter)
 if(!out.FORJA_RUN&&process.env.FORJA_RUN)out.FORJA_RUN=process.env.FORJA_RUN
 for(const name of ['HTTP_PROXY','HTTPS_PROXY','ALL_PROXY'])out[key(name)]=dead
 out[key('NO_PROXY')]='localhost,127.0.0.1,::1'
 return Object.assign(out,{GIT_ALLOW_PROTOCOL:'file',GIT_TERMINAL_PROMPT:'0',npm_config_offline:'true'})
}

const conhecidos=/^(?:node|npm|npx|tsx|esbuild|py|python[\d.]*|git|taskkill|tasklist|powershell|cmd|sh|bash|ps|ffmpeg|ffprobe)$/
const navegador=/^(?:chrome|chromium|headless_shell|chrome-headless-shell|msedge)$/
const programa=file=>basename(String(file).replaceAll('\\','/')).toLowerCase().replace(/\.(?:exe|cmd|bat)$/,'')
// Navegador: tudo que não é local vai para um proxy morto, inclusive DNS, e WebRTC não usa UDP fora dele.
const semRede=['--proxy-server='+dead,'--proxy-bypass-list=127.0.0.1;localhost;[::1]','--force-webrtc-ip-handling-policy=disable_non_proxied_udp','--disable-quic','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1, EXCLUDE [::1]']
function liberar(file){
 const name=programa(file)
 if(navegador.test(name))return true
 if(!conhecidos.test(name))throw refuse('programa',name)
 return false
}

if(!globalThis[Symbol.for('forja.rede')]){
 globalThis[Symbol.for('forja.rede')]=true
 const connect=net.Socket.prototype.connect
 net.Socket.prototype.connect=function(...args){
  const first=Array.isArray(args[0])?args[0][0]:args[0]
  let host,path
  if(first&&typeof first==='object')({host,path}=first)
  else if(typeof first==='string'&&!/^\d+$/.test(first))path=first
  else if(typeof args[1]==='string')host=args[1]
  // Pipe do Windows em outra máquina também é rede.
  const remote=path?/^[\\/]{2}(?![.?][\\/])/.test(path):!local(host)
  if(!remote)return connect.apply(this,args)
  // Como numa conexão real, o erro chega depois que quem chamou já pôde escutar.
  const error=refuse('tcp',path||`${host}:${first?.port??first}`)
  this.connecting=true
  setImmediate(()=>this.destroy(error))
  return this
 }
 for(const [target,promised] of [[dns,false],[dns.promises,true],[dns.Resolver.prototype,false],[dns.promises.Resolver.prototype,true]])
  for(const name of Object.getOwnPropertyNames(target)){
   if(!/^(?:lookup|lookupService|reverse|resolve\w*)$/.test(name)||typeof target[name]!=='function')continue
   const original=target[name]
   target[name]=function(host,...rest){
    if(local(host)||name==='lookup'&&net.isIP(host))return original.call(this,host,...rest)
    const error=refuse('dns',host)
    if(promised)return Promise.reject(error)
    const done=rest.at(-1)
    if(typeof done!=='function')throw error
    process.nextTick(done,error)
    return {}
   }
  }
 for(const name of ['send','connect']){
  const original=dgram.Socket.prototype[name]
  dgram.Socket.prototype[name]=function(...args){
   const host=args.slice(1).find(a=>typeof a==='string'&&!/^\d+$/.test(a))
   if(local(host))return original.apply(this,args)
   const error=refuse('udp',host),done=args.at(-1)
   if(typeof done==='function')process.nextTick(done,error)
   else process.nextTick(()=>this.emit('error',error))
  }
 }
 const start=cp.ChildProcess.prototype.spawn
 cp.ChildProcess.prototype.spawn=function(options){
  const browser=liberar(options.file)
  const env=Object.fromEntries((options.envPairs??Object.entries(process.env).map(([k,v])=>k+'='+v)).map(p=>{const at=p.indexOf('=',1);return [p.slice(0,at),p.slice(at+1)]}))
  return start.call(this,{...options,envPairs:Object.entries(proteger(env)).map(([k,v])=>k+'='+v),args:browser?[...options.args,...semRede]:options.args})
 }
 for(const name of ['spawnSync','execFileSync','execSync']){
  const original=cp[name]
  cp[name]=function(file,...rest){
   const list=Array.isArray(rest[0])?rest.shift():[],given=rest[0]??{}
   const options={...given,env:proteger(given.env??process.env)}
   if(name==='execSync')return original(file,options)
   if(!given.shell&&liberar(file))list.push(...semRede)
   return original(file,list,options)
  }
 }
 Object.assign(process.env,proteger(process.env))
 syncBuiltinESMExports()
}
module.exports={proteger}
