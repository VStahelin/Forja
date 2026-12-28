// npm run projeto -- <listar|ver|criar|editar|arquivar|restaurar|ativar|vincular> ...
import {resolve} from 'node:path';
import {parseArgs} from 'node:util';
const uso=`npm run projeto -- listar [busca]
npm run projeto -- ver <projeto>
npm run projeto -- criar <projeto> [--nome "Nome"]
npm run projeto -- editar <projeto> --nome "Nome"
npm run projeto -- arquivar <projeto>
npm run projeto -- restaurar <projeto>
npm run projeto -- ativar <projeto> <2d|3d|audio> [--peca id] [--modo free|box|mixed] [--simular]
npm run projeto -- vincular <projeto> <pasta do jogo>
Com --revisao N, a mudança só vale se o projeto ainda estiver nessa revisão.`;
try{
  const {values:v,positionals:[acao,id,extra]}=parseArgs({allowPositionals:true,options:{nome:{type:'string'},peca:{type:'string'},modo:{type:'string'},revisao:{type:'string'},simular:{type:'boolean'},help:{type:'boolean'}}});
  const s=await import('./servico.mjs');
  const revision=async()=>v.revisao!==undefined?Number(v.revisao):(await s.abrir(id)).revision;
  const acoes={
    listar:async()=>{const items=[];let cursor;do{const r=await s.listar({q:id??'',cursor});items.push(...r.items);cursor=r.next??undefined;}while(cursor);return items;},
    ver:()=>s.abrir(id),
    criar:()=>s.criar({projectId:id,...(v.nome&&{name:v.nome})}),
    editar:async()=>s.alterar(id,{name:v.nome,revision:await revision()}),
    arquivar:async()=>s.alterar(id,{state:'archived',revision:await revision()}),
    restaurar:async()=>s.alterar(id,{state:'active',revision:await revision()}),
    ativar:async()=>s.ativar(id,{engine:extra,revision:await revision(),...(v.peca&&{asset:v.peca}),...(v.modo&&{mode:v.modo}),...(v.simular&&{simulate:true})}),
    vincular:async()=>s.vincular(id,{dir:resolve(extra??''),revision:await revision()}),
  };
  if(v.help||!Object.hasOwn(acoes,acao??'')||(acao!=='listar'&&!id)||(['ativar','vincular'].includes(acao)&&!extra)||(acao==='editar'&&!v.nome)){
    console.log(uso);if(!v.help)process.exitCode=2;
  }else console.log(JSON.stringify(await acoes[acao](),null,2));
}catch(e){console.error(e.message);process.exitCode=1;}
