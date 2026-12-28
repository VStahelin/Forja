// UI-04: Imagens no front novo, com um Google falso. Nenhuma chamada real.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {once} from 'node:events';
import {existsSync,readFileSync} from 'node:fs';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {png} from './acervo.mjs';
import {cenario} from './cenario.mjs';

test('UI-04 imagem: valor confirmado, dono do pedido, rascunho e envio incerto',{timeout:120000},async t=>{
  const pedidos=[];let modo='ok',soltar;
  const google=createServer(async(req,res)=>{
    let corpo='';for await(const c of req)corpo+=c;pedidos.push(JSON.parse(corpo));
    if(modo==='cai')return req.socket.destroy();
    if(modo==='recusa'){res.writeHead(429,{'Content-Type':'application/json'});return res.end(JSON.stringify({error:{message:'Quota exceeded for chave-falsa'}}));}
    if(modo==='espera')await new Promise(r=>{soltar=r;});
    res.writeHead(200,{'Content-Type':'application/json'});
    res.end(JSON.stringify({status:'completed',usage:null,steps:[{type:'model_output',content:[{type:'image',data:png(8,[200,30,30]).toString('base64')}]}]}));
  });
  google.listen(0,'127.0.0.1');await once(google,'listening');
  t.after(()=>{google.closeAllConnections();google.close();});
  const {abrir,run,problemas}=await cenario(t,async run=>{
    run.env.FORJA_GOOGLE_TESTE='http://127.0.0.1:'+google.address().port;
    await writeFile(run.env.FORJA_GOOGLE_ENV,'GEMINI_API_KEY=chave-falsa\n');
  });
  const pasta=id=>join(run.library,'generated/projects',id,'2d/assets/ia');
  const page=await abrir('#/p/medieval-runner/imagens');await page.titulo('Imagens');
  await page.locator('.tile').first().waitFor();await page.faz('pedido');
  const texto=page.getByLabel('O que gerar'),nome=page.getByLabel('Pasta e nome'),gerar=page.getByRole('button',{name:/^Gerar imagem ·/}),sim=page.getByRole('button',{name:'Confirmar e gerar'});
  const custo=page.locator('.custo strong'),aba=n=>page.getByRole('tab',{name:n}),receita=id=>JSON.parse(readFileSync(join(pasta('medieval-runner'),id+'.json'),'utf8'));
  await texto.fill('espada curta');await nome.fill('espada');
  // A estimativa acompanha o tamanho e as referências.
  assert.match(await custo.textContent(),/US\$ 0,038 a 0,064/);
  await page.getByLabel('Imagens de referência').setInputFiles([{name:'ref.png',mimeType:'image/png',buffer:png(8,[1,2,3])},{name:'nota.txt',mimeType:'text/plain',buffer:Buffer.from('x')}]);
  await page.locator('.referencias li').waitFor();assert.match(await custo.textContent(),/US\$ 0,039 a 0,065/);
  await page.getByText('nota.txt: use PNG, JPG ou WebP.').waitFor();
  await page.getByLabel('Imagens de referência').setInputFiles(Array.from({length:14},(_,i)=>({name:'r'+i+'.png',mimeType:'image/png',buffer:png(8,[1,2,3])})));
  await page.getByText('São até 14 referências.').waitFor();assert.equal(await page.locator('.referencias li').count(),14);
  for(let i=14;i;i--)await page.locator('.referencias button').first().click();
  // O clique em gerar só pergunta. Mudar o pedido desfaz a pergunta.
  await gerar.click();
  await page.getByRole('alertdialog',{name:'Confirmar cobrança'}).getByText(/medieval-runner.*US\$ 0,064/).waitFor();
  assert.equal(pedidos.length,0);
  await page.locator('[name=size]').selectOption('4K');assert.equal(await sim.isVisible(),false);
  await gerar.click();await page.getByRole('alertdialog').getByText(/US\$ 0,143/).waitFor();
  await page.getByRole('button',{name:'Cancelar'}).click();assert.equal(pedidos.length,0);
  await page.locator('[name=size]').selectOption('1K');
  // Trocar de projeto derruba a pergunta e o rascunho fica com quem escreveu.
  await gerar.click();await page.faz('switch');await page.faz('switchTo:penumbra');
  // Sem imagem nenhuma, o pedido já está aberto no inspetor.
  await page.getByText('Nenhuma imagem neste projeto ainda').waitFor();
  await page.waitForFunction(()=>document.querySelector('[name=prompt]')?.value==='');
  assert.deepEqual([await sim.count(),pedidos.length],[0,0]);
  await page.faz('switch');await page.faz('switchTo:medieval-runner');
  await page.waitForFunction(()=>document.querySelector('[name=prompt]')?.value==='espada curta');
  // Resultado tardio fica no projeto de quem pediu, e as outras áreas esperam a vez.
  modo='espera';await gerar.click();await sim.click();
  await page.getByRole('button',{name:'Gerando…'}).waitFor();
  for(let i=0;i<100&&!soltar;i++)await new Promise(r=>setTimeout(r,50));
  const outra=await abrir('#/p/medieval-runner/imagens?aba=gerar');await outra.getByRole('button',{name:'Gerando…'}).waitFor();
  await page.faz('switch');await page.faz('switchTo:penumbra');
  await page.getByRole('button',{name:'Gerando…'}).waitFor();soltar();
  await page.locator('#notice',{hasText:/espada salva em medieval-runner/}).waitFor({timeout:20000});
  assert.ok(existsSync(join(pasta('medieval-runner'),'espada.png')));assert.ok(!existsSync(pasta('penumbra')));
  assert.equal(pedidos.length,1);await gerar.waitFor();
  // A outra janela libera o botão sozinha e recebe a imagem na lista.
  await outra.getByRole('button',{name:/^Gerar imagem ·/}).waitFor();await outra.locator('.tile',{hasText:'espada.png'}).waitFor();await outra.close();
  await page.faz('switch');await page.faz('switchTo:medieval-runner');
  await page.locator('.tile',{hasText:'espada.png'}).click();
  // A receita mostra o pedido e o custo, e serve para repetir ou usar como referência.
  await aba('Receita').click();await page.locator('.pedidoTexto',{hasText:'espada curta'}).waitFor();
  assert.match(await page.locator('.painel').innerText(),/Custo[\s\S]*Não informado[\s\S]*Geradas por prompt\s*2/i);
  await page.getByRole('button',{name:'Usar como referência'}).click();
  await page.locator('.referencias li',{hasText:'espada.png'}).waitFor();
  await texto.fill('outra coisa');await aba('Receita').click();await page.getByRole('button',{name:'Repetir o pedido'}).click();
  await page.waitForFunction(()=>document.querySelector('[name=prompt]')?.value==='espada curta');
  assert.equal(await nome.inputValue(),'espada');
  // Gerou com a área aberta: a nova entra na lista já selecionada, sem gravar por cima.
  modo='ok';await gerar.click();await sim.click();
  await page.locator('.tile[aria-pressed=true]',{hasText:'espada_2.png'}).waitFor();
  assert.equal(pedidos.length,2);assert.equal(pedidos[1].input[0].type,'image');assert.equal(receita('espada_2').prompt,'espada curta');
  // Recusa do Google aparece no pedido e não prende o próximo.
  modo='recusa';await gerar.click();await sim.click();await page.locator('.avisosPedido [role=alert]',{hasText:'429'}).waitFor();
  assert.ok(!(await page.content()).includes('chave-falsa'));assert.equal(pedidos.length,3);
  // Sem resposta: recarregar e repetir não envia de novo até liberar.
  await page.getByRole('button',{name:'Tirar espada.png'}).click();
  modo='cai';await texto.fill('escudo');await nome.fill('escudo');
  await gerar.click();await sim.click();
  const liberar=page.getByRole('button',{name:/liberar/});await liberar.waitFor();assert.equal(pedidos.length,4);
  await page.reload();await liberar.waitFor();assert.equal(await texto.inputValue(),'escudo');
  modo='ok';await gerar.click();await sim.click();await gerar.waitFor();await liberar.waitFor();
  assert.equal(pedidos.length,4);
  await liberar.click();await liberar.waitFor({state:'detached'});await gerar.click();await sim.click();
  await page.locator('.tile[aria-pressed=true]',{hasText:'escudo.png'}).waitFor();assert.equal(pedidos.length,5);
  // O endereço do painel anterior abre o pedido na tela nova.
  const antiga=await abrir('#/p/medieval-runner/imagens?painel=imagens');await antiga.getByLabel('O que gerar').waitFor();
  assert.equal(await antiga.locator('#mounted').count(),0);
  assert.deepEqual(problemas,[]);
});
