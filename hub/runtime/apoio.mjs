// Apoio dos testes que usam o painel e o terminal de verdade, dentro de uma sessão isolada.
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import {repo,session} from './session.mjs';

export async function terminal(env,script,...args){
  const child=spawn(process.execPath,[script,...args],{cwd:repo,env,windowsHide:true,stdio:['ignore','pipe','pipe']});
  let out='',err='';child.stdout.on('data',c=>out+=c);child.stderr.on('data',c=>err+=c);
  const [code]=await once(child,'close');
  return {code,out,err,json:()=>JSON.parse(out)};
}
// Encerra os processos antes de recolher a pasta: no Windows, um processo vivo impede a remoção.
export async function sessao(t,suite){
  const run=await session(suite);run.aoSair=[];
  t.after(async()=>{for(const fim of run.aoSair)await fim();await run.finish();});
  return run;
}
export async function painel(run,env=run.env){
  const child=spawn(process.execPath,['hub/server.mjs'],{cwd:repo,env,windowsHide:true,stdio:['ignore','pipe','pipe','ipc']}),fim=once(child,'exit');
  run.aoSair.push(async()=>{if(child.connected)child.disconnect();await fim;});
  let text='';for(const c of [child.stdout,child.stderr])c.on('data',d=>text+=d);
  for(let i=0;i<400&&!/em (http:\S+)\//.test(text)&&child.exitCode===null;i++)await new Promise(r=>setTimeout(r,75));
  const origin=/em (http:\S+)\//.exec(text)?.[1];
  assert.ok(origin,text);
  const http=async(method,path,body)=>{
    const r=await fetch(origin+path,{method,...(body&&{headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})});
    return {status:r.status,body:await r.json()};
  };
  return Object.assign(http,{origin,child,fim});
}
