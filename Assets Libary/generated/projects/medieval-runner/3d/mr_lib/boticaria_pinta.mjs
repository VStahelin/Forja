// Pintura da casa da boticária (mr_lib/boticaria.py): igreja_pinta.mjs com ervas, barro e vidro translúcido. Base:
// pintura das casas de enchimento (mr_lib/casas.py), cópia da pintura da Taverna, que segue o
// mesmo método da Casa do Guerreiro (env_vila_casa_guerreiro_01):
// as faces amostram o mesmo atlas.rgb de 128 × 128 (madeira, reboco, ardósia e pedra,
// 64 × 64 cada), com projeção local por face, fibra acompanhando o eixo maior da peça
// e um leve ganho de tom por peça. A ardósia segue as fiadas de cada água e a alvenaria
// usa coordenadas do mundo para continuar entre os blocos.
// A diferença: vidraças acesas e chamas ficam no atlas `glow`, material emissivo no Godot.
import fs from 'node:fs'
import path from 'node:path'
import {execFileSync} from 'node:child_process'
const file=process.argv[2], model=JSON.parse(fs.readFileSync(file))
const atlas=fs.readFileSync(new URL('casas_atlas.rgb',import.meta.url))
const sub=(a,b)=>a.map((n,i)=>n-b[i]), dot=(a,b)=>a.reduce((v,n,i)=>v+n*b[i],0)
const len=a=>Math.hypot(...a),unit=a=>a.map(x=>x/len(a))
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
model.textures=model.unhandled_root_fields.model_as_code.uv_packing.textures.map(({name,width,height},i)=>{
 const fn='texture'+(i?'_'+name:'')+'.png'
 return {uuid:model.textures[i]?.uuid??crypto.randomUUID(),id:String(i),name:fn,relative_path:fn,width,height,uv_width:width,uv_height:height,mode:'link',internal:false,saved:true,visible:true,render_mode:'default',render_sides:'auto'}
})
const maps=model.textures.map(t=>({...t,buf:Buffer.alloc(t.width*t.height*4)}))
const U=16
// Cotas do telhado (m), as mesmas de generate_model.py.
const fixed={iron:[50,53,55],brass:[191,135,64],foam:[214,205,180],fire:[255,205,99],glow:[226,143,60],glass:[35,48,55],folha:[74,104,52],folhb:[96,128,66],seca:[134,112,62],flor:[126,92,150],florb:[196,160,72],barro:[148,88,60],vidro:[150,182,176]}
const ervas=['folha','folhb','seca','flor','florb','barro']
for (const e of model.elements){
 const [mat,num,part]=e.name.split('_'),seed=Number(num)*17
 const v=e.vertices, box=Object.keys(v).length===8
 const axes=box?[1,2,4].map(k=>sub(v[k],v[0])).sort((a,b)=>len(b)-len(a)).map(unit):[]
 for(const f of Object.values(e.faces)){
  const t=maps[f.texture],keys=f.vertices,uv=keys.map(k=>f.uv[k]),pt=keys.map(k=>v[k])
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
    let X=dot(xyz,u)+seed,Y=dot(xyz,w)+seed*7,amp=.90+(seed%11)*.018
    let quad=[0,0] // madeira
    const horiz=Math.abs(n[0])>.5?xyz[2]:xyz[0]
    if(mat==='plaster'){quad=[64,0];X=horiz+64;Y=xyz[1];amp=.94}
    else if(mat==='wall'){quad=[64,64];X=Math.abs(n[1])>.7?xyz[0]:horiz;Y=Math.abs(n[1])>.7?xyz[2]:xyz[1];amp=.92}
    else if(mat==='stone'||mat==='quoin'){quad=[64,64];if(mat==='quoin')amp*=1.06}
    else if(mat==='slate'){
      quad=[0,64]
      // Fiadas pela própria peça: eixo 0 desce a água, eixo 2 corre ao longo da fiada.
      const down=unit(sub(v[4],v[0])),along=unit(sub(v[1],v[0]))
      X=dot(xyz,along);Y=dot(sub(xyz,v[0]),down)*8/6.72
      amp*=.96
    }
    // Folhas e barro: tom próprio por peça e manchas do reboco do atlas.
    if(ervas.includes(mat)){quad=[64,0];amp=.82+(seed%7)*.05}
    if(mat==='vidro'){quad=[64,0];amp=.9+(seed%5)*.04}
    if(['plank','sign','cask','crate'].includes(mat)){X*=2;Y*=2;amp*=1.4}
    const ix=(Math.floor(X)&63)+quad[0], iy=(Math.floor(Y)&63)+quad[1]
    const sample=(iy*128+ix)*3,idx=(y*t.width+x)*4
    let col=fixed[mat]||atlas.subarray(sample,sample+3)
    if(ervas.includes(mat)){const l=(atlas[sample]+atlas[sample+1])/2;const k=.72+.0022*(l-90);amp*=Math.max(.6,Math.min(1.25,k+.22))}
    for(let j=0;j<3;j++)t.buf[idx+j]=Math.min(255,Math.round(col[j]*amp))
    t.buf[idx+3]=mat==='vidro'?72:255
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
