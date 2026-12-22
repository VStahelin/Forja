import { layer, K, B, C } from './_parts';
export default layer(9,12,c=>{for(let x=0;x<9;x++)for(let y=0;y<12;y++)c.set(x,y,x===0||x===8||y<2||y===11?K:(x+y)%2===0?B:C);});
