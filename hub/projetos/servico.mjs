// Projetos para as três entradas: painel, terminal e MCP. O registro decide quem é o projeto, e os geradores só rodam por aqui.
import {createHash} from 'node:crypto';
import {existsSync} from 'node:fs';
import {mkdir} from 'node:fs/promises';
import {isAbsolute,join,relative,resolve} from 'node:path';
import lockfile from 'proper-lockfile';
import {kanbanHome,registroHome} from '../ambiente.mjs';
import {createCatalog} from '../catalogo/store.mjs';
import {gameRoot,link as vincularQuadro,vinculo as vinculoDoQuadro} from '../kanban.mjs';
import {capturar,forge2d,forge3d,library,projects,raizUnica,root} from '../workspace.mjs';
import {fail,json} from './files.mjs';
import {createRegistry} from './index.mjs';

const home=registroHome();
export const registro=createRegistry({library,home,boards:kanbanHome()});
const catalogo=createCatalog({library});
const motores=['2d','3d','audio'],id=/^[a-z0-9][a-z0-9_-]{0,79}$/;
const leituras={
  '2d':['list','inspect','check','capture'],
  '3d':['status','inspect','view','doctor'],
  audio:['lista','instrumentos','conferir','vozes','comparar','analisar','testar'],
};
const comecos={'2d':['new-project'],'3d':['project'],audio:['novo','registrar']};
export const soLeitura=(engine,args)=>!args.length||args.includes('--help')||args.includes('-h')||leituras[engine]?.includes(args[0]);

// Projetos citados no comando, pelo ID ou por um caminho dentro da biblioteca.
export function projetosDe(engine,args){
  const found=new Set(),cwd=engine==='2d'?forge2d:engine==='3d'?forge3d:root;
  const direct=engine==='2d'?args[1]:engine==='audio'&&['novo','tocar','registrar'].includes(args[0])?args[1]:null;
  if(direct&&id.test(direct))found.add(direct);
  for(const arg of args){
    const value=arg.startsWith('--')?arg.slice(arg.indexOf('=')+1):arg;
    if(!/[\\/]/.test(value)||/[\r\n\0]/.test(value))continue;
    const rel=relative(projects,resolve(cwd,value));
    if(!rel||isAbsolute(rel)||rel.startsWith('..'))continue;
    const name=rel.split(/[\\/]/)[0].toLowerCase();
    if(id.test(name))found.add(name);
  }
  return [...found];
}

// Arquivado, em conflito ou apelido de outro não recebe gerações. Pasta antiga sem registro continua funcionando.
export async function liberar(projectId){
  raizUnica();
  const items=await registro.list(),item=items.find(p=>p.projectId===projectId);
  if(item?.state==='archived')fail('ARCHIVED','O projeto está arquivado. Restaure-o antes de gerar.',409);
  if(item?.state==='conflict')fail('CONFLICT','O registro deste projeto tem um conflito. Corrija antes de gerar.',409);
  const dono=items.find(p=>p.aliases?.includes(projectId));
  if(dono)fail('CONFLICT','Este é um nome antigo. Use '+dono.projectId+'.',409);
  return item??null;
}

const travas=join(home,'travas',createHash('sha256').update(process.platform==='win32'?library.toLowerCase():library).digest('hex').slice(0,16));
// Vale entre processos: painel, terminal e MCP não mexem juntos no mesmo motor do projeto.
async function reservar(projectId,engine){
  await mkdir(travas,{recursive:true});
  try{return await lockfile.lock(travas,{lockfilePath:join(travas,projectId+'-'+engine+'.lock'),stale:15000,update:5000,retries:0});}
  catch(e){if(e.code==='ELOCKED')fail('BUSY','Já existe uma operação neste projeto.',409);throw e;}
}
const avisar=owner=>catalogo.notify({owner}).catch(e=>console.error('Catálogo: '+e.message));

async function anotarMotor(projectId,engine){
  for(let i=0;i<3;i++){
    const item=await registro.get(projectId);
    if(!item.revision||item.engines.includes(engine)||!item.available.includes(engine))return item;
    try{return await registro.update(projectId,{revision:item.revision,engines:[...item.engines,engine]});}
    catch(e){if(e.status!==409||i===2)throw e;}
  }
}

// Executa um gerador com as mesmas regras em qualquer entrada. action devolve {ok,...} ou o código de saída.
export async function executar(engine,args,action){
  if(soLeitura(engine,args))return action();
  raizUnica();
  const ids=projetosDe(engine,args),releases=[];
  try{
    for(const projectId of ids.sort()){
      await liberar(projectId);
      releases.push(await reservar(projectId,engine));
    }
    for(const projectId of ids)await avisar(projectId);
    const result=await action();
    for(const projectId of ids)await avisar(projectId);
    if((result===0||result?.ok)&&comecos[engine].includes(args[0]))for(const projectId of ids)await anotarMotor(projectId,engine);
    return result;
  }finally{for(const release of releases)await release().catch(()=>{});}
}

export async function listar({q='',state,limit=50,cursor}={}){
  const n=Number(limit);
  if(!Number.isInteger(n)||n<1||n>100||typeof q!=='string'||(cursor!==undefined&&!id.test(cursor))||(state!==undefined&&!['active','archived','legacy','planning','conflict'].includes(state)))
    fail('INVALID_INPUT','Revise a busca, o estado, o limite e o cursor.');
  const fold=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
  const all=(await registro.list()).filter(p=>(!state||p.state===state)&&fold(p.projectId+' '+p.name).includes(fold(q.trim())));
  const items=all.filter(p=>!cursor||p.projectId>cursor),page=items.slice(0,n);
  return {items:page,total:all.length,next:items.length>n?page.at(-1).projectId:null};
}
export async function abrir(projectId){
  const item=await registro.get(projectId);
  const own=item.libraryId?await json(home,'vinculos/'+item.libraryId+'/'+projectId+'.json'):null;
  return {...item,game:own?.dir??(await vinculoDoQuadro(projectId))??null};
}
export const criar=input=>{raizUnica();return registro.create(input);};
export const alterar=(projectId,input)=>{raizUnica();return registro.update(projectId,input);};
export async function vincular(projectId,input){
  raizUnica();
  await gameRoot(input.dir);
  const item=await registro.link(projectId,input);
  await vincularQuadro(projectId,input.dir);
  return {...item,game:resolve(input.dir)};
}

// Ativa um motor com o inicializador dele. Com simulate, só mostra o que seria criado e o que impediria.
export async function ativar(projectId,{engine,asset,mode='free',revision,simulate=false,...extra}={}){
  if(Object.keys(extra).length||!motores.includes(engine)||!['free','box','mixed'].includes(mode)||typeof simulate!=='boolean')fail('INVALID_INPUT','Parâmetros inválidos.');
  const item=await registro.get(projectId);
  await liberar(projectId);
  if(item.state==='planning')fail('CONFLICT','Cadastre o projeto antes de ativar um motor.',409);
  if(item.available.includes(engine)&&(item.engines.includes(engine)||!item.revision))return {...item,changed:false};
  const base=join(projects,projectId,engine),has=path=>existsSync(join(base,path));
  const pronto=item.available.includes(engine);
  if(engine!=='2d'&&!pronto&&!id.test(asset??''))fail('INVALID_INPUT',engine==='3d'?'Informe o ID da primeira peça.':'Informe o nome da primeira partitura.');
  const planned=pronto?[]:{'2d':['source/_theme.ts'],'3d':['project.json','scripts/'+asset,'assets/'+asset],audio:['source/'+asset+'.py']}[engine];
  const plan={projectId,engine,create:planned.map(p=>engine+'/'+p),collisions:planned.filter(has).map(p=>engine+'/'+p)};
  if(simulate)return {...plan,ready:!plan.collisions.length};
  if(revision!==item.revision)fail('CONFLICT','O projeto mudou. Atualize o registro.',409);
  if(plan.collisions.length)fail('CONFLICT','Já existe '+plan.collisions.join(', ')+'. Nada foi alterado.',409);
  if(!pronto){
    const args={'2d':['new-project',projectId],'3d':['project','init',base,'--project-id',projectId,'--asset',asset,'--mode',mode],audio:['novo',projectId,asset]}[engine];
    const result=await executar(engine,args,()=>capturar(engine,args));
    if(!result.ok)fail('ENGINE_FAILED',(result.stderr||result.stdout).trim().slice(-1500)||'O gerador não iniciou.',422);
  }else await anotarMotor(projectId,engine);
  return {...await registro.get(projectId),changed:true};
}
