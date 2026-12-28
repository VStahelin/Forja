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
  const perguntas=[];let aceitar=true;
  page.on('dialog',d=>{perguntas.push(d.message());return aceitar?d.accept():d.dismiss();});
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
  assert.deepEqual(perguntas,[]);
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
  await page.getByRole('button',{name:'Cancelar'}).click();
  assert.equal(perguntas.length,1);assert.equal(await page.locator('.kb-drafts').isVisible(),false);
  // Backup e restauração, só com confirmação.
  const vinculado=await terminal(run.env,'hub/kanban.mjs',P,jogo);assert.equal(vinculado.code,0,vinculado.err);
  await page.waitForTimeout(3600); // O quadro percebe o vínculo na próxima leitura.
  await page.locator('[data-backups]').click();await page.locator('[data-save]').click();
  const json=join(jogo,'docs/planejamento/kanban-'+P+'.json');
  for(let i=0;i<60&&!existsSync(json);i++)await page.waitForTimeout(50);
  assert.equal(JSON.parse(await readFile(json,'utf8')).cards.length,3);
  await outro('create',{card:{title:'Depois do backup'}});
  aceitar=false;await page.locator('[data-backups]').click();await page.locator('[data-restore]').click();
  assert.equal((await cards()).length,4);
  // Com mudança que a tela ainda não leu, a restauração é recusada.
  aceitar=true;await page.locator('[data-restore]').click();
  await page.locator('.kb-error',{hasText:'O quadro mudou'}).waitFor();assert.equal((await cards()).length,4);
  await page.keyboard.press('Escape');await page.locator('.kb-card',{hasText:'Depois do backup'}).waitFor();
  await page.locator('[data-backups]').click();await page.locator('[data-restore]').click();
  await page.locator('.kb-dialog').waitFor({state:'hidden'});
  assert.equal((await cards()).length,3);
  assert.deepEqual(problemas,[]);
});
