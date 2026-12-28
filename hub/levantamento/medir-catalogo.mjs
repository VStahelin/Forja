// Mede a primeira leitura de um acervo pelo catálogo. Só lê o acervo e grava o índice na pasta informada, que precisa ser desta Forja.
// node hub/levantamento/medir-catalogo.mjs <acervo> <pasta do índice>
import {lstat,readdir} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {createCatalog} from '../catalogo/store.mjs';

// Retrato do disco sem abrir arquivos: caminho, tamanho e data. Serve para provar que a leitura não mudou nada.
export async function retrato(root){
  const files=new Map();
  async function walk(dir,prefix){
    for(const e of await readdir(dir,{withFileTypes:true})){
      const path=prefix+e.name;
      if(e.isSymbolicLink()){files.set(path,'link');continue;}
      if(e.isDirectory()){await walk(join(dir,e.name),path+'/');continue;}
      const s=await lstat(join(dir,e.name)).catch(()=>null);
      files.set(path,s?s.size+':'+s.mtimeMs:'sumiu');
    }
  }
  await walk(root,'');
  return files;
}
export const resumo=files=>createHash('sha256').update(JSON.stringify([...files].sort())).digest('hex');
export function mudancas(a,b){
  return [...new Set([...a.keys(),...b.keys()])].filter(k=>a.get(k)!==b.get(k)).sort();
}

if(process.argv[1]&&import.meta.url===pathToFileURL(resolve(process.argv[1])).href){
  const [library,home]=process.argv.slice(2).map(p=>resolve(p));
  const clock=async run=>{const t=performance.now(),value=await run();return {ms:Math.round(performance.now()-t),value};};
  const before=await clock(()=>retrato(library));
  const bytes=[...before.value.values()].reduce((n,v)=>n+(Number(v.split(':')[0])||0),0);
  const m=createCatalog({library,home});
  let peak=0;const timer=setInterval(()=>{peak=Math.max(peak,process.memoryUsage().rss);},100);
  const first=await clock(()=>m.sync());
  const second=await clock(()=>m.sync());
  const cold=await clock(()=>createCatalog({library,home}).query('asset_buscar',{texto:'espada'}).catch(e=>({erro:e.code??e.message})));
  clearInterval(timer);
  const after=await retrato(library),changed=mudancas(before.value,after);
  const {available,rev,reason}=await m.status();
  console.log(JSON.stringify({instante:new Date().toISOString(),library,arquivosNoDisco:before.value.size,bytes,listarMs:before.ms,primeiraLeituraMs:first.ms,segundaLeituraMs:second.ms,primeiraConsultaMs:cold.ms,
    memoriaMB:Math.round(peak/1048576),estado:{available,rev,reason},resultado:Object.fromEntries(Object.entries(first.value??{}).filter(([,v])=>typeof v!=='object')),indice:m.dir,mudancasDuranteAMedida:changed.slice(0,40),totalMudancas:changed.length},null,1));
}
