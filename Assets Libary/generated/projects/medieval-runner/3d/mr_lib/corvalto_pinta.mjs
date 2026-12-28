// Pintura do castelo e das casas geminadas de Corvalto (28/12/2026): cópia de muralha_pinta.mjs, com a mesma pedra, mais
// ardósia, reboco em quatro tons, tecido, flor e vidraça acesa. O musgo respeita o chão da peça.
// Pintura do kit da muralha, pelo método da Casa do Guerreiro: cada face amostra o quadrante
// de pedra do mesmo atlas (muralha_atlas.rgb = atlas.rgb da casa) em projeção local, com origem
// deslocada por pedra. Assim cada bloco ganha suas próprias manchas de 2 a 3 tons.
// Musgo em manchas agrupadas nas duas primeiras fiadas. A chama fica no atlas `glow`.
// Também pinta o quadro de avisos e os itens dos aldeões: plank e oak no quadrante de madeira,
// paper no de reboco; aço, vermelho, latão e ocre em cor lisa.
import fs from 'node:fs'
import path from 'node:path'
import {execFileSync} from 'node:child_process'
const file=process.argv[2], model=JSON.parse(fs.readFileSync(file))
const atlas=fs.readFileSync(new URL('muralha_atlas.rgb',import.meta.url))
const sub=(a,b)=>a.map((n,i)=>n-b[i]), dot=(a,b)=>a.reduce((v,n,i)=>v+n*b[i],0)
const len=a=>Math.hypot(...a),unit=a=>a.map(x=>x/len(a))
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
const packing=model.unhandled_root_fields.model_as_code.uv_packing
const slots=packing.textures??[{name:'default',width:model.resolution.width,height:model.resolution.height}]
model.textures=slots.map(({name,width,height},i)=>{
 const fn=name==='default'?'texture.png':'texture_'+name+'.png'
 return {uuid:model.textures[i]?.uuid??crypto.randomUUID(),id:String(i),name:fn,relative_path:fn,width,height,uv_width:width,uv_height:height,mode:'link',internal:false,saved:true,visible:true,render_mode:'default',render_sides:'auto'}
})
const maps=model.textures.map(t=>({...t,buf:Buffer.alloc(t.width*t.height*4)}))
function hash(x,y,k){let h=Math.imul(x|0,374761393)^Math.imul(y|0,668265263)^Math.imul(k|0,2246822519);h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967296}
function vnoise(x,y,k){const ix=Math.floor(x),iy=Math.floor(y),fx=x-ix,fy=y-iy,sx=fx*fx*(3-2*fx),sy=fy*fy*(3-2*fy)
 const a=hash(ix,iy,k),b=hash(ix+1,iy,k),c=hash(ix,iy+1,k),d=hash(ix+1,iy+1,k);return a+(b-a)*sx+(c-a)*sy+(a-b-c+d)*sx*sy}
const interior=/_int_/.test(file)   // dentro de casa não nasce musgo
const tons={plaster:[1,1,1],plastero:[1.0,.90,.72],plasterr:[.98,.81,.71],plasterv:[.86,.91,.80]}
const tecido={red:[132,46,38],redd:[104,34,31],toldo:[142,60,44],toldob:[205,186,146],flor:[176,58,52],flora:[206,160,66],folha:[74,102,54],ferro:[70,72,78],ferrob:[50,52,58],ferrugem:[112,72,48],palha:[198,160,82],saco:[172,144,100],brim:[96,74,50]}
const fixed={glow:[226,143,60],glass:[35,48,55],coal:[34,32,33],agua:[52,88,108],noite:[62,86,128],vidro:[112,176,204],carne:[126,68,42],caldo:[176,112,50],dobra:[68,46,33],ouro:[226,172,64],barro:[140,88,58],pao:[178,124,66],runa:[120,220,240],veneno:[126,190,62],plate:[154,160,160],magia:[176,140,236],navy:[44,58,92],pena:[230,224,207],mustard:[176,138,58],leather:[96,66,45],gut:[200,186,150],iron:[50,53,55],fire:[255,205,99],void:[19,23,27],steel:[133,137,135],red:[124,47,38],brass:[175,133,87],ochre:[155,122,62]}
const moss=[72,86,54]
for (const e of model.elements){
 const [mat,num]=e.name.split('_'),seed=Number(num)*17
 const v=e.vertices, box=Object.keys(v).length===8
 const axes=box?[1,2,4].map(k=>sub(v[k],v[0])).sort((a,b)=>len(b)-len(a)).map(unit):[]
 for(const f of Object.values(e.faces)){
  const t=maps[f.texture||0],keys=f.vertices,uv=keys.map(k=>f.uv[k]),pt=keys.map(k=>v[k])
  const dens=(packing.uv_scale||1)*(t.name.includes('details')?2:1)
  const a=sub(pt[1],pt[0]),b=sub(pt[2],pt[0]),n=unit(cross(a,b))
  let u=axes.find(d=>Math.abs(dot(n,d))<.02)
  if(!u){let best=a;for(let i=0;i<pt.length;i++){const ed=sub(pt[(i+1)%pt.length],pt[i]);if(len(ed)>len(best))best=ed}u=unit(best)}
  const w=cross(n,u)
  const [x0,y0]=uv[0],[dx,dy]=sub(uv[1],uv[0]),[ex,ey]=sub(uv[2],uv[0]),det=dx*ey-dy*ex
  const xs=uv.map(p=>p[0]),ys=uv.map(p=>p[1])
  const lo=Math.max(0,Math.floor(Math.min(...xs))),hi=Math.min(t.width,Math.ceil(Math.max(...xs)))
  const bot=Math.max(0,Math.floor(Math.min(...ys))),top=Math.min(t.height,Math.ceil(Math.max(...ys)))
  for(let y=bot;y<top;y++)for(let x=lo;x<hi;x++){
    const p=((x+.5-x0)*ey-(y+.5-y0)*ex)/det||0,q=((y+.5-y0)*dx-(x+.5-x0)*dy)/det||0
    const xyz=pt[0].map((c,i)=>c+a[i]*p+b[i]*q)
    let X=dot(xyz,u)*dens+seed,Y=dot(xyz,w)*dens+seed*7,amp=.88+(seed%11)*.018
    let quad=[64,64],tint=[1,1,1]
    if(mat==='oak'){quad=[0,0];amp*=file.includes('casa_fileira')?1:.72}
    else if(mat==='plank'){quad=[0,0];amp*=.95}
    else if(mat==='paper'){quad=[64,0];amp=1.0;tint=[1.0,.97,.9]}
    else if(tons[mat]){quad=[64,0];tint=tons[mat];amp=.94;X=(Math.abs(n[0])>.5?xyz[2]:xyz[0])+64;Y=xyz[1]}
    else if(mat==='wall'||mat==='stone'||mat==='quoin'){amp=.90+(seed%11)*.018;if(mat==='quoin')amp*=1.06;if(mat==='wall'){amp=.92;X=Math.abs(n[1])>.7?xyz[0]:(Math.abs(n[0])>.5?xyz[2]:xyz[0]);Y=Math.abs(n[1])>.7?xyz[2]:xyz[1]}}
    else if(mat==='beam'||mat==='deck'){quad=[0,0]}
    else if(mat==='slate'&&box){quad=[0,64];const down=unit(sub(v[4],v[0])),along=unit(sub(v[1],v[0]));X=dot(xyz,along)+seed;Y=dot(sub(xyz,v[0]),down)*8/6.72;amp*=1.0}
    else if(mat==='base')amp*=.86
    else if(mat==='trim'){amp*=1.07;tint=[1.04,1.0,.93]}
    else if(mat==='core')amp=.42
    else if(mat==='fuligem')amp*=.5
    const ix=(Math.floor(X)&63)+quad[0], iy=(Math.floor(Y)&63)+quad[1]
    const sample=(iy*128+ix)*3,idx=(y*t.width+x)*4
    let col=fixed[mat]||Array.from(atlas.subarray(sample,sample+3)).map((c,j)=>c*amp*tint[j])
    if(tecido[mat]){const g=.80+.34*vnoise(X/1.6,Y/2.6,seed)+(hash(Math.floor(X),Math.floor(Y),seed)-.5)*.12;col=tecido[mat].map(c=>c*g)}
    if(!interior&&['block','base','trim','wall','stone','quoin'].includes(mat)&&xyz[1]<26){
      const hor=Math.abs(n[0])>.5?xyz[2]:xyz[0]
      const m=vnoise(hor/5,xyz[1]/3.5,7)*.7+vnoise(hor/2.5,xyz[1]/2,8)*.3
      if(m>.50+Math.max(0,xyz[1])/26*.25+(file.includes('casa_fileira')?.12:0))col=col.map((c,j)=>c+(moss[j]-c)*.62)
    }
    for(let j=0;j<3;j++)t.buf[idx+j]=Math.max(0,Math.min(255,Math.round(col[j])))
    t.buf[idx+3]=255
  }
 }
}
for(const t of maps){
 const data=Buffer.from(t.buf)
 for(let i=0;i<data.length;i+=4)if(!data[i+3]){
  const k=[4,-4,4*t.width,-4*t.width].find(k=>t.buf[i+k+3])
  if(k)t.buf.copy(data,i,i+k,i+k+4)
 }
 execFileSync('magick',['-size',t.width+'x'+t.height,'-depth','8','rgba:-','PNG32:'+path.join(path.dirname(file),t.name)],{input:data})
}
fs.writeFileSync(file,JSON.stringify(model))
