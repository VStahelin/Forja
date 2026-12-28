// UI-03: comandos 2D e 3D dentro do front novo.
import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {file} from '../catalogo/apoio.mjs';
import {registro3d} from './acervo.mjs';
import {cenario} from './cenario.mjs';

const P='generated/projects/';
const pecas=async run=>{
  await file(run.library,P+'medieval-runner/3d/project.json',registro3d('medieval-runner',['char_inimigo_breu_01']));
  await file(run.library,P+'penumbra/3d/project.json',registro3d('penumbra',['lampiao']));
  await file(run.library,P+'medieval-runner/2d/source/_theme.ts','export {}');
};

test('UI-03 comandos 2D pela tela, e 3D sem depender de motor',{timeout:240000},async t=>{
  const {abrir,http,run,problemas}=await cenario(t,pecas),page=await abrir('#/p/medieval-runner/2d');
  await page.faz('nav:library');await page.titulo('Biblioteca');assert.ok(await page.locator('.tile').count()>5);
  // O 3D novo não depende do motor.
  await page.faz('nav:cube');await page.titulo('Forja 3D');await page.locator('.tempo').waitFor({timeout:40000});
  await page.faz('nav:sprite');await page.titulo('Forja 2D');
  // Receita nova, conferência e exportação, com a peça aparecendo depois de atualizar.
  await page.faz('nav:sprite');await page.titulo('Forja 2D');
  const comando=async(acao,peca)=>{
    await page.faz('lab:job');await page.selectOption('[name=action]',acao);if(peca)await page.fill('[name=asset]',peca);
    await page.click('#labForm button[type=submit]');
    await page.locator('#labForm [role=alert]').filter({hasText:/^(?!\s*$|Em andamento)/}).waitFor({timeout:60000});
    const texto=await page.innerText('#labForm [role=alert]');await page.faz('close');return texto;
  };
  if(!existsSync(join(run.library,'generated/projects/medieval-runner/2d/source')))assert.match(await comando('init'),/Concluído/);
  assert.match(await comando('create','icones/teste'),/Concluído/);
  assert.match(await comando('check'),/Concluído/);
  assert.match(await comando('export','icones/teste'),/Concluído/);
  assert.ok(existsSync(join(run.library,'generated/projects/medieval-runner/2d/assets/icones/teste.png')));
  assert.doesNotMatch(await comando('export','icones/nao_existe'),/Concluído/);
  await page.faz('refresh');await page.fill('#search','icones/teste');
  await page.locator('.tile',{hasText:'teste.png'}).waitFor();
  assert.deepEqual(problemas,[]);
});
