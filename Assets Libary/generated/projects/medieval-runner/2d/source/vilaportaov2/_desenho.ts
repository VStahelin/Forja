import {Tela,hash,ruido,mix,mul,clamp01,camada,brilho,type Pt} from './_motor';
import type {RGB} from './_tema';
// Medidas de composição na prancheta 1360 × 765. Rasterização direta no destino.
const s=1920/1360;
type Paint=string|((x:number,y:number)=>RGB);
const rgb=(h:string):RGB=>[parseInt(h.slice(0,2),16)/255,parseInt(h.slice(2,4),16)/255,parseInt(h.slice(4),16)/255];
const ink='11141a',edge='211b1a', timber='513728';
const grain=(x:number,y:number)=>.91+hash(x/2,y/2)*.08+ruido(x,y,11)*.1;
function scene(t:Tela,id:string){
 const material=(m:Paint)=>{
  const c=typeof m==='string'?rgb(m):null;
  return (x:number,y:number)=>mul(c || (m as Function)(x/s,y/s),grain(x/s,y/s));
 };
 const flat={emissivo:true};
 function poly(m:Paint,...a:number[]){let pts:Pt[]=[];for(let i=0;i<a.length;i+=2)pts.push([a[i]*s,a[i+1]*s]);t.poligono(pts,material(m),flat)}
 function box(m:Paint,x:number,y:number,w:number,h:number){t.ret(x*s,y*s,w*s,h*s,material(m),flat)}
 function line(m:Paint,w:number,x:number,y:number,u:number,v:number){t.linha(x*s,y*s,u*s,v*s,w*s,material(m),flat)}
 function oval(m:Paint,x:number,y:number,w:number,h:number){t.disco(x*s,y*s,w*s,h*s,material(m),flat)}
 function beam(x:number,y:number,u:number,v:number,w=10,c=timber,hi='896648'){
  line(edge,w+4,x,y,u,v);line(c,w,x,y,u,v);
  let d=Math.hypot(u-x,v-y),a=(v-y)/d,b=(x-u)/d;
  for(let k of [-.33,.18,.36])line(k<0?hi:'35261f',1.35,x+a*w*k,y+b*w*k,u+a*w*k,v+b*w*k);
 }
 function brick(base:string,w=17,h=8,roof=0):Paint{
  const c=rgb(base);
  return (x,y)=>{
   let j=Math.floor(y/h),v=y-j*h,q=x+roof*y+hash(j,0)*w*.65+(j%2)*w*.5,i=Math.floor(q/w),u=q-i*w;
   let z=hash(i,j),k=.74+.43*z+.18*ruido(x,y,24);
   if(z<.22)k*=.93; if(u<1.3||v<1.3||u+v<3)k*=roof?.39:.75;
   else if(v<2.6||u<2.1)k*=1.14;
   else if(v>h-1.8)k*=.78;
   return mul(c,k);
  }
 }
 function light(x:number,y:number,w:number,h:number,hex:string,strength:number){
  let c=rgb(hex);
  for(let j=Math.max(0,Math.floor((y-h)*s));j<Math.min(1080,(y+h)*s);j++)
   for(let i=Math.max(0,Math.floor((x-w)*s));i<Math.min(1920,(x+w)*s);i++){
    let k=j*1920+i;if(!t.a[k])continue;
    let f=strength*Math.max(0,1-Math.hypot((i/s-x)/w,(j/s-y)/h))**2;
    t.r[k]+=c[0]*f;t.g[k]+=c[1]*f;t.b[k]+=c[2]*f;
   }
 }
 function tower(x:number,y:number,w:number,base:number,far=false){
  let a=far?'263747':'2f3d4b',b=brick(a,15,8);
  box(ink,x-2,y+31,w+4,base-y-31);box(b,x,y+32,w,base-y-32);
  box(brick('435463',12,8),x+w-9,y+32,8,base-y-33);
  box('192533',x-7,y+17,w+14,29);box(b,x-5,y+19,w+10,20);
  for(let i=0;i<4;i++){let z=x-6+i*(w-5)/3;box('121e29',z-2,y-2,20,20);box(a,z,y,16,22);box('587380',z,y,15,3)}
  for(let i=0;i<6;i++){let z=x+i*(w-7)/5;box('14212c',z-2,y+40,9,17);box('324353',z,y+40,5,13)}
  box('121d27',x+w/2-6,y+81,12,32);box('486172',x+w/2-8,y+111,16,3);
 }
 function lamp(x:number,y:number,r=1){
  box('171618',x-11*r,y-9*r,22*r,23*r);box('ec9540',x-8*r,y-7*r,16*r,18*r);box('ffe197',x-6*r,y-6*r,12*r,14*r);
  poly('31261d',x-14*r,y-9*r,x,y-23*r,x+14*r,y-9*r);line('63442a',2*r,x,y-9*r,x,y+11*r);
  light(x,y,45*r,47*r,'ffae47',.6)
 }
 function windowPane(x:number,y:number,w:number,h:number,lit=true){
  box(edge,x-5,y-6,w+10,h+12);box(lit?'ce7b36':'101a20',x,y,w,h);
  for(let i=0;i<2;i++)for(let j=0;j<3;j++)box(lit?'ffd577':'1d2c35',x+2+i*w/2,y+2+j*h/3,w/2-4,h/3-4);
  beam(x-8,y+h+5,x+w+7,y+h+4,5);if(lit)light(x+w/2,y+h/2,w*2.5,h*1.6,'f88730',.38)
 }
 function barrel(x:number,y:number,r:number){
  oval(ink,x,y+2*r,1.3*r,.35*r);box(edge,x-r,y,2*r,2*r);
  for(let i=0;i<8;i++)box(i%2?'533b2c':'704e35',x-r+2+i*(r-2)/4,y,(r-2)/4-1,2*r-3);
  for(let k of [0,.55,1.6,2]){oval('191c20',x,y+k*r,r+1,r*.18);oval(k?'54575a':'261c17',x,y+k*r-2,r-1,r*.12)}
 }
 if(id==='Ceu'){
  const a=rgb('0e1c2b'),b=rgb('336577');
  box((x,y)=>{let n=ruido(x,y*1.7,120)*.5+ruido(x,y,56)*.23+ruido(x,y,20)*.09;
    return mix(a,b,clamp01(y/238+n*.63-.32-.16*Math.cos(x/210)))},0,0,1360,765);
  for(let i=0;i<85;i++)box(i%5?'486478':'94b1bb',hash(i,0)*1360,hash(i,2)*167,1.6,1.6);
  for(let j=0;j<2;j++)for(let x=0;x<1360;x+=2){let y=230+j*38-ruido(x,12*j,140)*65-ruido(x,4*j,34)*19;box(j?'213947':'2b4b5a',x,y,2,170)}
  box((x,y)=>mix(rgb('336778'),rgb('68b3c0'),ruido(x,y,45)*.48+y/950),0,284,1360,192)
 }
 if(id==='Muralha'){
  for(let x=0;x<1360;x+=31){
   box(brick('233441',14,7),x,188,31,215);box('273d4d',x,172,19,21);box('192837',x,195,31,6)
  }
  tower(250,116,64,404,true);tower(1046,116,64,404,true);
  
  for(let j=0;j<570;j++)for(let i=0;i<1920;i++){let k=j*1920+i;if(!t.a[k])continue;let v=clamp01((j-180)/200)*.86;t.r[k]=t.r[k]*(1-v)+.19*v;t.g[k]=t.g[k]*(1-v)+.36*v;t.b[k]=t.b[k]*(1-v)+.42*v}
 }
 if(id==='Rua'){
  box((x,y)=>mul(rgb('393b30'),.7+ruido(x,y,68)*.32+hash(x/5,y/3)*.28),0,384,1360,381);
  const paving:Paint=(x,y)=>{
   let d=y-217,v=33*Math.log(d+20)+.095*ruido(x,y,11)+.075*hash(x/5,y/4),j=Math.floor(v),b=v-j,q=(x-680)*10.4/d+.046*ruido(x,y,10)+.031*hash(x/4,y/4)+hash(j,1)*2,i=Math.floor(q),a=q-i;
   let k=.69+.52*hash(i,j)+.17*ruido(x,y,30);
   if(a<.068||b<.13||a+b<.24||1-a+b<.22)k*=.58;else if(b<.26)k*=1.2;else if(b>.84)k*=.78;
   return mul(mix(rgb('536370'),rgb('35393e'),(y-380)/440),k)
  };
  poly(paving,630,382,733,382,1122,765,218,765);
  for(let f of [-1,1]){
   let x=680+f*55,u=680+f*455;line('191e23',19,x,387,u,765);line('5c5a55',12,x,387,u,765);
   for(let i=0;i<20;i++){let p=(i/20)**1.6;line('25272b',2,x+(u-x)*p-6,387+378*p,x+(u-x)*p+6,387+378*p)}
   light(680+f*232,655,218,105,'ff973f',.41);light(680+f*78,456,85,39,'ffad4a',.39)
  }
  light(448,497,200,109,'ff8d2b',.62);light(680,375,198,143,'4198ae',.4)
 }
 if(id==='Ferreiro'){
  poly(brick('252931'),244,332,309,284,379,365,379,526,240,519);
  poly(brick('474143',18,9),367,365,494,338,495,463,367,528);
  poly(brick('303741',18,10,-.91),230,342,296,270,440,279,516,354,374,383,294,286);
  beam(292,275,374,381,9,'25282d','535355');beam(374,381,516,354,7,'2e2c2a','736352');
  box(brick('33363b',14,9),374,232,43,86);box(ink,368,227,54,16);box('585755',372,230,46,9);
  poly(brick('5d554d',11,8),404,242,417,242,422,314,406,314);
  oval(ink,318,420,15,17);box(ink,303,420,30,27);box('9b502c',307,416,22,27);
  for(let i=0;i<3;i++)box('231c19',308+i*9,410,3,33);
  beam(302,447,335,447,3);
  poly(ink,389,484,389,421,397,400,415,386,452,380,478,384,488,397,488,459);
  poly(brick('45271c',13,7),397,467,397,420,410,398,437,388,470,389,482,401,482,440);
  for(let i=0;i<12;i++){
   let a=Math.PI*(1+i/12),z=a+Math.PI/12;
   poly(i%3?'71513b':'886044',439+54*Math.cos(a),410+37*Math.sin(a),439+54*Math.cos(z),410+37*Math.sin(z),439+44*Math.cos(z),410+27*Math.sin(z),439+44*Math.cos(a),410+27*Math.sin(a))
  }
  poly('241e1b',395,461,472,437,483,442,403,471);line('aa6333',6,397,463,478,440);
  for(let i=0;i<49;i++){let x=403+hash(i,2)*37,y=456-(x-403)*.28;box(['b54311','eb6515','ffbd38','ffe093'][i%4],x,y-hash(i,4)*18,5,6)}
  for(let i=0;i<46;i++)box('f89d33',404+hash(i,7)*72,395+hash(i,6)*70,2,2);
  beam(496,446,548,449,8);for(let x of [497,530,548])beam(x,448,x,477,5);
  line('8c7350',4,512,444,511,419);box('16191a',506,417,14,6);
  barrel(307,490,14);
  poly('49352b',397,426,410,399,425,396,443,416);line('c67b42',2,398,427,443,416);
  for(let i=0;i<24;i++)box('69351d',405+hash(i,10)*40,452+hash(i,14)*6,5,4);
  light(425,441,122,103,'ff7021',.57);light(435,371,69,43,'ef7625',.27);
  for(let i=0;i<3;i++)beam(332+i*6,514,338+i*9,473-i*5,3);
  box('38373a',332,500,13,21);beam(493,395,521,395,3);box('1c1e21',518,384,6,25);
  beam(535,442,551,429,3);box('696869',521,438,15,6);
  oval('322721',461,520,28,6);
  poly(ink,429,497,469,482,491,482,474,499,468,501,469,512,481,517,456,526,438,516,448,509,447,501);
  box(brick('373338',8,6),438,510,33,11);
  poly('92928a',429,496,470,481,491,482,462,494);line('ce9555',3,431,496,460,493);
 }
 if(id==='Fundos'){
  for(let f of [-1,1]){
   let x=680+f*120;
   poly('4c4544',x-(f>0?20:98),308,x+13,308,x+13,435,x-(f>0?20:98),449);
   if(f>0)box('3a4244',x,295,178,160);
   box('635c50',x-30,308,55,116);poly('665e55',x-27,309,x,252,x+27,309);
   poly(brick('4c3036',13,8,.45),x-(f>0?27:139),324,x+(f>0?108:-115),247,x,246,x+(f>0?132:-25),319);
   beam(x-28,320,x,248,5);beam(x,248,x+24,319,5);
   for(let j of [310,357,382])beam(x-(f<0?63:25),j,x+25,j-5,5);
   for(let j of [-24,1,23])beam(x+j,310,x+j,421,5);
   for(let j of [-16,7])box('1d262c',x+j,322,11,23);
   box(brick('35414b',12,7),x+f*88,230,18,48);
  }
  for(let k=0;k<t.a.length;k++)if(t.a[k]){t.r[k]=t.r[k]*.7+.054;t.g[k]=t.g[k]*.7+.095;t.b[k]=t.b[k]*.7+.12}
 }
 if(id==='Portao'){
  box((x,y)=>mix(rgb('245165'),rgb('62abb9'),ruido(x,y,34)*.35+(y-243)/227),623,235,114,150);
  const stone=brick('36424d',16,8);
  box(stone,558,166,245,74);
  for(let f of [-1,1]){
   const X=(a:number)=>680+a*f;
   poly(stone,680,214,X(95),214,X(95),389,X(51),389,X(51),289,X(42),265,680,239);
   for(let i=0;i<8;i++){
    let u=i/8,v=(i+1)/8;
    let p=(z:number,r:number)=>[X(r*Math.sin(z*1.57)),290-r*Math.cos(z*1.57)+z*4];
    poly(i%2?'514c46':'625a4f',...p(u,51),...p(v,51),...p(v,61),...p(u,61));
   }
   box(brick('55514a',10,8),X(56)-6,285,12,106);
   for(let x=5;x<=46;x+=11){let y=239+x*x/65;line('121e27',5,X(x),y,X(x),299);poly('121e27',X(x)-3,297,X(x)+3,297,X(x),306)}
   box('15232d',X(48)-5,208,10,26);lamp(X(56),357,.52);
  }
  box('172731',635,270,90,5);box('192831',630,286,100,5);
  for(let x=597;x<756;x+=35){box(ink,x,145,27,24);box('415261',x+2,148,23,20);box('73a1aa',x+2,147,23,3)}
  box('182332',588,177,184,8);
  for(let x=596;x<763;x+=18)box('252831',x,180,9,15);
  poly('716454',668,200,692,200,691,220,680,230,669,220);
  poly('343d44',671,203,689,203,688,218,680,226,672,218);
  tower(500,71,100,181);tower(761,71,100,181);
  for(let x of [500,761]){
   box(stone,x,176,100,68);
   for(let z of [x+4,x+88])box(brick('425365',12,8),z,170,9,76)
  }
  for(let f of [-1,1]){
   let x=680+f*82;box(brick('34424d',14,8),x-13,186,25,169);
   for(let y of [191,319,341])box('242e36',x-15,y,30,6)
  }
  for(let j=0;j<540;j++)for(let i=0;i<1920;i++){let k=j*1920+i;if(!t.a[k])continue;let v=clamp01((j-241)/335)*.5;t.r[k]+=.08*v;t.g[k]+=.16*v;t.b[k]+=.17*v}
 }
 if(id==='Postes'){
  for(let f of [-1,1])for(let far of [true,false]){
   let x=680+f*(far?100:316),y=far?442:618,r=far?.47:1;
   beam(x,y,x,y-168*r,10*r);beam(x,y-152*r,x-f*45*r,y-152*r,8*r);
   beam(x,y-123*r,x-f*27*r,y-151*r,4*r);
   box('25272a',x-10*r,y-32*r,20*r,32*r);box('575455',x-6*r,y-32*r,12*r,28*r);
   lamp(x-f*31*r,y-117*r,r);
  }
 }
 if(id==='Casa'){
  poly(brick('303742',17,9),-12,439,274,412,270,603,83,703,-12,678);
  poly('52463e',-18,374,87,391,87,663,-18,644);
  poly('9d7e5d',82,387,201,210,284,349,270,583,85,668);
  for(let y of [373,475,505])beam(83,y+49,278,y-14,10);
  for(let x of [86,127,177,218,263,283])beam(x,391-(x-86)*.16,x,528-(x-86)*.33,9);
  for(let x of [84,264])beam(x,531-(x-84)*.33,x,665-(x-84)*.4,12);
  beam(84,532,284,465,15);beam(-4,514,84,532,13);
  beam(5,396,28,515,10);beam(35,516,81,401,10);
  beam(95,393,278,351,10);beam(141,302,244,294,9);beam(199,213,199,363,10);beam(154,305,199,362,8);beam(234,299,199,362,8);
  poly(brick('67332f',24,18,.62),-20,204,212,191,83,402,-24,396);
  beam(-8,206,210,192,6,'76372c','ae6647');beam(-8,393,86,401,7,'392225');
  beam(84,403,211,193,12,'562c25','a66547');beam(211,193,313,365,12,'4e2a26','9c5838');
  beam(107,403,206,227,8);beam(208,221,289,368,8);
  box(brick('514b45',15,10),45,173,48,96);box('231c1b',40,165,58,18);box('776257',44,168,50,11);
  windowPane(139,408,28,55);windowPane(226,394,20,48);windowPane(119,559,33,52);
  windowPane(-3,557,36,63,false);
  poly('201917',188,530,255,505,255,609,190,642);
  for(let x=196;x<251;x+=8)beam(x,537-(x-196)*.43,x,630-(x-196)*.46,6);
  for(let y of [563,614])line('35393c',6,205,y,241,y-17);
  beam(188,533,257,506,10);box('17181a',231,568,5,14);
  barrel(292,570,20);
  for(let x of [116,151,194])beam(x,641,x+16,727-(x-116)*.4,8);
  beam(103,669,205,628,7);beam(113,737,211,693,7);
  for(let x of [128,151,171]){line(ink,11,x,635,x+18,707);line('a1abad',6,x,646,x+17,704);line('a98043',5,x-9,654,x+16,648)}
  oval('2a2322',189,669,22,31);oval('846342',189,668,19,26);oval('424b4e',189,667,15,22);oval('8b8c80',190,668,6,8);
  light(179,432,145,152,'ffa154',.22);
 }
 if(id==='Salao'){
  const stone=brick('38434a',15,10);
  poly(stone,829,439,835,224,916,206,944,235,1004,230,1038,314,1042,503);
  poly(brick('202d34',15,9),919,211,945,229,953,254,972,254,982,229,1005,227,1036,310,1032,398,937,377);
  box('293943',941,249,74,12);
  for(let x of [853,888,969,1022]){
   let y=x>1000?414:318;poly('10191e',x-10,y,x-10,y-29,x,y-49,x+10,y-29,x+10,y);
   for(let f of [-1,1]){line('687377',3,x+f*12,y,x+f*12,y-28);line('555d5e',4,x+f*12,y-28,x,y-52)}
  }
  beam(827,263,922,251,8,'394146','737e80');
  for(let x of [832,860,890,910])box(stone,x,215-(x-832)*.13,14,24);
  for(let x of [831,913,942,980,1036]){
   let y=x<920?318:338;
   box(brick('262f34',14,9),x-8,y,24,137);box(stone,x-10,y,12,128);box('565c5a',x-12,y,24,6)
  }
  poly('111a1e',862,455,864,387,884,351,905,389,907,469);
  for(let f of [-1,1]){line('6a6c67',6,884,351,884+f*23,386);line('343d43',6,884+f*23,386,884+f*23,456)}
  for(let x of [847,944])poly('54393b',x,334,x+17,338,x+14,413,x+8,391,x,405);
  for(let i=0;i<5;i++)beam(847-7*i,453+i*8,912-6*i,478+i*9,8,'444b4d','6d7370');
  for(let i=0;i<69;i++){let x=788+hash(i,4)*238,y=440+(x-788)*.25+hash(i,7)*28;oval(i%2?'34393a':'555953',x,y,3+hash(i,11)*9,5)}
 }
 if(id==='Taverna'){
  const wall=brick('333a40',16,9);
  poly(wall,1060,408,1368,391,1370,694,1251,710,1057,611);
  poly('706457',1060,361,1148,217,1269,379,1269,675,1061,606);
  poly('3b3934',1270,385,1360,377,1360,648,1270,678);
  poly('0c1419',1122,623,1122,527,1147,501,1166,534,1166,650);
  for(let x of [1082,1187,1318]){
   for(let y of [406,555]){
    windowPane(x,y+(x-1180)*.18,39,56,false);
    if(y===555||x===1082)for(let j of [0,1])beam(x-6,y+(x-1180)*.18+j*38,x+46,y+(x-1180)*.18+21+j*5,8);
   }
  }
  for(let x of [1064,1112,1179,1268,1330])beam(x,358+(x-1064)*.16,x,606+(x-1064)*.31,11,'392c23','66513e');
  beam(1051,351,1271,383,11);beam(1025,355,1154,206,11);beam(1149,206,1276,390,13);
  beam(1149,210,1151,357,10);beam(1131,201,1367,226,14);beam(1196,202,1283,342,11);
  poly(brick('262e35',21,17,-.63),1240,210,1360,216,1360,389,1270,396,1226,329,1284,320);
  poly('131b20',1109,337,1114,299,1148,265,1167,316,1181,286,1205,339,1208,347,1185,340,1169,362,1150,342,1122,352);
  poly('0c161d',1177,456,1181,404,1197,412,1202,434,1216,413,1225,449,1218,462);
  for(let i=0;i<4;i++)beam(1112-i*16,234+i*25,1211+i*24,249+i*24,6);
  poly(wall,1285,242,1285,184,1297,162,1303,190,1328,174,1324,253);
  for(let x of [1017,1172])beam(x,x===1017?418:460,x,x===1017?617:703,12);
  for(let y of [430,469,479])beam(1014,y,1178,y+53,9);
  for(let x=1028;x<1172;x+=21)beam(x,432+(x-1014)*.32,x,467+(x-1014)*.32,5);
  beam(1175,527,1268,504,10);beam(1174,484,1268,463,9);
  for(let x=1190;x<1260;x+=23)beam(x,480-(x-1190)*.21,x,521-(x-1190)*.21,6);
  for(let i=0;i<4;i++)beam(1111-i*9,635+i*8,1157-i*10,656+i*8,8,'454544','686258');
  barrel(1229,675,26);barrel(1060,594,20);beam(982,677,1070,665,8);beam(1118,704,1163,651,9);
  oval(edge,1317,719,31,23);oval('604631',1304,719,19,23);
 }
 if(id==='Quadro'){
  for(let x of [590,769])beam(x,526,x,710,14);
  box(brick('523b29',69,18),589,552,185,109);
  for(let y of [550,660]){beam(572,y,788,y,13,'61432c','987350');for(let x of [589,772])oval('888780',x,y,3,3)}
  for(let [x,y,w,h] of [[607,568,25,28],[620,567,80,69],[718,567,33,39],[692,610,30,34],[610,615,19,26],[733,617,18,23]]){
   box('35291e',x-2,y+2,w+4,h+1);box('b69f76',x,y,w,h);oval('584335',x+w*.5,y+4,2,2);
   if(w>40){
   poly('8e784f',632,582,644,573,659,584,663,596,682,577,692,582,679,606,669,614,673,632,658,628,646,614,631,605);
   for(let j=0;j<27;j++)box('665542',x+10+hash(j,0)*55,y+9+hash(j,2)*49,3,3)
  }
   else for(let j=9;j<h-3;j+=5)line('7c6447',2,x+4,y+j,x+w-4-hash(j,2)*5,y+j)
  }
 }
 if(id==='Vegetacao'){
  for(let i=0;i<210;i++){
   let y=424+hash(i,4)*357,f=i%2?1:-1,x=680+f*(91+(y-385)*1.06+hash(i,7)*126);
   if(y<584&&x>318&&x<525)continue;
   for(let j=0;j<18;j++){
    let u=x+hash(i,j)*28,v=y+hash(j,i)*11;
    line(['2b3426','475032','1c2a24','635931'][j%4],2,u,v,u+hash(i,j+32)*7-4,v-3-hash(i+12,j)*8)
   }
  }
  for(let i=0;i<40;i++){let x=402+hash(i,1)*226,y=484+hash(i,2)*70;box(i%2?'edaa54':'a67440',x,y,2+hash(i,9)*6,2)}
 }
 if(id==='Atmosfera'){
  // Névoa e fumaça independentes com opacidade contínua.
  for(let j=0;j<1080;j++)for(let i=0;i<1920;i++){
   let x=i/s,y=j/s,k=j*1920+i;
   let fog=clamp01(1-Math.abs(y-368)/156)*clamp01(1-Math.abs(x-680)/336);
   let smoke=clamp01(1-Math.abs(x-(393-(224-y)*.36+12*Math.sin(y/17)))/(11+(227-y)*.24));
   smoke*=y<227&&y>80?(y-80)/147:0;
   let alpha=clamp01(.45*fog*(.45+ruido(x,y*2,50))+.65*smoke*ruido(x,y,29));
   if(alpha>.005){t.a[k]=Math.round(255*alpha);t.r[k]=smoke>0?.58:.26;t.g[k]=smoke>0?.58:.53;t.b[k]=.61}
  }
 }
 if(id!=='Atmosfera'){
  for(let k=0;k<t.a.length;k++)if(t.a[k]){
   let x=(k%1920)/s,y=Math.floor(k/1920)/s;
   let v=1-.36*Math.pow(Math.abs(x-680)/680,3)-.16*Math.pow(y/765,5);
   if(id!=='Ceu'){
    let a=Math.floor(x/3),b=Math.floor(y/3);
    v*=.87+.16*hash(a,b)+.13*ruido(a,b,7);
    if(hash(a,b,33)<.04)v*=.72
   }
   t.r[k]*=v;t.g[k]*=v;t.b[k]*=v
  }
 }
 // BUILDINGS
 if(['Ferreiro','Casa','Quadro','Taverna','Portao','Salao'].includes(id))t.contorno(rgb('101217'),.88);
}
export const layer=(id:string,glow=false)=>(glow?brilho:camada)(t=>scene(t,id));
