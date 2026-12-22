import { layer, K, W, letters } from './_parts';
export default layer(304,12,c=>{[...'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:'].forEach((ch,i)=>{
const bits=letters[ch];for(let y=0;y<8;y++)for(let x=0;x<5;x++)if(parseInt(bits.slice(2*y,2*y+2),16)&(16>>x))c.set(i*8+x+1,y+1,W);
});c.addOutline(K);});
