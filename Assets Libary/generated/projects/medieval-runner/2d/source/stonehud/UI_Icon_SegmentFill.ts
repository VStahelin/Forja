import { layer, R, H } from './_parts';
export default layer(7,9,c=>{for(let y=0;y<9;y++)for(let x=0;x<7;x++)c.set(x,y,y===8?H:x===6?'#98241f':R);});
