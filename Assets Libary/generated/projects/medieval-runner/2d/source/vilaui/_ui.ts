import {layer} from '../stonehud/_parts';
export function ui(w:number,h:number,encoded:string){
 return layer(w,h,c=>{
  const data=atob(encoded);
  for(let i=0;i<w*h;i++){
   if(data.charCodeAt(4*i+3)<120)continue;
   const rgb=(data.charCodeAt(4*i)<<16)|(data.charCodeAt(4*i+1)<<8)|data.charCodeAt(4*i+2);
   c.set(i%w,Math.floor(i/w),'#'+rgb.toString(16).padStart(6,'0'));
  }
 });
}