// Atlas de albedo, projeção local por face e fibra acompanhando o eixo maior.
import fs from 'node:fs'
import path from 'node:path'
import {execFileSync} from 'node:child_process'
const file=process.argv[2], model=JSON.parse(fs.readFileSync(file))
const atlas=fs.readFileSync(new URL('atlas.rgb',import.meta.url))
const sub=(a,b)=>a.map((n,i)=>n-b[i]), dot=(a,b)=>a.reduce((v,n,i)=>v+n*b[i],0)
const len=a=>Math.hypot(...a),unit=a=>a.map(x=>x/len(a))
const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
model.textures=(model.unhandled_root_fields.model_as_code.uv_packing.textures??[{name:'default',...model.resolution}]).map(({name,width,height},i)=>{
 const fn='texture'+(i?'_'+name:'')+'.png'
 return {uuid:model.textures[i]?.uuid??crypto.randomUUID(),id:String(i),name:fn,relative_path:fn,width,height,uv_width:width,uv_height:height,mode:'link',internal:false,saved:true,visible:true,render_mode:'default',render_sides:'auto'}
})
const maps=model.textures.map(t=>({...t,buf:Buffer.alloc(t.width*t.height*4)}))
// Ruído em duas escalas, mais comprido na direção da fibra.
function grain(x,y,k){
 let h=Math.imul(Math.floor(x),1274126177)^Math.imul(Math.floor(y),1597334677)^Math.imul(k,374761393)
 h=Math.imul(h^(h>>>16),2246822507)
 return ((h^(h>>>13))>>>0)/4294967296-.5
}
for (const e of model.elements){
 const [mat,num]=e.name.split('_'),seed=Number(num)*17
 const v=e.vertices, axes=v[7]?[1,2,4].map(k=>sub(v[k],v[0])).sort((a,b)=>len(b)-len(a)).map(unit):[]
 for(const f of Object.values(e.faces)){
  f.texture=0
  const t=maps[0],keys=f.vertices,uv=keys.map(k=>f.uv[k]),pt=keys.map(k=>v[k])
  const a=sub(pt[1],pt[0]),b=sub(pt[2],pt[0]),n=unit(cross(a,b))
  const u=axes.find(d=>Math.abs(dot(n,d))<.02)||unit(a),w=cross(n,u)
  const [x0,y0]=uv[0],[dx,dy]=sub(uv[1],uv[0]),[ex,ey]=sub(uv[2],uv[0]),det=dx*ey-dy*ex
  const xs=uv.map(p=>p[0]),ys=uv.map(p=>p[1])
  const lo=Math.max(0,Math.floor(Math.min(...xs))),hi=Math.min(t.width,Math.ceil(Math.max(...xs)))
  const bot=Math.max(0,Math.floor(Math.min(...ys))),top=Math.min(t.height,Math.ceil(Math.max(...ys)))
  for(let y=bot;y<top;y++)for(let x=lo;x<hi;x++){
    const p=((x+.5-x0)*ey-(y+.5-y0)*ex)/det||0,q=((y+.5-y0)*dx-(x+.5-x0)*dy)/det||0
    const xyz=pt[0].map((c,i)=>c+a[i]*p+b[i]*q)
    let X=dot(xyz,u)+seed,Y=dot(xyz,w)+seed*7
    if(mat==='oak'){ X=xyz[1]; Y=Math.atan2(xyz[0],xyz[2])*2.3 }
    const wood=['oak','deck','stump'].includes(mat),iron=mat==='iron',tile=mat==='slate'
    if(tile){X=xyz[2];Y=Math.abs(xyz[0])*Math.SQRT2*8/6.5}
    if(['iron','gold','glass','oak','lead'].includes(mat)){X*=2;Y*=2}
    if(['wall','pier','base'].includes(mat)){X=Math.abs(n[0])>.5?xyz[2]:xyz[0];Y=xyz[1]}
    const pixel=grain(X,Y,seed),patch=grain(X/2.7,Y/2,seed),fleck=grain(X/1.7,Y,seed)
    const ix=(Math.floor(X)&63)+(wood||tile?0:64)
    const iy=(Math.floor(Y)&63)+(wood?0:64)
    const sample=(iy*128+ix)*3,idx=(y*t.width+x)*4
    let col=Array.from(atlas.subarray(sample,sample+3))
    let amp=.97+(seed%11-5)*.026
    if(wood && (xyz[1]<.85 || xyz[1]>4.53)){col=[62,67,70];amp+=patch*.31}else if(wood){
      const streak=grain(X/10,Y+Math.floor(X/23),seed)
      amp*=1.10+streak*.45+grain(X/4,Y,seed)*.23+pixel*.10
      col=col.map((c,j)=>(c-47)*1.23+47+[0,4,6][j])
    }else if(tile){
      amp*=1.05+patch*.25+pixel*.09
    }else if(iron||mat==='lead'||mat==='gold'){
      col=mat==='gold'?[193,141,70]:mat==='lead'?[33,43,50]:[56,63,68]
      amp*=.96+patch*.28+pixel*.12
    }else if(mat==='glass'){
      col=[46,106,136]
      amp*=.98+patch*.22+pixel*.07+grain(X/6,Y/7,seed)*.32
    }else{
      col=col.map((c,i)=>c*[.91,.98,1.03][i])
      amp*=.91+patch*.25+fleck*.11+pixel*.065
      if(mat==='light')amp*=1.25
      if(mat==='trim')amp*=1.06
      if(['wall','pier','base'].includes(mat)){
        const row=Math.floor(Y/7),offset=Math.floor(grain(row,5,41)*15)
        const block=Math.floor((X+offset)/12)
        const mortar=(Math.floor(Y)%7===0||Math.floor(X+offset)%12===0)
        amp*=.97+grain(row,block,42)*.27
        if(mortar)amp*=.66+patch*.2
        if(Y<12&&grain(X/5,Y/3,8)>.03)col=col.map((c,i)=>c*[.74,.82,.6][i])
        if(mat==='base')amp*=.84
      }
    }
    for(let j=0;j<3;j++)t.buf[idx+j]=Math.min(255,Math.max(6,Math.round(col[j]*amp)))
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
