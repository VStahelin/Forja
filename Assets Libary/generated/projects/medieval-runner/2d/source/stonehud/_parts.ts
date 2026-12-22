import { defineAsset } from '@core';
import { PixelCanvas } from '@core/pixel';
import { PALETTES as P } from '../_theme';

export { P };
export const K=P.breu0, A='#141517', B='#252629', C='#393a39', D='#5e5d5d',
  E='#868580', F='#aaa9a3', G='#d6d5cd', W='#ede9de',
  R='#b9332b', H='#84201b', J='#551618', T='#bba577', U='#e0c899', V='#806d53';

export function layer(width:number,height:number,draw:(c:PixelCanvas)=>void) {
  return defineAsset({width,height,scale:1,antialiasing:'none',render({ctx}){
    const c=new PixelCanvas(width,height);
    draw(c);
    c.render(ctx);
  }});
}

export function frame(c:PixelCanvas,w:number,h:number) {
  const row=[K,A,G,E,B,A,K];
  for(let y=0;y<h;y++) for(let x=0;x<w;x++){
    const dx=Math.min(x,w-x-1),dy=Math.min(y,h-y-1);
    if(dx+dy<3) continue;
    const d=Math.min(dx,dy,Math.floor((dx+dy-3)/2));
    if(d>4) continue;
    let col=row[d];
    if(d===2) col= y>h-4?E:x>w-4?D:(x+y)%11<3?F:G;
    if(d===3) col=y>h-5?D:(x+y)%7<2?E:D;
    c.set(x,y,col);
  }
}

export function helm(c:PixelCanvas) {
  // Metade esquerda refletida. A luz assimétrica entra nos planos metálicos.
  function span(y:number,l:number,r:number,color:string,right=color) {
    for(let i=l;i<=r;i++){c.set(i,y,color);c.set(39-i,y,right);}
  }
  const rows=[
    '....................','..................kk','.................kgg',
    '....k............kfe','...kuk......kkkkkkfe','...kuk....kkfeeegkfe',
    '..kuuk...kefedddfkfe','..kutvk.kefeddddfkfe','..kuttkkefeddcccfkfe',
    '..kvuttkfeddccccfkfe','...kvutkeddcccccfkfe','....kvvkedccccccfkfe',
    '.....kkkeeeeeeeefkfe','.......kgggggggggfgg','......kkddddddddefed',
    '......kekkkkkkkkdfed','......kekktttttkkded','......kekuuuuuuukkkk',
    '......kekuttttttuuuu','......kekutkkkkktttu','......kekutkkkkkktuu',
    '......kekutkkkkkktuu','......kekvtkkkkktuut','......kekvtukkkututt',
    '......kekvttuuuuuttk','......kekkvtttttutkk','......kedkvtuuuuttkk',
    '......kedkkvtuuttttt','......kedckvtttututu','.......kdckvttukukuk',
    '........kdkvtttttttt','.........kkvtvkkkkkk','...........kvttututu',
    '...........kvttttttt','............kvttutut','.............kvttttt',
    '..............kkkkkk'];
  const colors:Record<string,string>={k:K,u:U,t:T,v:V,g:G,f:F,e:E,d:D,c:C};
  const shadow:Record<string,string>={g:F,f:E,e:D,d:C,c:B};
  rows.forEach((s,y)=>[...s].forEach((ch,i)=>{
    if(colors[ch]) span(y,i,i,colors[ch],shadow[ch]??colors[ch]);
  }));
  for(let y=15;y<=28;y++){
    span(y,7,9,D,C);span(y,7,7,E,D);span(y,10,10,K);
  }
  span(14,8,17,F,E);span(24,13,14,U);span(27,15,17,U);
  span(6,12,14,F,E);span(10,10,11,F,E);
  span(2,19,19,G,F); for(let y=3;y<=16;y++)span(y,19,19,F,E);
  span(16,18,19,D,C);
  // Chifres em degraus e cavidades inclinadas.
  for (let y=1;y<12;y++) {
    const x=y<7?2:y<9?3:4;
    span(y,x-1,x+3,K);
    span(y,x,x+(y<3?0:2),y<8?U:T);
    if(y>=4)span(y,x+2,x+2,V);
  }
  span(19,12,14,K);span(20,12,16,K);span(21,12,16,K);
  span(22,13,16,K);span(23,14,15,K);
  span(29,12,13,D);span(30,12,13,C);
  span(34,14,14,K);span(35,14,15,K);
  c.addOutline(K);
}

export const letters:Record<string,string>={
 A:'0e1111111f111111',B:'1e11111e1111111e',C:'0f1010101010100f',D:'1e1111111111111e',
 E:'1f10101e1010101f',F:'1f10101e10101010',G:'0f1010131111110f',H:'1111111f11111111',
 I:'1f0404040404041f',J:'070202020212120c',K:'1112141814121111',L:'101010101010101f',
 M:'111b151511111111',N:'1119191515131311',O:'0e1111111111110e',P:'1e1111111e101010',
 Q:'0e1111111115120d',R:'1e11111e14121111',S:'0f10100e0101011e',T:'1f04040404040404',
 U:'111111111111110e',V:'11111111110a0a04',W:'111111111515150a',X:'11110a04040a1111',
 Y:'11110a0404040404',Z:'1f0102040408101f',
 '0':'0e1111131519110e','1':'040c14040404041f','2':'0e1101020408101f','3':'1e01010e0101011e',
 '4':'02060a121f020202','5':'1f10101e0101011e','6':'0e10101e1111110e','7':'1f01020204040808',
 '8':'0e11110e1111110e','9':'0e1111110f01010e',':':'0004040000040400'
};

