// Apoio dos testes do catálogo: acervo sintético, cliente stdio e leitura das respostas.
import {mkdir,writeFile} from 'node:fs/promises';
import {dirname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {Client} from '@modelcontextprotocol/sdk/client/index.js';
import {StdioClientTransport} from '@modelcontextprotocol/sdk/client/stdio.js';
import {session} from '../runtime/session.mjs';
export async function file(root,path,value){
  const target=join(root,path);
  await mkdir(dirname(target),{recursive:true});
  await writeFile(target,value);
}
export async function setup(t,name){
  const run=await session(name);
  t.after(()=>run.finish());
  const library=join(run.dir,'library'),home=run.env.FORJA_CATALOG_HOME;
  return {run,library,home};
}
export async function connect(t,run,{env={},args=[]}={}){
  const client=new Client({name:'catalogo',version:'1.0.0'});
  await client.connect(new StdioClientTransport({command:process.execPath,args:[...args,fileURLToPath(new URL('../kanban-mcp.mjs',import.meta.url))],env:{...run.env,...env}}));
  t.after(()=>client.close());
  const call=(name,input)=>client.callTool({name,arguments:input});
  return {client,call,data:async(name,input)=>{const r=await call(name,input);if(r.isError)throw Error(JSON.stringify(r));return r.structuredContent;}};
}
