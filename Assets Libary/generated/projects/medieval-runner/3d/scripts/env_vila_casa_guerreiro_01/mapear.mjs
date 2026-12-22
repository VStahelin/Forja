// Atlas de albedo, projeção local por face e fibra acompanhando o eixo maior.
import fs from 'node:fs'
import path from 'node:path'
import {execFileSync} from 'node:child_process'
const file=process.argv[2], model=JSON.parse(fs.readFileSync(file))
const atlas=fs.readFileSync(new URL('atlas.rgb',import.meta.url))
const sub=(a,b)=>a.map((n,i)=>n-b[i]), dot=(a,b)=>a.reduce((v,n,i)=>v+n*b[i],0)
const len=a=>Math.hypot(...a),unit=a=>a.map(x=>x/len(a))
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
model.textures=model.unhandled_root_fields.model_as_code.uv_packing.textures.map(({name,width,height},i)=>{
 const fn='texture'+(i?'_'+name:'')+'.png'
 return {uuid:model.textures[i]?.uuid??crypto.randomUUID(),id:String(i),name:fn,relative_path:fn,width,height,uv_width:width,uv_height:height,mode:'link',internal:false,saved:true,visible:true,render_mode:'default',render_sides:'auto'}
})
const maps=model.textures.map(t=>({...t,buf:Buffer.alloc(t.width*t.height*4)}))
const fixed={iron:[50,53,55],silver:[203,199,175],red:[121,34,28],brass:[191,135,64],fire:[255,205,99]}
for (const e of model.elements){
 const [mat,num]=e.name.split('_'),seed=Number(num)*17
 const v=e.vertices, axes=v[7]&&mat!='red'?[1,2,4].map(k=>sub(v[k],v[0])).sort((a,b)=>len(b)-len(a)).map(unit):[]
 for(const f of Object.values(e.faces)){
  const t=maps[f.texture],keys=f.vertices,uv=keys.map(k=>f.uv[k]),pt=keys.map(k=>v[k])
  const a=sub(pt[1],pt[0]),b=sub(pt[2],pt[0]),n=unit(cross(a,b))
  const u=axes.find(d=>Math.abs(dot(n,d))<.02)||unit(a),w=cross(n,u)
  const [x0,y0]=uv[0],[dx,dy]=sub(uv[1],uv[0]),[ex,ey]=sub(uv[2],uv[0]),det=dx*ey-dy*ex
  const xs=uv.map(p=>p[0]),ys=uv.map(p=>p[1])
  const lo=Math.max(0,Math.floor(Math.min(...xs))),hi=Math.min(t.width,Math.ceil(Math.max(...xs)))
  const bot=Math.max(0,Math.floor(Math.min(...ys))),top=Math.min(t.height,Math.ceil(Math.max(...ys)))
  for(let y=bot;y<top;y++)for(let x=lo;x<hi;x++){
    const p=((x+.5-x0)*ey-(y+.5-y0)*ex)/det||0,q=((y+.5-y0)*dx-(x+.5-x0)*dy)/det||0
    const xyz=pt[0].map((c,i)=>c+a[i]*p+b[i]*q)
    let X=dot(xyz,u)+seed,Y=dot(xyz,w)+seed*7,amp=.90+(seed%11)*.018
    if(mat=='plaster'){X=(Math.abs(n[0])>.5?xyz[2]:xyz[0])+64;Y=xyz[1];amp=.94}
    if(mat=='slate'){X=xyz[2];Y=Math.hypot(xyz[0],144-xyz[1])*8/6.72; amp*=.96}
    if(mat=='plank'){X*=2;Y*=2;amp*=1.4}
    const ix=(Math.floor(X)&63)+(['plaster','stone'].includes(mat)?64:0)
    const iy=(Math.floor(Y)&63)+(['slate','stone'].includes(mat)?64:0)
    const sample=(iy*128+ix)*3,idx=(y*t.width+x)*4
    let col=fixed[mat]||atlas.subarray(sample,sample+3)
    if(mat=='glass')col=xyz[2]>43&&xyz[0]>0?[226,143,60]:[35,48,55]
    for(let j=0;j<3;j++)t.buf[idx+j]=Math.min(255,Math.round(col[j]*amp))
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
