// Demonstração do front novo com acervo de exemplo. Não lê a biblioteca nem os quadros reais e não sai para a rede.
//   node hub/estudio/vitrine.mjs [pasta com modelos para juntar ao Medieval Runner]
import {cp,readdir,readFile,utimes} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {painel} from '../runtime/apoio.mjs';
import {fixtures,repo,session} from '../runtime/session.mjs';
import {portas} from '../ambiente.mjs';
import {file} from '../catalogo/apoio.mjs';
import {acervo,bbmodel,glb,registro3d,xadrez} from './acervo.mjs';

// Os modelos trazidos mantêm variantes e filtro do registro que fica ao lado da pasta deles.
async function registro(pastas){
  const dados=JSON.parse(registro3d('medieval-runner',pastas));
  const origem=process.argv[2]&&await readFile(join(process.argv[2],'..','project.json'),'utf8').then(JSON.parse).catch(()=>null);
  for(const id of pastas)if(origem?.assets?.[id])dados.assets[id]=origem.assets[id];
  return JSON.stringify(dados);
}
const run=await session('vitrine');run.aoSair=[];
let fechando=false;
async function fechar(){
  if(fechando)return;fechando=true;
  for(const fim of run.aoSair)await fim();
  await run.finish();process.exit();
}
process.on('SIGINT',fechar);process.on('SIGTERM',fechar);
try{
  await fixtures(run);await acervo(run.library);
  const jogo='generated/projects/medieval-runner/3d/assets/';
  if(process.argv[2])await cp(process.argv[2],join(run.library,jogo),{recursive:true});
  // As peças 2D e as músicas do mesmo projeto vêm junto, quando existem ao lado.
  for(const motor of ['2d','audio'])if(process.argv[2])for(const parte of ['assets','source']){
    const de=join(process.argv[2],'../..',motor,parte);
    if(existsSync(de))await cp(de,join(run.library,'generated/projects/medieval-runner',motor,parte),{recursive:true});
  }
  // Efeitos, rigs e texturas comuns, quando a pasta de origem tem o acervo inteiro.
  for(const parte of ['Animations','FX','VFX','Smokes','Models'])if(process.argv[2]){
    const de=join(process.argv[2],'../../../../..',parte);
    if(existsSync(de))await cp(de,join(run.library,parte),{recursive:true});
  }
  // Quantidade suficiente para experimentar a rolagem.
  for(let i=0;i<1200;i++){
    const tom=n=>60+(i*37+n*71)%150,cor=[tom(0),tom(1),tom(2)],textura=xadrez(8,cor,cor.map(c=>Math.round(c*.78))),dia=new Date(Date.now()-(i*7919%700)*864e5),nome='exemplo_'+String(i).padStart(4,'0');
    const peca=jogo+(i%4?nome+'/model.bbmodel':'engine/'+nome+'.glb');
    await file(run.library,peca,i%4?bbmodel(textura):glb(textura));
    // Datas espalhadas em quase dois anos, para a ordem e o filtro por data terem o que mostrar.
    await utimes(join(run.library,peca),dia,dia);
  }
  const pastas=(await readdir(join(run.library,jogo),{withFileTypes:true})).map(d=>d.name).filter(n=>n!=='engine');
  await file(run.library,'generated/projects/medieval-runner/3d/project.json',await registro(pastas));
  await file(run.library,'generated/projects/penumbra/3d/project.json',registro3d('penumbra',['lampiao']));
  for(const id of ['medieval-runner','penumbra'])await cp(join(repo,'forja-2d/templates/project/source'),join(run.library,'generated/projects',id,'2d/source'),{recursive:true});
  const http=await painel(run,{...run.env,FORGE_PORT:String(process.env.VITRINE_PORT??portas.estudio)});
  const pedir=async(...a)=>{const r=await http(...a);if(r.status>=300)throw Error(a[1]+': '+r.body.error);return r.body;};
  for(const [id,name] of [['medieval-runner','Medieval Runner'],['penumbra','Penumbra']])await pedir('PATCH','/api/v1/projects/'+id,{name,revision:0});
  const {board}=await pedir('POST','/api/kanban',{action:'read',project:'medieval-runner'});
  let revision=board.revision;
  for(const card of [{title:'Vila de exemplo',type:'epic'},{title:'Pintar o telhado da taverna',parent:1,status:'doing',priority:'high'},{title:'Conferir o brilho dos modelos',parent:1,status:'review'},{title:'Escolher o tema da praça',parent:1}])
    revision=(await pedir('POST','/api/kanban',{action:'create',project:'medieval-runner',revision,card})).board.revision;
  console.log('Demonstração em '+http.origin+'/estudio/');
  http.fim.then(fechar);
}catch(error){console.error(error.message);await fechar();}
