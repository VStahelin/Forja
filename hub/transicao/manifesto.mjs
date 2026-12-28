// Fotografa, só lendo, o que não pode sumir numa atualização da Forja, e compara duas fotografias.
// node hub/transicao/manifesto.mjs "<Forja>" <saida.json> [pasta extra...]
// node hub/transicao/manifesto.mjs --comparar <antes.json> <depois.json>
// node hub/transicao/manifesto.mjs --colisoes "<Forja>" <commit que vai entrar>
import {createHash} from 'node:crypto';
import {createReadStream} from 'node:fs';
import {lstat,readFile,readdir,writeFile} from 'node:fs/promises';
import {spawnSync} from 'node:child_process';
import {join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const git=(raiz,...args)=>{const r=spawnSync('git',['-C',raiz,...args],{encoding:'utf8',maxBuffer:1<<30,windowsHide:true,env:{...process.env,GIT_OPTIONAL_LOCKS:'0'}});if(r.status!==0)throw Error(r.stderr);return r.stdout.split('\0').filter(Boolean);};
const sha=p=>new Promise((ok,no)=>{const h=createHash('sha256');createReadStream(p).on('data',c=>h.update(c)).on('error',no).on('end',()=>ok(h.digest('hex')));});
async function todos(pasta){const saida=[];for(const e of await readdir(pasta,{withFileTypes:true})){const p=join(pasta,e.name);if(e.isDirectory())saida.push(...await todos(p));else if(e.isFile())saida.push(p);}return saida;}
// Dependências e temporários ficam de fora: são refeitos, não são conteúdo.
const refeito=/(^|\/)(node_modules|__pycache__)\/|^(\.dados|temp)\//;

export async function manifesto(raiz,extras=[]){
  const grupos={acervo:git(raiz,'ls-files','-z','--','Assets Libary'),modificados:git(raiz,'diff','--name-only','-z'),novos:git(raiz,'ls-files','-z','-o','--exclude-standard'),ignorados:git(raiz,'ls-files','-z','-o','-i','--exclude-standard')};
  const papel=new Map();for(const [g,lista] of Object.entries(grupos))for(const p of lista)if(!refeito.test(p))papel.set(p,g);
  const alvos=[...papel].map(([p,g])=>[p,g,join(raiz,p)]);
  for(const pasta of extras)for(const p of await todos(pasta))alvos.push([p.replaceAll('\\','/'),'externo',p]);
  const arquivos={};let i=0;
  await Promise.all(Array.from({length:8},async()=>{while(i<alvos.length){const [nome,grupo,p]=alvos[i++],s=await lstat(p).catch(()=>null);if(s?.isFile())arquivos[nome]={grupo,tamanho:s.size,sha256:await sha(p)};}}));
  return {instante:new Date().toISOString(),raiz:resolve(raiz),commit:git(raiz,'rev-parse','HEAD')[0].trim(),total:Object.keys(arquivos).length,arquivos};
}
// Arquivos que o commit traz e que já existem no disco fora do Git. O Git troca os ignorados sem avisar.
export async function colisoes(raiz,ref){
  const base=git(raiz,'merge-base','HEAD',ref)[0].trim(),vem=git(raiz,'diff','--name-only','-z','--no-renames',base,ref),meus=new Set([...git(raiz,'ls-files','-z','-o'),...git(raiz,'diff','--name-only','-z','HEAD')].map(p=>p.toLowerCase()));
  const daqui=new Set(git(raiz,'diff','--name-only','-z','--no-renames',base,'HEAD'));
  return {vem:vem.length,foraDoGit:vem.filter(p=>meus.has(p.toLowerCase())),nosDoisLados:vem.filter(p=>daqui.has(p))};
}
export function comparar(a,b){
  const r={iguais:0,sumiram:[],mudaram:[],novos:[]};
  for(const [p,x] of Object.entries(a.arquivos)){const y=b.arquivos[p];if(!y)r.sumiram.push(p);else if(y.sha256!==x.sha256)r.mudaram.push(p);else r.iguais++;}
  r.novos=Object.keys(b.arquivos).filter(p=>!a.arquivos[p]);return r;
}
if(resolve(process.argv[1]??'')===fileURLToPath(import.meta.url)){
  const [a,b,...c]=process.argv.slice(2);
  if(a==='--colisoes'){
    const r=await colisoes(b,c[0]);console.log(JSON.stringify(r,null,2));if(r.foraDoGit.length||r.nosDoisLados.length)process.exitCode=1;
  }else if(a==='--comparar'){
    const r=comparar(...await Promise.all([b,c[0]].map(async p=>JSON.parse(await readFile(p,'utf8')))));
    console.log(JSON.stringify({iguais:r.iguais,sumiram:r.sumiram.length,mudaram:r.mudaram.length,novos:r.novos.length,exemplos:{sumiram:r.sumiram.slice(0,20),mudaram:r.mudaram.slice(0,20),novos:r.novos.slice(0,20)}},null,2));
    if(r.sumiram.length||r.mudaram.length)process.exitCode=1;
  }else{
    const m=await manifesto(a,c);await writeFile(b,JSON.stringify(m),{flag:'wx'});
    const n={};for(const x of Object.values(m.arquivos))n[x.grupo]=(n[x.grupo]??0)+1;console.log(m.commit,m.total,JSON.stringify(n));
  }
}
