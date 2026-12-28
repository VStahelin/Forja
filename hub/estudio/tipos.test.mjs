// UI-13: FX, rigs, atlas, sequências e o que faltava na Biblioteca, na tela nova.
import test from 'node:test';
import assert from 'node:assert/strict';
import {file} from '../catalogo/apoio.mjs';
import {glb,wav,xadrez} from './acervo.mjs';
import {cenario} from './cenario.mjs';

const cena='[gd_scene format=3]\n[ext_resource type="Shader" path="res://zap.gdshader" id="1"]\n[sub_resource type="ShaderMaterial" id="m"]\nshader = ExtResource("1")\ntint_color = Color(0.2, 0.6, 1, 1)\n[sub_resource type="SphereMesh" id="s"]\nmaterial = SubResource("m")\nradius = 0.4\n[sub_resource type="ParticleProcessMaterial" id="p"]\ninitial_velocity_max = 2.0\n[node name="Raiz" type="Node3D"]\n[node name="Faiscas" type="GPUParticles3D" parent="."]\namount = 6\nlifetime = 1.2\nprocess_material = SubResource("p")\ndraw_pass_1 = SubResource("s")\n[node name="Nucleo" type="MeshInstance3D" parent="."]\nmesh = SubResource("s")\n';
const FX='FX/Pacote/Raios/effects/',tile=(page,t)=>page.locator('.tile',{hasText:t});

test('UI-13 FX: órbita, gravação do Godot, tempo e ficha',{timeout:60000},async t=>{
  const {abrir,run,problemas}=await cenario(t,async run=>{await file(run.library,FX+'raio.tscn',cena);await file(run.library,FX+'brasa.tscn',cena);await file(run.library,'FX/Pacote/demo.tscn',cena);});
  const page=await abrir('#/p/medieval-runner/biblioteca');await page.titulo('Biblioteca');
  // Gravação de verdade, feita pelo próprio navegador.
  const video=await page.evaluate(async()=>{const c=document.createElement('canvas');c.width=80;c.height=50;const g=c.getContext('2d'),m=new MediaRecorder(c.captureStream(25),{mimeType:'video/webm'}),p=[];m.ondataavailable=e=>p.push(e.data);m.start();for(let i=0;i<30;i++){g.fillStyle='hsl('+i*12+' 80% 50%)';g.fillRect(0,0,80,50);await new Promise(r=>setTimeout(r,30));}await new Promise(r=>{m.onstop=r;m.stop();});return [...new Uint8Array(await new Blob(p).arrayBuffer())];});
  await file(run.library,FX+'raio.godot.webm',Buffer.from(video));
  // A origem padrão é só o projeto, e os efeitos são comuns: o tipo já abre com eles.
  await page.faz('kind:fx');await tile(page,'raio.tscn').waitFor();assert.equal(await tile(page,'demo').count(),0);
  await page.fill('#search','brasa');await tile(page,'raio.tscn').waitFor({state:'detached'});await tile(page,'brasa').click();
  await page.locator('.palcoFx canvas').waitFor();const painel=page.locator('.painel');
  assert.match(await painel.innerText(),/não tem gravação[\s\S]*Emissores\s*1[\s\S]*Malhas\s*1[\s\S]*Shaders\s*1/);
  const tempo=()=>page.locator('.stagefoot input').inputValue().then(Number);
  await page.waitForFunction(()=>Number(document.querySelector('.stagefoot input').value)>.15);
  await page.locator('.stagefoot').getByLabel('Pausar').click();const parado=await tempo();await page.waitForTimeout(200);assert.equal(await tempo(),parado);
  await page.locator('.stagefoot input').fill('1');await page.waitForTimeout(80);assert.equal(await tempo(),1);
  await page.locator('.palcoFx').hover();await page.mouse.wheel(0,300);await painel.getByRole('button',{name:'Recentrar'}).click();
  await painel.getByLabel('Velocidade').selectOption('2');await painel.getByLabel('Repetir').uncheck();
  await page.getByLabel('Reiniciar o efeito').click();await page.waitForFunction(()=>{const i=document.querySelector('.stagefoot input');return i.value===i.max&&document.querySelector('.stagefoot [aria-label=Tocar]');},null,{timeout:6000});
  // Com gravação, ela é o padrão e a órbita fica a um clique.
  await page.fill('#search','raio');await tile(page,'raio.tscn').click();await page.locator('.palcoFx video').waitFor();
  assert.match(await painel.innerText(),/Gravação\s*80 × 50/);await painel.getByText('Órbita 3D',{exact:true}).click();await page.locator('.palcoFx canvas').waitFor();
  await painel.getByText('Gravação do Godot',{exact:true}).click();await page.locator('.palcoFx video').waitFor();
  const [cenaBaixada]=await Promise.all([page.waitForEvent('download'),page.locator('#ficha a[download]').first().click()]);assert.equal(cenaBaixada.suggestedFilename(),'raio.tscn');
  await page.faz('kind:');assert.equal(await page.locator('#source').inputValue(),'own');
  assert.equal(await page.locator('[data-do^="panel:fx"],[data-do^="panel:animation"],iframe').count(),0);assert.deepEqual(problemas,[]);
});

test('UI-13 rigs: busca por clipe, vizinhos entre pacotes, avanço sozinho e formatos',{timeout:60000},async t=>{
  const textura=xadrez(8,[200,150,90],[90,60,40]),{abrir,problemas}=await cenario(t,async run=>{
    await file(run.library,'Animations/Pacote/Godot/base.glb',glb(textura,['Walk_Loop','Idle']));await file(run.library,'Animations/Pacote/Unity/base.fbx',Buffer.from('fbx'));
    await file(run.library,'Animations/Pacote/Godot/base_RM.glb',glb(textura,['Roll_RM']));
  });
  const page=await abrir('#/p/medieval-runner/biblioteca?tipo=rigs');await page.titulo('Biblioteca');
  await tile(page,'base.glb').locator('small',{hasText:'2 clipes'}).waitFor();
  await page.fill('#search','walk loop');await tile(page,'base_RM').waitFor({state:'detached'});await tile(page,'base.glb').click();
  const clipe=n=>page.locator('.clipes .item[data-clipe="'+n+'"]');await clipe('Walk_Loop').waitFor();assert.equal(await clipe('Idle').count(),0);
  await page.fill('#search','');await tile(page,'base_RM').waitFor();await tile(page,'base.glb').click();await clipe('Idle').waitFor();
  assert.match(await page.locator('.painel').innerText(),/Movimento de raiz\s*Sem/);
  await page.locator('.clipes .item.on[data-clipe=Walk_Loop]').waitFor();await page.getByLabel('Próxima animação').click();await page.locator('.clipes .item.on[data-clipe=Idle]').waitFor();await page.getByLabel('Animação anterior').click();await page.locator('.clipes .item.on[data-clipe=Walk_Loop]').waitFor();
  // Avança sozinho até o outro pacote e volta.
  await page.getByLabel('Avançar sozinho').check();await page.getByLabel('Próxima animação').click();
  await page.locator('.clipes .item.on[data-clipe=Roll_RM]').waitFor({timeout:9000});assert.match(await page.locator('.painel').innerText(),/Movimento de raiz\s*Incluído/);
  await page.locator('.clipes .item.on[data-clipe=Walk_Loop]').waitFor({timeout:9000});
  await page.getByLabel('Avançar sozinho').uncheck();await page.locator('[data-aba=arquivo]').click();
  const [fbx]=await Promise.all([page.waitForEvent('download'),page.getByRole('link',{name:/Baixar FBX/}).click()]);assert.equal(fbx.suggestedFilename(),'base.fbx');
  await page.faz('filters');await page.check('#aux');await page.faz('kind:');await page.selectOption('#source','common');await tile(page,'base.fbx').waitFor();
  assert.deepEqual(problemas,[]);
});

test('UI-13 atlas TGA, sequência, texto cortado, filtro lembrado e aviso de versão',{timeout:60000},async t=>{
  const tga=Buffer.alloc(18+16*16*4,200);tga.fill(0,0,18);tga[2]=2;tga.writeUInt16LE(16,12);tga.writeUInt16LE(16,14);tga[16]=32;
  const {abrir,contexto,problemas}=await cenario(t,async run=>{
    await file(run.library,'VFX/fogo_4x4.tga',tga);for(let i=1;i<4;i++)await file(run.library,'Smokes/A/nuvem0'+i+'.png',xadrez(8,[40*i,90,90],[20,20,20]));
    await file(run.library,'Textures/leia.txt','linha longa\n'.repeat(20000));await file(run.library,'Voices/Male/a.wav',wav(1,.1));
  });
  const page=await abrir('#/p/medieval-runner/biblioteca');await page.titulo('Biblioteca');await page.selectOption('#source','common');
  await page.fill('#search','nuvem01');await tile(page,'nuvem01').click();const pe=page.locator('#miniTempo');await pe.getByLabel(/quadros por segundo|FPS/i).fill('24');await pe.getByLabel('Pausar').click();await pe.getByLabel('Tocar').click();await pe.getByLabel('Pausar').waitFor();
  await page.fill('#search','fogo');await tile(page,'fogo').click();await page.locator('#imagem canvas').waitFor();assert.match(await page.innerText('#ficha'),/TGA/);
  await page.faz('filters');await page.check('#aux');await page.fill('#search','leia');await tile(page,'leia.txt').click();await page.locator('#meta summary',{hasText:'Prévia do texto'}).click();await page.locator('#meta',{hasText:'Só o começo aparece aqui'}).waitFor();
  // Outro dia: aba nova, sem endereço, volta com o mesmo tipo e o mesmo modo.
  await page.fill('#search','');await page.faz('kind:sprite');await page.faz('list');await page.waitForFunction(()=>location.hash.includes('tipo=2d'));
  const outra=await contexto.newPage();await outra.goto(page.url().replace(/#.*/,'#/p/medieval-runner/biblioteca'));await outra.locator('.files.rows').waitFor();
  assert.equal(await outra.locator('[data-do="kind:sprite"]').getAttribute('class'),'on');assert.equal(await outra.inputValue('#source'),'common');await outra.close();
  // Forja atualizada com a tela aberta: avisa e só recarrega quando a pessoa pede.
  await page.route('**/api/v1/changes*',async rota=>{const r=await rota.fetch();await rota.fulfill({response:r,json:{...await r.json(),version:'outra'}});});
  await page.locator('#update').waitFor();await page.unroute('**/api/v1/changes*');await Promise.all([page.waitForEvent('load'),page.locator('#update button').click()]);await page.titulo('Biblioteca');assert.equal(await page.locator('#update').count(),0);
  assert.deepEqual(problemas,[]);
});
