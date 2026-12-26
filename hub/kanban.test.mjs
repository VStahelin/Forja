import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

test('Kanban local, concorrência, MCP e restauração', async t => {
  const temp=await mkdtemp(join(tmpdir(),'forja-kanban-'));
  process.env.FORJA_KANBAN_HOME=join(temp,'local');
  const {execute,link}=await import('./kanban.mjs');
  const project='teste';
  const run=(action,revision,params={})=>execute(action,{project,revision,...params});
  const client=new Client({name:'test',version:'1.0.0'});
  t.after(async()=>{await client.close();await rm(temp,{recursive:true,force:true});});
  await client.connect(new StdioClientTransport({command:process.execPath,
    args:[fileURLToPath(new URL('./kanban-mcp.mjs',import.meta.url))],
    env:{...process.env,FORJA_KANBAN_HOME:process.env.FORJA_KANBAN_HOME}}));
  assert.equal((await client.listTools()).tools.length,10);
  await assert.rejects(execute('read',{project:'../x'}));
  await assert.rejects(link(project,fileURLToPath(new URL('../',import.meta.url))));
  await link(project,temp);
  const invoke=async(action,args)=>client.callTool({name:'kanban_'+action,arguments:{project,...args}});
  const result=await invoke('create',{revision:0,card:{title:'Épico',type:'epic'}});
  assert.equal(result.structuredContent.board.cards[0].id,1);
  await run('create',1,{card:{title:'Tarefa',parent:1,assignee:'Lia',description:'**OK**'}});
  await run('create',2,{card:{title:'Filha',type:'subtask',parent:2}});
  await assert.rejects(run('update',3,{id:2,patch:{parent:3}}));
  await assert.rejects(run('update',3,{id:1,patch:{archived:true}}));
  const edited=await invoke('update',{revision:3,id:2,patch:{priority:'urgent'}});
  assert.equal(edited.structuredContent.board.cards[1].assignee,'Lia');
  await run('move',4,{id:3,status:'todo',before:1});
  const race=await Promise.allSettled([1,2].map(id=>run('comment',5,{id,author:'Ana',body:'**Olá**'})));
  assert.equal(race.filter(r=>r.status==='fulfilled').length,1);
  const {path}=await run('backup',6);
  const snapshot=JSON.parse(await readFile(path,'utf8'));
  assert.deepEqual(snapshot.cards.map(x=>x.id),[3,1,2]);
  assert.equal(snapshot.cards.flatMap(x=>x.comments).length,1);
  await run('update',6,{id:3,patch:{archived:true}});
  const restored=await run('restore',7,{confirm:true});
  assert.deepEqual(restored.board.cards,snapshot.cards);
  assert.equal(restored.board.revision,8);
  await writeFile(path,JSON.stringify({...snapshot,project:'outro'}));
  await assert.rejects(run('restore',8,{confirm:true}));
  assert.equal((await invoke('read',{})).structuredContent.board.revision,8);
  assert.deepEqual((await execute('read',{project:'outro'})).board.cards,[]);
});
