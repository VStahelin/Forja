import { layer, R, H, J } from './_parts';
export default layer(156,9,c=>{for(let y=0;y<9;y++)for(let x=0;x<156;x++){
const col=y===0?H:y===1?'#d55342':y<4?R:y>=8?J:y===7?H:(x+y)%2===0?'#98241f':'#b3352c';c.set(x,y,col);}});
