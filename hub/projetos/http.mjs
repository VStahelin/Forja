// Rotas /api/v1/projects. Devolve null quando o caminho não é daqui.
import {abrir,alterar,ativar,criar,listar,vincular} from './servico.mjs';
const falha=(status,code,message)=>Object.assign(new Error(message),{status,code});
export async function rotaDeProjetos(method,url,lerCorpo){
  const match=/^\/api\/v1\/projects(?:\/([^/]+)(?:\/(engines|link))?)?$/.exec(url.pathname);
  if(!match)return null;
  const [,id,acao]=match,rota=method+(id?' id':'')+(acao?' '+acao:'');
  if(rota==='GET')return {status:200,value:await listar(Object.fromEntries(url.searchParams))};
  if(rota==='GET id')return {status:200,value:await abrir(id)};
  if(rota==='POST')return {status:201,value:await criar(await lerCorpo())};
  if(rota==='PATCH id')return {status:200,value:await alterar(id,await lerCorpo())};
  if(rota==='POST id engines')return {status:200,value:await ativar(id,await lerCorpo())};
  if(rota==='POST id link')return {status:200,value:await vincular(id,await lerCorpo())};
  throw falha(405,'METHOD','Operação indisponível neste endereço.');
}
