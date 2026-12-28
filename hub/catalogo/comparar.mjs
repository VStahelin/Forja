// Confere o índice com a leitura antiga da biblioteca, arquivo por arquivo. consultar(caminho) devolve o JSON da rota.
//   node hub/catalogo/comparar.mjs http://127.0.0.1:8790
import {pathToFileURL} from 'node:url';
async function paginas(consultar,query,ler){
  for(let cursor=null;;){
    const page=await consultar('/api/v1/assets?limit=30&'+query+(cursor?'&cursor='+encodeURIComponent(cursor):''));
    for(const item of page.items)await ler(item);
    if(!(cursor=page.next))return;
  }
}
export async function comparar(consultar){
  const antiga=await consultar('/api/library'),projetos=(await consultar('/api/v1/projects?limit=100')).items;
  const indice=new Map(),pecas=[],repetidos=[];
  for(const dono of [null,...projetos.map(p=>p.projectId)]){
    const escopo=dono?'projectId='+dono:'scope=common',base=dono?'generated/projects/'+dono+'/':'';
    await paginas(consultar,escopo,async item=>{
      const files=[];
      for(let next=null;;){
        const [row]=(await consultar('/api/v1/assets/details?'+escopo+'&id='+item.id+'&fields=files'+(next?'&filesCursor='+encodeURIComponent(next):''))).items;
        files.push(...row.files);
        if(!(next=row.nextFiles))break;
      }
      pecas.push({...item,files:files.length});
      for(const file of files){
        const path=base+file.path;
        // Dependência compartilhada aparece em mais de uma peça, de propósito.
        if(indice.has(path)&&file.role!=='dependency'&&indice.get(path).role!=='dependency')repetidos.push(path);
        indice.set(path,{owner:dono,role:file.role,size:file.size});
      }
    });
  }
  const antigos=new Map(antiga.entries.map(e=>[e.path,e]));
  const faltam=[...antigos.keys()].filter(p=>!indice.has(p)).sort();
  const divergentes=[...antigos].filter(([p,e])=>indice.has(p)&&(indice.get(p).owner!==e.project||indice.get(p).size!==e.size)).map(([p])=>p).sort();
  const extras=[...indice].filter(([p])=>!antigos.has(p)).map(([path,f])=>({path,role:f.role})).sort((a,b)=>a.path<b.path?-1:1);
  const papeis={};
  for(const p of antigos.keys())if(indice.has(p)){const r=indice.get(p).role;papeis[r]=(papeis[r]??0)+1;}
  return {arquivos:antigos.size,pecas:pecas.length,papeis,faltam,divergentes,repetidos:repetidos.sort(),extras,igual:!faltam.length&&!divergentes.length&&!repetidos.length};
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  const origin=process.argv[2]??'http://127.0.0.1:8790';
  const result=await comparar(async path=>{
    const r=await fetch(origin+path),body=await r.json();
    if(!r.ok)throw Error(path+': '+body.error);
    return body;
  });
  console.log(JSON.stringify(result,null,2));
  if(!result.igual)process.exitCode=1;
}
