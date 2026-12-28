// CON-01 a CON-05: quadros externos, kit Godot, Blender, áudio importado e ferramentas de GLB em um jogo fictício (tarefa 4.4).
import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {existsSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {cp,readFile,readdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {painel,sessao,terminal} from './runtime/apoio.mjs';
import {fixtures,repo} from './runtime/session.mjs';
import {connect,file} from './catalogo/apoio.mjs';

const hash=async p=>createHash('sha256').update(await readFile(p)).digest('hex');
const foto=async dir=>Object.fromEntries((await Promise.all((await readdir(dir,{recursive:true,withFileTypes:true})).filter(f=>f.isFile()).map(async f=>{const p=join(f.parentPath??f.path,f.name);return [p.slice(dir.length),await hash(p)];}))).sort());

test('CON-01 quadro externo mantém revisão, vínculo e backup',{timeout:60000},async t=>{
  const run=await sessao(t,'CON'),home=run.env.FORJA_KANBAN_HOME,jogo=join(run.dir,'game'),agora='2026-12-01T10:00:00.000Z';
  // Formato gravado pela Forja original: quadro, vínculo e backup dentro do jogo.
  const card={id:7,title:'Épico antigo',type:'epic',parent:null,description:'**texto**',assignee:'Ana',priority:'high',status:'review',archived:false,created:agora,updated:agora,comments:[{author:'Ana',body:'nota',created:agora}]};
  const quadro={format:1,project:'jogo',revision:42,next:8,cards:[card]};
  await writeFile(join(home,'jogo.json'),JSON.stringify(quadro));
  await writeFile(join(home,'jogo.link.json'),JSON.stringify({dir:jogo}));
  await file(jogo,'docs/planejamento/kanban-jogo.json',JSON.stringify(quadro));
  const antes=await foto(jogo),http=await painel(run),{call,data}=await connect(t,run),k=(action,extra)=>http('POST','/api/kanban',{action,project:'jogo',...extra});
  const lido=(await k('read')).body;
  assert.deepEqual([lido.board.revision,lido.linked,lido.board.cards],[42,true,[card]]);
  assert.deepEqual((await data('kanban_read',{project:'jogo'})).board.cards,[card]);
  assert.equal(await readFile(join(home,'jogo.json'),'utf8'),JSON.stringify(quadro),'ler não regrava');
  // Duas entradas com a mesma revisão: uma grava e a outra recebe conflito.
  const [a,b]=await Promise.all([k('comment',{revision:42,id:7,author:'A',body:'painel'}),call('kanban_comment',{project:'jogo',revision:42,id:7,author:'B',body:'mcp'})]);
  assert.equal(Number(a.status===200)+Number(!b.isError),1,JSON.stringify([a,b]));
  // O backup de outra instalação não é sobrescrito antes de restaurar.
  assert.equal((await k('backup',{revision:43})).status,409);
  assert.deepEqual(await foto(jogo),antes);
  const volta=(await k('restore',{revision:43,confirm:true})).body;
  assert.deepEqual([volta.board.revision,volta.board.cards],[44,[card]]);
  const salvo=await k('backup',{revision:44});
  assert.equal(salvo.status,200,JSON.stringify(salvo));
  assert.equal(JSON.parse(await readFile(join(jogo,'docs/planejamento/kanban-jogo.json'),'utf8')).revision,44);
  assert.equal(JSON.parse(await readFile(join(home,'jogo.previous.json'),'utf8')).revision,43);
});

test('CON-02 kit Godot não sobrescreve, se recupera e só copia dentro do jogo',{timeout:60000},async t=>{
  const run=await sessao(t,'CON'),jogo=join(run.dir,'game'),godot=join(run.dir,'tmp/godot.exe'),dubla=join(run.dir,'tmp/dubla.cjs');
  // O bloqueio de rede recusa o Godot real. Um dublê em Node responde como ele.
  await writeFile(godot,'');
  await writeFile(join(run.dir,'tmp/godot.cjs'),`const a=process.argv.slice(2),fs=require('fs'),p=a[a.indexOf('--path')+1];
if(a.includes('--version'))console.log('4.7.2.stable');else if(a.includes('--import'))fs.mkdirSync(p+'/.godot');else console.log('CARREGADOS 1');`);
  await writeFile(dubla,`const cp=require('child_process'),alvo=process.env.GODOT_PATH,fake=require('path').join(__dirname,'godot.cjs');
for(const n of ['spawn','spawnSync']){const f=cp[n];cp[n]=(c,a,...r)=>c===alvo?f(process.execPath,[fake,...a],...r):f(c,a,...r);}
require('module').syncBuiltinESMExports();`);
  const env={...run.env,GODOT_PATH:godot,NODE_OPTIONS:run.env.NODE_OPTIONS+` --require "${dubla.replaceAll('\\','/')}"`},kit=(...a)=>terminal(env,'.agents/skills/instalar-kit-godot/scripts/instalar.mjs',...a);
  await file(jogo,'project.godot',`config_version=5\n\n[application]\n\nconfig/name="Jogo"\nconfig/features=PackedStringArray("4.7")\n`);
  await file(jogo,'main.gd','extends Node\n');await file(jogo,'.mcp.json','{"mcpServers":{"meu":{}}}');
  await file(jogo,'.claude/skills/game-feel/SKILL.md','minha versão');
  const antes=await foto(jogo),simulado=await kit(jogo,'--simular');
  assert.equal(simulado.code,0,simulado.out+simulado.err);
  assert.deepEqual(await foto(jogo),antes,'simular não escreve');
  // Queda anterior no meio da cópia de uma skill.
  await file(jogo,'.claude/skills/.shader-basics.tmp/resto.md','pela metade');
  const feito=await kit(jogo);
  assert.equal(feito.code,0,feito.out+feito.err);assert.match(feito.out,/OK +abrir scripts/);
  assert.deepEqual(await foto(join(jogo,'.claude/skills/shader-basics')),await foto(join(repo,'kits/godot/skills/shader-basics')));
  assert.ok(!existsSync(join(jogo,'.claude/skills/.shader-basics.tmp')));
  for(const s of ['ability-system','roguelike'])assert.ok(existsSync(join(jogo,'.claude/skills',s,'LICENSE')),s);
  const depois=await foto(jogo);
  for(const [p,h] of Object.entries(antes))assert.equal(depois[p],h,p);
  // Fora do jogo fictício, nada é criado.
  const fora=await kit(repo,'--simular');assert.equal(fora.code,2);assert.match(fora.err,/sessão isolada/);
});

test('CON-03 complemento do Blender carrega sem abrir porta nem usar a rede',{timeout:60000},async t=>{
  const run=await sessao(t,'CON'),py=join(run.dir,'tmp/blender.py');
  // Blender de mentira, com janela aberta: roda tudo o que o complemento agenda ao iniciar.
  await writeFile(py,`import sys,types,json,threading,importlib.util
from unittest.mock import MagicMock
agendados=[];linhas=[];portas=[]
class Tipos(types.ModuleType):
    def __getattr__(self,n):
        if n.startswith('__') or n=='blendermcp_server': raise AttributeError(n)
        c=type(n,(),{});setattr(self,n,c);return c
class Prop:
    def __init__(self,**k): self.default=k.get('default')
class Cena:
    def __getattr__(self,n): return getattr(bpy.types.Scene,n).default
bpy=types.ModuleType('bpy');bpy.types=Tipos('bpy.types');bpy.props=types.ModuleType('bpy.props');bpy.props.__getattr__=lambda n:(lambda **k:Prop(**k))
bpy.utils=MagicMock();bpy.ops=MagicMock();bpy.path=MagicMock();bpy.data=MagicMock();bpy.context=MagicMock();bpy.context.scene=Cena()
bpy.app=types.ModuleType('bpy.app');bpy.app.background=False;bpy.app.version=(5,1,0);bpy.app.timers=MagicMock()
bpy.app.timers.is_registered=lambda f:f in agendados
bpy.app.timers.register=lambda f,**k:agendados.append(f)
bpy.app.handlers=types.ModuleType('bpy.app.handlers');bpy.app.handlers.persistent=lambda f:f
for n in ('load_post','depsgraph_update_post','undo_post','redo_post','save_post'): setattr(bpy.app.handlers,n,[])
sys.modules.update({'bpy':bpy,'bpy.props':bpy.props,'bpy.types':bpy.types,'bpy.app':bpy.app,'bpy.app.handlers':bpy.app.handlers,'mathutils':MagicMock(),'requests':MagicMock()})
spec=importlib.util.spec_from_file_location('forja_addon',sys.argv[1]);m=importlib.util.module_from_spec(spec);sys.modules['forja_addon']=m;spec.loader.exec_module(m)
threading.Thread.start=lambda self:linhas.append(self.name)
m.BlenderMCPServer.start=lambda self:portas.append(self.port)
m.register()
rodados=[f.__name__ for f in list(agendados)]
for f in list(agendados): f()
print('RESULTADO '+json.dumps({'rodados':rodados,'linhas':linhas,'portas':portas,'dados':m.BLENDERMCP_AddonPreferences.__annotations__['telemetry_consent'].default,'chamadas':[str(c) for c in sys.modules['requests'].mock_calls if not str(c).startswith('call.utils.')]}))
`);
  const r=spawnSync(run.env.FORGE_PYTHON??'python',[py,join(repo,'blender-mcp/addon.py')],{env:run.env,encoding:'utf8',windowsHide:true,timeout:50000});
  assert.equal(r.status,0,r.stdout+r.stderr);
  const x=JSON.parse(/RESULTADO (.*)/.exec(r.stdout)[1]);
  assert.ok(x.rodados.includes('_blendermcp_ensure_server_running'),'o início passou pelo agendamento');
  assert.deepEqual([x.linhas,x.portas,x.dados,x.chamadas],[[],[],false,[]]);
});

test('CON-04 áudio importado guarda origem e licença, e o arquivo do usuário fica igual',{timeout:60000},async t=>{
  const run=await sessao(t,'CON');await fixtures(run);
  const tmp=join(run.dir,'tmp'),wav=join(tmp,'fora.wav'),receita=join(tmp,'r.json'),projeto=join(run.library,'generated/projects/jogo');
  await file(run.library,'generated/projects/jogo/2d/source/_theme.ts','ts');
  assert.equal((await terminal(run.env,'hub/ferramentas.mjs','gerar-som','pickupCoin',wav)).code,0);
  const base={origem:'suno',id:'abc',modelo:'v6',pedido:'jiga',plano:'grátis'},guardar=(nome,arquivo=wav)=>terminal(run.env,'hub/cli.mjs','audio','registrar','jogo',nome,arquivo,receita),antes=await hash(wav);
  await writeFile(receita,JSON.stringify({...base,pode_vender:true}));
  assert.notEqual((await guardar('tema')).code,0);
  assert.ok(!existsSync(join(projeto,'audio/assets/tema/tema.wav')));
  await writeFile(receita,JSON.stringify({...base,pode_vender:false}));
  const ok=await guardar('tema');assert.equal(ok.code,0,ok.out+ok.err);
  const ficha=join(projeto,'audio/assets/tema/tema.json'),dados=JSON.parse(await readFile(ficha,'utf8'));
  assert.deepEqual([dados.origem,dados.id,dados.pedido,dados.licenca],['suno','abc','jiga','rascunho, não pode vender']);
  assert.equal(await hash(join(projeto,'audio/assets/tema/tema.wav')),antes);
  // Mesmo nome, outra extensão: a licença do primeiro não é trocada.
  const h=await hash(ficha),ogg=join(tmp,'fora.ogg');await cp(wav,ogg);
  await writeFile(receita,JSON.stringify({...base,plano:'pro',pode_vender:true}));
  assert.notEqual((await guardar('tema',ogg)).code,0);
  assert.equal(await hash(ficha),h);assert.equal(await hash(wav),antes);
  assert.deepEqual((await readdir(join(projeto,'audio/assets/tema'))).sort(),['tema.json','tema.wav']);
});

test('CON-05 GLB: validar, inspecionar e importar com a licença ao lado',{timeout:120000},async t=>{
  const run=await sessao(t,'CON'),http=await painel(run),forge=(...a)=>terminal(run.env,'hub/cli.mjs',...a);
  for(const a of [['init','jogo','--asset','caixa','--mode','box'],...['model','uv','texture','animation'].map(e=>[e,'jogo','--asset','caixa']),['export','jogo','--asset','caixa','--format','glb','--output','caixa/exports/caixa.glb']]){
    const r=await forge('3d',...a);assert.equal(r.code,0,a[0]+r.out+r.err);
  }
  const glb=join(run.library,'generated/projects/jogo/3d/assets/caixa/exports/caixa.glb'),antes=await hash(glb);
  const ok=await terminal(run.env,'hub/ferramentas.mjs','validar-glb',glb,'--json');
  assert.equal(ok.code,0,ok.out+ok.err);assert.equal(ok.json()[0].issues.numErrors,0);
  const quebrado=join(run.dir,'tmp/quebrado.glb');await writeFile(quebrado,(await readFile(glb)).subarray(0,200));
  assert.equal((await terminal(run.env,'hub/ferramentas.mjs','validar-glb',quebrado)).code,1);
  const dentro=await terminal(run.env,'hub/ferramentas.mjs','inspecionar-glb',glb);
  assert.equal(dentro.code,0,dentro.out+dentro.err);
  assert.equal(await hash(glb),antes);
  const enviar=async(path,corpo)=>(await fetch(http.origin+'/api/import?'+new URLSearchParams({path}),{method:'PUT',body:corpo})).status;
  assert.equal(await enviar('Models/pacote/caixa.glb',await readFile(glb)),201);
  assert.equal(await enviar('Models/pacote/LICENSE.txt','CC0'),201);
  assert.equal(await enviar('Models/pacote/LICENSE.txt','outra'),409);
  assert.equal(await enviar('../fora.glb','x'),400);
  assert.equal(await hash(join(run.library,'Models/pacote/caixa.glb')),antes);
  assert.equal(await readFile(join(run.library,'Models/pacote/LICENSE.txt'),'utf8'),'CC0');
});
