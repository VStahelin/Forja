// Consultas do índice por HTTP, com os mesmos casos de uso do MCP. Devolve null quando o caminho não é daqui.
//   GET /api/v1/assets?projectId=jogo&kind=image&limit=20          lista
//   GET /api/v1/assets?projectId=jogo&any=chave&any=porta          busca
//   GET /api/v1/assets/details?scope=common&id=a_1&fields=files     detalhes
//   GET /api/v1/medidas                                         dimensões e durações, para ordenar
//   GET /api/v1/catalog                                             estado do índice
import {error} from './contract.mjs';
const listas={any:'any',id:'ids',fields:'fields'},logicos=['includeCommon','requireFresh'];
function entrada(params){
  const input={};
  for(const name of new Set(params.keys())){
    const values=params.getAll(name);
    if(Object.hasOwn(listas,name)){input[listas[name]]=values;continue;}
    if(values.length>1||name==='ids')throw error('INVALID_INPUT');
    const [value]=values;
    if(logicos.includes(name)){
      if(value!=='true'&&value!=='false')throw error('INVALID_INPUT');
      input[name]=value==='true';
    }else input[name]=name==='limit'?Number(value):value;
  }
  return input;
}
export async function rotaDoCatalogo(method,url,catalogo){
  const rota={'/api/v1/assets':'lista','/api/v1/assets/details':'asset_detalhar','/api/v1/catalog':'estado','/api/v1/medidas':'medidas'}[url.pathname];
  if(!rota)return null;
  if(method!=='GET')throw Object.assign(new Error('Operação indisponível neste endereço.'),{status:405,code:'METHOD'});
  if(rota==='estado'){
    const {found,...estado}=await catalogo.status();
    return estado;
  }
  if(rota==='medidas')return catalogo.medidas();
  const input=entrada(url.searchParams);
  return catalogo.query(rota==='lista'?(input.any?'asset_buscar':'asset_listar'):rota,input);
}
