// Prova do bloqueio. Os destinos são reservados para documentação (RFC 5737 e RFC 2606): mesmo sem bloqueio, nada chegaria a um serviço real.
import test from 'node:test'
import assert from 'node:assert/strict'
import {spawn,spawnSync,execFileSync,execSync} from 'node:child_process'
import {once} from 'node:events'
import {createServer} from 'node:http'
import {readFile,writeFile,unlink} from 'node:fs/promises'
import {createRequire} from 'node:module'
import {join} from 'node:path'
import {session,repo} from '../session.mjs'
const require=createRequire(join(repo,'forja-2d/package.json'))

const node=`
import net from 'node:net';import dns from 'node:dns';import dgram from 'node:dgram';import https from 'node:https';import tls from 'node:tls';import {Worker} from 'node:worker_threads';
const local=process.argv.at(-1),out={};
const code=async(name,run)=>{try{await run();out[name]='passou'}catch(e){out[name]=e.cause?.code??e.code??e.message}};
const event=s=>new Promise((ok,no)=>{s.once('connect',ok);s.once('error',no)});
await code('fetch',()=>fetch('http://192.0.2.1/'));
await code('nome',()=>fetch('https://example.invalid/'));
await code('tcp',()=>event(net.connect(80,'192.0.2.1')));
await code('tls',()=>event(tls.connect({port:443,host:'192.0.2.1'})));
await code('https',()=>new Promise((ok,no)=>https.get('https://192.0.2.1/',ok).on('error',no)));
await code('ipv6',()=>event(net.connect({port:80,host:'2001:db8::1'})));
await code('lookup',()=>new Promise((ok,no)=>dns.lookup('example.invalid',e=>e?no(e):ok())));
await code('resolve',()=>dns.promises.resolve4('example.invalid'));
await code('resolver',()=>new dns.promises.Resolver().resolveTxt('example.invalid'));
await code('udp',()=>new Promise((ok,no)=>{const s=dgram.createSocket('udp4');s.send('x',53,'192.0.2.1',e=>{s.close();e?no(e):ok()})}));
await code('worker',()=>new Promise((ok,no)=>new Worker("fetch('http://192.0.2.1/').then(()=>{},e=>{throw Object.assign(Error(),{code:e.cause.code})})",{eval:true}).on('error',no).on('exit',ok)));
await code('local',async()=>{if(await(await fetch(local)).text()!=='ok')throw Error('local')});
console.log(JSON.stringify(out));`
const esperado={fetch:'REDE_BLOQUEADA',nome:'REDE_BLOQUEADA',tcp:'REDE_BLOQUEADA',tls:'REDE_BLOQUEADA',https:'REDE_BLOQUEADA',ipv6:'REDE_BLOQUEADA',
 lookup:'REDE_BLOQUEADA',resolve:'REDE_BLOQUEADA',resolver:'REDE_BLOQUEADA',udp:'REDE_BLOQUEADA',worker:'REDE_BLOQUEADA',local:'passou'}
const python=`
import asyncio,json,socket,subprocess,sys,urllib.request
out={}
def code(name,run):
    try: run(); out[name]='passou'
    except Exception as e: out[name]='REDE_BLOQUEADA' if 'REDE_BLOQUEADA' in str(e) else type(e).__name__
direct=urllib.request.build_opener(urllib.request.ProxyHandler({}))
code('tcp',lambda:socket.create_connection(('192.0.2.1',80),2))
code('dns',lambda:socket.getaddrinfo('example.invalid',80))
code('udp',lambda:socket.socket(socket.AF_INET,socket.SOCK_DGRAM).sendto(b'x',('192.0.2.1',53)))
code('urllib',lambda:direct.open('http://192.0.2.1/',timeout=2))
code('asyncio',lambda:asyncio.run(asyncio.wait_for(asyncio.open_connection('192.0.2.1',80),2)))
def ok():
    assert direct.open(sys.argv[1],timeout=5).read()==b'ok'
    async def local():
        r,w=await asyncio.open_connection('127.0.0.1',int(sys.argv[1].rsplit(':',1)[1].strip('/'))); w.close()
    asyncio.run(local())
code('local',ok)
if len(sys.argv)<3: out['filho']=json.loads(subprocess.run([sys.executable,'-c',sys.stdin.read(),sys.argv[1],'x'],capture_output=True,text=True).stdout)
print(json.dumps(out))`
const esperadoPy={tcp:'REDE_BLOQUEADA',dns:'REDE_BLOQUEADA',udp:'REDE_BLOQUEADA',urllib:'REDE_BLOQUEADA',asyncio:'REDE_BLOQUEADA',local:'passou'}

const rodar=async(file,args,{env,input}={})=>{
 const child=spawn(file,args,{env,cwd:repo,windowsHide:true,stdio:['pipe','pipe','pipe']})
 child.stdin.end(input);let out='',err='';child.stdout.on('data',c=>out+=c);child.stderr.on('data',c=>err+=c)
 await once(child,'close');return {out,err}
}

test('REDE-01 | rede externa recusada no Node, no Python, no navegador e nos filhos',{timeout:90000},async t=>{
 const run=await session('REDE'),log=join(run.dir,'logs/rede.log')
 const server=createServer((_,res)=>res.end('ok')).listen(0,'127.0.0.1');await once(server,'listening')
 const url=`http://127.0.0.1:${server.address().port}/`
 t.after(async()=>{server.close();await run.finish()})
 const json=({out,err})=>{try{return JSON.parse(out)}catch{assert.fail(out+err)}}
 const args=['--input-type=module','-e',node,url],py=run.env.FORGE_PYTHON??'python3'
 const cenario=join(run.dir,'tmp/cenario.mjs');await writeFile(cenario,node)
 // Um filho com ambiente montado do zero ainda recebe o bloqueio.
 const limpo={FORJA_RUN:run.dir,...Object.fromEntries(Object.entries(run.env).filter(([k])=>/^(?:path|systemroot)$/i.test(k)))}
 const [direto,vazio,npm,python1]=await Promise.all([
  rodar(process.execPath,args,{env:run.env}),rodar(process.execPath,args,{env:limpo}),
  rodar(process.execPath,[run.env.npm_execpath,'exec','--offline','-c',`node "${cenario}" ${url}`],{env:run.env}),
  rodar(py,['-c',python,url],{env:run.env,input:python})])
 for(const r of [direto,vazio,npm])assert.deepEqual(json(r),esperado)
 assert.deepEqual(json(python1),{...esperadoPy,filho:esperadoPy})
 // Formas síncronas e programa fora da lista.
 const curto="fetch('http://192.0.2.1/').catch(e=>console.log(e.cause.code))"
 assert.match(spawnSync(process.execPath,['-e',curto],{env:limpo,encoding:'utf8'}).stdout,/REDE_BLOQUEADA/)
 assert.match(execFileSync(process.execPath,['-e',curto],{env:limpo,encoding:'utf8'}),/REDE_BLOQUEADA/)
 assert.match(execSync(`"${process.execPath}" -e "${curto}"`,{env:run.env,encoding:'utf8'}),/REDE_BLOQUEADA/)
 assert.throws(()=>spawn('curl',[url]),{code:'REDE_BLOQUEADA'})
 assert.throws(()=>spawnSync('curl.exe',[url]),{code:'REDE_BLOQUEADA'})
 assert.match(spawnSync('git',['ls-remote','https://example.invalid/x.git'],{env:run.env,encoding:'utf8'}).stderr,/not allowed/)
 const linhas=(await readFile(log,'utf8')).trim().split('\n').map(JSON.parse)
 for(const processo of ['node','python'])for(const tipo of ['tcp','dns','udp'])assert.ok(linhas.some(l=>l.processo===processo&&l.tipo===tipo),processo+tipo)
 // As tentativas acima são a prova. Sem apagar o registro, a própria suíte seria reprovada.
 if(process.env.FORJA_RUN)await unlink(join(process.env.FORJA_RUN,'logs/rede.log')).catch(()=>{})
})

test('REDE-02 | navegador aberto pelo Node e pelo Python só alcança este computador',{timeout:90000},async t=>{
 const run=await session('REDE')
 const server=createServer((_,res)=>res.end('ok')).listen(0,'127.0.0.1');await once(server,'listening')
 const url=`http://127.0.0.1:${server.address().port}/`
 t.after(async()=>{server.close();await run.finish()})
 const {chromium}=require('playwright'),browser=await chromium.launch({env:run.env})
 try{
  const page=await browser.newPage()
  assert.equal(await (await page.goto(url)).text(),'ok')
  for(const alvo of ['http://192.0.2.1/','http://example.invalid/'])await assert.rejects(page.goto(alvo,{timeout:15000}),/ERR_PROXY_CONNECTION_FAILED/)
  // WebRTC só pode oferecer endereço por UDP se escapar do proxy.
  const candidatos=await page.evaluate(async()=>{
   const pc=new RTCPeerConnection({iceServers:[{urls:'stun:192.0.2.1:3478'}]}),found=[]
   pc.createDataChannel('x');pc.onicecandidate=e=>{if(e.candidate?.candidate)found.push(e.candidate.candidate)}
   await pc.setLocalDescription(await pc.createOffer());await new Promise(r=>setTimeout(r,1500));pc.close();return found})
  assert.deepEqual(candidatos.filter(c=>/ udp /i.test(c)),[])
 }finally{await browser.close()}
 const script=`import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); page=b.new_page(); print(page.goto(sys.argv[1]).text())
    try: page.goto('http://192.0.2.1/',timeout=15000); print('passou')
    except Exception as e: print(str(e).split(' at ')[0])
    b.close()`
 const r=await rodar(run.env.FORGE_PYTHON??'python3',['-c',script,url],{env:run.env})
 assert.match(r.out,/^ok\s+[\s\S]*ERR_PROXY_CONNECTION_FAILED/,r.err)
})
