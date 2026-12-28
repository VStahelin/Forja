// TRO: entrada deste código na Forja antiga por pull, troca de nome da pasta e volta, num clone sintético.
// Rodar direto, fora do inicializador: node --test hub/transicao/ensaio.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {existsSync} from 'node:fs';
import {mkdir,mkdtemp,readFile,readdir,rename,rm,symlink,unlink,writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {dirname,join} from 'node:path';
import {Client} from '@modelcontextprotocol/sdk/client/index.js';
import {StdioClientTransport} from '@modelcontextprotocol/sdk/client/stdio.js';
import {deOutra,root as repo} from '../ambiente.mjs';
import {colisoes,comparar,manifesto} from './manifesto.mjs';

const ANTIGA='59d2d841';
const roda=(cwd,cmd,args,env=process.env)=>{const r=spawnSync(cmd,args,{cwd,env,encoding:'utf8',windowsHide:true,maxBuffer:1<<28});return {...r,texto:r.stdout+r.stderr};};
const temBase=roda(repo,'git',['cat-file','-e',ANTIGA+'^{commit}']).status===0;

test('TRO-01 pull, quadros, troca de nome e volta sem perder arquivo',{timeout:300000,skip:!temBase&&'sem o commit antigo'||deOutra(tmpdir())&&'temporário dentro de outra Forja'},async t=>{
  const base=await mkdtemp(join(tmpdir(),'forja-troca-')),velha=join(base,'forja de assets'),nova=join(base,'forja'),casa=join(base,'casa'),quadros=join(casa,'.forja/kanban'),jogo=join(base,'jogo');
  const ligacoes=['node_modules','forja-2d/node_modules'];
  t.after(async()=>{for(const r of [velha,nova])for(const l of ligacoes)await unlink(join(r,l)).catch(()=>{});await rm(base,{recursive:true,force:true,maxRetries:10,retryDelay:200});});
  const env={};for(const [k,v] of Object.entries(process.env))if(!/^(FORJA_|FORGE_P|FORGE_I|ASSET_|ESTUDIO_|USERPROFILE$|HOME$)/i.test(k))env[k]=v;
  Object.assign(env,{HOME:casa,USERPROFILE:casa,FORGE_PORT:'0',PYTHONUTF8:'1'});
  const g=(...a)=>{const r=roda(velha,'git',a);assert.equal(r.status,0,a.join(' ')+'\n'+r.texto);return r.stdout.trim();};
  const grava=async(p,v)=>{await mkdir(dirname(p),{recursive:true});await writeFile(p,typeof v==='string'||Buffer.isBuffer(v)?v:JSON.stringify(v,null,2)+'\n');};

  // A antiga como está hoje: um commit só dela, um arquivo mudado, um novo e um ignorado.
  assert.equal(roda(base,'git',['clone','-q','--shared','--no-checkout',repo,velha]).status,0);
  await writeFile(join(velha,'.git/info/exclude'),'node_modules\n');
  g('config','user.name','Ensaio');g('config','user.email','ensaio@example.invalid');
  g('sparse-checkout','set','--no-cone','/*','!/Assets Libary/','/Assets Libary/generated/projects/wallbox/','/Assets Libary/generated/projects/ensaio/');
  g('checkout','-q','-B','main',ANTIGA);
  for(const l of ligacoes)await symlink(join(repo,l),join(velha,l),'junction');
  const P=join(velha,'Assets Libary/generated/projects/ensaio');
  const png=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==','base64');
  await grava(join(P,'2d/assets/salvo.png'),png);g('add','.');g('commit','-qm','Conteúdo do jogo');
  await grava(join(P,'2d/assets/novo.png'),png);await grava(join(P,'2d/source/_theme.ts'),'export {}\r\n');
  await grava(join(P,'3d/assets/x/model.bbmodel.bak'),'{"antigo":true}');
  const mudado=join(velha,'Assets Libary/generated/projects/wallbox/2d/source/_theme.ts');await writeFile(mudado,await readFile(mudado,'utf8')+'// edição sem commit\r\n');
  // Quadros antigos, com vínculo e backup dentro do jogo.
  const card={id:1,title:'Muralha',type:'task',parent:null,description:'',assignee:'',priority:'normal',status:'todo',archived:false,created:'2026-12-01T00:00:00.000Z',updated:'2026-12-01T00:00:00.000Z',comments:[]};
  const quadro=(revision,cards)=>({format:1,project:'ensaio',revision,next:9,cards});
  await grava(join(quadros,'ensaio.json'),quadro(7,[card,{...card,id:2,title:'Portão'}]));await grava(join(quadros,'ensaio.link.json'),{dir:jogo});
  await grava(join(jogo,'docs/planejamento/kanban-ensaio.json'),quadro(5,[card]));

  const foto=raiz=>manifesto(raiz,[quadros,jogo]),antes=await foto(velha);
  assert.deepEqual([...new Set(Object.values(antes.arquivos).map(x=>x.grupo))].sort(),['acervo','externo','ignorados','modificados','novos']);
  const vem=roda(repo,'git',['rev-parse','HEAD']).stdout.trim();
  g('fetch','-q',repo,vem);
  const {foraDoGit,nosDoisLados}=await colisoes(velha,vem);assert.deepEqual([foraDoGit,nosDoisLados],[[],[]]);
  g('tag','antes-da-reestruturacao');const inicio=performance.now();
  g('merge','--no-ff','-m','Forja reestruturada',vem);
  const depois=comparar(antes,await foto(velha));assert.deepEqual([depois.sumiram,depois.mudaram],[[],[]]);
  t.diagnostic(`Pull e conferência em ${Math.round(performance.now()-inicio)} ms, ${depois.iguais} arquivos iguais`);

  // Quadros: simulação não grava, cópia confere, e repetir não muda nada.
  const importar=(raiz,...a)=>roda(raiz,process.execPath,['hub/transicao/quadros.mjs',quadros,...a],env);
  assert.match(importar(velha).stdout,/Simulação/);assert.ok(!existsSync(join(velha,'.dados')));
  const copia=importar(velha,'--gravar');assert.equal(copia.status,0,copia.texto);assert.equal(importar(velha,'--gravar').status,0);
  // Uma janela antiga ainda gravou no lugar velho: a cópia que ninguém mexeu aqui acompanha.
  const tarde=quadro(8,[card,{...card,id:2,title:'Portão'},{...card,id:3,title:'Torre'}]);await grava(join(quadros,'ensaio.json'),tarde);
  assert.match(importar(velha,'--gravar').stdout,/atualizar/);assert.deepEqual(JSON.parse(await readFile(join(velha,'.dados/kanban/ensaio.json'),'utf8')),tarde);

  const mcp=async(raiz,uso)=>{
    const client=new Client({name:'ensaio',version:'1.0.0'});
    await client.connect(new StdioClientTransport({command:process.execPath,args:[join(raiz,'hub/kanban-mcp.mjs')],env,cwd:base}));
    try{return await uso(async(name,args={})=>{const r=await client.callTool({name,arguments:args});assert.ok(!r.isError,name+': '+r.content?.[0]?.text);return r.structuredContent;});}finally{await client.close();}
  };
  const cli=(raiz,...a)=>{const r=roda(raiz,process.execPath,a,env);assert.equal(r.status,0,r.texto);return r.stdout;};
  cli(velha,'hub/projetos/cli.mjs','criar','inedito','--nome','Inédito');cli(velha,'hub/catalogo/cli.mjs','sincronizar');
  const consulta=raiz=>mcp(raiz,async call=>({
    projetos:(await call('projeto_listar')).items.map(p=>p.projectId??p.id).sort(),
    pecas:(await call('asset_listar',{projectId:'ensaio'})).items.map(a=>a.id).sort(),
    quadro:(await call('kanban_read',{project:'ensaio'})).board}));
  const a=await consulta(velha);assert.ok(a.pecas.length>=2);assert.equal(a.quadro.revision,8);
  await mcp(velha,call=>call('kanban_backup',{project:'ensaio',revision:8}));
  assert.equal(JSON.parse(await readFile(join(jogo,'docs/planejamento/kanban-ensaio.json'),'utf8')).cards.length,3);
  const identidade=await readFile(join(velha,'Assets Libary/.forja/library.json'),'utf8');

  // Troca de nome: índice, identidade, vínculo e quadro continuam, sem sincronizar de novo.
  await rename(velha,nova);
  assert.deepEqual(await consulta(nova),a);
  cli(nova,'hub/projetos/cli.mjs','editar','inedito','--nome','Outro nome');cli(nova,'hub/catalogo/cli.mjs','sincronizar');
  assert.deepEqual((await consulta(nova)).pecas,a.pecas);assert.equal(await readFile(join(nova,'Assets Libary/.forja/library.json'),'utf8'),identidade);
  await mcp(nova,async call=>{const {board}=await call('kanban_update',{project:'ensaio',revision:8,id:1,patch:{status:'done'}});await call('kanban_backup',{project:'ensaio',revision:board.revision});});
  assert.equal((await readdir(join(nova,'.dados/catalogos'))).length,1);
  // O quadro andou aqui: importar de novo não volta atrás. Se andou nos dois lados, recusa.
  assert.match(importar(nova,'--gravar').stdout,/mais novo aqui/);await grava(join(quadros,'ensaio.json'),{...tarde,revision:9});
  const recusa=importar(nova,'--gravar');assert.equal(recusa.status,1);assert.match(recusa.stdout,/Nada foi gravado/);
  assert.equal(JSON.parse(await readFile(join(nova,'.dados/kanban/ensaio.json'),'utf8')).cards[0].status,'done');

  // Volta: o código antigo retorna por um commit novo, e o conteúdo fica, inclusive o que foi feito depois.
  await grava(join(nova,'Assets Libary/generated/projects/ensaio/2d/assets/tardio.png'),png);
  const v=(...x)=>{const r=roda(nova,'git',x);assert.equal(r.status,0,r.texto);return r.stdout.trim();};
  const antesDaVolta=await foto(nova);v('revert','--no-edit','-m','1','HEAD');
  const volta=comparar(antesDaVolta,await foto(nova));assert.deepEqual([volta.sumiram,volta.mudaram],[[],[]]);
  assert.equal(v('diff','--name-only','antes-da-reestruturacao','HEAD'),'');
  const lista=cli(nova,'--input-type=module','-e',"const {listLibrary}=await import('./hub/library.mjs');console.log((await listLibrary()).map(e=>e.path).join('\\n'))");
  for(const nome of ['salvo.png','novo.png','tardio.png'])assert.ok(lista.includes(nome),nome);
});
