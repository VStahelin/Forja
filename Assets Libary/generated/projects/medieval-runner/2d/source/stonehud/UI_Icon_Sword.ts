import { layer, K, D, E, F, G, P } from './_parts';
export default layer(30,30,c=>{
for(let y=1;y<29;y++)for(let x=1;x<29;x++){
const s=x-y,d=x+y-29;
if(s>=-10&&s<=25&&Math.abs(d)<=Math.min(3,26-s)) c.set(x,y,d<0?G:d===0?F:E);
if(s>=-21&&s<-10&&Math.abs(d)<=2)c.set(x,y,d<0?P.madeira3:P.couro2);
if(s>=-25&&s<-21&&Math.abs(d)<=2)c.set(x,y,d<0?F:D);
if(s>=-13&&s<=-10&&Math.abs(d)<=7)c.set(x,y,s===-10?G:s===-11?E:D);
}c.addOutline(K);});
