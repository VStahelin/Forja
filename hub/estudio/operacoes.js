// Carregado só quando o servidor declara que aceita escrita.
const $=selector=>document.querySelector(selector)
const request=async(path,options={})=>{
 const result=await fetch(path,options)
 const body=await result.json()
 if(!result.ok)throw Object.assign(Error(body.error?.message||body.error||body.message||'O servidor não respondeu.'),{status:result.status,code:body.code??body.error?.code,operationId:body.operationId})
 return body
}
const write=(path,body,method='POST')=>request(path,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
const operationId=()=>crypto.randomUUID()
export async function projects(){
 const {items}=await request('/api/v1/projects')
 if(!Array.isArray(items)||!items.every(p=>/^[a-z0-9][a-z0-9_-]{0,79}$/.test(p.projectId)))throw Error('Registro inválido')
 return items
}
export function projectTable({btn,matches,html,owner,entries,empty,displayName},registry){
 const rows=registry.filter(p=>matches([p.projectId,p.name,p.state].join(' ')))
 return `<div class="toolbar"><b>Projetos</b><small>${rows.length} registros</small><span class="spacer"></span>${btn('lab:project','plus','Novo projeto',undefined,'primary')}</div>`+
 (rows.length?`<section class="scroll"><table class="registry"><thead><tr><th>Projeto</th><th>Estado</th><th>2D</th><th>3D</th><th>Music</th><th>Imagens</th><th>Arquivos</th><th>Gestão</th></tr></thead><tbody>
 ${rows.map(p=>{
  const id=p.projectId, files=entries.filter(e=>e.project===id), archived=p.state==='archived'
  return `<tr class="${owner===id?'here':''}"><td><strong>${html(displayName(id))}</strong><small>${id}</small></td>
  <td>${archived?'Arquivado':p.state==='active'?'Ativo':'Legado'}<small>rev. ${html(p.revision)}</small></td>
  ${['sprite','cube','music','image'].map(k=>`<td>${archived?'—':btn('area:'+id+':'+k,k,String(files.filter(f=>f.kind===k).length),id+' · '+({sprite:'2D',cube:'3D',music:'Music',image:'Imagens'})[k])}</td>`).join('')}
  <td>${files.length}</td><td>${!archived?btn('project:'+id,'arrow',id===owner?'Continuar':'Abrir'):''}${btn('lab:project:'+id,'filter','Configurar','Configurar '+id)}</td></tr>`
 }).join('')}</tbody></table><p class="hint">As colunas mostram arquivos disponíveis por tipo de prévia. Para ativar um motor, abra a área e escolha Comandos.</p></section>`:empty('Nenhum registro encontrado','Cadastre um projeto ou ajuste os filtros.',btn('clear','reset','Limpar')))
}
// Um comando do gerador, com a operação aparecendo na lista enquanto roda.
export function command(input,watch){
 const working=write('/api/job',input)
 setTimeout(watch,300)
 return working.finally(watch)
}
const engines={sprite:'2d',cube:'3d',music:'audio'}
export function toolbar({page,edit,entry,btn}){
 if(!edit)return ''
 let actions=''
 if(page==='library'){
  actions=btn('lab:import','upload','Importar')+
   (importRoot(entry)!==null&&entry?btn('lab:move','file','Mover ou renomear'):'')+
   btn('panel:fx','spark','FX')+btn('panel:animation','play','Rigs e animações')
 }
 if(engines[page])actions=btn('lab:job','gear','Comandos')+(page==='music'?btn('panel:audio','music','Mesa e partituras'):page==='sprite'?btn('panel:viewer','expand','Visualizador completo'):'')
 if(page==='image')actions=btn('panel:imagens','spark','Gerar imagem')
 if(!actions)return ''
 return `<div class="toolbar labrow">${actions}</div>`
}
function dialog(ctx,title,fields,label,submit){
 ctx.openDialog(title,`<form id="labForm">${fields}<p role="alert"></p><button class="primary" type="submit">${ctx.html(label)}</button></form>`)
 const form=$('#labForm'), modal=$('#modal'), alert=form.querySelector('[role=alert]'), submitter=form.querySelector('button[type=submit]')
 const draft='janela.'+(ctx.draftOwner??ctx.owner)+'.'+title
 // Senha, arquivo e campo oculto nunca entram no rascunho.
 const fieldsOf=()=>[...form.elements].filter(el=>el.name&&!el.readOnly&&!['file','password','hidden'].includes(el.type))
 const restore=()=>{
  const saved=ctx.drafts.read(draft)
  if(!saved)return
  for(const el of fieldsOf())if(el.name in saved){if(el.type==='checkbox')el.checked=saved[el.name];else el.value=saved[el.name]}
 }
 if(ctx.drafts.read(draft)){
  const note=document.createElement('p');note.className='draftNote'
  note.innerHTML='<span>Rascunho recuperado.</span> <button type="button">Descartar</button>'
  note.querySelector('button').onclick=()=>{ctx.drafts.clear(draft);form.reset();form.dispatchEvent(new Event('restaurar'));note.remove()}
  form.prepend(note)
 }
 form.addEventListener('input',()=>ctx.drafts.write(draft,Object.fromEntries(fieldsOf().map(el=>[el.name,el.type==='checkbox'?el.checked:el.value]))))
 let busy=false
 form.onsubmit=async e=>{
   e.preventDefault()
   if(busy||ctx.signal.aborted)return
   busy=true;submitter.disabled=true;alert.textContent='Em andamento…'
   try{
    const data=Object.fromEntries(new FormData(form))
    const working=submit(data,form)
    setTimeout(ctx.watchOperations,300)
    const result=await working
    ctx.drafts.clear(draft)
    if(!result)return
    if(form.isConnected&&modal.open)modal.close()
    ctx.record(result.message,ctx.owner)
    ctx.toast(result.message)
    if(result.refresh)await ctx.reload(result.id)
   }catch(error){
    ctx.record('Falha · '+title,ctx.owner)
    if(form.isConnected&&modal.open)alert.textContent=error.message
    else ctx.toast(error.message)
   }finally{
    busy=false;submitter.disabled=false
    ctx.watchOperations()
   }
 }
 restore()
 return Object.assign(form,{restore})
}
function projectDialog(ctx,id){
 const p=ctx.registry.find(item=>item.projectId===id), esc=ctx.html
 const operation=operationId()
 if(id&&!p)throw Error('Projeto ausente.')
 // O cadastro não pertence ao projeto aberto.
 dialog({...ctx,draftOwner:''},p?'Configurar · '+id:'Novo projeto',`<label>ID do projeto<input name="projectId" value="${id||''}" pattern="[a-z0-9][a-z0-9_\x2d]{0,79}" required ${p?'readonly':''}></label>
 <label>Nome<input name="name" required maxlength="100" value="${esc(p?.name||'')}"></label>
 ${p?`<label>Estado<select name="state">${ctx.options([['active','Ativo'],['archived','Arquivado']],p.state)}</select></label>
 <p>Motores · ${esc(p.engines?.join(', ')||'Nenhum registrado')}<br>Arquivar mantém os arquivos e bloqueia novas operações.</p>`:'<p>O projeto nasce sem motores. Ative cada um na área dele.</p>'}`,
 p?'Salvar alterações':'Criar projeto',async data=>{
   const name=data.name.trim()
   if(!name)throw Error('Digite um nome.')
   const key=p?id:data.projectId
   if(p)await write('/api/v1/projects/'+id,{name,revision:p.revision,state:data.state,operationId:operation},'PATCH')
   else await write('/api/v1/projects',{projectId:key,name,operationId:operation})
   return {refresh:true,id:p?ctx.owner:key,message:key+' · '+(p?'Registro atualizado':'Projeto criado')}
 })
}
const jobNames={
 '2d':[['init','Ativar 2D'],['create','Nova receita'],['sandbox','Nova sandbox'],['check','Verificar'],['export','Exportar']],
 '3d':[['init','Ativar 3D com peça'],['create','Nova peça'],['status','Consultar estado'],['model','Modelo'],['uv','UV'],['texture','Textura'],['animation','Animação'],['preview','Prévia'],['export','Exportar']],
 audio:[['novo','Nova partitura'],['tocar','Renderizar partitura']]
}
function jobDialog(ctx){
 const engine=engines[ctx.page], owner=ctx.owner
 if(!engine)return
 const f=ctx.entry?.project===owner?ctx.entry:null
 const guess=f&&(engine==='3d'&&f.format==='bbmodel'?f.path.split('/').at(-2):engine==='2d'&&f.engine==='2d'?f.path.split('/assets/').at(-1).replace(/\.[^.]+$/,''):engine==='audio'?f.name.split(/[._]{2}|\./)[0]:'')||''
 const form=dialog(ctx,'Comandos · '+owner,`<label>Operação<select name="action">${ctx.options(jobNames[engine],guess?(engine==='3d'?'status':engine==='2d'?'check':'novo'):'')}</select></label><div id="jobOptions"></div><pre id="jobOutput"></pre>`,'Executar',
 async(data,form)=>{
  const out=form.querySelector('pre')
  out.textContent=''
  const command={engine,project:owner,...data}
  if(command.mockup)command.mockup=true
  for(const key of ['frames','fps'])if(key in command)command[key]=Number(command[key])
  const result=await write('/api/job',command)
  const text=(result.stderr||result.stdout||result.message||'').slice(-4000)
  if(result.ok===false)throw Error(text||'Comando recusado.')
  const msg=owner+' · '+data.action+' concluído'
  if(!form.isConnected||!$('#modal').open)return {message:msg}
  ctx.record(msg,owner)
  out.textContent=text||msg
  form.querySelector('[role=alert]').textContent='Concluído · Atualize o catálogo para ver as alterações.'
 })
 const select=form.elements.action, area=form.querySelector('#jobOptions')
 const update=()=>{
  const a=select.value, newAsset=['create','init'].includes(a)
  let fields=''
  if(engine!=='2d'||['create','export'].includes(a)){
    fields+=`<label>Identificador da peça<input name="asset" maxlength="160" value="${ctx.html(newAsset?'':guess)}" placeholder="${engine==='2d'?'icones/item':'item_01'}" required></label>`
  }
  if(engine==='2d'&&a==='create')fields+='<label>Motor<select name="mode"><option>pixel</option><option>brush</option></select></label><label>Tamanho<input name="size" required value="128x128"></label><label>Quadros<input type="number" name="frames" min="1" max="128" value="1"></label><label>FPS<input name="fps" type="number" min="1" value="6"></label>'
  if(engine==='3d'&&newAsset)fields+='<label>Modo<select name="mode"><option>free</option><option>box</option><option>mixed</option></select></label>'
  if(a==='export')fields+=engine==='3d'?'<label>Formato<select name="format"><option>glb</option><option>bbmodel</option><option>png</option></select></label>':'<label>Formato<select name="format"><option>png</option><option>jpeg</option></select></label><label>Folha<select name="sheet"><option value="">Padrão</option><option value="grid">Grade</option><option value="compact">Compacta</option></select></label><label><input type="checkbox" name="mockup"> Simular apresentação</label>'
  area.innerHTML=fields
 }
 select.onchange=update;update();form.restore();update();form.restore()
 form.addEventListener('restaurar',update)
}
function importDialog(ctx){
 const owner=ctx.owner
 dialog(ctx,'Importar',`<label>Destino<select name="target"><option value="project">${ctx.html(ctx.displayName(owner))} · privado</option><option value="common">Acervo comum</option></select></label>
 <label>Tipo<select name="category">${ctx.options(['Textures','Models','Animations','Masks','Smokes','Sounds','Voices','VFX','FX','Text','Other'].map(c=>[c,c]),'Textures')}</select></label><label>Pasta ou pacote<input name="folder" placeholder="pacote-medieval" maxlength="160"></label>
 <label>Arquivos<input type="file" multiple name="files"></label><label>Ou pasta<input type="file" multiple webkitdirectory name="directory"></label>
 <p>Material privado fica só neste projeto. Nada é sobrescrito: nomes repetidos aparecem no fim. Traga também a licença do pacote.</p>`,'Importar',async(data,form)=>{
  const files=[...form.elements.files.files,...form.elements.directory.files]
  if(!files.length)throw Error('Escolha arquivos ou uma pasta.')
  let count=0
  const skipped=[], group=data.folder.trim().replace(/^\/+|\/+$/g,''), alert=form.querySelector('[role=alert]')
  for(const [i,file] of files.entries()){
    if(alert.isConnected)alert.textContent='Importando '+(i+1)+' de '+files.length+'…'
    const params=new URLSearchParams({path:[data.category,group,file.webkitRelativePath||file.name].filter(Boolean).join('/')})
    if(data.target==='project')params.set('project',owner)
    try{await request('/api/import?'+params,{method:'PUT',body:file});count++}
    catch(error){skipped.push(file.name+' ('+error.message+')')}
  }
  if(skipped.length){
   if(count)ctx.record(count+' arquivos importados',owner)
   throw Error(count+' de '+files.length+' importados. Ficaram de fora: '+skipped.slice(0,5).join(' · ')+(skipped.length>5?' e mais '+(skipped.length-5):''))
  }
  return {refresh:true,message:count+(count===1?' arquivo importado':' arquivos importados')}
 })
}
const importRoot=f=>f?.engine==='import'?'generated/projects/'+f.project+'/imports/':f&&!f.project?'':null
function moveDialog(ctx){
 const f=ctx.entry, root=importRoot(f)
 if(root===null)throw Error('Só arquivos importados mudam de lugar. O que os geradores criam segue a receita.')
 const path=f.path.slice(root.length), folder=path.split('/').slice(0,-1).join('/')
 dialog(ctx,'Mover ou renomear · '+(f.project?ctx.displayName(f.project):'Comum'),`<p>${ctx.html(path)}</p>${folder.includes('/')?'<label><input type="checkbox" name="folder"> Mover a pasta inteira</label>':''}<label>Destino completo<input name="to" required value="${ctx.html(path)}"></label><p>O destino precisa estar livre. Nada é sobrescrito.</p>`,'Mover',async(data,form)=>{
  const whole=form.elements.folder?.checked
  await write('/api/move',{from:whole?folder:path,to:data.to.trim(),...(f.project&&{project:f.project})})
  return {refresh:true,message:'Caminho atualizado'}
 }).elements.folder?.addEventListener('change',e=>{const to=e.target.form.elements.to;to.value=e.target.checked?folder:path})
}
export function action(key,id,ctx){
 if(key==='project')return projectDialog(ctx,id)
 if(!ctx.edit)throw Error('Escolha um projeto ativo.')
 return ({import:importDialog,move:moveDialog,job:jobDialog})[key]?.(ctx)
}

const embeddedStyles=`
:host{display:block;overflow:auto;--surface:#1a1d23;--raised:#20232b;--sidebar:#17191f;--green-shadow:#34271f;--radius:6px;--rail:0px}
.page,.kb{max-width:none;width:100%;margin:0;font:13px/1.45 "Segoe UI",system-ui,sans-serif}
.page{padding:10px}
.kb{grid-template-columns:minmax(0,1fr);min-height:0;--bg:#101115;--surface:#17191f;--raised:#20232b;--line:#2d3039;--text:#edf0f7;--muted:#a1a8b8;--accent:#ffad72;--well:#141519}
.kb .kb-side{position:static;height:auto;flex-direction:row;align-items:center;gap:8px;overflow:auto;padding:4px 8px;border-right:0;border-bottom:1px solid var(--line)}
.kb-project,.kb-local,.kb-side h2,.kb-breadcrumb,.kb-head h1{display:none}
.kb-side .kb-views,.kb-side .kb-links{display:flex;white-space:nowrap;align-items:center;background:transparent;padding:0;gap:3px}
.kb .kb-side button{padding:4px 8px;min-height:30px;gap:6px;width:auto}
.kb .kb-side button[aria-current]{background:#372922;color:#ffad72}
.kb-main{padding:8px 10px}.kb-tools,.kb-epics{margin:8px 0}
.kb .kb-columns{grid-template-columns:repeat(4,minmax(218px,1fr));gap:8px;overflow:auto}
.kb .kb-card{margin-bottom:6px}.kb-dialog{max-width:94vw}
.kb .btn.primary:hover{background:#ffc090}
.af-page #af-view{padding:12px}
.af-page .af-explorer{width:205px;height:calc(100dvh - 130px)}
.af-page .af-bar{bottom:22px;left:var(--studio-side);margin:0}
.page.af-page h1{font-size:17px}
.im-page>.page-head,.im-page .im-form>label:first-child{display:none}
.im-page .im-title{font-size:14px}
@media(pointer:coarse){
button,.btn,select,summary,input:not([type=checkbox],[type=radio],[type=range],[type=file]),.kb .kb-side button,.kb button,.kb .btn,#af-tree button,.kb select,.kb input,.af-page button,.im-page button{min-height:44px;min-width:44px}
summary{display:flex;align-items:center}
.kb .kb-card .kb-open{display:flex;align-items:center}
}
@media(max-width:760px){.kb .kb-side{display:flex}.af-page .af-explorer{width:100%;height:auto}}
`
let markdown
function loadMarkdown(){
 if(window.markdownit)return
 return markdown??=new Promise((resolve,reject)=>{
   const script=document.createElement('script')
   script.src='/vendor/markdown-it.min.js'
   script.onload=resolve;script.onerror=()=>{markdown=null;reject(Error('Falha ao carregar o Markdown local.'))}
   document.head.append(script)
 })
}
function legacyRoot(target,key){
 const board=key==='board'
 const shadow=target.attachShadow({mode:'open'})
 shadow.innerHTML=`<link rel="stylesheet" href="/legacy/styles.css">${board?'<link rel="stylesheet" href="/legacy/kanban.css">':key==='imagens'?'<link rel="stylesheet" href="/legacy/images.css">':''}<style>${embeddedStyles}</style><div class="${board?'kb':key==='imagens'?'page im-page':'page'}"></div>`
 return shadow.querySelector('div')
}
// Quadros numerados de fumaça formam uma sequência.
function sequenceOf(file,entries){
 const stem=f=>f.category==='Smokes'?f.path.match(/^(.*?)(\d{2,3})\.png$/i)?.[1]:undefined
 const mine=stem(file)
 if(!mine)return []
 const all=entries.filter(f=>stem(f)===mine).sort((a,b)=>a.path.localeCompare(b.path,undefined,{numeric:true}))
 return all.length<=100?all:[]
}
export const isEffect=(file,entries)=>Boolean(file.preview==='tga'||file.columns||sequenceOf(file,entries).length>1)
export async function mount(target,key,ctx){
 const {signal,owner}=ctx
 if(!ctx.edit)throw Error('Escolha um projeto ativo.')
 if(key==='viewer')return mountViewer(target,ctx)
 const root=legacyRoot(target,key)
 root.textContent='Carregando…'
 const svg=k=>ctx.icon(({sound:'music',grid:'library',previous:'back',refresh:'reset',repeat:'reset',comment:'file',folder:'projects'})[k]||k).replace('class="ico"','class="icon"')
 const scoped=ctx.entries.filter(e=>e.project===owner?ctx.source!=='common':!e.project&&ctx.source!=='own')
 if(key==='board'){
  await loadMarkdown()
  const {mount}=await import('/legacy/kanban.js')
  if(signal.aborted)return
  const post=async(path,input)=>{
   signal.throwIfAborted()
   if(input.action==='list')return {projects:[owner]}
   if(input.project!==owner)throw Error('Quadro fora deste projeto.')
   const result=await write('/api/kanban',input)
   if(input.action!=='read')ctx.record('Quadro · '+input.action,owner)
   return result
  }
  await mount(root,{post,svg,esc:ctx.html,announce:ctx.toast,signal,drafts:{read:()=>ctx.drafts.read('quadro.'+owner),write:value=>ctx.drafts.write('quadro.'+owner,value)}})
  return
 }
 if(key==='imagens'){
  const {mount}=await import('/legacy/images.js')
  if(signal.aborted)return
  const post=(path,input)=>{
   signal.throwIfAborted()
   if(path==='/api/images'&&input.jogo!==owner)throw Error('Pedido fora deste projeto.')
   return write(path,input)
  }
  await mount(root,{api:request,post,esc:ctx.html,svg,announce:ctx.toast,signal,projects:[owner],owner,confirm:true,saved:ctx.saved,
   draft:{read:()=>ctx.drafts.read('imagem.'+owner),write:value=>ctx.drafts.write('imagem.'+owner,value)}})
  return
 }
 if(key==='audio'){
  const {audioForge}=await import('/legacy/audio.js')
  if(signal.aborted)return
  const api=async()=>{
   const result=await request('/api/audio?project='+encodeURIComponent(owner),{signal})
   return {...result,projetos:ctx.source==='common'?[]:result.projetos.filter(p=>p.id===owner),historico:result.historico.filter(run=>run.jogo===owner)}
  }
  const post=async(path,input)=>{
   signal.throwIfAborted()
   if(path!=='/api/job'||input.project!==owner||input.engine!=='audio'||input.action!=='tocar')throw Error('Comando incompatível com o projeto.')
   return write(path,input).finally(ctx.saved)
  }
  await audioForge(root,{api,post,entries:scoped,esc:ctx.html,svg,announce:ctx.toast,route:ctx.address},signal)
  return
 }
 if(key==='animation'){
   const {animationWorkbench}=await import('/legacy/animations.js')
   if(!signal.aborted)await animationWorkbench(root,scoped,signal)
   return
 }
 const tools=await import('/legacy/media-tools.js')
 if(signal.aborted)return
 if(key==='fx')return tools.fxWorkbench(root,scoped,signal)
 if(key==='sheet'){
  const file=ctx.entry,sequence=sequenceOf(file,ctx.entries)
  root.innerHTML='<div class="preview"></div>'
  await tools.attachEffectPreview(root.firstElementChild,file,sequence,signal)
 }
}
async function mountViewer(target,ctx){
 const engine=engines[ctx.page], project=ctx.owner
 const nonce=operationId()
 target.textContent='Iniciando visualizador de '+project+'…'
 const {origins}=await request('/api/workbench?'+new URLSearchParams({engine,project}),{signal:ctx.signal})
 const url=new URL(origins[engine])
 if(url.protocol!=='http:'||url.hostname!=='127.0.0.1'||url.username||url.password)throw Error('Origem inválida do visualizador.')
 url.pathname=engine==='2d'?'/viewer/':'/'
 const base=`generated/projects/${project}/${engine}/assets/`,inside=ctx.entry?.project===project&&ctx.entry.path.startsWith(base)?ctx.entry.path.slice(base.length):''
 const model=inside.match(/^([^/]+)\/model\.bbmodel$/)
 const start=engine==='2d'?inside&&{asset:inside}:model?{asset:model[1]}:/\.glb$/i.test(inside)&&{glb:inside}
 url.search=new URLSearchParams({project,embed:1,studioNonce:nonce,studioOrigin:location.origin,...start})
 const frame=document.createElement('iframe')
 frame.title='Visualizador '+engine+' · '+project
 frame.hidden=true
 const status=document.createElement('p')
 const fail=text=>{
  clearTimeout(timer)
  const note=document.createElement('p'),again=document.createElement('button')
  note.setAttribute('role','alert');note.textContent=text
  again.textContent='Tentar de novo';again.onclick=()=>mountViewer(target,ctx).catch(error=>{if(!ctx.signal.aborted)fail(error.message)})
  target.replaceChildren(note,again)
 }
 const timer=setTimeout(()=>fail('O visualizador não confirmou o projeto. Tente novamente.'),30000)
 ctx.signal.addEventListener('abort',()=>clearTimeout(timer),{once:true})
 window.addEventListener('message',event=>{
  const msg=event.data
  if(event.origin!==url.origin||event.source!==frame.contentWindow||msg?.nonce!==nonce||msg?.v!==1||msg?.project!==project)return
  if(msg.type==='ready'){
   frame.contentWindow.postMessage({type:'context',v:1,project,nonce},url.origin)
  }else if(msg.type==='acknowledged'){
   clearTimeout(timer)
   frame.hidden=false
   status.remove()
  }else if(msg.type==='failed')fail(String(msg.error||'O visualizador não abriu este projeto.'))
 },{signal:ctx.signal})
 frame.src=url.href
 status.textContent='Confirmando projeto '+project+'…'
 target.replaceChildren(status,frame)
}
