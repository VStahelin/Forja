// UI-05: quadro no front novo, com projetos de exemplo e pasta de jogo temporária.
import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdir,readFile} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {terminal} from '../runtime/apoio.mjs';
import {cenario} from './cenario.mjs';

const P='medieval-runner';
test('UI-05 quadro: hierarquia, teclado, rascunho, conflito e backup',{timeout:150000},async t=>{
  const {abrir,http,run,problemas}=await cenario(t),jogo=join(run.dir,'tmp/jogo');
  const quadro=async(action,args={})=>{const r=await http('POST','/api/kanban',{action,project:P,...args});assert.equal(r.status,200,JSON.stringify(r.body));return r.body.board;};
  // Outra pessoa grava pela API, sempre na revisão atual.
  const outro=async(action,args)=>quadro(action,{revision:(await quadro('read')).revision,...args});
  const cards=async()=>(await quadro('read')).cards,card=async titulo=>(await cards()).find(c=>c.title===titulo);
  await mkdir(jogo,{recursive:true});await mkdir(join(jogo,'.git'));
  const page=await abrir('#/p/'+P+'/kanban');await page.titulo('Kanban');
  page.on('dialog',d=>{problemas.push('Janela do navegador: '+d.message());return d.dismiss();});
  const janela=page.locator('#modal'),responder=sim=>janela.getByRole('button',{name:sim}).click();
  // Só teclado: criar épico, tarefa e subtarefa, e mudar de coluna.
  const criar=async(titulo,tipo)=>{
    await page.locator('.kb-tools [data-new]').focus();await page.keyboard.press('Enter');
    await page.keyboard.type(titulo);await page.keyboard.press('Tab');
    if(tipo)await page.keyboard.press(tipo);
    await page.locator('.kb-title').focus();await page.keyboard.press('Enter');
    await page.locator('.kb-dialog').waitFor({state:'hidden'});
  };
  await criar('Vila','ArrowUp');await criar('Taverna');
  assert.deepEqual((await cards()).map(c=>[c.title,c.type]),[['Vila','epic'],['Taverna','task']]);
  await page.locator('.kb-card .kb-open',{hasText:'Taverna'}).focus();await page.keyboard.press('Enter');
  await page.locator('.kb-aside [name=parent]').selectOption({label:'MR-1 · Vila'});
  await page.locator('.kb-tags',{hasText:'Vila'}).waitFor();
  await page.getByRole('button',{name:'Adicionar subtarefa'}).click();await page.keyboard.type('Telhado');await page.keyboard.press('Enter');
  await page.locator('.kb-item',{hasText:'Telhado'}).waitFor();
  await page.locator('.kb-aside [name=status]').selectOption('doing');
  await page.locator('.kb-top',{hasText:'Em andamento'}).waitFor();
  assert.deepEqual((await cards()).map(c=>[c.title,c.parent,c.status]),[['Vila',null,'todo'],['Taverna',1,'doing'],['Telhado',2,'todo']]);
  await page.keyboard.press('Escape');await page.keyboard.press('Escape');
  await page.locator('.kb-dialog').waitFor({state:'hidden'});
  // Texto não salvo volta depois de fechar, trocar de projeto e recarregar.
  await page.locator('.kb-card .kb-open',{hasText:'Taverna'}).click();
  await page.getByRole('button',{name:/Adicionar uma descrição/}).click();await page.keyboard.type('Texto em andamento');
  await page.keyboard.press('Escape');await page.locator('.kb-drafts',{hasText:'Taverna'}).waitFor();
  await page.faz('switch');await page.faz('switchTo:penumbra');await page.locator('.kb-columns').waitFor();
  assert.equal(await page.locator('.kb-drafts').isVisible(),false);
  await page.faz('switch');await page.faz('switchTo:'+P);await page.reload();
  await page.locator('.kb-drafts button').click();
  assert.equal(await page.locator('[name=description]').inputValue(),'Texto em andamento');
  assert.equal(await janela.isVisible(),false);
  // Enquanto isso, outra pessoa mudou a descrição: avisa, e só troca se salvar de novo.
  await outro('update',{id:2,patch:{description:'Versão de outra pessoa'}});
  await page.getByRole('button',{name:'Salvar'}).click();
  await page.locator('.kb-error',{hasText:'alterado por outra pessoa'}).waitFor();
  assert.equal((await card('Taverna')).description,'Versão de outra pessoa');
  await page.getByRole('button',{name:'Salvar'}).click();
  await page.locator('.kb-md',{hasText:'Texto em andamento'}).waitFor();
  assert.equal((await card('Taverna')).description,'Texto em andamento');
  // Mudança em outro campo não atrapalha nem se perde, e quem digita não perde o texto quando o quadro se atualiza.
  await page.locator('.kb-top [name=title]').fill('Taverna do Porto');
  await outro('update',{id:2,patch:{priority:'high'}});await page.waitForTimeout(3600);
  assert.equal(await page.locator('.kb-top [name=title]').inputValue(),'Taverna do Porto');
  await page.keyboard.press('Enter');
  for(let i=0;i<60&&!await card('Taverna do Porto');i++)await page.waitForTimeout(50);
  assert.equal((await card('Taverna do Porto')).priority,'high');
  await page.keyboard.press('Escape');
  // Card novo: fechar guarda, Cancelar descarta com pergunta.
  await page.locator('.kb-tools [data-new]').click();await page.keyboard.type('Ideia solta');await page.keyboard.press('Escape');
  await page.reload();await page.locator('.kb-drafts button',{hasText:'Ideia solta'}).click();
  assert.equal(await page.locator('.kb-title').inputValue(),'Ideia solta');
  await page.locator('.kb-dialog').getByRole('button',{name:'Cancelar'}).click();await janela.getByText('Descartar o texto?').waitFor();
  await responder('Descartar');await page.locator('.kb-dialog').waitFor({state:'hidden'});assert.equal(await page.locator('.kb-drafts').isVisible(),false);
  // Backup e restauração, só com confirmação.
  const vinculado=await terminal(run.env,'hub/kanban.mjs',P,jogo);assert.equal(vinculado.code,0,vinculado.err);
  await page.waitForTimeout(3600); // O quadro percebe o vínculo na próxima leitura.
  await page.locator('[data-backups]').click();await page.locator('[data-save]').click();await responder('Salvar');
  const json=join(jogo,'docs/planejamento/kanban-'+P+'.json');
  for(let i=0;i<60&&!existsSync(json);i++)await page.waitForTimeout(50);
  assert.equal(JSON.parse(await readFile(json,'utf8')).cards.length,3);
  await outro('create',{card:{title:'Depois do backup'}});
  await page.locator('[data-backups]').click();await page.locator('[data-restore]').click();await responder('Cancelar');
  assert.equal((await cards()).length,4);
  // Com mudança que a tela ainda não leu, a restauração é recusada.
  await page.locator('[data-restore]').click();await responder('Restaurar');
  await page.locator('.kb-error',{hasText:'O quadro mudou'}).waitFor();assert.equal((await cards()).length,4);
  await page.keyboard.press('Escape');await page.locator('.kb-card',{hasText:'Depois do backup'}).waitFor();
  await page.locator('[data-backups]').click();await page.locator('[data-restore]').click();await responder('Restaurar');
  await page.locator('.kb-dialog').waitFor({state:'hidden'});
  assert.equal((await cards()).length,3);
  assert.deepEqual(problemas,[]);
});

test('UI-05 quadro: visões, filtros, Markdown, itens, comentários, arraste e arquivo',{timeout:150000},async t=>{
  const {abrir,http,problemas}=await cenario(t);
  const quadro=async(action,args={})=>{const r=await http('POST','/api/kanban',{action,project:P,...args});assert.equal(r.status,200,JSON.stringify(r.body));return r.body.board;};
  const cria=async card=>quadro('create',{revision:(await quadro('read')).revision,card}),cards=async()=>(await quadro('read')).cards;
  await cria({title:'Muralha do norte',type:'epic'});await cria({title:'Porto',type:'epic'});
  await cria({title:'Luz das torres',type:'task',parent:1});await cria({title:'Cena ao anoitecer',type:'subtask',parent:3});await cria({title:'Conferir no celular',type:'subtask',parent:3});
  await cria({title:'Câmera do cais',type:'task',parent:2,status:'review',assignee:'Rui'});
  const page=await abrir('#/p/'+P+'/kanban'),um=(s,o)=>page.locator(s,o),titulos=async()=>(await page.locator('.kb-card>.kb-open').allTextContents()).sort();
  await um('.kb-card').first().waitFor();
  // Épicos na faixa, subtarefas dentro da tarefa, contagem em cada visão.
  assert.deepEqual(await titulos(),['Câmera do cais','Luz das torres']);assert.equal(await um('.kb-nested button').count(),2);assert.equal(await um('.kb-epics article').count(),2);
  assert.deepEqual((await um('.kb-views').innerText()).split(/\s+/).filter(Boolean),['Tudo','6','Épicos','2','Tarefas','2','Subtarefas','2']);
  // A busca é a da barra de cima e ignora acento.
  await page.getByLabel('Buscar nesta área').fill('camera');await page.waitForFunction(()=>document.querySelectorAll('.kb-card').length===1);
  assert.equal(await page.evaluate(()=>document.activeElement.id),'search');assert.match(await page.hash(),/q=camera/);
  await um('[data-reset]').click();assert.equal(await page.getByLabel('Buscar nesta área').inputValue(),'');assert.equal(await um('.kb-card').count(),2);
  await um('#kb-owner').selectOption('Rui');assert.deepEqual(await titulos(),['Câmera do cais']);await um('[data-reset]').click();
  await um('#kb-epic').selectOption('1');assert.deepEqual(await titulos(),['Luz das torres']);await um('[data-only="1"]').click();assert.equal(await um('.kb-card').count(),2);
  await um('[data-only="2"]').click();assert.deepEqual(await titulos(),['Câmera do cais']);await um('[data-only="2"]').click();
  await um('[data-fold]').click();assert.equal(await um('.kb-epics article').count(),0);await um('[data-fold]').click();
  // A visão fica no endereço e volta ao recarregar.
  await um('[data-view=subtask]').click();assert.equal(await um('.kb-card').count(),2);assert.match(await page.hash(),/ver=subtarefas/);
  await page.reload();await um('.kb-card',{hasText:'Cena ao anoitecer'}).waitFor();assert.equal(await um('.kb-card').count(),2);
  await um('.kb-card[data-id="4"]').dragTo(um('[data-col=doing]'));await um('[data-col=doing] [data-id="4"]').waitFor();
  await um('[data-view=""]').click();
  // Arrastar muda a coluna e respeita a posição.
  await um('.kb-card[data-id="3"]').dragTo(um('.kb-card[data-id="6"]'),{targetPosition:{x:60,y:4}});await um('[data-col=review] [data-id="3"]').waitFor();
  assert.deepEqual(await um('[data-col=review] .kb-card').evaluateAll(l=>l.map(e=>e.dataset.id)),['3','6']);
  // Descrição em Markdown, sem imagem nem HTML, com duplo clique e Ctrl+Enter.
  await um('.kb-card [data-card="3"]').first().click();await um('.kb-blank').click();
  await um('[name=description]').fill('**Objetivo**\n\n- Sombras\n\n<img src=x onerror=alert(1)>');await page.keyboard.press('Control+Enter');
  await um('.kb-view strong',{hasText:'Objetivo'}).waitFor();assert.equal(await um('.kb-view img').count(),0);
  await um('.kb-view').dblclick();await um('[name=description]').waitFor();await page.keyboard.press('Escape');await um('.kb-view').waitFor();
  // Itens: marcar, progresso, esconder feitos e abrir um deles.
  await um('[data-check="5"]').click();await um('.kb-item.done').waitFor();assert.equal(await um('.kb-dialog .kb-bar small').innerText(),'50%');
  await um('[data-hide]').click();assert.equal(await um('.kb-item').count(),1);await um('[data-hide]').click();assert.equal(await um('.kb-item').count(),2);
  // Prioridade e responsável salvam ao sair do campo, sem engolir o clique seguinte.
  await um('.kb-aside [name=priority]').selectOption('urgent');await um('.kb-aside [name=assignee]').fill('Ana Silva');await um('[data-draft=comment]').click();
  await um('[name=author]').fill('Vitor');await um('[name=comment]').fill('Revisão **concluída**.');await um('#kb-comment .primary').click();
  await um('.kb-note strong',{hasText:'concluída'}).waitFor();
  await um('[data-draft=comment]').click();assert.equal(await um('[name=author]').inputValue(),'Vitor');await um('[data-cancel=comment]').click();
  const luz=(await cards()).find(c=>c.id===3);assert.deepEqual([luz.priority,luz.assignee,luz.comments.length,luz.status],['urgent','Ana Silva',1,'review']);
  await um('.kb-child[data-card="4"]').click();await um('.kb-path .kb-link',{hasText:'Luz das torres'}).click();await um('.kb-md').first().waitFor();
  // Tarefa com itens não arquiva. Sem itens, sai do quadro e dá para restaurar em Arquivados.
  await um('[data-archive]').click();await um('.kb-error',{hasText:'itens filhos'}).waitFor();await page.keyboard.press('Escape');
  await um('.kb-card [data-card="6"]').first().click();
  await um('[data-archive]').click();await um('.kb-dialog').waitFor({state:'hidden'});assert.deepEqual(await titulos(),['Luz das torres']);
  await um('[data-archived]').click();await um('.kb-card [data-card="6"]').first().click();await um('[data-archive]').click();await um('.kb-dialog').waitFor({state:'hidden'});
  await um('[data-archived]').click();await um('.kb-card[data-id="6"]').waitFor();if(process.env.UI_CAPTURAS)await page.screenshot({path:join(process.env.UI_CAPTURAS,'quadro.png')});
  // Card novo nasce na coluna pedida, com todos os campos.
  await um('[data-col=doing] .kb-colhead [data-new]').click();await um('.kb-title').fill('Enquadrar o cais');
  await um('#kb-edit [name=priority]').selectOption('low');await um('#kb-edit [name=assignee]').fill('Rui');await um('#kb-edit [name=parent]').selectOption('2');await um('#kb-edit [name=description]').fill('Texto');
  await um('#kb-edit .primary').click();await um('.kb-dialog').waitFor({state:'hidden'});
  const novo=(await cards()).at(-1);assert.deepEqual([novo.title,novo.status,novo.priority,novo.assignee,novo.parent,novo.description,novo.type],['Enquadrar o cais','doing','low','Rui',2,'Texto','task']);
  await page.setViewportSize({width:390,height:845});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390);
  assert.deepEqual(problemas,[]);
});
