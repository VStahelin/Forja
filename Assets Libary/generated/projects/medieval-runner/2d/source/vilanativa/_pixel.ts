import {defineAsset} from '@core';
import {PixelCanvas} from '@core/pixel';
import {PALETTES as P} from '../_theme';
const W=2720,H=1530;
export function recorte(spans:number[],rgb:string,glow:boolean){
 return defineAsset({width:W,height:H,scale:1,antialiasing:'none',render({ctx}){
  const px=new PixelCanvas(W,H);
  const data=glow?'':atob(rgb);
  const mask=new Uint8Array(W*H);
  let j=0;
  for(let n=0;n<spans.length;n+=2){
   const end=spans[n]+spans[n+1];
   if(glow){mask.fill(1,spans[n],end);continue}
   for(let k=spans[n];k<end;k++){
    const c=(data.charCodeAt(j++)<<16)|(data.charCodeAt(j++)<<8)|data.charCodeAt(j++);
    px.set(k%W,Math.floor(k/W),'#'+c.toString(16).padStart(6,'0'));
   }
  }
  if(glow){
   // Contorno interno. Evita invadir o prédio vizinho e ilumina inclusive os vãos.
   for(let d=0;d<5;d++){
    const edge:number[]=[];
    for(let n=0;n<spans.length;n+=2)for(let k=spans[n];k<spans[n]+spans[n+1];k++){
     if(!mask[k])continue;
     if((k%W>0&&!mask[k-1])||(k%W<W-1&&!mask[k+1])||(k>=W&&!mask[k-W])||(k<W*(H-1)&&!mask[k+W]))edge.push(k)
    }
    for(const k of edge){
     mask[k]=0;
     px.set(k%W,Math.floor(k/W),[P.ouro2,P.ouro3,P.ouro3,P.ouro2+'ac',P.ouro2+'50'][d])
    }
   }
  }
  px.render(ctx)
 }})
}
