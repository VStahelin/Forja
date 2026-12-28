// UI-15: o que faltava provar da paridade. Esqueleto com pele, GLB só para ver, câmera mantida, versões da peça, conferência e cenas 2D.
// amostras/esqueleto.bbmodel sai de rigged_builder() em forja-3d/tests/test_armature.py, com pesos no osso upper e o clipe turn.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {repo} from '../runtime/session.mjs';
import {file} from '../catalogo/apoio.mjs';
import {bbmodel,glb,png,registro3d,wav,xadrez} from './acervo.mjs';
import {cenario} from './cenario.mjs';

const M='generated/projects/medieval-runner/3d/',PECA='char_inimigo_breu_01',BB=M+`assets/${PECA}/model.bbmodel`,GLB=M+`assets/${PECA}/exports/${PECA}.glb`,PELE=M+'assets/pele/model.bbmodel';
const esqueleto=async()=>{const m=JSON.parse(await readFile(join(repo,'hub/estudio/amostras/esqueleto.bbmodel')));m.textures=[{name:'skin.png',relative_path:'skin.png'}];return m;};
const abrir3d=async(abrir,caminho,aba)=>{
  const page=await abrir('#/p/medieval-runner/3d?arquivo='+encodeURIComponent(caminho)+'&aba='+aba);await page.titulo('Forja 3D');
  await page.waitForFunction(()=>document.querySelector('.painel')?.childElementCount&&document.querySelector('.tempo'),null,{timeout:40000});
  return Object.assign(page,{aba:n=>page.locator(`[data-aba=${n}]`).click(),num:n=>page.getByLabel(n,{exact:true}),
    // A cena de verdade, para medir vértices, juntas na tela e câmera.
    cena:f=>page.evaluate(`import('/estudio/cena3d.js').then(m=>m.abrirCena(document.querySelector('#model'))).then(${f})`)});
};
test('UI-15 esqueleto com pele: junta no palco, repouso, pose e cópia',{timeout:120000},async t=>{
  const modelo=await esqueleto(),{abrir,run,problemas}=await cenario(t,async run=>{await file(run.library,PELE,JSON.stringify(modelo));await file(run.library,M+'assets/pele/skin.png',png(8,[200,20,20]));});
  const page=await abrir3d(abrir,PELE,'animacoes'),vertices=()=>page.cena('c=>Array.from(c.modelo.parser.skinnedMeshes[0].mesh.geometry.attributes.position.array)');
  await page.getByLabel('Posição em segundos').fill('0.5');await page.keyboard.press('Enter');
  await page.aba('rig');await page.locator('.juntas .item').nth(1).waitFor();await page.waitForTimeout(200);
  // Clicar no ponto desenhado escolhe a junta. O quadro da animação vira pose.
  const p=await page.cena(`c=>{const j=[...c.rig.entries.values()].find(j=>j.object.name==='upper').id,p=c.rigTela.points.find(p=>p.id===j),r=c.sobre.getBoundingClientRect();return {x:r.x+p.x,y:r.y+p.y}}`);
  await page.mouse.click(p.x,p.y);await page.locator('.juntas .item[aria-pressed=true]',{hasText:'upper'}).waitFor();
  await page.getByRole('button',{name:'Usar o quadro'}).click();assert.equal(Math.round(Number(await page.num('Rotação (°) Z').inputValue())),20);
  await page.getByRole('button',{name:'Zerar pose'}).click();
  // Seta soma um grau, e um décimo no deslocamento.
  await page.num('Rotação (°) Z').press('ArrowUp');assert.equal(await page.num('Rotação (°) Z').inputValue(),'1');
  await page.num('Deslocamento X').press('ArrowUp');assert.equal(await page.num('Deslocamento X').inputValue(),'0.1');
  await page.getByRole('button',{name:'Zerar pose'}).click();
  // Osso preso à ponta do pai acompanha o comprimento, sem mexer na pele.
  await page.getByRole('button',{name:'Repouso'}).click();assert.equal(await page.num('Pivô local Y').isDisabled(),true);const repouso=await vertices();
  await page.locator('.juntas .item',{hasText:'lower'}).click();await page.num('Comprimento').fill('4');await page.keyboard.press('Enter');
  await page.locator('.juntas .item',{hasText:'upper'}).click();assert.equal(await page.num('Pivô local Y').inputValue(),'4');assert.deepEqual(await vertices(),repouso);
  await page.getByText('Encaixar na ponta do pai').click();assert.equal(await page.num('Pivô local Y').isDisabled(),false);await page.getByText('Encaixar na ponta do pai').click();
  await page.getByRole('button',{name:'Pose',exact:true}).click();await page.num('Rotação (°) Z').fill('65');await page.keyboard.press('Enter');
  await page.getByLabel('Nome da pose').fill('Braço alto');await page.getByRole('button',{name:'Guardar'}).click();assert.notDeepEqual(await vertices(),repouso);
  const [d]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:'Baixar BBModel com as edições'}).click()]),j=JSON.parse(await readFile(await d.path()));
  assert.deepEqual(j.animations.map(a=>a.name),['turn','pose.braco_alto']);assert.ok(Math.abs(Object.values(j.animations[1].animators)[0].keyframes.find(k=>k.channel==='rotation').data_points[0].z-65)<1e-6);
  const nome=n=>e=>e.name===n,malha=e=>e.type==='mesh';
  assert.equal(j.elements.find(nome('lower')).length,4);assert.deepEqual(j.elements.find(nome('upper')).origin,[0,4,0]);
  assert.deepEqual(j.elements.find(malha).vertex_weights,modelo.elements.find(malha).vertex_weights);assert.match(j.textures[0].source,/^data:image\/png;base64,/);
  await page.getByRole('button',{name:'Remover',exact:true}).click();assert.equal(await page.getByLabel('Poses guardadas').count(),0);
  // O arquivo mudou por fora: o rascunho é ignorado, com aviso. Junta bloqueada não aceita edição.
  await page.getByLabel('Nome da pose').fill('Outra');await page.getByRole('button',{name:'Guardar'}).click();
  const mudado=structuredClone(modelo);mudado.elements.find(nome('upper')).locked=true;mudado.elements.find(nome('lower')).length=5;await writeFile(join(run.library,PELE),JSON.stringify(mudado));
  await page.reload();await page.getByText('O rascunho antigo foi ignorado').waitFor({timeout:40000});
  await page.locator('.juntas .item',{hasText:'upper'}).click();await page.getByText('Esta junta está bloqueada').waitFor();assert.equal(await page.num('Rotação (°) Z').isDisabled(),true);
  assert.deepEqual(problemas,[]);
});
test('UI-15 GLB só para ver, versões da peça, câmera mantida, apoio e hierarquia longa',{timeout:120000},async t=>{
  const longo=JSON.parse(bbmodel(png(8,[9,90,90]))),base=longo.elements[0];
  for(let i=0;i<100;i++){const uuid='77777777-7777-4777-8777-'+String(i).padStart(12,'0');longo.elements.push({...base,uuid,name:'pedaco_'+i});longo.outliner[0].children.push(uuid);}
  const {abrir,run,problemas}=await cenario(t,async run=>{await file(run.library,M+'project.json',registro3d('medieval-runner',[PECA]));await file(run.library,GLB,glb(xadrez(8,[200,90,60],[90,40,20]),['Sobe']));await file(run.library,M+'assets/longo/model.bbmodel',JSON.stringify(longo));});
  const page=await abrir3d(abrir,BB,'textura');
  await page.getByLabel('Arquivo',{exact:true}).selectOption(GLB);await page.waitForFunction(g=>decodeURIComponent(location.hash).includes(g),GLB);await page.locator('.tempo').waitFor();
  await page.aba('rig');await page.locator('.painel',{hasText:/só para ver|não tem juntas/}).waitFor();assert.equal(await page.getByRole('button',{name:'Baixar BBModel com as edições'}).count(),0);
  await page.aba('textura');await page.getByLabel('Arquivo',{exact:true}).selectOption(BB);await page.waitForFunction(g=>decodeURIComponent(location.hash).includes(g),BB);await page.locator('.tempo').waitFor();
  // Refeito por fora: câmera, clipe e instante continuam.
  await page.aba('animacoes');await page.locator('.clipes [data-clipe=Idle]').waitFor();await page.getByLabel('Posição em segundos').fill('0.5');await page.keyboard.press('Enter');
  const c=await page.locator('.cena').boundingBox();await page.mouse.move(c.x+30,c.y+30);await page.mouse.down();await page.mouse.move(c.x+140,c.y+60,{steps:5});await page.mouse.up();
  await page.mouse.move(c.x+60,c.y+60);await page.mouse.down({button:'right'});await page.mouse.move(c.x+90,c.y+80,{steps:4});await page.mouse.up({button:'right'});
  const olhar=()=>page.cena('c=>[...c.setup.camera.position.toArray(),...c.setup.controls.target.toArray()].map(n=>+n.toFixed(2))');
  // O giro tem inércia: espera parar.
  let antes;for(let i=0;i<30;i++){const agora=await olhar();if(String(agora)===String(antes))break;antes=agora;await page.waitForTimeout(400);}
  const novo=JSON.parse(bbmodel(png(8,[200,30,30])));novo.elements[0].to[1]=20;await writeFile(join(run.library,BB),JSON.stringify(novo));
  await page.waitForFunction(()=>import('/estudio/cena3d.js').then(m=>m.abrirCena(document.querySelector('#model'))).then(c=>c.modelo?.bbox&&c.modelo.modelData?.elements[0].to[1]===20),null,{timeout:30000});
  const depois=await olhar();assert.ok(depois.every((n,i)=>Math.abs(n-antes[i])<.05),[antes,depois].join(' | '));assert.equal(Number(await page.locator('.tempo input[type=range]').inputValue()),.5);
  // Esqueleto e pivôs desenham no palco.
  await page.aba('hierarquia');
  for(const x of ['Esqueleto','Pivôs']){await page.locator('.painel').getByText(x,{exact:true}).click();assert.equal(await page.getByRole('switch',{name:x}).isChecked(),true);}
  assert.match(await page.hash(),/osso\.1/);assert.match(await page.hash(),/pivo\.1/);
  // Mais de 75 filhos vêm em blocos.
  await page.locator('.tile',{hasText:'longo'}).first().click();await page.waitForFunction(()=>decodeURIComponent(location.hash).includes('/longo/'));await page.locator('.no',{hasText:'raiz'}).waitFor();
  if(!await page.locator('.no',{hasText:'pedaco_0'}).count())await page.locator('.no',{hasText:'raiz'}).getByRole('button',{name:/^Abrir/}).click();
  await page.locator('.no',{hasText:'pedaco_0'}).first().waitFor();
  assert.ok(await page.locator('.no').count()<=77);await page.getByRole('button',{name:/^Mostrar mais/}).click();assert.ok(await page.locator('.no').count()>=101);
  assert.deepEqual(problemas,[]);
});
test('UI-15 conferência com falha na Music e cena montada no 2D',{timeout:90000},async t=>{
  const A='generated/projects/medieval-runner/audio/assets/alta/alta',som=wav(1,.05);
  const {abrir,contexto,problemas}=await cenario(t,async run=>{
    await file(run.library,A+'.wav',som);await file(run.library,A+'.json',JSON.stringify({titulo:'Alta demais',tipo:'musica',segundos:1,conferencia:[{arquivo:'alta.wav',medidas:{lufs:-3,pico_db:0},falhas:['pico acima do limite']}]}));
    await file(run.library,'generated/projects/medieval-runner/2d/sandboxes/vitral/index.html','<title>Vitral</title>');
  });
  const page=await abrir('#/p/medieval-runner/music');await page.titulo('Music');await page.locator('.tile',{hasText:'Alta demais'}).click();
  await page.locator('.tile .selo.falha',{hasText:'conferir'}).waitFor();await page.locator('[data-aba=ficha]').click();await page.locator('.painel',{hasText:'pico acima do limite'}).waitFor();
  await page.faz('nav:sprite');await page.titulo('Forja 2D');await page.locator('.prancha canvas').waitFor();await page.locator('[data-aba=gerar]').click();
  await contexto.route('**/sandboxes/**',r=>r.fulfill({contentType:'text/html',body:'<title>Vitral</title>'}));
  const [cena]=await Promise.all([contexto.waitForEvent('page',{timeout:40000}),page.getByRole('button',{name:'vitral'}).click()]);
  await cena.waitForURL(/\/projects\/medieval-runner\/sandboxes\/vitral\/$/,{timeout:40000});await cena.close();
  assert.deepEqual(problemas,[]);
});
