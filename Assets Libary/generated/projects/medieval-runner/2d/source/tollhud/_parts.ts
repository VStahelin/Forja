import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { PALETTES as P } from '../_theme';
const K=P.breu0,A=P.metal0,B=P.metal1,C=P.metal2,D=P.metal3,E=P.metal4;
const O=P.ouro0,G=P.ouro1,H=P.ouro2,L=P.ouro3;
export function layer(width:number,height:number,draw:(c:PixelCanvas)=>void){
  return defineAsset({width,height,scale:1,antialiasing:'none',render({ctx}){
    const c=new PixelCanvas(width,height);
    draw(c);c.render(ctx);
  }});
}
function rect(c:PixelCanvas,x:number,y:number,w:number,h:number,color:string){
  for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)c.set(i,j,color);
}
export function frame(c:PixelCanvas){
  for(let side=0;side<2;side++){
    const r=(x:number,y:number,w:number,h:number,col:string)=>rect(c,side?27-x-w:x,y,w,h,col);
    r(5,4,5,89,K);r(6,6,3,85,B);r(6,11,1,78,side?C:D);r(7,12,1,76,C);
    for(let i=0;i<3;i++){
      r(2+i,4+i*2,8-i,3,K);
      r(3+i,5+i*2,6-i,2,B);
      r(2+i,92-i*2,8-i,3,K);
      r(3+i,92-i*2,6-i,2,C);
    }
    for(const y of [5,8,90,93]){
      r(6,y,2,2,A);r(6,y,1,1,D);
    }
    r(4,44,6,6,K);r(5,45,4,4,C);r(5,45,3,1,D);r(5,46,1,2,D);
    r(7,46,2,2,A);r(7,46,1,1,D);
  }
  for(const y of [0,94]){
    rect(c,0,y,27,5,K);rect(c,1,y+1,25,3,B);rect(c,1,y+1,22,2,C);
    rect(c,1,y+1,6,1,D);rect(c,1,y+1,1,3,D);rect(c,21,y+1,4,1,D);
    rect(c,4,y+2,1,1,D);rect(c,23,y+2,1,1,C);
  }
}
export function track(c:PixelCanvas){
  rect(c,0,0,7,89,A);rect(c,1,2,6,87,B);
}
export function fill(c:PixelCanvas){
  rect(c,0,0,7,89,O);rect(c,1,1,5,88,G);rect(c,1,2,4,85,H);
  rect(c,1,4,1,80,L);rect(c,2,86,3,3,G);
}
export function gem(c:PixelCanvas,on:boolean){
  for(let y=0;y<9;y++)for(let x=0;x<9;x++){
    const dx=x-4,dy=y-4,d=Math.abs(dx)+Math.abs(dy);
    if(d>4) continue;
    let a=dy<0?(dx<1?D:C):dx<0?B:A;
    if(dy===0)a=C;
    c.set(x,y,d===4?K:on?(dy<0&&dx<1?P.fogo3:dy===0?H:dx<0?H:G):a);
  }
}
export function face(c:PixelCanvas,awake:boolean){
  const pixels=[
    '........kkkkkkkkk..........',
    '.......kddeeecccbk.........',
    '......kdecddccdacbk........',
    '......kcbddcccbecbk........',
    '......kcccccbbbbbbkkk......',
    '.....kdddeeecccccbkkck.....',
    '.....kcccbkkkkkkkkkkk......',
    '....kkkksmmllmssskkkk......',
    '..kkkkssllmllmllmsskkkkk...',
    '..kllmskmllssllmksmmlmk....',
    '...kmsmkkkrmmmrkkksmsk.....',
    '...kslmsskmllmkssmlmsk.....',
    '....kskmmmsllsmmmmksk......',
    '.....ksmlmskkksmlmsk.......',
    '.....kmmfmmmmmmmfmmk.......',
    '.....ksftkkkkkkktfsk......',
    '.....ksfttlllllttfsk.......',
    '.....kmmssmmmmmssmmk.......',
    '......kssmmmmmmmmsk........',
    '.......kkssmllmsskk........',
    '.........kkkkkkkk..........'
  ];
  const pal:Record<string,string>={k:K,b:B,c:C,d:D,e:E,s:P.palha0,m:P.palha1,l:P.palha2,f:P.palha3,t:P.couro4,r:P.sangue1};
  if(awake)Object.assign(pal,{l:P.palha3,s:P.palha1,m:P.palha2,d:P.couro4,e:L,r:P.sangue2,t:G,f:P.fogo3});
  if(awake){
    for(const side of [0,1]){
      const line=(x:number,y:number,w:number,h:number,col:string)=>rect(c,side?27-x-w:x,y,w,h,col);
      line(1,20,5,1,P.couro4);line(2,20,3,1,H);
      line(4,25,3,1,P.couro4);line(6,27,1,2,G);
      line(5,64,3,1,P.couro4);line(5,65,1,1,H);
      line(6,109,3,1,P.couro4);line(6,110,1,2,G);
    }
    rect(c,10,21,7,1,L);
  }
  const rows=pixels.map(p=>p.replace(/ /g,''));
  for(let y=0;y<rows.length;y++){
    const line=rows[y],left=line.indexOf('k'),right=line.lastIndexOf('k');
    const shift= y<7?0:13-Math.round((left+right)/2);
    for(let x=left;x<=right;x++){
      let col=pal[line[x]];
      if(!col)continue;
      if(awake&&(x===left||x===right||y===0))col=y>15?G:L;
      c.set(x+shift,y,col);
    }
  }
  for(const x of [10,16]){
    rect(c,x-1,10,3,1,K);
    c.set(x,10,P.sangue1);
    if(awake){rect(c,x-1,10,3,2,P.sangue2);c.set(x,10,P.fogo3);c.set(x,11,P.sangue3);}
  }
}


