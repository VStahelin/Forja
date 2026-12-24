// Pintura das lojas da vila (mr_lib/lojas_vila.py): muralha_pinta.mjs com textura no lugar da cor lisa.
// Pedra e madeira seguem o atlas da casa. Pano tem trama, desbotado e barra encardida; metal tem mancha,
// risco e borda gasta; barro tem anéis de torno; couro e comida têm manchas. O que acende fica liso.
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
const fixed={coal:[34,32,33],agua:[52,88,108],noite:[62,86,128],vidro:[112,176,204],folha:[70,98,52],carne:[126,68,42],caldo:[176,112,50],dobra:[68,46,33],ouro:[226,172,64],barro:[140,88,58],pao:[178,124,66],runa:[120,220,240],veneno:[122,150,78],plate:[154,160,160],magia:[176,140,236],navy:[44,58,92],pena:[230,224,207],mustard:[176,138,58],leather:[96,66,45],gut:[206,192,158],iron:[50,53,55],fire:[255,205,99],void:[19,23,27],steel:[133,137,135],red:[124,47,38],brass:[175,133,87],ochre:[155,122,62]}
const LISOS=['fire','runa','magia','vidro','agua','noite','void']
const PANOS=['red','navy','mustard','gut']
const METAIS=['iron','steel','plate','brass','ouro']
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
    if(mat==='oak'){quad=[0,0];amp*=.72}
    else if(mat==='plank'){quad=[0,0];amp*=.95}
    else if(mat==='paper'){quad=[64,0];amp=1.0;tint=[1.0,.97,.9]}
    else if(mat==='base')amp*=.86
    else if(mat==='trim'){amp*=1.07;tint=[1.04,1.0,.93]}
    else if(mat==='core')amp=.42
    else if(mat==='fuligem')amp*=.5
    const ix=(Math.floor(X)&63)+quad[0], iy=(Math.floor(Y)&63)+quad[1]
    const sample=(iy*128+ix)*3,idx=(y*t.width+x)*4
    let col=fixed[mat]
    if(!col)col=Array.from(atlas.subarray(sample,sample+3)).map((c,j)=>c*amp*tint[j])
    else if(!LISOS.includes(mat)){
      // Distância do texel até a borda da face, em texels: bordas gastas e barras.
      let borda=1e9
      for(let i=0;i<uv.length;i++){const A=uv[i],B=uv[(i+1)%uv.length],ab=sub(B,A);borda=Math.min(borda,Math.abs((x+.5-A[0])*ab[1]-(y+.5-A[1])*ab[0])/(len(ab)||1))}
      const gx=Math.floor(X),gy=Math.floor(Y),fino=hash(gx,gy,seed)-.5,mancha=vnoise(X/5,Y/4,seed)-.5,grande=vnoise(X/13,Y/11,seed+3)-.5
      let g=1
      if(PANOS.includes(mat)){
        g=.90+((gx+gy)&1?.035:-.035)+fino*.07+mancha*.20+grande*.22
        if(borda<1.1)g*=.84
        col=col.map((c,j)=>c+([128,112,88][j]-c)*Math.max(0,grande)*.35)
      }else if(METAIS.includes(mat)){
        const risco=hash(Math.floor(X/6+hash(gy,1,seed)*6),gy,seed)-.5
        g=.88+mancha*.34+risco*.16+fino*.08
        if(borda<1.05)g*=hash(gx,gy,seed+9)>.3?1.24:.92
        else if(mancha>.24&&(mat==='iron'||mat==='steel'))col=col.map((c,j)=>c+([104,70,48][j]-c)*.34)
      }else if(mat==='barro'||mat==='ochre'){
        g=.90+(hash(Math.floor(xyz[1]*dens*.9),2,seed)-.5)*.20+mancha*.18+fino*.08
      }else{
        g=.92+mancha*.34+grande*.18+fino*.14
        if(borda<1.05&&mat==='leather')g*=1.18
      }
      col=col.map(c=>c*g)
    }
    if(['base','trim'].includes(mat)&&xyz[1]<9&&vnoise(X/5,Y/4,7)>.60)col=col.map((c,j)=>c+(moss[j]-c)*.5)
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
