const states = { todo:'A fazer', doing:'Em andamento', review:'Em revisão', done:'Concluído' };
const types = { epic:'Épico', task:'Tarefa', subtask:'Subtarefa' };
const views = { '':'Tudo', epic:'Épicos', task:'Tarefas', subtask:'Subtarefas' };
const levels = { low:'Baixa', normal:'Normal', high:'Alta', urgent:'Urgente' };
const colors = ['#579dff','#4bce97','#9f8fef','#f5cd47','#fea362','#6cc3e0','#e774bb','#94c748'];
const glyphs = {
  epic:'M13 3 6 13h5l-1 8 8-11h-6z', task:'m5 12 5 5 9-10', subtask:'M6 4v8a3 3 0 0 0 3 3h9m-4-4 4 4-4 4',
  urgent:'m5 11 7-6 7 6M5 19l7-6 7 6', high:'m5 15 7-6 7 6', normal:'M4 9h16M4 15h16', low:'m5 9 7 6 7-6',
  tree:'M9 3h6v5H9zM3 16h6v5H3zm12 0h6v5h-6zM12 8v4m-6 4v-4h12v4', check:'m4 12 6 6L20 6',
  funnel:'M4 5h16l-6 8v6l-4-2v-4z', text:'M4 6h16M4 11h16M4 16h10', list:'M4 5h4v4H4zm0 10h4v4H4zM12 7h8m-8 10h8',
  layers:'m12 3 9 5-9 5-9-5zM3 13l9 5 9-5', archive:'M3 4h18v5H3zm2 5v11h14V9M9 13h6', pencil:'m4 20 1-5L16 4l4 4L9 19z',
};
const glyph = name => `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${glyphs[name]}"/></svg>`;
const date = s => new Date(s).toLocaleString('pt-BR',{dateStyle:'short',timeStyle:'short'});
const tint = s => colors[Array.from(s).reduce((n,c) => n+c.codePointAt(0),0)%colors.length];

// O front novo passa `drafts` ({read,write}): o texto não salvo fica guardado por card e volta ao reabrir.
export async function mount(root, {post, esc, svg, announce, signal, drafts}) {
  const md = window.markdownit({html:false,breaks:true});
  md.disable('image');
  md.renderer.rules.link_open = (tokens,i,options,env,renderer) => {
    tokens[i].attrSet('target','_blank');
    tokens[i].attrSet('rel','noreferrer noopener');
    return renderer.renderToken(tokens,i,options);
  };
  const call = (action,args={}) => post('/api/kanban',{action,...args});
  const projects = (await call('list')).projects;
  const preferred = localStorage.getItem('kb-project') || 'medieval-runner';
  let project = projects.includes(preferred) ? preferred : projects[0] || 'medieval-runner';
  if (!projects.length) projects.push(project);
  let b, linked, drag, busy=false, running, sequence=0;
  let archived=false, query='', owner='', epic='', type='';
  let current=null, draft={}, pendingType='', hideDone=false;
  const previous = new Map();
  const kept = drafts?.read() || {};
  const focused = () => root.getRootNode().activeElement;
  const find = id => b.cards.find(c=>c.id===Number(id));
  const children = id => b.cards.filter(c=>c.parent===id && !c.archived);
  const key = id => project.split('-').map(w=>w[0]).join('').slice(0,4).toUpperCase()+'-'+id;
  const opt = (value,label,selected) => `<option value="${esc(value)}" ${String(value)===String(selected)?'selected':''}>${esc(label)}</option>`;
  const opts = (map,selected) => Object.entries(map).map(([k,label])=>opt(k,label,selected)).join('');
  const kind = c => `<span class="kb-kind ${c.type}" title="${types[c.type]}">${glyph(c.type)}</span>`;
  const priority = c => `<span class="kb-prio ${c.priority}" title="Prioridade ${levels[c.priority].toLowerCase()}">${glyph(c.priority)}</span>`;
  const state = c => `<span class="kb-state ${c.status}">${states[c.status]}</span>`;
  const code = c => `<span class="kb-key${c.status==='done'?' done':''}">${esc(key(c.id))}</span>`;
  const avatar = s => s ? `<b class="kb-avatar" style="--t:${tint(s)}" title="${esc(s)}" aria-label="${esc(s)}">${esc(s.split(/\s+/).slice(0,2).map(w=>w[0]).join('').toUpperCase())}</b>` : '';
  const epicFor = c => c.type==='epic'?c:find(c.type==='task'?c.parent:find(c.parent)?.parent);
  const epicColor = c => colors[b.cards.filter(x=>x.type==='epic'&&x.id<c.id).length%colors.length];
  const label = c => `<span class="kb-label" style="--t:${epicColor(c)}">${esc(c.title)}</span>`;
  const count = c => { const kids=children(c.id); return {done:kids.filter(x=>x.status==='done').length,total:kids.length}; };
  root.innerHTML = `<aside class="kb-side" aria-label="Projeto">
      <div class="kb-project"><span class="kb-logo">${svg('board')}</span><div><select aria-label="Projeto" id="kb-project"></select><small>Quadro local</small></div>
        <button class="kb-icon" data-new-project title="Novo projeto" aria-label="Novo projeto">${svg('plus')}</button></div>
      <h2>Planejamento</h2><nav class="kb-views" aria-label="O que mostrar no quadro"></nav>
      <h2>Projeto</h2><div class="kb-links"><button data-archived>${glyph('archive')}<span>Arquivados</span></button>
        <button data-backups>${svg('folder')}<span>Backups</span></button></div>
      <p class="kb-local">Salvo neste computador</p></aside>
    <div class="kb-main"><header class="kb-head"><div><div class="kb-breadcrumb">Projetos <i>/</i> <span id="kb-name"></span></div>
      <h1 id="kb-heading">Quadro</h1></div><div class="kb-overview"></div></header>
    <div class="kb-drafts" role="status" hidden></div>
    <div class="kb-tools"><label class="search">${svg('search')}<input type="search" placeholder="Buscar no quadro" aria-label="Buscar no quadro" id="kb-q"></label>
      <select aria-label="Épico" id="kb-epic"></select><select aria-label="Responsável" id="kb-owner"></select>
      <button class="kb-link" data-reset hidden>Limpar filtros</button>
      <button class="btn primary" data-new="todo">${svg('plus')} Criar card</button></div>
    <section class="kb-epics" aria-label="Épicos"></section>
    <div class="kb-columns"></div></div><dialog class="kb-dialog"></dialog>`;
  const $ = s=>root.querySelector(s);
  const modal=$('dialog');
  const notice = e => {
    if (!modal.open) return announce(e.message);
    const box=modal.querySelector('.kb-error');
    box.textContent=e.message;
    box.scrollIntoView({block:'nearest'});
  };
  function filterOptions() {
    $('#kb-project').innerHTML=projects.map(p=>opt(p,p,project)).join('');
    $('#kb-name').textContent=project;
    const epics=b.cards.filter(c=>c.type==='epic' && (!c.archived || archived));
    const owners=[...new Set(b.cards.map(c=>c.assignee).filter(Boolean))].sort();
    if (!epics.some(c=>c.id===+epic)) epic='';
    if (!owners.includes(owner)) owner='';
    $('#kb-owner').hidden=!owners.length;
    $('#kb-owner').innerHTML=opt('','Responsável',owner)+owners.map(s=>opt(s,s,owner)).join('');
    $('#kb-epic').innerHTML=opt('','Todos os épicos',epic)+epics.map(c=>opt(c.id,c.title,epic)).join('');
  }
  function clear() {
    query=owner=epic='';
    $('#kb-q').value='';
    filterOptions();
  }
  function card(c,nested) {
    const parent=find(c.parent), top=epicFor(c), {done,total}=count(c);
    return `<article class="kb-card" draggable="${!archived}" data-id="${c.id}">
      <button type="button" class="kb-open" data-card="${c.id}">${esc(c.title)}</button>
      ${parent?.type==='task'?`<span class="kb-from">${kind(parent)} ${esc(parent.title)}</span>`:''}
      ${top && top!==c?label(top):''}
      ${c.type==='epic'&&total?`<span class="kb-progress"><progress value="${done}" max="${total}"></progress>${done}/${total}</span>`:''}
      ${nested.length?`<div class="kb-nested">${nested.map(x=>`<button type="button" class="${x.status}" data-card="${x.id}"><i>${x.status==='done'?glyph('check'):''}</i><span>${esc(x.title)}</span>${['doing','review'].includes(x.status)?state(x):''}</button>`).join('')}</div>`:''}
      <span class="kb-foot">${kind(c)}${code(c)}<span class="kb-meta">
        ${c.comments.length?`<small title="Comentários">${svg('comment')}${c.comments.length}</small>`:''}
        ${c.type==='task'&&total?`<small title="Subtarefas concluídas">${glyph('tree')}${done}/${total}</small>`:''}
        ${priority(c)}${avatar(c.assignee)}</span></span></article>`;
  }
  function epicTile(c) {
    const {done,total}=count(c);
    return `<article style="--t:${epicColor(c)}" class="${+epic===c.id?'on':''}"><button type="button" class="kb-open" data-card="${c.id}" title="${esc(c.title)}">${esc(c.title)}</button>
      <button type="button" class="kb-icon" data-only="${c.id}" aria-pressed="${+epic===c.id}" title="${+epic===c.id?'Mostrar todos os épicos':'Ver só este épico'}" aria-label="Ver só o épico ${esc(c.title)}">${glyph('funnel')}</button>
      <span class="kb-foot">${kind(c)}${code(c)}<progress value="${done}" max="${total||1}" aria-label="Tarefas concluídas"></progress><small>${done}/${total}</small></span></article>`;
  }
  function paint() {
    const all=b.cards.filter(c=>c.archived===archived);
    const text=query.toLowerCase();
    const matches=c=>(!owner||c.assignee===owner)&&(!epic||epicFor(c)?.id===+epic)
      && [key(c.id),c.title,c.description,c.assignee,...c.comments.map(x=>x.body)].join(' ').toLowerCase().includes(text);
    const everything=!type&&!archived;
    // Em "Tudo", os épicos ficam na faixa de cima e as subtarefas dentro da tarefa.
    const visible=all.filter(c=>everything ? c.type==='task'&&(matches(c)||children(c.id).some(matches)) : (!type||type===c.type)&&matches(c));
    const epics=everything?all.filter(c=>c.type==='epic'):[];
    const shown=epics.filter(c=>epic||!(text||owner)||matches(c)||visible.some(x=>x.parent===c.id));
    const finished=all.filter(c=>c.status==='done').length;
    $('#kb-heading').textContent=archived?'Arquivados':type?views[type]:'Quadro';
    $('.kb-overview').innerHTML=`<span>${finished} de ${all.length} concluídos</span><progress max="${all.length||1}" value="${finished}" aria-label="Progresso do quadro"></progress>
      <span>${all.length?Math.round(finished/all.length*100):0}%</span>`;
    $('.kb-views').innerHTML=Object.entries(views).map(([k,name])=>`<button data-view="${k}" ${!archived&&type===k?'aria-current="true"':''}>
      ${k?glyph(k):svg('board')}<span>${name}</span><small>${b.cards.filter(c=>!c.archived&&(!k||c.type===k)).length}</small></button>`).join('');
    $('[data-reset]').hidden=!(owner||epic||query);
    remind();
    $('[data-archived]').toggleAttribute('aria-current',archived);
    const folded=localStorage.getItem('kb-epics')==='fechado';
    $('.kb-epics').hidden=!epics.length;
    $('.kb-epics').innerHTML=`<button class="kb-fold" data-fold aria-expanded="${!folded}">${svg('arrow')} Épicos <small>${shown.length}</small></button>
      ${folded?'':`<div>${shown.map(epicTile).join('')}</div>`}`;
    $('.kb-columns').innerHTML=Object.entries(states).map(([s,title],i)=>{
      const group=visible.filter(c=>c.status===s);
      const empty=type==='subtask'&&!i&&!all.some(c=>c.type==='subtask')?'Nenhuma subtarefa ainda. Abra uma tarefa e use "Adicionar subtarefa".':'Nenhum card';
      return `<section data-col="${s}"><header><h2>${title}</h2>${s==='done'?glyph('check'):''}<small>${group.length}</small>
        ${archived?'':`<button class="kb-icon" data-new="${s}" aria-label="Criar em ${title}">${svg('plus')}</button>`}</header>
        <div class="kb-stack">${group.map(c=>card(c,everything?children(c.id):[])).join('') || `<div class="kb-empty">${empty}</div>`}</div>
        ${archived?'':`<button class="kb-add" data-new="${s}">${svg('plus')} Criar card</button>`}</section>`;
    }).join('');
  }
  function remind() {
    const waiting=Object.keys(kept).filter(id=>id==='new'||find(id)), box=$('.kb-drafts');
    box.hidden=!waiting.length;
    box.innerHTML=waiting.length?'<span>Texto não salvo:</span> '+waiting.map(id=>id==='new'
      ?`<button type="button" class="btn" data-new="todo">${esc(kept.new.title||'Card novo')}</button>`
      :`<button type="button" class="btn" data-card="${id}">${esc(find(id).title)}</button>`).join(''):'';
  }
  function persist() {
    if (!drafts||!modal.open) return;
    const form=$('#kb-edit'), id=current||(form?'new':0);
    if (!id) return;
    if (dirty()) kept[id]=current?{...draft}:formValues(form); else delete kept[id];
    drafts.write(kept);
    remind();
  }
  function accept(data) {
    b=data.board; linked=data.linked;
    filterOptions(); paint();
  }
  async function load(name) {
    const token=++sequence;
    const data=await call('read',{project:name});
    if (signal.aborted||token!==sequence) return;
    project=name;
    localStorage.setItem('kb-project',name);
    archived=false; type='';
    b=data.board;
    clear(); accept(data);
  }
  // Outro agente pode ter gravado no meio: relê e repete, menos quando ele mexeu no mesmo campo.
  async function send(action,args) {
    const request=()=>call(action,{project,revision:b.revision,...args});
    try { return await request(); }
    catch(e) {
      if (!e.message.startsWith('O quadro mudou')||['backup','restore'].includes(action)) throw e;
      const old=find(args.id), data=await call('read',{project});
      if (signal.aborted) throw e;
      accept(data);
      const now=find(args.id);
      if (args.patch && Object.keys(args.patch).some(k=>old?.[k]!==now?.[k])) {
        if ('description' in args.patch && draft.base!==undefined) draft.base=now?.description;
        throw Error('Este campo acabou de ser alterado por outra pessoa. Salve de novo para trocar pelo seu texto.');
      }
      return request();
    }
  }
  function mutate(action,args,after) {
    if (busy) return;
    busy=true;
    running=change(action,args,after);
  }
  async function change(action,args,after) {
    const token=++sequence;
    try {
      const data=await send(action,args);
      if (token!==sequence||signal.aborted) return;
      if (data.board) accept(data);
      after?.(data);
    } catch(e) {
      if (modal.open && current && !dirty()) show();
      notice(e);
    }
    finally { busy=false; }
  }
  const patch = (values,after) => mutate('update',{id:current,patch:values},()=>{ after?.(); show(); });
  function open(html,wide) {
    modal.classList.toggle('wide',!!wide);
    modal.innerHTML=html;
    if (!modal.open) modal.showModal();
  }
  function dialogForm(title,html) {
    current=null; draft={};
    open(`<header class="kb-row"><h2>${esc(title)}</h2><button type="button" class="kb-icon" data-close aria-label="Fechar">${svg('close')}</button></header>
      <div class="kb-error" role="alert"></div>${html}`);
    modal.scrollTop=0;
    modal.querySelector('[autofocus]')?.focus();
  }
  const parentOptions = (kindOf,id,value) => opt('',kindOf==='subtask'?'Selecione a tarefa':'Sem épico',value)+
    b.cards.filter(c=>!c.archived && c.id!==id && c.type===(kindOf==='subtask'?'task':'epic')).map(c=>opt(c.id,key(c.id)+' · '+c.title,value)).join('');
  const people = () => `<datalist id="kb-people">${[...new Set(b.cards.map(x=>x.assignee).filter(Boolean))].map(x=>opt(x,x,'')).join('')}</datalist>`;
  function parents(value) {
    const form=$('#kb-edit'), chosen=form.elements.type.value, input=form.elements.parent;
    input.closest('label').hidden=chosen==='epic';
    input.required=chosen==='subtask';
    input.innerHTML=parentOptions(chosen,0,value);
    if (chosen==='epic') input.value='';
  }
  function create(status) {
    dialogForm('Criar card',`<form id="kb-edit">
      <input name="title" class="kb-title" required autofocus maxlength="180" aria-label="Título" placeholder="O que precisa ser feito?">
      <div class="kb-fields"><label>Tipo<select name="type">${opts(types,type||'task')}</select></label>
      <label>Coluna<select name="status">${opts(states,status)}</select></label>
      <label>Prioridade<select name="priority">${opts(levels,'normal')}</select></label>
      <label>Responsável<input name="assignee" maxlength="80" placeholder="Nome" list="kb-people"></label>${people()}
      <label class="kb-parent">Item pai<select name="parent"></select></label></div>
      <label>Descrição em Markdown<textarea name="description" rows="7" maxlength="30000" placeholder="Contexto, critérios de aceite e links…"></textarea></label>
      <footer><button class="btn" type="button" ${drafts?'data-drop':'data-close'}>Cancelar</button><button class="btn primary">Criar card</button></footer></form>`);
    parents(type&&type!=='task'?'':epic);
    const old=kept.new, form=$('#kb-edit');
    if (!old) return;
    form.elements.type.value=old.type;
    parents(old.parent);
    for (const name of ['title','status','priority','assignee','description']) form.elements[name].value=old[name]??'';
    draft.form=true;
  }
  function checklist(c) {
    const kids=children(c.id), {done,total}=count(c), name=c.type==='epic'?'tarefa':'subtarefa';
    const percent=total?Math.round(done/total*100):0;
    const rows=hideDone?kids.filter(x=>x.status!=='done'):kids;
    return `<section class="kb-block">${glyph('list')}<div class="kb-row"><h3>${c.type==='epic'?'Tarefas':'Subtarefas'}</h3>
      ${done?`<button type="button" class="btn" data-hide>${hideDone?`Mostrar concluídas (${done})`:'Ocultar concluídas'}</button>`:''}</div>
      ${total?`<div class="kb-bar"><small>${percent}%</small><progress value="${done}" max="${total}"></progress></div>`:''}
      ${rows.map(x=>`<div class="kb-item ${x.status}"><button type="button" role="checkbox" aria-checked="${x.status==='done'}" data-check="${x.id}" aria-label="Concluir ${esc(x.title)}">${x.status==='done'?glyph('check'):''}</button>
        <button type="button" class="kb-child" data-card="${x.id}"><span>${esc(x.title)}</span>${code(x)}${state(x)}</button></div>`).join('')}
      ${c.archived?'':draft.child===undefined?`<button type="button" class="btn" data-draft="child">Adicionar ${name}</button>`:
      `<form id="kb-child"><input name="child" required maxlength="180" aria-label="Título da ${name}" placeholder="Título da ${name}" value="${esc(draft.child)}">
        <div class="kb-actions"><button class="btn primary">Adicionar</button><button type="button" class="kb-link" data-cancel="child">Cancelar</button></div></form>`}</section>`;
  }
  function show(id=current) {
    const c=find(id);
    if (!c) return close();
    if (id!==current) { persist(); draft={...kept[id]}; pendingType=''; }
    const same=id===current&&modal.open, scroll=same?modal.scrollTop:0, focus=same&&modal.contains(focused())?focused().name:'';
    current=id;
    const top=epicFor(c), parent=find(c.parent), chosen=pendingType||c.type;
    const writing=draft.description!==undefined;
    open(`<header class="kb-top">${kind(c)}<div class="kb-path">${[top,parent].filter((x,i,list)=>x&&x!==c&&list.indexOf(x)===i).map(x=>`<button type="button" class="kb-link" data-card="${x.id}">${esc(x.title)}</button><i>/</i>`).join('')}${code(c)}</div>
        <button type="button" class="kb-icon" data-close aria-label="Fechar">${svg('close')}</button>
        <textarea name="title" class="kb-title" rows="1" maxlength="180" aria-label="Título">${esc(c.title)}</textarea>
        <p>na coluna ${state(c)}${c.archived?' · arquivado':''}</p></header>
      <div class="kb-error" role="alert"></div>
      <div class="kb-body"><div class="kb-content">
        ${top&&top!==c?`<div class="kb-tags"><h4>Épico</h4>${label(top)}</div>`:''}
        <section class="kb-block">${glyph('text')}<div class="kb-row"><h3>Descrição</h3>${writing||!c.description?'':`<button type="button" class="btn" data-draft="description">Editar</button>`}</div>
          ${writing?`<form id="kb-desc"><textarea name="description" maxlength="30000" aria-label="Descrição em Markdown">${esc(draft.description)}</textarea>
            <div class="kb-actions"><button class="btn primary">Salvar</button><button type="button" class="kb-link" data-cancel="description">Cancelar</button><small>Markdown · Ctrl + Enter salva</small></div></form>`:
          c.description?`<div class="kb-md kb-view" title="Clique duas vezes para editar">${md.render(c.description)}</div>`:
          '<button type="button" class="kb-blank" data-draft="description">Adicionar uma descrição mais detalhada…</button>'}</section>
        ${c.type==='subtask'?'':checklist(c)}
        <section class="kb-block">${svg('comment')}<div class="kb-row"><h3>Comentários${c.comments.length?` · ${c.comments.length}`:''}</h3>
          ${draft.comment===undefined?'<button type="button" class="btn" data-draft="comment">Adicionar comentário</button>':''}</div>
          ${draft.comment===undefined?'':`<form id="kb-comment"><textarea name="comment" aria-label="Comentário" maxlength="12000" required placeholder="Escreva um comentário em Markdown…">${esc(draft.comment)}</textarea>
            <div class="kb-actions"><button class="btn primary">Comentar</button><button type="button" class="kb-link" data-cancel="comment">Cancelar</button>
            <label>Assinar como<input name="author" placeholder="Seu nome" maxlength="80" required value="${esc(draft.author??localStorage.getItem('kb-author')??'')}"></label></div></form>`}
          ${[...c.comments].reverse().map(x=>`<article class="kb-note">${avatar(x.author)}<div><b>${esc(x.author)}</b> <small>${date(x.created)}</small>
            <div class="kb-md">${md.render(x.body)}</div></div></article>`).join('')}</section>
      </div><aside class="kb-aside"><h4>Detalhes</h4>
        <label>Coluna<select name="status">${opts(states,c.status)}</select></label>
        <label>Prioridade<select name="priority">${opts(levels,c.priority)}</select></label>
        <label>Responsável<input name="assignee" maxlength="80" value="${esc(c.assignee)}" placeholder="Ninguém" list="kb-people"></label>${people()}
        <label>Tipo<select name="type">${opts(types,chosen)}</select></label>
        ${chosen==='epic'?'':`<label>${chosen==='subtask'?'Tarefa':'Épico'}<select name="parent">${parentOptions(chosen,c.id,chosen===c.type?c.parent||'':'')}</select></label>`}
        <h4>Ações</h4><button type="button" class="btn" data-archive="${c.id}">${glyph('archive')} ${c.archived?'Restaurar card':'Arquivar'}</button>
        <p>Criado em ${date(c.created)}<br>Atualizado em ${date(c.updated)}</p></aside></div>`,true);
    modal.scrollTop=scroll;
    persist();
    if (focus) modal.querySelector(`[name="${focus}"]`)?.focus();
  }
  function write(name) {
    draft[name]=name==='description'?find(current).description:'';
    if (name==='description') draft.base=draft[name];
    show();
    const field=modal.querySelector(`.kb-content [name="${name}"]`);
    field.focus();
    field.setSelectionRange(field.value.length,field.value.length);
    field.scrollIntoView({block:'nearest'});
  }
  function changed(name) {
    if (draft[name]===undefined) return false;
    return name==='description'?draft[name]!==find(current)?.description:!!draft[name].trim();
  }
  function backups() {
    dialogForm('Backups · '+project,`<p>O quadro fica neste computador. O JSON inclui cards, vínculos, comentários e arquivados.</p>
      ${linked?`<p>Arquivo no projeto do jogo</p><code>docs/planejamento/kanban-${esc(project)}.json</code>
      <p>Salvar substitui o JSON vinculado. Restaurar substitui o quadro local e guarda uma cópia do estado anterior. O Git fica sob seu controle.</p>
      <footer><button class="btn" data-restore>Restaurar JSON</button><button class="btn primary" data-save>Salvar JSON</button></footer>`:
      `<p>Para escolher o destino, rode na raiz da Forja com a pasta do jogo</p><code>npm run quadro:vincular -- ${esc(project)} "caminho do jogo"</code>`}`);
  }
  function formValues(form) {
    const values=Object.fromEntries(new FormData(form));
    if ('parent' in values) values.parent=Number(values.parent)||null;
    return values;
  }
  const dirty = () => modal.open && (current ? ['description','child','comment'].some(changed) : draft.form===true);
  const discard = () => !!drafts || !dirty() || confirm('Descartar o que ainda não foi salvo?');
  const close = () => { persist(); current=null; draft={}; pendingType=''; modal.close(); };
  function cancel(name) {
    if (changed(name) && !confirm('Descartar o que ainda não foi salvo?')) return;
    delete draft[name];
    if (name==='description') delete draft.base;
    show();
  }
  modal.addEventListener('cancel',e=>{
    e.preventDefault();
    const name=['description','child','comment'].find(x=>draft[x]!==undefined);
    if (current && name && !(drafts && changed(name))) cancel(name);
    else if (discard()) close();
  });
  modal.addEventListener('pointerdown',e=>{
    const r=modal.getBoundingClientRect();
    if (e.target===modal && (e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) && discard()) close();
  });
  modal.addEventListener('input',e=>{
    const {name,value}=e.target;
    if (!current) draft.form=true;
    else if (['description','child','comment','author'].includes(name)) draft[name]=value;
    persist();
  });
  modal.addEventListener('dblclick',e=>{
    if (e.target.closest('.kb-view')&&!e.target.closest('a')) { getSelection().removeAllRanges(); write('description'); }
  });
  modal.addEventListener('keydown',e=>{
    if (e.key!=='Enter'||e.isComposing) return;
    if (e.target.matches('.kb-top .kb-title')) { e.preventDefault(); e.target.blur(); }
    else if ((e.ctrlKey||e.metaKey) && e.target.form) { e.preventDefault(); e.target.form.requestSubmit(); }
  });
  root.addEventListener('submit',event=>{
    event.preventDefault();
    const form=event.target, values=formValues(form);
    if (form.id==='kb-project-form') {
      const name=values.project;
      if (!projects.includes(name)) projects.push(name);
      load(name).then(close).catch(notice);
    } else if (form.id==='kb-desc') {
      // O texto partiu de uma versão que já não é a atual: avisa antes de trocar.
      const now=find(current).description;
      if (draft.base!==undefined && draft.base!==now) {
        draft.base=now;
        persist();
        return notice(Error('Este campo acabou de ser alterado por outra pessoa. Salve de novo para trocar pelo seu texto.'));
      }
      patch({description:values.description},()=>{ delete draft.description; delete draft.base; });
    }
    else if (form.id==='kb-comment') mutate('comment',{id:current,author:values.author,body:values.comment},()=>{
      localStorage.setItem('kb-author',values.author);
      delete draft.comment; delete draft.author;
      show();
    });
    else if (form.id==='kb-child') mutate('create',{card:{title:values.child,parent:current,type:find(current).type==='epic'?'task':'subtask'}},()=>{
      draft.child='';
      show();
      modal.querySelector('[name=child]').focus();
    });
    else if (form.id==='kb-edit') mutate('create',{card:values},()=>{
      draft={};
      close();
      archived=false;
      if (type && type!==values.type) type='';
      clear(); paint();
      announce('Card criado.');
    });
  });
  root.addEventListener('click',event=>{
    const btn=event.target.closest('button');
    if (!btn) return;
    const d=btn.dataset;
    if ('close' in d) { if (discard()) close(); return; }
    if ('drop' in d) { if (!dirty() || confirm('Descartar o que ainda não foi salvo?')) { draft={}; close(); } return; }
    // Um campo que salva ao perder o foco não pode engolir o clique seguinte.
    if (busy) return running.then(()=>{ if (btn.isConnected) btn.click(); });
    if ('newProject' in d) dialogForm('Abrir projeto',`<form id="kb-project-form"><label>Identificador do projeto<input required autofocus name="project" pattern="[a-z0-9][a-z0-9_\\-]{0,79}" placeholder="meu-jogo"></label><p>Use letras minúsculas, números, traço ou sublinhado. O primeiro card salva o quadro.</p><footer><button class="btn primary">Abrir quadro</button></footer></form>`);
    if ('new' in d) create(d.new);
    if (d.card && discard()) show(+d.card);
    if (d.draft) write(d.draft);
    if (d.cancel) cancel(d.cancel);
    if ('hide' in d) { hideDone=!hideDone; show(); }
    if (d.check) {
      const item=find(d.check), done=item.status==='done';
      if (!done) previous.set(item.id,item.status);
      mutate('update',{id:item.id,patch:{status:done?previous.get(item.id)||'todo':'done'}},()=>show());
    }
    if ('view' in d) { type=d.view; if (archived) { archived=false; filterOptions(); } paint(); }
    if (d.only) { epic=epic===d.only?'':d.only; filterOptions(); paint(); }
    if ('fold' in d) { localStorage.setItem('kb-epics',btn.ariaExpanded==='true'?'fechado':'aberto'); paint(); }
    if ('reset' in d) { clear(); paint(); }
    if ('archived' in d) { archived=!archived; type=''; clear(); paint(); }
    if (d.archive && discard()) mutate('update',{id:+d.archive,patch:{archived:!find(d.archive).archived}},close);
    if ('backups' in d) backups();
    if ('save' in d && confirm('Salvar o quadro no jogo e substituir o JSON anterior, se houver?'))
      mutate('backup',{},data=>{close();announce('Backup gravado em '+data.path);});
    if ('restore' in d && confirm('Substituir o quadro local pelo backup do jogo?'))
      mutate('restore',{confirm:true},()=>{close();clear();paint();announce('Quadro restaurado.');});
  });
  root.addEventListener('input',e=>{ if (e.target.id==='kb-q') { query=e.target.value.trim();paint(); } });
  root.addEventListener('change',e=>{
    const {id,value,name}=e.target;
    if (id==='kb-project') return load(value).catch(notice);
    if (!modal.contains(e.target)) {
      if (id==='kb-epic') epic=value;
      if (id==='kb-owner') owner=value;
      if (id==='kb-epic'||id==='kb-owner') paint();
      return;
    }
    if (!current) { if (name==='type') parents(''); return; }
    const c=find(current);
    if (name==='title' && !value.trim()) return show();
    if (['title','priority','assignee'].includes(name)) mutate('update',{id:current,patch:{[name]:value.trim()}});
    if (name==='status') patch({status:value});
    if (name==='type') {
      pendingType=value===c.type?'':value;
      // Subtarefa só é salva depois de escolher a tarefa dela.
      if (!pendingType||value==='subtask') return show();
      const parent=value==='task'?epicFor(c)?.id:null;
      pendingType='';
      patch({type:value,parent:parent&&parent!==c.id?parent:null});
    }
    if (name==='parent') {
      if (!value && (pendingType||c.type)==='subtask') return show();
      const values={parent:Number(value)||null,...(pendingType?{type:pendingType}:{})};
      pendingType='';
      patch(values);
    }
  });
  function resetDrop() {
    root.querySelectorAll('.kb-over,.kb-before').forEach(el=>el.classList.remove('kb-over','kb-before'));
  }
  root.addEventListener('dragstart',e=>{
    const item=e.target.closest('.kb-card');
    if (!item||archived) return;
    drag=+item.dataset.id;
    e.dataTransfer.setData('text/plain',String(drag));
    e.dataTransfer.effectAllowed='move';
  });
  function destination(e) {
    const col=e.target.closest('[data-col]');
    if (!drag||!col) return;
    e.preventDefault();
    const before=[...col.querySelectorAll('.kb-card')].find(el=>{
      const rect=el.getBoundingClientRect();
      return +el.dataset.id!==drag && e.clientY<rect.top+rect.height/2;
    });
    return {col,before};
  }
  root.addEventListener('dragover',e=>{
    const dest=destination(e);
    resetDrop();
    dest?.col.classList.add('kb-over');
    dest?.before?.classList.add('kb-before');
  });
  root.addEventListener('drop',e=>{
    const dest=destination(e);
    resetDrop();
    if (dest) mutate('move',{id:drag,status:dest.col.dataset.col,before:Number(dest.before?.dataset.id)||null});
    drag=null;
  });
  root.addEventListener('dragend',()=>{drag=null;resetDrop();});
  await load(project);
  const timer=setInterval(async()=>{
    const editing=()=>modal.open && (!current || Object.keys(draft).length>0 || !!pendingType || modal.contains(focused()) && focused().matches('input,select,textarea'));
    if (document.hidden||editing()||busy||drag||signal.aborted) return;
    const token=sequence;
    const data=await call('read',{project}).catch(()=>null);
    if (data && token===sequence && !editing() && !busy && !drag && !signal.aborted &&
        (data.board.revision!==b.revision||data.linked!==linked)) {
      accept(data);
      if (modal.open) show();
    }
  },3000);
  signal.addEventListener('abort',()=>clearInterval(timer),{once:true});
}
