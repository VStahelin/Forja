// IMG-01 a IMG-03: no máximo um envio por operação, com um Google falso (tarefa 4.3). Nenhuma chamada real.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {once} from 'node:events';
import {existsSync} from 'node:fs';
import {readFile,readdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {painel,sessao,terminal} from './runtime/apoio.mjs';
import {connect,file} from './catalogo/apoio.mjs';

const chave='chave-falsa-987',png=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=','base64');
async function cenario(t){
  const run=await sessao(t,'IMG'),pedidos=[],g={modo:'ok',pedidos};
  const servidor=createServer(async(req,res)=>{
    let corpo='';for await(const c of req)corpo+=c;
    pedidos.push(corpo);
    if(g.modo==='mudo')return;
    if(g.modo==='cai')return req.socket.destroy();
    if(g.modo==='desvia'){res.writeHead(302,{Location:'http://127.0.0.1:1/'});return res.end();}
    await new Promise(r=>setTimeout(r,400));
    const erro={500:500,429:429}[g.modo];
    res.writeHead(erro??200,{'Content-Type':'application/json'});
    res.end(JSON.stringify(erro?{error:{message:'falha com '+chave}}:g.modo==='texto'?{status:'completed',steps:[{type:'model_output',content:[{type:'text',text:'recusado'}]}]}
      :{status:'completed',usage:null,steps:[{type:'model_output',content:[{type:'image',data:png.toString('base64')}]}]}));
  });
  servidor.listen(0,'127.0.0.1');await once(servidor,'listening');
  run.aoSair.push(()=>{servidor.closeAllConnections();servidor.close();});
  run.env.FORJA_GOOGLE_TESTE='http://127.0.0.1:'+servidor.address().port;run.env.FORJA_GOOGLE_ESPERA='1500';
  await writeFile(run.env.FORJA_GOOGLE_ENV,'GEMINI_API_KEY='+chave+'\n');
  await file(run.library,'generated/projects/jogo/2d/source/_theme.ts','ts');
  return {run,g,pasta:join(run.library,'generated/projects/jogo/2d/assets/ia')};
}
const base={jogo:'jogo',prompt:'uma poção com segredo-do-prompt',nome:'pocao',maximo_usd:0.07};

test('IMG-01 repetição, duplicidade entre processos e valor confirmado',{timeout:60000},async t=>{
  const {run,g,pasta}=await cenario(t),http=await painel(run),{call}=await connect(t,run),gerar=d=>http('POST','/api/images',{...base,...d});
  // Clique duplo no painel e o mesmo ID pelo MCP: um envio só.
  const juntos=await Promise.all([gerar({operationId:'operacao-1'}),gerar({operationId:'operacao-1'}),call('imagem_gerar',{...base,operationId:'operacao-1'})]);
  assert.equal(g.pedidos.length,1,JSON.stringify(juntos));
  const de_novo=await gerar({operationId:'operacao-1'}),mcp=await call('imagem_gerar',{...base,operationId:'operacao-1'});
  assert.deepEqual([de_novo.status,de_novo.body.repetida,de_novo.body.nome,mcp.structuredContent.repetida],[201,true,'pocao',true]);
  assert.equal(g.pedidos.length,1);
  assert.equal((await gerar({operationId:'operacao-1',prompt:'outra coisa'})).status,409);
  // Valor maior que o confirmado, referência inválida e projeto arquivado param antes do envio.
  const caro=await gerar({operationId:'operacao-2',tamanho:'4K'});
  assert.deepEqual([caro.status,caro.body.code],[409,'ESTIMATE_CHANGED']);
  for(const data of [Buffer.from('não é imagem').toString('base64'),'',png.subarray(0,10).toString('base64')])
    assert.equal((await gerar({imagens:[{nome:'r.png',mime:'image/png',data}]})).status,400);
  assert.equal((await gerar({imagens:[{nome:'r.jpg',mime:'image/jpeg',data:png.toString('base64')}]})).status,400);
  const falsa=join(run.dir,'tmp/falsa.png');await writeFile(falsa,'texto');
  assert.ok((await call('imagem_gerar',{...base,referencias:[falsa]})).isError);
  assert.match((await terminal(run.env,'hub/imagem.mjs','jogo','x','teste','--referencia',falsa,'--gerar')).err,/não é uma imagem válida/);
  await http('PATCH','/api/v1/projects/jogo',{name:'Jogo',revision:0});
  const {revision}=(await http('GET','/api/v1/projects/jogo')).body;
  assert.equal((await http('PATCH','/api/v1/projects/jogo',{state:'archived',revision})).status,200);
  assert.equal((await gerar({operationId:'operacao-3'})).status,409);
  assert.equal(g.pedidos.length,1);
  assert.deepEqual((await readdir(pasta)).sort(),['pocao.json','pocao.png']);
});

test('IMG-02 sem resposta não reenvia até alguém conferir a conta',{timeout:60000},async t=>{
  const {run,g,pasta}=await cenario(t),http=await painel(run),{call,data}=await connect(t,run),gerar=d=>http('POST','/api/images',{...base,...d});
  for(const [i,modo] of ['mudo','cai','500','desvia'].entries()){
    g.modo=modo;
    const nome='caso_'+i,id='incerta-'+i,antes=g.pedidos.length,r=await gerar({nome,operationId:id});
    assert.deepEqual([r.status,r.body.code,r.body.operationId],[504,'UNCERTAIN',id],modo+JSON.stringify(r.body));
    g.modo='ok';
    // Nem com o mesmo ID, nem com outro, nem por outra entrada.
    assert.equal((await gerar({nome,operationId:id})).body.code,'UNCERTAIN');
    assert.equal((await gerar({nome,operationId:'segunda-'+i})).body.code,'UNCERTAIN');
    assert.ok((await call('imagem_gerar',{...base,nome})).isError);
    assert.equal(g.pedidos.length,antes+1,modo);
  }
  assert.equal((await http('GET','/api/images')).body.pendentes.length,4);
  assert.equal((await data('imagem_pendentes',{})).pendentes.length,4);
  const lista=await terminal(run.env,'hub/imagem.mjs','--pendentes');
  assert.equal(lista.json().length,4);
  assert.equal((await terminal(run.env,'hub/imagem.mjs','--liberar','incerta-0')).code,0);
  assert.equal((await http('POST','/api/images/release',{operationId:'incerta-1'})).status,200);
  assert.equal((await http('POST','/api/images/release',{operationId:'incerta-1'})).status,409);
  assert.equal((await gerar({nome:'caso_0',operationId:'incerta-0'})).status,409);
  assert.equal((await gerar({nome:'caso_0',operationId:'depois-0'})).status,201);
  assert.deepEqual((await readdir(pasta)).sort(),['caso_0.json','caso_0.png']);
});

test('IMG-03 recusa certa, resposta sem imagem, queda do painel e segredo',{timeout:60000},async t=>{
  const {run,g,pasta}=await cenario(t);let http=await painel(run);const gerar=d=>http('POST','/api/images',{...base,...d});
  g.modo='429';
  const recusa=await gerar({operationId:'recusada-1'});
  assert.match(recusa.body.error,/429/);assert.ok(!JSON.stringify(recusa).includes(chave));
  g.modo='texto';
  assert.match((await gerar({operationId:'sem-imagem-1'})).body.error,/recusado/);
  assert.deepEqual((await http('GET','/api/images')).body.pendentes,[]);
  // O painel cai com o pedido no ar. O próximo processo sabe que houve envio.
  g.modo='mudo';const antes=g.pedidos.length;
  gerar({operationId:'queda-0001'}).catch(()=>{});
  for(let i=0;i<100&&g.pedidos.length===antes;i++)await new Promise(r=>setTimeout(r,20));
  http.child.kill('SIGKILL');await http.fim;
  g.modo='ok';http=await painel(run);
  assert.equal((await gerar({operationId:'queda-0001'})).body.code,'UNCERTAIN');
  assert.equal((await gerar({operationId:'queda-0002'})).body.code,'UNCERTAIN');
  assert.equal(g.pedidos.length,antes+1);
  // Sem conexão nada saiu: pode tentar de novo com outro ID.
  const vaga=createServer().listen(0,'127.0.0.1');await once(vaga,'listening');const {port}=vaga.address();vaga.close();await once(vaga,'close');
  const fora=await terminal({...run.env,FORJA_GOOGLE_TESTE:'http://127.0.0.1:'+port},'hub/imagem.mjs','jogo','x','teste','--gerar');
  assert.match(fora.err,/Nada foi enviado nem cobrado/);
  assert.ok(!existsSync(join(pasta,'x.png')));
  // Nem a chave nem o prompt ficam no diário. A chave não aparece em nenhum arquivo ou resposta.
  const diario=join(run.dir,'home/registro/imagens');
  for(const n of await readdir(diario)){const s=await readFile(join(diario,n),'utf8');assert.ok(!s.includes(chave)&&!s.includes('segredo-do-prompt'),n);}
  assert.ok(!(fora.out+fora.err).includes(chave));
});
