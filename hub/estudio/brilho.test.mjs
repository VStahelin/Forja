// UI-08: a cor do modelo no painel é a do visualizador 3D. Reprova se a imagem voltar a estourar.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {join} from 'node:path';
import {painel,sessao} from '../runtime/apoio.mjs';
import {repo} from '../runtime/session.mjs';
import {file} from '../catalogo/apoio.mjs';
import {bbmodel,glb,xadrez} from './acervo.mjs';

const {chromium}=createRequire(join(repo,'forja-2d/package.json'))('playwright');
// Dois tons próximos por modelo: se a luz estourar, eles viram um só.
const tons={claro:[[236,234,230],[206,204,200]],medio:[[150,110,80],[120,85,60]],escuro:[[48,44,58],[30,28,38]]};
test('UI-08 brilho de BBModel e GLB, claro, médio e escuro, na miniatura e na prévia',{timeout:120000},async t=>{
  const run=await sessao(t,'UI'),dir='Models/brilho/';
  for(const [nome,[a,b]] of Object.entries(tons)){
    await file(run.library,dir+nome+'.bbmodel',bbmodel(xadrez(8,a,b)));
    await file(run.library,dir+nome+'.glb',glb(xadrez(8,a,b)));
  }
  const http=await painel(run),browser=await chromium.launch({args:['--enable-unsafe-swiftshader'],...(run.env.FORGE_BROWSER&&{executablePath:run.env.FORGE_BROWSER})});
  run.aoSair.unshift(()=>browser.close());
  const page=await browser.newPage();await page.goto(http.origin+'/estudio/');
  const medir=(url,onde)=>page.evaluate(async([url,onde])=>{
    const m=await import('/estudio/model.js'),stop=new AbortController();
    let src;
    if(onde==='miniatura')src=await m.modelThumbnail(url,stop.signal);
    else{
      const box=document.createElement('div');box.style.cssText='position:fixed;inset:0;width:480px;height:360px';document.body.append(box);
      await m.showModel(box,url,stop.signal);
      // O quadro só pode ser lido no mesmo passo em que foi desenhado.
      src=await (async()=>{await new Promise(r=>setTimeout(r,400));return new Promise(r=>requestAnimationFrame(()=>r(box.querySelector('canvas').toDataURL())))})();
      stop.abort();box.remove();
    }
    const img=new Image();img.src=src;await img.decode();
    const c=document.createElement('canvas');c.width=img.width;c.height=img.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(img,0,0);
    const p=x.getImageData(0,0,c.width,c.height).data,lum=[];
    let estourado=0;
    // Centro da imagem, onde só há modelo.
    for(let j=Math.floor(c.height*.42);j<c.height*.58;j++)for(let i=Math.floor(c.width*.45);i<c.width*.55;i++){
      const k=(j*c.width+i)*4;if(p[k+3]<250)continue;
      if(p[k]>=254&&p[k+1]>=254)estourado++;
      lum.push((p[k]*.3+p[k+1]*.59+p[k+2]*.11));
    }
    lum.sort((a,b)=>a-b);
    return {n:lum.length,estourado:estourado/lum.length,baixo:lum[Math.floor(lum.length*.1)],alto:lum[Math.floor(lum.length*.9)]};
  },[url,onde]);
  const l=c=>c[0]*.3+c[1]*.59+c[2]*.11,medidas={};
  for(const nome of Object.keys(tons))for(const formato of ['bbmodel','glb'])for(const onde of ['miniatura','previa']){
    const m=await medir('/media/'+dir+nome+'.'+formato,onde),[a,b]=tons[nome],caso=[nome,formato,onde].join(' ');
    medidas[caso]=[m.baixo,m.alto].map(Math.round).join('-');
    assert.ok(m.n>200,caso+' sem modelo na imagem');
    assert.ok(m.estourado<.01,caso+' estourado: '+(m.estourado*100).toFixed(0)+'%');
    assert.ok(m.alto<=l(a)*1.2+4&&m.baixo>=l(b)*.55,caso+' fora da cor da textura: '+medidas[caso]);
    assert.ok(m.alto-m.baixo>=(l(a)-l(b))*.6,caso+' perdeu a textura: '+medidas[caso]);
  }
  t.diagnostic('Luminância 10-90%: '+JSON.stringify(medidas));
});
