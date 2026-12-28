// Levantamento repetível de uma Forja em uso, somente leitura. Não abre painel, MCP, chaves nem quadros.
// node hub/levantamento/levantar.mjs "<Forja original>" ["<outra cópia>"]
// Manifestos completos em .dados/levantamento/. Resumo na saída e em resumo.json.
import {execFile,spawnSync} from 'node:child_process';
import {readFile,readdir,mkdir,writeFile,lstat} from 'node:fs/promises';
import {basename,join,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {promisify} from 'node:util';
import {dados,proprio} from '../ambiente.mjs';
import {compare,inventory} from '../projetos/inventario.mjs';
import {hash} from '../projetos/files.mjs';
import {mudancas,resumo,retrato} from './medir-catalogo.mjs';

const me=fileURLToPath(import.meta.url),run=promisify(execFile),big={maxBuffer:256*1024*1024,windowsHide:true,encoding:'utf8'};
const count=(list,key)=>{const out={};for(const x of list){const k=key(x);out[k]=(out[k]??0)+1;}return Object.fromEntries(Object.entries(out).sort(([a],[b])=>a<b?-1:1));};
const readable=path=>lstat(path).then(s=>s.isDirectory(),()=>false);

// Filhos: um inventário por raiz e a listagem feita pelo código da própria instalação, sem importar o servidor dela.
if(process.argv[2]==='--inventario'){
  const [root,prefix,git,out]=process.argv.slice(3);
  await writeFile(out,JSON.stringify(await inventory(root,{prefix,git:git==='1'})));
  process.exit();
}
if(process.argv[2]==='--listagem'){
  const {listLibrary,getCategories}=await import(pathToFileURL(join(process.argv[3],'hub/library.mjs')).href);
  const [entries,categories]=[await listLibrary(),await getCategories()];
  await writeFile(process.argv[4],JSON.stringify({instante:new Date().toISOString(),entries,categories}));
  process.exit();
}

// Filtros da Biblioteca, copiados de hub/ui/app.js. O resumo avisa se o trecho mudar.
const modelFormats=new Set(['glb','gltf','obj','fbx','blend','bbmodel','stl','dae','usd','usdz']);
function primary(f){
  if(f.category==='Models')return modelFormats.has(f.format);
  if(f.category==='Animations')return f.preview==='model';
  if(['Sounds','Voices'].includes(f.category))return f.preview==='audio';
  if(f.category==='FX'&&['tscn','tres','gdshader','gdshaderinc','anim','glb','gltf'].includes(f.format))return true;
  if(['Textures','Masks','Smokes','VFX','FX'].includes(f.category))return ['image','tga'].includes(f.preview)&&!/^(preview|sample)(?:[ ._(]|$)/i.test(f.name);
  if(/\.(bak|blend1|url|html)$/i.test(f.name))return false;
  return !(f.project&&f.format==='json');
}
const FILTRO='function primaryAsset(file) {',filterDigest=async root=>{
  const text=(await readFile(join(root,'hub/ui/app.js'),'utf8').catch(()=>'')).replaceAll('\r\n','\n'),at=text.indexOf(FILTRO);
  return at<0?null:hash(text.slice(at,text.indexOf('function renderGallery'))).slice(0,12);
};
function panel({instante,entries}){
  const main=entries.filter(primary),owners=list=>count(list,f=>f.project??'(comum)');
  return {instante,filtro:'sem busca, pacote, origem ou categoria',api:entries.length,principais:main.length,apiPorDono:owners(entries),principaisPorDono:owners(main),
    gerados:main.filter(f=>f.project).length,principaisPorCategoria:count(main,f=>f.category),auxiliares:count(entries.filter(f=>!primary(f)),f=>'.'+f.format)};
}

function processes(root){
  if(process.platform!=='win32')return {indisponivel:'só no Windows'};
  const script=`$l=Get-NetTCPConnection -State Listen -EA SilentlyContinue; $u=Get-NetTCPConnection -State Listen -EA SilentlyContinue | ? { @(8780,5174,8790,5184,8796,8797) -contains $_.LocalPort } | % OwningProcess;
Get-CimInstance Win32_Process -Filter "Name='node.exe' OR Name='python.exe' OR Name='py.exe'" | ? { $_.CommandLine -match 'forja|hub.server|Tools\\.forge' -or $u -contains $_.ProcessId } | % { $i=$_; [pscustomobject]@{pid=$i.ProcessId;pai=$i.ParentProcessId;inicio=$i.CreationDate.ToString('o');portas=@($l | ? OwningProcess -eq $i.ProcessId | % { $_.LocalPort });cmd=$i.CommandLine} } | ConvertTo-Json -Depth 3 -Compress`;
  const r=spawnSync('powershell.exe',['-NoProfile','-Command',script],big);
  let list;try{list=[JSON.parse(r.stdout||'[]')].flat();}catch{return {indisponivel:'consulta falhou'};}
  // Só o papel e a raiz saem daqui. A linha de comando inteira pode ter argumento sensível.
  const role=cmd=>/kanban-mcp\.mjs/.test(cmd)?'MCP':/Tools\.forge\s+view/.test(cmd)?'visualizador 3D':/estudio[\\/]server\.mjs/.test(cmd)?'estúdio (piloto)':/hub[\\/]server\.mjs/.test(cmd)?'painel':null;
  return list.map(({cmd,...p})=>({...p,papel:role(cmd??''),raiz:cmd?.toLowerCase().includes(root.toLowerCase())?'original':/\\worktrees\\1328\\/i.test(cmd??'')?'worktree 1328':/projects\\forja\\/i.test(cmd??'')?'Forja nova':'não informada na linha de comando'})).filter(p=>p.papel);
}
function git(root){
  const env={...process.env,GIT_OPTIONAL_LOCKS:'0'},ask=(...a)=>{const r=spawnSync('git',['--no-optional-locks','-C',root,...a],{...big,env});return r.status===0?r.stdout:null;};
  const raw=ask('status','--porcelain=v1','-z','--no-renames','--untracked-files=all');
  if(raw===null)return {indisponivel:true};
  const rows=raw.split('\0').filter(Boolean).map(l=>({state:l.slice(0,2).trim(),path:l.slice(3)}));
  const area=p=>{const s=p.split('/');return s[0]==='Assets Libary'?(s[1]==='generated'?'acervo: '+(s[3]??'?')+'/'+(s[4]??'?'):'acervo comum: '+s[1]):s[0]==='hub'||s[0].startsWith('forja-')?'código: '+s[0]:'outros: '+s[0];};
  return {head:ask('rev-parse','HEAD').trim(),ramo:ask('rev-parse','--abbrev-ref','HEAD').trim(),worktrees:ask('worktree','list','--porcelain').split('\n').filter(l=>l.startsWith('worktree ')).map(l=>l.slice(9)),
    mudancas:rows.length,porArea:count(rows,r=>r.state+' '+area(r.path)),codigo:rows.filter(r=>!r.path.startsWith('Assets Libary/')).map(r=>r.state+' '+r.path)};
}
function difference(a,b){
  const rows=compare(a,b),of=state=>rows.filter(r=>r.state===state).map(r=>r.path),left=new Map(a.files.map(f=>[f.path,f])),right=new Map(b.files.map(f=>[f.path,f]));
  const kind=f=>f.role==='backup'?'cópia ou trava ('+(/\.(\w+)$/.exec(f.path)?.[1]??'?')+')':(f.owner??'(comum)')+' · '+f.role;
  return {estados:count(rows,r=>r.state),soNaOrigem:count(of('source-only').map(p=>left.get(p)),kind),soNoDestino:count(of('target-only').map(p=>right.get(p)),kind),
    exclusivosQueNaoSaoCopia:of('source-only').filter(p=>left.get(p).role!=='backup'),exclusivosDoDestino:of('target-only').filter(p=>right.get(p).role!=='backup').slice(0,60),conteudoDiferente:of('changed')};
}

const roots=process.argv.slice(2).map(p=>resolve(p)),[original,copy]=roots;
if(!original)throw Error('Informe a pasta da Forja a levantar.');
const out=proprio(join(dados,'levantamento',new Date().toISOString().replace(/[:.]/g,'-')));
await mkdir(out,{recursive:true});
const started=Date.now(),lib=root=>join(root,'Assets Libary'),indexOf=async root=>{const s=await lstat(join(root,'.git/index')).catch(()=>null);return s?hash(await readFile(join(root,'.git/index'))):null;};
const watched=[lib(original),join(original,'forja-2d/projects'),join(original,'forja-3d/projects')];
const before=await Promise.all(watched.map(retrato)),index=await indexOf(original);

const jobs=[['original',lib(original),'',1]];
if(copy)jobs.push(['copia',lib(copy),'',1]);
for(const engine of ['2d','3d'])for(const e of await readdir(join(original,`forja-${engine}/projects`),{withFileTypes:true}).catch(()=>[]))
  if(e.isDirectory())jobs.push([`legado-${engine}-${e.name}`,join(original,`forja-${engine}/projects`,e.name),`generated/projects/${e.name}/${engine}/`,1]);
const clean=Object.fromEntries(Object.entries(process.env).filter(([k])=>!/^(FORJA_|FORGE_|ASSET_|ESTUDIO_|GEMINI|GOOGLE)/i.test(k)));
const inv={};
const queue=[...jobs];
await Promise.all([1,2,3].map(async()=>{for(let j;(j=queue.shift());){const [name,root,prefix,g]=j,file=join(out,name+'.json');await run(process.execPath,[me,'--inventario',root,prefix,String(g),file],big);inv[name]=JSON.parse(await readFile(file,'utf8'));}}));
const lists={};
for(const [name,root] of [['original',original],...(copy?[['copia',copy]]:[])]){const file=join(out,'listagem-'+name+'.json');await run(process.execPath,[me,'--listagem',root,file],{...big,env:clean,cwd:out});lists[name]=JSON.parse(await readFile(file,'utf8'));}

const o=inv.original,listed=new Map(lists.original.entries.map(f=>[f.path,f])),central=(prefix)=>({...o,files:o.files.filter(f=>f.path.startsWith(prefix))});
const why=f=>{const l=listed.get(f.path);return !l?(f.owner?'fora de assets: '+f.path.split('/').slice(3,5).join('/').replace(/\/[^/]*\.[^/]*$/,''):f.path.startsWith('generated/')?'gerado sem projeto':'não listado'):primary(l)?'na galeria':'só em auxiliares';};
// Uma peça por dono e tipo na galeria, e uma por motivo de ausência. Ordem alfabética, então a escolha se repete.
const samples={},add=(k,f)=>{samples[k]??={path:f.path,sha256:f.digest,bytes:f.size};};
for(const f of o.files){const l=listed.get(f.path),w=why(f);if(w==='na galeria')add(`${f.owner??'(comum)'} · ${l.engine??l.category} · ${l.format}`,f);else add(`${f.owner??'(comum)'} · ${w} · ${f.role}`,f);}
const issues=count(o.files.flatMap(f=>[...new Set(f.issues)]),x=>x);
const result={
  instante:new Date(started).toISOString(),original,copia:copy??null,
  acervo:{raiz:lib(original),raizDupla:await readable(join(original,'Assets Library')),variaveisDoUsuario:Object.keys(process.env).filter(k=>/^(FORJA_|FORGE_|ASSET_|ESTUDIO_|GEMINI|GOOGLE)/i.test(k))},
  processos:processes(original),git:{original:git(original),...(copy?{copia:git(copy)}:{})},
  painel:Object.fromEntries(Object.entries(lists).map(([k,v])=>[k,panel(v)])),filtroDaTela:{original:await filterDigest(original),conferido:'primaryAsset'},
  fisico:Object.fromEntries(Object.entries(inv).map(([k,v])=>[k,{...v.counts,bytes:v.files.reduce((n,f)=>n+f.size,0),instaveis:v.unstable,excluidos:count(v.excluded,e=>e.reason+' '+basename(e.path))}])),
  porDono:count(o.files,f=>(f.owner??'(comum)')+' · '+f.role),porGit:count(o.files,f=>f.git),ausenciasDaGaleria:count(o.files,why),repetidos:{grupos:o.duplicates.length,caminhos:o.duplicates.reduce((n,d)=>n+d.paths.length,0)},
  pendencias:issues,referenciasQuebradas:o.files.filter(f=>f.issues.includes('MISSING_REFERENCE')).map(f=>f.path),
  originalContraCopia:copy?difference(o,inv.copia):null,
  legadosContraCentral:Object.fromEntries(jobs.filter(([n])=>n.startsWith('legado')).map(([n,,prefix])=>[n,difference(inv[n],central(prefix))])),
  amostras:samples,
};
const after=await Promise.all(watched.map(retrato)),changed=watched.flatMap((r,i)=>mudancas(before[i],after[i]).map(p=>join(r,p)));
result.semAlteracao={retratoAntes:before.map(resumo),retratoDepois:after.map(resumo),mudaramDuranteALeitura:changed,indiceGitIgual:index===await indexOf(original)};
result.duracaoMs=Date.now()-started;
await writeFile(join(out,'resumo.json'),JSON.stringify(result,null,1));
console.log(join(out,'resumo.json'));
