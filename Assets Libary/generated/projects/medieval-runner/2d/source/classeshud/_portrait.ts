import {layer,helm,K,A,B,C,D,E,F,G,W,R,H,J,T,U,V} from '../stonehud/_parts';
import {PALETTES as P} from '../_theme';

// Rampas exclusivas de tecido e joias da interface, do avesso à luz.
const moss=['#142623','#224238','#386348','#689154','#afd179'];
const blue=['#16182e','#252639','#3b456a','#625d8c','#d2c9df'];
const gold=[P.ouro0,P.ouro1,P.ouro2,P.ouro3,W];
const wine=[J,H,R,'#db5443','#ff9670'];
const ice=['#11343b','#29595c','#5b8178','#6fe4cd','#e2f9ea'];
const bone=[P.couro1,V,T,U,W], steel=[B,C,D,F,G], night=[A,'#1e252f','#303c4b','#536579','#92a6ba'];
type Ramp=string[];
export function portrait(id:string){
 return layer(40,40,c=>{
  const buf=Array<string>(1600).fill('');
  const set=(x:number,y:number,col:string)=>{if(x>=1&&x<39&&y>=1&&y<39)buf[x+y*40]=col};
  function poly(col:string,...p:number[]){
   for(let y=1;y<39;y++){
    const cross:number[]=[];
    for(let i=0;i<p.length;i+=2){
     const j=(i+2)%p.length;
     if((p[i+1]>y)!=(p[j+1]>y))cross.push(p[i]+(y-p[i+1])*(p[j]-p[i])/(p[j+1]-p[i+1]));
    }
    cross.sort((a,b)=>a-b);
    for(let i=0;i<cross.length;i+=2)for(let x=Math.round(cross[i]);x<Math.round(cross[i+1]);x++)set(x,y,col);
   }
  }
  function box(col:string,x:number,y:number,w:number,h:number){
   for(let i=x;i<x+w;i++)for(let j=y;j<y+h;j++)set(i,j,col)
  }
  function both(col:string,...p:number[]){
   poly(col,...p);poly(col,...p.map((v,i)=>i%2?v:40-v))
  }
  function stripe(col:string,x:number,y:number,w:number,h:number){
   box(col,x,y,w,h);box(col,40-x-w,y,w,h)
  }
  function gem(x:number,y:number,r:Ramp){
   poly(K,x,y-5,x+5,y,x,y+5,x-5,y);
   poly(r[1],x,y-4,x+4,y,x,y+4,x-4,y);
   poly(r[3],x,y-4,x+4,y,x,y+1,x-4,y);
   box(r[2],x-1,y,2,3);box(r[4],x-1,y-2,2,2)
  }
  function skull(){
   both(K,8,14,21,13,21,38,14,38,12,35,12,30,8,27);
   both(V,10,15,21,15,21,37,15,37,13,34,13,29,10,26);
   both(T,11,16,21,16,21,36,16,36,14,34,14,28,11,26);
   poly(U,11,17,26,16,23,22,20,25,19,28,14,28,11,25);
   both(K,11,19,18,21,18,24,16,26,13,26,11,24);
   stripe(V,12,18,5,1);stripe(W,12,26,3,1);
   both(K,19,25,21,25,21,28,18,29);
   stripe(U,14,29,5,2);box(K,14,31,12,2);
   for(let i=15;i<=24;i+=3){box(V,i,30,1,5);box(K,i,30,1,3)}
   box(U,16,35,5,1);
  }
  function hood(r:Ramp,peak=3){
   both(r[0],20,peak,21,14,12,20,10,26,15,37,2,34,6,26,5,16,10,8);
   both(r[1],20,peak,21,13,11,19,9,26,12,34,4,32,7,25,6,16,11,8);
   both(r[2],20,peak,21,11,10,18,8,26,7,16,12,8);
   poly(r[3],20,peak,25,peak+3,18,peak+3,10,14,13,8);
   both(K,20,11,21,14,12,20,11,28,8,24,9,17);
   both(r[3],20,10,21,12,10,18,8,24,9,16);
   poly(r[4],9,16,17,11,15,14,9,18);
   both(r[2],8,26,10,31,6,32);
   box(r[4],12,9,2,1);
  }
  function scarf(r:Ramp){
   both(K,8,25,21,29,21,39,11,36,6,32);
   both(r[1],9,26,21,30,21,38,12,35,7,32);
   poly(r[2],8,27,21,31,30,29,21,35,12,33);
   poly(r[3],8,27,21,31,14,31,9,30);
   poly(r[0],13,33,28,29,20,34);
  }
  function feather(x:number,y:number,r:Ramp){
   const f=(color:string,...pts:number[])=>poly(color,...pts.map((v,i)=>v+(i%2?y:x)));
   f(K,0,14,3,5,8,0,15,0,13,6,6,9,3,11,1,16);
   f(r[2],1,13,4,5,8,1,14,1,12,5,6,8);
   f(r[3],4,6,8,1,14,1,10,3);
   f(r[4],1,14,5,6,12,2,6,7);
   box(K,x+9,y+5,3,1)
  }
  if(id==='Guerreiro'){
   helm(c);
   // Reforços de bronze sobre o elmo de Stonepass.
   for(const x of [9,29]){c.set(x,13,P.ouro3);c.set(x+1,13,P.ouro1);c.set(x,14,P.ouro1)}
   return
  }
  skull();
  switch(id){
   case 'Maga':
    both(blue[1],6,16,11,16,10,26,14,34,6,32,4,22);
    both(blue[3],6,21,10,28,7,27);
    poly(blue[1],7,15,15,5,26,1,35,4,26,7,31,16);
    poly(blue[2],9,14,16,5,26,1,30,3,22,6,25,15);
    poly(blue[3],11,13,16,5,26,2,19,6,16,12);
    poly(gold[2],8,12,29,10,30,14,8,16);
    poly(blue[0],1,18,12,13,28,12,39,17,33,20,20,18,6,21);
    poly(blue[3],1,18,14,13,27,12,39,17,25,15,11,17);
    box(blue[4],6,16,5,1);gem(21,13,ice);stripe(ice[3],14,22,2,2);break;
   case 'Patrulheira':
    for(const x of [28,34]){
     poly(V,x-6,24,x,5,x+2,5,x-3,23);
     poly(U,x-2,12,x-2,6,x+3,2,x+3,9);
     box(W,x-1,6,1,4);
    }
    hood(moss,5);scarf(moss);gem(9,29,gold);break;
   case 'Paladino':
    poly(wine[0],14,12,17,4,22,1,32,2,37,7,37,15,30,10,23,8,22,13);
    poly(wine[2],16,10,18,4,24,1,32,3,36,9,29,6,21,6,20,11);
    box(wine[3],21,3,9,2);
    both(steel[0],6,14,13,9,21,8,21,38,18,38,7,32);
    both(steel[2],7,14,14,10,20,9,20,37,8,31);
    poly(steel[3],7,14,14,10,19,10,19,36,9,31);
    both(steel[4],7,14,16,11,20,12,8,16);
    both(K,6,18,20,20,20,24,7,22);
    both(gold[1],6,16,20,18,20,21,6,19);
    box(gold[2],18,10,4,26);box(gold[3],18,11,2,24);
    box(gold[3],8,17,10,1);gem(20,19,gold);
    for(const x of [10,13,16])stripe(B,x,25,1,x-6);break;
   case 'Bardo':
    both(P.madeira2,7,14,12,17,10,25,13,29,7,31,4,26);
    stripe(P.couro4,7,21,2,6);
    poly(wine[1],3,14,6,9,17,6,30,9,33,17,28,20,11,18);
    poly(wine[2],3,14,7,9,16,6,25,8,17,12,12,16);
    poly(wine[3],6,11,15,7,20,8,12,10);
    poly(gold[1],3,13,25,15,37,10,34,17,27,20,7,18);
    poly(gold[3],4,14,25,15,36,11,26,17,8,16);
    feather(22,1,gold);gem(26,15,wine);stripe(gold[3],8,29,2,3);
    box(K,14,30,2,1);box(K,24,30,2,1);break;
   case 'Ladino':
    hood(night,6);poly(night[2],6,17,8,8,21,2,33,4,23,7,17,13);
    poly(night[3],8,10,20,2,32,4,18,5);
    scarf(night);poly(H,5,33,26,29,35,25,31,31,14,35);
    poly(R,8,33,32,27,20,32);stripe(G,13,22,3,1);
    poly(V,21,12,32,16,29,18,24,17);break;
   case 'Cleriga':
    hood(bone,4);
    both(U,6,14,12,6,21,3,21,12,9,18,8,33,3,35,5,23);
    both(W,7,13,12,6,21,3,21,5,13,8);
    both(gold[1],6,15,20,11,21,14,6,18);
    both(gold[3],6,15,20,11,21,12,7,16);
    box(gold[0],17,5,6,12);box(gold[0],14,8,12,5);
    box(gold[2],18,5,4,11);box(gold[2],14,9,12,3);
    box(W,19,6,2,8);box(W,16,9,8,1);stripe(gold[2],6,23,1,10);break;
   case 'Barbaro':
    both(P.madeira1,5,14,13,8,20,10,20,18,12,18,9,30,3,32,5,26,2,27);
    both(P.couro3,5,16,10,13,8,25,4,27,6,21,3,23);
    both(H,13,17,10,8,15,10,14,4,18,6,20,1,21,17);
    poly(R,12,9,17,12,15,5,19,8,20,2,23,6,19,15,14,17);
    box(wine[3],18,10,2,4);box(wine[3],20,5,1,3);
    box(P.madeira1,6,15,28,4);box(P.couro4,7,15,26,1);
    for(const x of [9,14,19])stripe(U,x,16,2,2);
    stripe(R,12,26,2,5);stripe(H,15,27,1,2);
    box(R,17,19,2,2);stripe(W,12,29,2,4);break;
   case 'Druida':
    hood(moss,9);
    both(V,16,16,5,11,2,3,5,6,7,7,8,1,10,8,13,10,14,5,16,13);
    both(U,16,15,6,10,3,5,8,9,8,2,10,10,14,12,14,7);
    stripe(W,8,6,1,4);
    both(moss[2],18,14,9,12,2,14,8,18,3,21,10,23,13,18);
    both(moss[4],15,15,4,14,10,17);
    both(moss[3],7,20,13,17,10,21);
    gem(20,13,gold);stripe(moss[4],14,22,2,2);break;
   case 'Bruxo':
    hood(wine,7);
    both(blue[0],12,18,3,12,1,7,5,1,6,7,12,10,18,16);
    both(blue[2],13,16,5,12,2,7,5,2,4,8,10,11);
    both(blue[4],3,7,5,3,4,8,9,12,5,10);
    stripe(gold[2],8,11,2,3);
    gem(20,12,wine);stripe(wine[3],14,22,3,2);
    scarf(blue);stripe(gold[2],12,31,1,4);break;
   case 'Necromante':
    hood(night,6);
    both(ice[1],6,18,2,9,8,13,10,4,16,11,20,1,21,18);
    both(ice[3],8,16,4,11,9,14,10,5,13,14,16,14,20,2,21,16);
    both(B,7,19,4,13,12,16,11,9,16,14,20,6,21,16);
    both(E,7,19,9,16,20,14,21,16);
    gem(20,14,ice);stripe(ice[2],13,21,4,4);stripe(ice[4],14,22,2,2);
    stripe(ice[3],15,25,1,4);stripe(ice[2],8,27,1,6);break;
  }
  for(let i=0;i<1600;i++){
   const col=buf[i]||([-1,1,-40,40].some(d=>buf[i+d])?K:'');
   if(col)c.set(i%40,Math.floor(i/40),col);
  }
 });
}
