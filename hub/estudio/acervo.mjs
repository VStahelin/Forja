// Acervo sintético pequeno para o teste do estúdio. Os nomes repetem os casos do acervo real, o conteúdo é gerado aqui.
import {mkdir,writeFile} from 'node:fs/promises'
import {dirname,join} from 'node:path'
import {deflateSync} from 'node:zlib'

const crc32=data=>{let c=~0;for(const b of data){c^=b;for(let i=0;i<8;i++)c=c>>>1^(c&1?0xedb88320:0)}return ~c>>>0}

function imagem(size,rows){
 const chunk=(type,data)=>{
  const out=Buffer.alloc(data.length+12);out.writeUInt32BE(data.length);out.write(type,4);data.copy(out,8)
  out.writeUInt32BE(crc32(out.subarray(4,-4)),data.length+8);return out
 }
 const head=Buffer.alloc(13);head.writeUInt32BE(size);head.writeUInt32BE(size,4);head[8]=8;head[9]=6
 return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',head),chunk('IDAT',deflateSync(rows)),chunk('IEND',Buffer.alloc(0))])
}
export function png(size,[r,g,b]){
 const rows=Buffer.alloc(size*(size*4+1))
 for(let y=0;y<size;y++)for(let x=0;x<size;x++)rows.set([r,g,b,(x+y)%5?255:0],y*(size*4+1)+1+x*4)
 return imagem(size,rows)
}
export function wav(seconds,tone){
 const rate=22050,length=Math.round(rate*seconds),out=Buffer.alloc(44+length*2)
 out.write('RIFF');out.writeUInt32LE(out.length-8,4);out.write('WAVEfmt ',8);out.writeUInt32LE(16,16)
 out.writeUInt16LE(1,20);out.writeUInt16LE(1,22);out.writeUInt32LE(rate,24);out.writeUInt32LE(rate*2,28)
 out.writeUInt16LE(2,32);out.writeUInt16LE(16,34);out.write('data',36);out.writeUInt32LE(length*2,40)
 for(let i=0;i<length;i++)out.writeInt16LE(Math.round(9000*Math.sin(i*tone)*Math.exp(-i/9000)),44+i*2)
 return out
}
// Dois tons em xadrez, sem transparência.
export function xadrez(size,a,b){
 const rows=Buffer.alloc(size*(size*4+1))
 for(let y=0;y<size;y++)for(let x=0;x<size;x++)rows.set([...((x+y)%2?a:b),255],y*(size*4+1)+1+x*4)
 return imagem(size,rows)
}
// Cubo com textura embutida e material fosco.
// Cada clipe sobe a peça em `dura` segundos.
export function glb(texture,clipes=[],dura=.4){
 const pos=[],uv=[],nor=[],ind=[]
 for(const [n,u,v] of [[[1,0,0],[0,0,-1],[0,1,0]],[[-1,0,0],[0,0,1],[0,1,0]],[[0,1,0],[1,0,0],[0,0,-1]],[[0,-1,0],[1,0,0],[0,0,1]],[[0,0,1],[1,0,0],[0,1,0]],[[0,0,-1],[-1,0,0],[0,1,0]]]){
  const base=pos.length/3
  for(const [s,t] of [[-1,-1],[1,-1],[1,1],[-1,1]]){pos.push(...n.map((c,i)=>(c+u[i]*s+v[i]*t)*.5));uv.push((s+1)/2,(1-t)/2);nor.push(...n)}
  ind.push(base,base+1,base+2,base,base+2,base+3)
 }
 const parts=[new Float32Array(pos),new Float32Array(nor),new Float32Array(uv),new Uint16Array(ind)].map(a=>Buffer.from(a.buffer)).concat(texture,clipes.length?[new Float32Array([0,dura]),new Float32Array([0,0,0,0,1,0])].map(a=>Buffer.from(a.buffer)):[])
 let offset=0
 const views=parts.map(p=>{const view={buffer:0,byteOffset:offset,byteLength:p.length};offset+=Math.ceil(p.length/4)*4;return view})
 const bin=Buffer.alloc(offset);parts.forEach((p,i)=>p.copy(bin,views[i].byteOffset))
 const json=Buffer.from(JSON.stringify({asset:{version:'2.0'},scene:0,scenes:[{nodes:[0]}],nodes:[{mesh:0}],
  meshes:[{primitives:[{attributes:{POSITION:0,NORMAL:1,TEXCOORD_0:2},indices:3,material:0}]}],
  ...(clipes.length?{animations:clipes.map(name=>({name,samplers:[{input:4,output:5}],channels:[{sampler:0,target:{node:0,path:'translation'}}]}))}:{}),
  materials:[{pbrMetallicRoughness:{baseColorTexture:{index:0},metallicFactor:0,roughnessFactor:.9}}],
  textures:[{source:0,sampler:0}],samplers:[{magFilter:9728,minFilter:9728}],images:[{bufferView:4,mimeType:'image/png'}],
  accessors:[{bufferView:0,componentType:5126,count:24,type:'VEC3',min:[-.5,-.5,-.5],max:[.5,.5,.5]},{bufferView:1,componentType:5126,count:24,type:'VEC3'},{bufferView:2,componentType:5126,count:24,type:'VEC2'},{bufferView:3,componentType:5123,count:36,type:'SCALAR'},...(clipes.length?[{bufferView:5,componentType:5126,count:2,type:'SCALAR',min:[0],max:[dura]},{bufferView:6,componentType:5126,count:2,type:'VEC3'}]:[])],
  bufferViews:views,buffers:[{byteLength:offset}]}))
 const text=Buffer.concat([json,Buffer.alloc((4-json.length%4)%4,32)]),head=Buffer.alloc(20),mid=Buffer.alloc(8)
 head.write('glTF');head.writeUInt32LE(2,4);head.writeUInt32LE(28+text.length+bin.length,8);head.writeUInt32LE(text.length,12);head.write('JSON',16)
 mid.writeUInt32LE(bin.length);mid.write('BIN',4)
 return Buffer.concat([head,text,mid,bin])
}
export function bbmodel(texture){
 const face=side=>({uv:[0,0,8,8],texture:0,side})
 const faces=Object.fromEntries(['north','east','south','west','up','down'].map(side=>[side,face(side)]))
 const bone='11111111-1111-4111-8111-111111111111',cube='22222222-2222-4222-8222-222222222222'
 const key=(time,y)=>({channel:'rotation',data_points:[{x:'0',y:String(y),z:'0'}],uuid:`33333333-3333-4333-8333-33333333333${time}`,time,interpolation:'linear'})
 return JSON.stringify({
  meta:{format_version:'4.10',model_format:'free',box_uv:false},name:'inimigo',resolution:{width:8,height:8},
  elements:[{name:'corpo',uuid:cube,type:'cube',from:[-4,0,-4],to:[4,12,4],origin:[0,0,0],rotation:[0,0,0],faces}],
  outliner:[{name:'raiz',uuid:bone,origin:[0,0,0],rotation:[0,0,0],children:[cube]}],
  textures:[{name:'texture.png',uuid:'44444444-4444-4444-8444-444444444444',id:'0',width:8,height:8,uv_width:8,uv_height:8,source:'data:image/png;base64,'+texture.toString('base64')}],
  animations:[{uuid:'55555555-5555-4555-8555-555555555555',name:'Idle',loop:'loop',length:2,snapping:24,animators:{[bone]:{name:'raiz',type:'bone',keyframes:[key(0,0),key(1,20),key(2,0)]}}}]
 })
}
export async function acervo(library){
 const files={},P='generated/projects/',m=P+'medieval-runner/'
 // Mais de uma página da Biblioteca, que mostra 48 por vez.
 for(let i=0;i<54;i++)files[`${m}2d/assets/itens/item_${String(i).padStart(2,'0')}.png`]=png(16+i%3*8,[40+i*3,90,200-i*2])
 files[m+'2d/assets/ia/uma_vila_medieval.png']=png(64,[120,80,40])
 files[m+'2d/assets/ia/uma_vila_medieval.json']=JSON.stringify({prompt:'amostra sintética'})
 files[m+'3d/assets/char_inimigo_breu_01/texture.png']=png(8,[90,30,120])
 files[m+'3d/assets/char_inimigo_breu_01/model.bbmodel']=bbmodel(png(8,[90,30,120]))
 files[m+'audio/assets/tema/tema.wav']=wav(1.2,0.06)
 files[m+'audio/assets/tema/tema__baixo.wav']=wav(1.2,0.02)
 files[P+'penumbra/3d/assets/lampiao/texture.png']=png(8,[220,180,60])
 files[P+'penumbra/3d/assets/lampiao/model.bbmodel']=bbmodel(png(8,[220,180,60]))
 files['Textures/pedra/pedra_01.png']=png(32,[110,110,110])
 files['Sounds/passo.wav']=wav(0.3,0.09)
 files['Sounds/LICENCA.txt']='Amostra gerada pelo teste. CC0.'
 for(const [path,data] of Object.entries(files)){
  const file=join(library,path);await mkdir(dirname(file),{recursive:true});await writeFile(file,data,{flag:'wx'})
 }
 return Object.keys(files)
}
// Registro das peças 3D, exigido pelo visualizador.
export const registro3d=(id,pecas)=>JSON.stringify({schema:1,id,name:id,assets:Object.fromEntries(pecas.map(p=>[p,{model:`assets/${p}/model.bbmodel`,scripts:'scripts/'+p}]))})
