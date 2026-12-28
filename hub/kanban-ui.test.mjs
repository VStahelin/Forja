import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, rm, readFile, mkdir } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createRequire } from 'node:module';
import { forge2d, root } from './workspace.mjs';
const {chromium}=createRequire(join(forge2d,'package.json'))('playwright');
const tmp=await mkdtemp(join(tmpdir(),'forja-quadro-'));
process.env.FORJA_KANBAN_HOME=join(tmp,'data');
const {link,execute}=await import('./kanban.mjs');
const project='medieval-runner';
await link(project,tmp);
await mkdir(join(tmp,'lib','generated','projects',project),{recursive:true});
const child=spawn(process.execPath,['hub/server.mjs'],{cwd:root,windowsHide:true,
  stdio:['ignore','pipe','inherit','ipc'],env:{...process.env,ASSET_LIBRARY_ROOT:join(tmp,'lib'),FORGE_PORT:'0'}});
const exit=once(child,'exit');
let browser;
try {
  const url=await new Promise((yes,no)=>{
    const timer=setTimeout(()=>no(Error('Servidor indisponível')),25000);
    child.stdout.on('data',buf=>{
      const origin=String(buf).match(/http:\/\/127.0.0.1:\d+/)?.[0];
      if (origin) {clearTimeout(timer);yes(origin);}
    });
  });
  browser=await chromium.launch({headless:true,...(process.env.FORGE_BROWSER?{executablePath:process.env.FORGE_BROWSER}:{})});
  const page=await browser.newPage({viewport:{width:1400,height:865}});
  const errors=[];
  page.on('pageerror',e=>{console.error(e);errors.push(e);});
  page.on('dialog',d=>d.accept());
  page.setDefaultTimeout(7000);
  const el=(s,options)=>page.locator(s,options);
  const click=s=>el(s).click();
  const shot=async name=>{if(process.env.KB_SHOTS) await page.screenshot({path:join(process.env.KB_SHOTS,name+'.png')});};
  await page.goto(url+'/antigo/#projetos');
  await el('[data-col=todo]').waitFor();
  await shot('vazio');
  async function save(title) {
    await el('#kb-edit [name=title]').fill(title);
    await click('#kb-edit .primary');
    await el('.kb-dialog').waitFor({state:'hidden'});
  }
  await click('.kb-tools [data-new]');
  await el('#kb-edit [name=type]').selectOption('epic');
  await save('A muralha do norte');
  // O épico fica na faixa de cima, e a tarefa nasce dentro dele.
  await click('.kb-epics [data-card="1"]');
  async function addChild(title) {
    if (!await el('[name=child]').count()) await click('[data-draft=child]');
    await el('[name=child]').fill(title);
    await click('#kb-child .primary');
    await el('.kb-child',{hasText:title}).waitFor();
  }
  await addChild('Ajustar a luz das torres');
  await click('.kb-child[data-card="2"]');
  await click('.kb-blank');
  await el('.kb-content [name=description]').fill('**Objetivo**\n\n- Revisar as sombras\n- Testar a câmera\n\n<img src=x onerror=alert(1)>');
  await click('#kb-desc .primary');
  assert.equal(await el('.kb-view strong').innerText(),'Objetivo');
  assert.equal(await el('.kb-view img').count(),0);
  await el('.kb-view').dblclick();
  await el('.kb-content [name=description]').press('End');
  await el('.kb-content [name=description]').press('Escape');
  await el('.kb-view').waitFor();
  assert.ok(await el('.kb-dialog').isVisible());
  await el('.kb-aside [name=priority]').selectOption('high');
  await el('.kb-aside [name=assignee]').fill('Ana Silva');
  // Clicar fora do campo salva o responsável e ainda abre o formulário.
  await addChild('Comparar a cena ao anoitecer');
  await addChild('Conferir no celular');
  await click('[data-check="4"]');
  await el('.kb-item.done').waitFor();
  assert.equal(await el('.kb-bar small').innerText(),'50%');
  assert.equal(await el('[name=comment]').count(),0);
  await click('[data-draft=comment]');
  await el('[name=author]').fill('Vitor');
  await el('[name=comment]').fill('Revisão **concluída**.');
  // Outro agente grava enquanto o comentário está aberto.
  const {board}=await execute('read',{project});
  await execute('update',{project,revision:board.revision,id:3,patch:{priority:'low'}});
  await click('#kb-comment .primary');
  await el('.kb-note strong').waitFor();
  await shot('cartao');
  await click('.kb-top [data-close]');
  let cards=(await execute('read',{project})).board.cards;
  assert.deepEqual([cards[1].parent,cards[1].priority,cards[1].assignee,cards[1].comments.length],[1,'high','Ana Silva',1]);
  assert.deepEqual([cards[2].type,cards[2].parent,cards[2].priority,cards[3].status],['subtask',2,'low','done']);
  assert.equal(await el('.kb-card').count(),1);
  assert.equal(await el('.kb-card .kb-nested button').count(),2);
  await el('.kb-card[data-id="2"]').dragTo(el('[data-col=doing]'));
  await el('[data-col=doing] [data-id="2"]').waitFor();
  await click('[data-view=subtask]');
  await el('.kb-card[data-id="3"]').dragTo(el('[data-col=review]'));
  await el('[data-col=review] [data-id="3"]').waitFor();
  assert.equal(await el('.kb-card').count(),2);
  await click('[data-view=epic]');
  assert.equal(await el('.kb-card').count(),1);
  await click('[data-view=""]');
  await click('.kb-tools [data-new]');
  await el('#kb-edit [name=status]').selectOption('review');
  await el('#kb-edit [name=assignee]').fill('Rui');
  await save('Validar o enquadramento da câmera');
  await shot('quadro');
  await el('#kb-owner').selectOption('Rui');
  assert.equal(await el('.kb-card').count(),1);
  await click('[data-reset]');
  await click('[data-only="1"]');
  assert.equal(await el('.kb-card').count(),1);
  await click('[data-only="1"]');
  assert.equal(await el('.kb-card').count(),2);
  await click('[data-backups]');
  await click('[data-save]');
  await el('.kb-dialog').waitFor({state:'hidden'});
  assert.equal(JSON.parse(await readFile(join(tmp,'docs','planejamento','kanban-medieval-runner.json'))).cards.length,5);
  await click('.kb-card [data-card="5"]');
  await click('[data-archive]');
  await el('.kb-dialog').waitFor({state:'hidden'});
  assert.equal(await el('.kb-card').count(),1);
  await click('[data-archived]');
  await el('.kb-card[data-id="5"]').waitFor();
  await click('[data-backups]');
  await click('[data-restore]');
  await el('.kb-dialog').waitFor({state:'hidden'});
  await click('[data-view=""]');
  assert.equal(await el('.kb-card').count(),2);
  await page.reload();
  await el('[data-col=doing] [data-id="2"]').waitFor();
  await page.setViewportSize({width:390,height:845});
  await shot('celular');
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390);
  assert.equal((await execute('read',{project})).board.cards.length,5);
  assert.deepEqual(errors,[]);
  console.log('Quadro, hierarquia, visões, Markdown, comentários, arraste, filtros, arquivo, backup e celular OK.');
} finally {
  await browser?.close();
  if(child.connected) child.disconnect();
  await exit;
  await rm(tmp,{recursive:true,force:true});
}

