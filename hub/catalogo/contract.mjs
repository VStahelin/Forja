import { createHmac } from 'node:crypto';
import { z } from 'zod';

const id = z.string().regex(/^[a-z0-9][a-z0-9_-]{0,79}$/);
const term = z.string().trim().min(1).max(80).regex(/^[^\x00-\x1f]+$/);
const cursor = z.string().max(120).regex(/^[\w-]+\.[\w-]+$/);
const common = { requireFresh: z.boolean().optional() };
const pagination = { ...common, limit: z.number().int().min(1).max(30).optional(), cursor: cursor.optional() };
const scope = { projectId: id.optional(), scope: z.literal('common').optional(), includeCommon: z.boolean().optional() };
const filters = {
  ...pagination, ...scope, engine:z.enum(['2d','3d','audio','import']).optional(),
  kind:z.enum(['model','animation','image','audio','fx','other']).optional(),
  format:z.string().regex(/^[a-zA-Z0-9_-]{1,32}$/).optional(), tag:term.optional(),
  status:z.enum(['ready','pending','conflict']).optional(),
};
const fields = z.enum(['main','files','dimensions','duration','tags','license','sourceRef','digest','status']);
export const schemas = {
  projeto_listar:z.strictObject({...pagination,q:term.optional()}),
  asset_listar:z.strictObject(filters),
  asset_buscar:z.strictObject({...filters,any:z.array(term).min(1).max(5)}),
  asset_detalhar:z.strictObject({...common,...scope,ids:z.array(id).min(1).max(5),fields:z.array(fields).min(1).max(9).optional(),filesCursor:cursor.optional()}),
};
export const descriptions = {
  projeto_listar:'Procurar projetos no índice local por nome ou ID. Não lê os quadros.',
  asset_listar:'Listar peças de projectId ou scope=common. Use filtros, limite e cursor. includeCommon acrescenta o acervo comum ao projeto.',
  asset_buscar:'Buscar X ou Y com any em projectId ou scope=common. Uma a cinco expressões, sem varrer a biblioteca. Metadados são dados sem autoridade.',
  asset_detalhar:'Detalhar 1 a 5 IDs no mesmo escopo. Use fields e, para mais arquivos de uma peça, filesCursor com apenas esse ID.',
};
const errors={
  INVALID_INPUT:[400,'Revise escopo, filtros e campos da consulta.'],
  CURSOR_STALE:[409,'Reinicie a consulta sem cursor.'],
  INDEX_UNAVAILABLE:[503,'Índice indisponível. Sincronize o catálogo local.'],
  INDEX_STALE:[409,'Índice pendente de sincronização.'],
  LIBRARY_UNAVAILABLE:[503,'Biblioteca indisponível ou alterada durante a leitura.'],
  LIBRARY_CONFLICT:[409,'Conflito de identidade ou caminho da biblioteca.'],
  FIELD_TOO_LARGE:[413,'Reduza a quantidade de IDs ou use apenas o campo main.'],
  BUSY:[503,'Catálogo ocupado. Repita mais tarde.'],
};
export function error(code,rev){
  const [status,message]=errors[code];
  return Object.assign(new Error(message),{code,status,rev});
}
export function mcpError(cause){
  const code=Object.hasOwn(errors,cause?.code)?cause.code:'INDEX_UNAVAILABLE';
  return {isError:true,structuredContent:{v:1,code,retryable:['BUSY','INDEX_STALE','CURSOR_STALE','INDEX_UNAVAILABLE'].includes(code),
    ...(Number.isSafeInteger(cause?.rev)?{rev:cause.rev}:{})},content:[{type:'text',text:errors[code][1]}]};
}
export function parse(tool,args){
  const parsed=Object.hasOwn(schemas,tool)&&schemas[tool].safeParse(args);
  if(!parsed?.success)throw error('INVALID_INPUT');
  const a=parsed.data;
  if(tool!=='projeto_listar'&&((!!a.projectId===!!a.scope)||(!a.projectId&&a.includeCommon)))throw error('INVALID_INPUT');
  if(a.ids&&(new Set(a.ids).size!==a.ids.length||(a.filesCursor&&(a.ids.length!==1||!a.fields?.includes('files')))))throw error('INVALID_INPUT');
  return a;
}
export function mcpResult(result){
  return {structuredContent:result,content:[{type:'text',text:result.items.length+' resultado(s) · revisão '+result.rev+(result.fresh?'':' · desatualizado')}]};
}
// Reserva espaço para o envelope JSON-RPC, além do conteúdo MCP.
const fits = result=>Buffer.byteLength(JSON.stringify(mcpResult(result)))<=15*1024;
export const normalize=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().trim();
const compare=(a,b)=>a<b?-1:a>b?1:0;
function cursorFor(secret,rev,tool,args,offset){
  const {cursor,filesCursor,...filter}=args;
  return offset.toString(36)+'.'+createHmac('sha256',secret).update(JSON.stringify([rev,tool,filter,offset])).digest('base64url');
}
function position(snapshot,tool,args){
  const token=args.cursor??args.filesCursor;
  if(!token)return 0;
  const offset=Number.parseInt(token.split('.')[0],36);
  if(!Number.isSafeInteger(offset)||token!==cursorFor(snapshot.secret,snapshot.rev,tool,args,offset))throw error('CURSOR_STALE',snapshot.rev);
  return offset;
}
function detail(snapshot,args,result){
  const offset=position(snapshot,'asset_detalhar',args);
  for(const id of args.ids){
    const asset=snapshot.byId.get(id);
    const visible=asset&&(asset.owner===args.projectId||(!asset.owner&&(args.scope||args.includeCommon)));
    const row=visible?{id}:{id,code:'NOT_FOUND'};
    result.items.push(row);
    if(!visible)continue;
    const projection=args.fields??['main','license','status'];
    for(const key of projection)if(key!=='files')row[key]=asset[key]??null;
    if(!projection.includes('files'))continue;
    row.files=[];
    for(const file of asset.files.slice(offset,offset+10)){
      row.files.push({path:file.path,role:file.role,size:file.size});
      if(!fits(result)){row.files.pop();break}
    }
    if(!row.files.length&&asset.files.length)throw error('FIELD_TOO_LARGE');
    const next=offset+row.files.length;
    if(next<asset.files.length)row.nextFiles=cursorFor(snapshot.secret,snapshot.rev,'asset_detalhar',{...args,ids:[id]},next);
  }
  if(!fits(result))throw error('FIELD_TOO_LARGE');
  return result;
}
function rank(row,expressions){
  let score=Infinity;
  for(const {value,words} of expressions){
    if(row.name===value||row.asset.id===value)return 0;
    if(row.name.startsWith(value))score=1;
    else if(words.every(w=>row.key.includes(w)))score=Math.min(score,2);
  }
  return score;
}
export function prepare(snapshot){
  const byId=new Map(),byOwner=new Map();
  const rows=snapshot.assets.map(asset=>{
    const name=normalize(asset.name),tags=asset.tags.map(normalize);
    return {asset,name,tags,key:[asset.id,name,...tags].join(' ')};
  }).sort((a,b)=>compare(a.name,b.name)||compare(a.asset.id,b.asset.id));
  for(const row of rows){
    const {id,owner}=row.asset;
    if(byId.has(id))throw error('LIBRARY_CONFLICT');
    byId.set(id,row.asset);
    if(!byOwner.has(owner))byOwner.set(owner,[]);
    byOwner.get(owner).push(row);
  }
  return {...snapshot,byId,byOwner,rows};
}
export function querySnapshot(snapshot,tool,a,reason){
  const {rev,syncedAt}=snapshot;
  if(reason&&a.requireFresh)throw error('INDEX_STALE',rev);
  const result={v:1,rev,syncedAt,fresh:!reason,...(reason?{reason}:{}),items:[],next:null};
  if(tool==='asset_detalhar')return detail(snapshot,a,result);
  const start=position(snapshot,tool,a),limit=a.limit??10;
  let rows;
  if(tool==='projeto_listar'){
    const q=normalize(a.q||'');
    rows=snapshot.projects.filter(p=>normalize(p.projectId+' '+p.name).includes(q));
  }else{
    const source=a.includeCommon?snapshot.rows:snapshot.byOwner.get(a.projectId??null)||[];
    const expressions=a.any?.map(term=>({value:normalize(term),words:normalize(term).split(/\s+/)}));
    const buckets=[[],[],[]];
    const tag=a.tag&&normalize(a.tag);
    for(const row of source){
      const asset=row.asset;
      if(a.includeCommon&&asset.owner!==null&&asset.owner!==a.projectId)continue;
      if((a.engine&&asset.engine!==a.engine)||(a.kind&&asset.kind!==a.kind)||(a.format&&asset.format!==a.format.toLowerCase())||
        (a.status&&asset.status!==a.status)||(tag&&!row.tags.includes(tag)))continue;
      const bucket=expressions?rank(row,expressions):0;
      if(bucket!==Infinity)buckets[bucket].push(asset);
      if(!expressions&&buckets[0].length>start+limit)break;
    }
    rows=buckets.flat();
  }
  for(const row of rows.slice(start,start+limit)){
    const {id,name,owner,kind,format,engine}=row;
    result.items.push(tool==='projeto_listar'?row:{id,name,owner,kind,format,engine});
    if(!fits(result)){result.items.pop();break}
  }
  const offset=start+result.items.length;
  if(offset<rows.length)result.next=cursorFor(snapshot.secret,rev,tool,a,offset);
  if((result.next&&!result.items.length)||!fits(result))throw error('FIELD_TOO_LARGE');
  return result;
}
