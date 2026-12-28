import test from 'node:test'
import assert from 'node:assert/strict'
import {readFile,writeFile,access,lstat,utimes} from 'node:fs/promises'
import {join} from 'node:path'
import {session,collect,base} from './session.mjs'

test('ISO-01 | concorrência, lease, marcador, descarte e sentinela',async()=>{
 const a=await session('teste-a'), b=await session('teste-b')
 try{
  assert.notEqual(a.env.TMP,b.env.TMP)
  for(const key of ['HOME','TEMP','FORJA_KANBAN_HOME','ASSET_LIBRARY_ROOT','FORGE_PROJECTS_ROOT','FORGE_INSTRUMENTOS','FORJA_GOOGLE_ENV','FORJA_RUNTIME']){
   assert.ok(a.env[key].startsWith(a.dir))
  }
  assert.equal(a.env.GEMINI_API_KEY,undefined)
  const sentinel=join(b.home,'persistente')
  await writeFile(sentinel,'preservar')
  const file=join(a.dir,'owner.json'),m=await readFile(file)
  await assert.rejects(collect(a.id,{apply:true}),/ativa/)
  await assert.rejects(collect('..',{apply:true}),/inválido/)
  await writeFile(file,'{}')
  await assert.rejects(collect(a.id),/desconhecido/)
  await writeFile(file,m)
  await a.finish()
  await assert.rejects(access(a.dir),{code:'ENOENT'})
  assert.equal(await readFile(sentinel,'utf8'),'preservar')
  const owner=join(b.dir,'owner.json'),data=JSON.parse(await readFile(owner))
  await b.finish({retain:true})
  const old=new Date(Date.now()-90000000)
  await writeFile(owner,JSON.stringify({...data,pid:2147483646,started:old.getTime()}))
  await utimes(join(b.dir,'heartbeat'),old,old)
  assert.ok((await collect(b.id)).bytes>0)
  assert.equal(await readFile(sentinel,'utf8'),'preservar')
  await collect(b.id,{apply:true})
  await assert.rejects(lstat(join(base,b.id)),{code:'ENOENT'})
 }finally{await a.finish();await b.finish()}
})
