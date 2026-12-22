import { layer, A, B } from './_parts';
export default layer(156,9,c=>{for(let y=0;y<9;y++)for(let x=0;x<156;x++)c.set(x,y,y<2||y===8?A:B);});
