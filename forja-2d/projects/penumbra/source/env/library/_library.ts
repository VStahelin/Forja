import { decal, hash, noise, surface } from '../../_surface';
import { RAMPS } from '../../_theme';

export function finish(kind: string, ramp: keyof typeof RAMPS) {
  const colors = RAMPS[ramp];
  return surface((x,y) => {
    const grain = noise(x,y,5,52,31);
    const cloud = noise(x,y,9,9,73);
    let tone = 2;
    if (kind === 'oak' || kind === 'edge' || kind === 'dark') {
      const row = Math.floor(y/32);
      const joint = (x+row*85)%256;
      const wave = (y + Math.round(Math.sin(x*Math.PI/128 + row)*3 + grain*3))%12;
      tone = y%32 < 2 || joint<2 ? 0 : y%32 === 2 ? 4 : wave<2 ? 1 : grain>.55 ? 3 : 2;
      if ((joint===5 || joint===249) && (y%32===6 || y%32===26)) tone=0;
    } else if (kind === 'rug') {
      const dx=Math.abs(x%64-32), dy=Math.abs(y%64-32);
      if (Math.abs(dx+dy-24)<2 || (dx<3 && dy<5)) return RAMPS.latao[2];
      tone=(x+y)%4===0 ? 1 : 2;
    } else if (kind === 'stone') {
      const dx=(x+Math.floor(y/64)*64)%128, dy=y%64;
      tone=dx<2||dy<2 ? 0 : dx<4||dy<4 ? 3 : cloud>.56 ? 2 : 1;
    } else if (kind === 'sky') {
      const seam=Math.min((x+y)%64,(x-y+256)%64);
      tone=seam<3 ? 0 : seam<5 ? 4 : cloud>.55 ? 3 : 2;
    } else if (kind === 'paper') {
      tone=cloud<.32 ? 2 : grain>.68 ? 4 : 3;
    } else if (kind === 'gold' || kind === 'iron') {
      tone=cloud<.35 ? 1 : grain>.64 ? 4 : 2;
    } else {
      tone=cloud<.32 ? 1 : grain>.61 ? 3 : 2;
      if (y%64<3) return RAMPS.latao[y%64===1?3:1];
    }
    return colors[tone];
  });
}

export const folio = decal(64,48,(x,y)=>{
  const u=x-32,v=y-24;
  if(Math.abs(u)>27 || Math.abs(v+.12*Math.abs(u))>17 || (x>52 && y<10)) return null;
  const edge=Math.abs(u)>25 || Math.abs(v+.12*Math.abs(u))>15;
  const ink=Math.abs(u)>4 && Math.abs(u)<22 && (y+Math.floor(Math.abs(u)*.12))%5===0 && hash(x>>2,y,9)>.22;
  return {coverage:1,color:RAMPS.osso[edge||Math.abs(u)<2?1:ink?2:4]};
});
export const seal = decal(64,64,(x,y)=>{
  const u=x-32,v=y-32,r=Math.hypot(u,v);
  const eye=Math.abs(Math.abs(v)-(1-(u/18)**2)*8)<1.4 && Math.abs(u)<19;
  if (!(Math.abs(r-24)<1.4 || Math.abs(r-21)<1 || eye || Math.abs(u)<2 && Math.abs(v)<5)) return null;
  return {coverage:1,color:RAMPS.latao[(x+y)%7===0?2:4]};
});
