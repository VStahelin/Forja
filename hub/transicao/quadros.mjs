// Copia os quadros de uma pasta antiga, como ~/.forja/kanban, para os dados desta Forja. A origem só é lida.
// node hub/transicao/quadros.mjs "<pasta dos quadros>" [--gravar]     Sem --gravar, só mostra.
// Pode repetir: se o quadro só andou na origem, o daqui é atualizado e o anterior fica guardado ao lado.
import {createHash} from 'node:crypto';
import {constants} from 'node:fs';
import {copyFile,mkdir,readFile,readdir,rename,writeFile} from 'node:fs/promises';
import {dirname,join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {kanbanHome} from '../ambiente.mjs';

const sha=b=>createHash('sha256').update(b).digest('hex'),ler=p=>readFile(p).catch(e=>{if(e.code==='ENOENT')return null;throw e;});
const nomes=/^[a-z0-9][a-z0-9_-]{0,79}(\.link|\.previous-backup|\.previous|\.backup)?\.json$/;

export async function importar(origem,{gravar=false}={}){
  const destino=kanbanHome();if(resolve(origem)===resolve(destino))throw Error('A origem e o destino são a mesma pasta.');
  const registro=join(dirname(destino),'quadros-importados.json'),vindos=JSON.parse(await ler(registro)??'{}'),itens=[];
  for(const nome of (await readdir(origem)).filter(n=>nomes.test(n)).sort()){
    const bytes=await readFile(join(origem,nome));JSON.parse(bytes.toString('utf8').replace(/^\uFEFF/,''));
    const atual=await ler(join(destino,nome));
    itens.push({nome,sha256:sha(bytes),estado:!atual?'novo':sha(atual)===sha(bytes)?'igual':sha(atual)===vindos[nome]?'atualizar':vindos[nome]===sha(bytes)?'mais novo aqui':'conflito'});
  }
  // Um quadro que já mudou aqui nunca é trocado: alguém precisa decidir.
  const conflitos=itens.filter(i=>i.estado==='conflito');
  if(!gravar||conflitos.length)return {destino,itens,gravado:false};
  await mkdir(destino,{recursive:true});
  for(const i of itens.filter(i=>['novo','atualizar'].includes(i.estado))){
    if(i.estado==='atualizar')await rename(join(destino,i.nome),join(destino,i.nome+'.'+Date.now()+'.antes'));
    await copyFile(join(origem,i.nome),join(destino,i.nome),constants.COPYFILE_EXCL);
    if(sha(await readFile(join(destino,i.nome)))!==i.sha256||sha(await readFile(join(origem,i.nome)))!==i.sha256)throw Error('A cópia de '+i.nome+' não confere. O quadro mudou durante a cópia?');
    vindos[i.nome]=i.sha256;
  }
  for(const i of itens.filter(i=>i.estado==='igual'))vindos[i.nome]=i.sha256;
  await writeFile(registro,JSON.stringify(vindos,null,2)+'\n');
  // O backup dentro do jogo foi feito por este mesmo quadro: a marca deixa o próximo backup continuar dali.
  for(const {nome} of itens.filter(i=>i.nome.endsWith('.link.json'))){
    const id=nome.slice(0,-10),marca=join(destino,id+'.backup.json');
    const jogo=JSON.parse(await readFile(join(destino,nome),'utf8')).dir,salvo=await ler(join(jogo,'docs/planejamento/kanban-'+id+'.json')),quadro=await ler(join(destino,id+'.json'));
    if(!salvo||!quadro||await ler(marca))continue;
    const b=JSON.parse(salvo),q=JSON.parse(quadro);
    if(b.project===id&&b.revision<=q.revision)await writeFile(marca,JSON.stringify({digest:sha(JSON.stringify(b))},null,2)+'\n',{flag:'wx'});
  }
  return {destino,itens,gravado:true};
}
if(resolve(process.argv[1]??'')===fileURLToPath(import.meta.url)){
  const [origem,...resto]=process.argv.slice(2);
  if(!origem)throw Error('Informe a pasta dos quadros.');
  const r=await importar(origem,{gravar:resto.includes('--gravar')});
  for(const i of r.itens)console.log(i.estado.padEnd(14),i.sha256.slice(0,12),i.nome);
  const c=r.itens.filter(i=>i.estado==='conflito').length;
  console.log(c?c+' em conflito. Nada foi gravado.':r.gravado?'Quadros copiados e conferidos em '+r.destino:'Simulação. Use --gravar para copiar para '+r.destino);
  if(c)process.exitCode=1;
}
