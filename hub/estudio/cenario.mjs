// Apoio dos testes do front novo: painel de verdade, biblioteca sintética e navegador.
import {createRequire} from 'node:module';
import {join} from 'node:path';
import {painel,sessao} from '../runtime/apoio.mjs';
import {fixtures,repo} from '../runtime/session.mjs';
import {acervo} from './acervo.mjs';

const {chromium}=createRequire(join(repo,'forja-2d/package.json'))('playwright');
export async function cenario(t,preparar){
  const run=await sessao(t,'UI');await fixtures(run);await acervo(run.library);await preparar?.(run);
  const http=await painel(run),browser=await chromium.launch({args:['--enable-unsafe-swiftshader'],...(run.env.FORGE_BROWSER&&{executablePath:run.env.FORGE_BROWSER})});
  run.aoSair.unshift(()=>browser.close());
  const contexto=await browser.newContext({viewport:{width:1366,height:768}}),problemas=[];
  async function abrir(hash=''){
    const page=await contexto.newPage();page.setDefaultTimeout(12000);
    page.on('pageerror',e=>problemas.push(e.message));
    const f=q=>page.locator('[data-do="'+q+'"]').first();
    await page.goto(http.origin+'/estudio/'+hash);
    return Object.assign(page,{faz:q=>f(q).click(),el:f,titulo:async(texto)=>{await page.waitForFunction(x=>document.querySelector('h1')?.textContent===x,texto);},hash:()=>page.evaluate(()=>location.hash)});
  }
  return {run,http,abrir,problemas,contexto};
}
