import { layer, B } from './_parts';
export default layer(38,38,c=>{for(let x=3;x<35;x++)for(let y=3;y<35;y++)c.set(x,y,(x+y)%2===0?B:'#202124');});
