// UI-09: Forja 3D nativa. Palco, barra de tempo e as oito abas do inspetor, sem o visualizador antigo.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,rm,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {file} from '../catalogo/apoio.mjs';
import {bbmodel,png,registro3d} from './acervo.mjs';
import {cenario} from './cenario.mjs';

const M='generated/projects/medieval-runner/3d/',PECA='char_inimigo_breu_01',MODELO=M+`assets/${PECA}/model.bbmodel`;
const registro=()=>{const r=JSON.parse(registro3d('medieval-runner',[PECA]));r.assets[PECA].variants={noite:{path:`assets/${PECA}/noite.png`},falta:{path:`assets/${PECA}/falta.png`}};return JSON.stringify(r)};
const pecas=async run=>{
  await file(run.library,M+'project.json',registro());
  await file(run.library,M+`assets/${PECA}/noite.png`,png(8,[20,30,90]));
  await file(run.library,M+`scripts/${PECA}/generate_model.py`,'ASSET_BUILD_GEOMETRY = "manual"\n');
};
const abrir3d=async(abrir,extra='')=>{
  const page=await abrir('#/p/medieval-runner/3d?arquivo='+encodeURIComponent(MODELO)+extra);await page.titulo('Forja 3D');
  await page.locator('.tempo').waitFor({timeout:40000});
  return Object.assign(page,{aba:n=>page.locator(`[data-aba=${n}]`).click(),tempo:()=>page.locator('.tempo input[type=range]').inputValue().then(Number),painel:page.locator('.painel')});
};
const ate=async(page,f,m)=>{for(let i=0;i<100;i++){if(await f())return;await page.waitForTimeout(50);}assert.fail(m);};

test('UI-09 animações e linha do tempo',{timeout:90000},async t=>{
  const {abrir,problemas}=await cenario(t,pecas),page=await abrir3d(abrir);
  assert.equal(await page.locator('iframe').count(),0);assert.equal(await page.el('panel:viewer').count(),0);
  assert.equal(await page.tempo(),0,'abre parado no começo');
  // Um clique no nome toca e outro pausa. O ícone acompanha.
  const linha=page.locator('.clipes [data-clipe=Idle]');await linha.locator('.nome').click();await ate(page,async()=>await page.tempo()>0.05,'o clique no nome não tocou');
  await linha.getByLabel('Pausar Idle').waitFor();await linha.locator('.nome').click();await linha.getByLabel('Tocar Idle').waitFor();const quieto=await page.tempo();await page.waitForTimeout(200);assert.equal(await page.tempo(),quieto);
  await linha.getByLabel('Tocar Idle').click();await ate(page,async()=>await page.tempo()>quieto+.05,'não tocou');
  await page.locator('.tempo [aria-label=Pausar]').click();const parado=await page.tempo();await page.waitForTimeout(200);assert.equal(await page.tempo(),parado);
  await page.getByLabel('Posição em segundos').fill('0.5');await page.keyboard.press('Enter');assert.equal(await page.tempo(),.5);
  await page.locator('.tempo input[type=range]').focus();await page.keyboard.press('ArrowRight');assert.ok(Math.abs(await page.tempo()-.55)<.002);
  await page.locator('.tempo [aria-label="Quadro anterior"]').click();assert.ok(Math.abs(await page.tempo()-(.55-1/24))<.002);
  await page.locator('.tempo [aria-label="Voltar ao início"]').click();assert.equal(await page.tempo(),0);
  // Barra e inspetor mandam na mesma reprodução.
  await page.locator('.tempo [aria-label=Velocidade]').selectOption('2');assert.equal(await page.painel.getByLabel('Velocidade').inputValue(),'2');
  await page.painel.getByLabel('Repetição').selectOption('once');assert.equal(await page.locator('.tempo [aria-label=Repetição]').inputValue(),'once');
  await page.locator('.cena').click({position:{x:5,y:5}});await await page.keyboard.press('Space');await ate(page,async()=>await page.tempo()===2,'uma vez não para no fim');
  await page.waitForTimeout(150);assert.equal(await page.tempo(),2);
  await page.getByRole('button',{name:'Pose base'}).click();await page.getByText('Pose base, sem animação').waitFor();
  assert.deepEqual(problemas,[]);
});

test('UI-09 hierarquia e palco se acompanham',{timeout:90000},async t=>{
  const {abrir,problemas}=await cenario(t,pecas),page=await abrir3d(abrir,'&aba=hierarquia');
  const c=await page.locator('.cena').boundingBox();await page.mouse.click(c.x+c.width/2,c.y+c.height/2);
  const sel=page.locator('.no[aria-selected=true]');await sel.filter({hasText:'corpo'}).waitFor();
  assert.match(await page.locator('.escolhido').innerText(),/corpo/);assert.match(await page.locator('.transformacao').innerText(),/Posição/);
  await page.aba('medidas');await page.getByRole('button',{name:'Ver na hierarquia'}).click();await sel.filter({hasText:'corpo'}).waitFor();
  await sel.locator('.olho').click();assert.equal(await page.locator('.no.oculto').count(),1);
  // Parte oculta não é escolhida por clique no palco.
  await page.getByRole('button',{name:'Limpar seleção',exact:true}).last().click();await page.mouse.click(c.x+c.width/2,c.y+c.height/2);await page.waitForTimeout(200);assert.equal(await sel.count(),0);
  await page.getByRole('button',{name:'Mostrar tudo'}).click();assert.equal(await page.locator('.no.oculto').count(),0);
  await page.getByLabel('Buscar parte').fill('corpo');await page.locator('.no',{hasText:'corpo'}).waitFor();
  await page.getByLabel('Buscar parte').fill('nada disso');await page.getByText('Nenhuma parte com esse nome.').waitFor();await page.getByLabel('Buscar parte').fill('');
  await page.locator('.no').first().focus();await page.keyboard.press('ArrowLeft');assert.equal(await page.locator('.no').count(),1);await page.keyboard.press('ArrowRight');assert.ok(await page.locator('.no').count()>1);
  await page.keyboard.press('ArrowDown');await page.keyboard.press('Enter');await sel.filter({hasText:'raiz'}).waitFor();
  assert.deepEqual(problemas,[]);
});

test('UI-09 rig: pose, repouso, rascunho e BBModel baixado',{timeout:120000},async t=>{
  const {abrir,run,problemas}=await cenario(t,pecas),page=await abrir3d(abrir,'&aba=rig'),antes=await readFile(join(run.library,MODELO));
  await page.locator('.juntas .item',{hasText:'raiz'}).waitFor();
  await page.getByRole('slider',{name:'Girar Y'}).fill('30');assert.equal(await page.getByLabel('Rotação (°) Y').inputValue(),'30');
  await page.getByLabel('Nome da pose').fill('Olhar para o lado');await page.getByRole('button',{name:'Guardar'}).click();
  await page.getByLabel('Nome da pose').fill('olhar para o LADO');await page.getByRole('button',{name:'Guardar'}).click();await page.getByText('Já existe uma pose').waitFor();
  await page.getByRole('button',{name:'Zerar pose'}).click();assert.equal(await page.getByLabel('Rotação (°) Y').inputValue(),'0');
  await page.getByRole('button',{name:'Aplicar'}).click();assert.equal(Number(await page.getByLabel('Rotação (°) Y').inputValue()),30);
  await page.getByRole('button',{name:'Repouso'}).click();await page.getByLabel('Pivô local Y').fill('2');await page.keyboard.press('Enter');
  await page.getByText('guardada só nesta aba').waitFor();
  const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:'Baixar BBModel com as edições'}).click()]);
  assert.equal(d.suggestedFilename(),'inimigo-rig.bbmodel');const j=JSON.parse(await readFile(await d.path()));
  const pose=j.animations.find(a=>a.name==='pose.olhar_para_o_lado');assert.ok(Math.abs(Object.values(pose.animators)[0].keyframes.find(k=>k.channel==='rotation').data_points[0].y-30)<1e-6);
  assert.equal(j.outliner[0].origin[1],2);assert.match(j.textures[0].source,/^data:image/);
  await page.reload();await page.locator('.juntas .item').first().waitFor({timeout:40000});await page.getByText('guardada só nesta aba').waitFor();
  assert.equal(await page.getByLabel('Poses guardadas').locator('option').count(),1);
  await page.getByRole('button',{name:'Repouso'}).click();assert.equal(await page.getByLabel('Pivô local Y').inputValue(),'2');
  await page.getByRole('button',{name:'Restaurar junta'}).click();assert.equal(await page.getByLabel('Pivô local Y').inputValue(),'0');
  // Sair da aba devolve a animação.
  await page.aba('animacoes');await page.locator('.clipes .item.on',{hasText:'Idle'}).waitFor();
  assert.deepEqual(await readFile(join(run.library,MODELO)),antes,'o arquivo original não muda');
  assert.deepEqual(problemas,[]);
});

test('UI-09 textura, visual, medidas e endereço',{timeout:120000},async t=>{
  const {abrir,contexto,problemas}=await cenario(t,pecas),page=await abrir3d(abrir,'&aba=textura');
  const v=page.getByLabel('Variante',{exact:true});assert.equal(await v.locator('option[value=falta]').getAttribute('disabled'),'');
  await v.selectOption('noite');await ate(page,async()=>/variante=noite/.test(page.url()),'variante fora do endereço');await page.locator('.texturas figure').waitFor();
  await page.aba('visual');
  const cor=()=>page.evaluate(async()=>{const m=await import('/estudio/cena3d.js'),a=document.createElement('div'),c=await m.abrirCena(document.querySelector('#model'));void a;const i=new Image();const u=c.capturar();i.src=typeof u==='string'?u:URL.createObjectURL(u);await i.decode();const x=Object.assign(document.createElement('canvas'),{width:i.width,height:i.height}).getContext('2d');x.drawImage(i,0,0);return [...x.getImageData(3,3,1,1).data]});
  const escuro=await cor();await page.getByLabel('Fundo').selectOption('claro');const claro=await cor();assert.ok(claro[0]>escuro[0]+100,JSON.stringify([escuro,claro]));
  for(const x of ['Malha em linhas','Grade','Eixos','Iluminação'])await page.painel.getByText(x,{exact:true}).click();
  await page.getByRole('button',{name:'Ortográfica'}).click();await page.getByRole('button',{name:'Frente'}).click();
  await page.setInputFiles('.painel input[type=file]',{name:'ref.png',mimeType:'image/png',buffer:png(16,[200,20,20])});
  await page.getByRole('slider',{name:'Opacidade'}).fill('80');await page.getByLabel('Lugar').selectOption('overlay');await page.getByRole('button',{name:'Remover imagem'}).click();
  const outra=await contexto.newPage();await outra.goto(page.url());await outra.locator('.tempo').waitFor({timeout:40000});
  assert.equal(await outra.getByLabel('Malha em linhas').isChecked(),true);assert.equal(await outra.getByLabel('Grade',{exact:true}).last().isChecked(),false);
  assert.equal(await outra.getByLabel('Fundo').inputValue(),'claro');assert.equal(await outra.getByRole('button',{name:'Ortográfica'}).getAttribute('aria-pressed'),'true');await outra.close();
  await page.getByRole('button',{name:'Voltar ao padrão'}).click();assert.doesNotMatch(page.url(),/visual=/);
  await page.aba('medidas');const texto=await page.painel.innerText();for(const x of [/Triângulos\s+12/,/Tamanho X × Y × Z\s+8 × 12 × 8/,/Idle\s+2,00 s/])assert.match(texto,x);
  await page.getByText('Dados originais em JSON').click();await page.locator('.painel pre',{hasText:'format_version'}).waitFor();
  const [d]=await Promise.all([page.waitForEvent('download'),page.el('shot3d').click()]);assert.match(d.suggestedFilename(),/_render\.png$/);
  assert.deepEqual(problemas,[]);
});

test('UI-09 gerar avisa sobre edição à mão, exporta e atualiza sozinho',{timeout:180000},async t=>{
  const {abrir,run,problemas}=await cenario(t,pecas),page=await abrir3d(abrir,'&aba=gerar');
  await page.getByText('Geometria editada à mão').waitFor();
  assert.equal(await page.getByRole('button',{name:'UV'}).isDisabled(),true,'sem receita, sem botão');
  await page.painel.getByRole('button',{name:'Modelo'}).click();await page.locator('#modal',{hasText:'apaga essas edições'}).waitFor();await page.faz('close');
  await page.getByText('assets/'+PECA+'/exports/'+PECA+'.glb').waitFor();await page.getByLabel('Formato').selectOption('bbmodel');
  await page.painel.getByRole('button',{name:'Exportar'}).click();await page.getByText('Exportar concluído.').waitFor({timeout:90000});
  assert.ok((await readFile(join(run.library,M,`assets/${PECA}/exports/${PECA}.bbmodel`))).length);
  // Arquivo refeito por fora: a peça aberta recarrega e mantém a aba e a parte escolhida.
  await page.aba('hierarquia');await page.getByLabel('Buscar parte').fill('corpo');await page.locator('.no',{hasText:'corpo'}).click();
  const novo=JSON.parse(bbmodel(png(8,[200,30,30])));novo.elements[0].to[1]=20;await writeFile(join(run.library,MODELO),JSON.stringify(novo));
  await page.getByLabel('Buscar parte').blur();await page.aba('medidas');await page.getByText('8 × 20 × 8').waitFor({timeout:30000});
  assert.match(await page.locator('.escolhido').innerText(),/corpo/);
  const avulso=join(run.library,M,'assets/novo_vaso/model.bbmodel');await file(run.library,M+'assets/novo_vaso/model.bbmodel',bbmodel(png(8,[9,99,9])));
  await page.locator('.tile',{hasText:'novo_vaso'}).waitFor({timeout:30000});await rm(avulso);await page.locator('.tile',{hasText:'novo_vaso'}).waitFor({state:'detached',timeout:30000});
  assert.deepEqual(problemas,[]);
});

test('UI-10 grade e lista em cada área, com largura e escolha guardadas',{timeout:120000},async t=>{
  const {abrir,problemas}=await cenario(t,pecas),page=await abrir('#/p/medieval-runner/2d');
  for(const [nav,nome] of [['sprite','Forja 2D'],['cube','Forja 3D'],['music','Music'],['library','Biblioteca']]){
    await page.faz('nav:'+nav);await page.titulo(nome);await page.locator('.tile').first().waitFor();
    for(const m of ['grid','list','grid']){await page.faz(m);await page.locator(m==='grid'?'.files.tiles .tile':'.files.rows .tile').first().waitFor();}
  }
  await page.faz('nav:sprite');await page.titulo('Forja 2D');await page.locator('.files.tiles').waitFor();
  await page.locator('.files').evaluate(e=>{e.scrollTop=900});await page.waitForTimeout(200);
  const visivel=()=>page.evaluate(()=>{const b=document.querySelector('.editor .collection').getBoundingClientRect(),e=document.querySelector('.tile[aria-pressed=true],.tile.selected,.tile.on')?.getBoundingClientRect();return !!e&&e.top<b.bottom&&e.bottom>b.top});
  await page.locator('.tile').nth(20).click();const aberto=await page.hash();
  assert.ok(await visivel());await page.faz('list');assert.ok(await visivel(),'sumiu na lista');await page.faz('grid');assert.ok(await visivel(),'sumiu na grade');assert.equal(await page.hash(),aberto);
  const col=page.locator('.editor .collection'),w=()=>col.evaluate(e=>e.offsetWidth),b=await page.locator('.divisor').boundingBox(),w0=await w();
  await page.mouse.move(b.x+3,b.y+200);await page.mouse.down();await page.mouse.move(b.x+63,b.y+200,{steps:4});await page.mouse.up();const w1=await w();assert.ok(Math.abs(w1-w0-60)<6,[w0,w1].join());
  await page.reload();await page.locator('.files.tiles').waitFor();assert.equal(await w(),w1);await page.locator('.divisor').dblclick();assert.equal(await w(),w0);
  assert.deepEqual(problemas,[]);
});

test('UI-16 barras quebram de linha e mantêm ordem e grade à vista',{timeout:120000},async t=>{
  const {abrir,run,problemas}=await cenario(t,pecas);await file(run.library,'generated/projects/medieval-runner/2d/assets/ia/teste.png',png(8,[9,99,9]));
  const page=await abrir('#/p/medieval-runner/2d'),faltas=[];await page.titulo('Forja 2D');
  const medir=()=>page.evaluate(()=>{
    const ruim=[...document.querySelectorAll('.toolbar')].filter(b=>b.offsetParent&&b.scrollWidth>b.clientWidth+1).map(b=>'rola: '+b.className+' '+b.scrollWidth+'>'+b.clientWidth);
    if(document.documentElement.scrollWidth>innerWidth)ruim.push('página rola');
    if(!document.querySelector('.tile'))return ruim;
    for(const s of ['#sort','[data-do=invert]','[data-do=grid]','[data-do=list]','[data-do=inspect]']){
      const e=document.querySelector(s),r=e?.getBoundingClientRect(),no=r&&document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
      if(!r||r.left<0||r.right>innerWidth||!(e===no||e.contains(no)))ruim.push('escondido: '+s);
    }
    return ruim;
  });
  for(const width of [1024,1256,1440,1920]){
    await page.setViewportSize({width,height:860});
    for(const [nav,nome] of [['library','Biblioteca'],['cube','Forja 3D'],['sprite','Forja 2D'],['music','Music'],['image','Imagens'],['board','Kanban']]){
      await page.faz('nav:'+nav);await page.titulo(nome);if(nav!=='board')await page.locator('.tile').first().waitFor();
      for(const vez of nav==='board'?['']:['inspetor como estava','inspetor alternado','filtros abertos']){
        if(vez==='inspetor alternado')await page.faz('inspect');if(vez==='filtros abertos')await page.faz('filters');
        for(const f of await medir())faltas.push([width,nome,vez,f].join(' · '));
      }
      if(nav!=='board'){await page.faz('filters');await page.faz('inspect');}
      if(process.env.UI_CAPTURAS&&width===1256)await page.screenshot({path:join(process.env.UI_CAPTURAS,'barra-'+nav+'.png')});
    }
  }
  assert.deepEqual(faltas,[]);assert.deepEqual(problemas,[]);
});

test('UI-09 pastas, cenas montadas, peça sem modelo e avisos',{timeout:120000},async t=>{
  const {abrir,run,contexto,problemas}=await cenario(t,async run=>{
    await pecas(run);await file(run.library,M+'project.json',registro3d('medieval-runner',[PECA,'casa_futura']));
    await file(run.library,M+'assets/barril/model.bbmodel',bbmodel(png(8,[90,60,30])));
    await file(run.library,M+'sandboxes/praca/index.html','<title>Praça</title>');
    const quebrado=JSON.parse(bbmodel(png(8,[1,2,3])));for(const t of quebrado.textures){delete t.source;t.relative_path='sumiu.png';t.path='sumiu.png';}
    await file(run.library,M+'assets/quebrado/model.bbmodel',JSON.stringify(quebrado));
  });
  const page=await abrir3d(abrir);
  // Árvore: a pasta filtra, a busca abre os ramos.
  await page.faz('folders');const arvore=page.locator('.arvore');await arvore.locator(`[data-do="folder:${M}assets/barril"]`).click();
  await page.waitForFunction(()=>document.querySelector('.counter').textContent.startsWith('1 '));await arvore.locator('[data-do="folder:"]').click();
  await page.faz('branches');assert.equal(await arvore.locator(`[data-do="folder:${M}assets/barril"]`).count(),0);
  await page.fill('#search','barril');await arvore.locator('span',{hasText:'barril'}).waitFor();await page.fill('#search','');
  // Peça registrada sem modelo leva direto à etapa que falta.
  await page.locator('.semModelo summary').click();await page.faz('lab:job:casa_futura');
  assert.equal(await page.inputValue('#labForm [name=action]'),'model');assert.equal(await page.inputValue('#labForm [name=asset]'),'casa_futura');await page.faz('close');
  // Cena montada abre em outra aba, no endereço da cena.
  await page.locator('.tile',{hasText:PECA}).first().click();await page.locator('.tempo').waitFor();await page.aba('gerar');
  await contexto.route('**/sandbox/**',r=>r.fulfill({contentType:'text/html',body:'<title>Praça</title>'}));
  const [cena]=await Promise.all([contexto.waitForEvent('page',{timeout:40000}),page.getByRole('button',{name:'praca'}).click()]);
  await cena.waitForURL(/\/sandbox\/medieval-runner\/praca\/$/,{timeout:40000});await cena.close();
  // Textura ausente e peça apagada avisam.
  await page.locator('.tile',{hasText:'quebrado'}).first().click();await page.locator('.model-message',{hasText:'textura'}).waitFor();
  await rm(join(run.library,M,'assets/quebrado'),{recursive:true});await page.locator('#notice',{hasText:'saiu da biblioteca'}).waitFor({timeout:15000});
  // Situação da atualização.
  await contexto.route('**/api/v1/changes*',r=>r.abort());await page.locator('.vivo.off').waitFor({timeout:8000});
  await contexto.unroute('**/api/v1/changes*');await page.locator('.vivo:not(.off)').waitFor({timeout:8000});
  assert.deepEqual(problemas,[]);
});
