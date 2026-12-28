'use strict';
const $ = (q) => document.querySelector(q),
  html = (s) =>
    String(s ?? '').replace(
      /[&<>"']/g,
      (x) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[x],
    );
const demo = location.protocol === 'file:' || location.search === '?demo';
const { ordens, periodos, tamanhos, noPeriodo, naFaixa, ordenar } = Ordem;
const base = new URL('.', document.currentScript.src).href;
let studio, acervo='', registry=[], mode='Leitura'
const activeProject = () => registry.find(item => item.projectId === project)
// Peça de outro projeto aparece só para ver. Os comandos valem no projeto dela.
const foreign = (f) => Boolean(f?.project && f.project !== project);
const canEdit = () => Boolean(studio && project && activeProject()?.state!=='archived')
// Projeto sem cadastro tem o ID como nome.
const displayName = id=>{const name=registry.find(item=>item.projectId===id)?.name;return name&&name!==id?name:pretty(id)}
const nav = {
  projects: 'Projetos',
  library: 'Biblioteca',
  sprite: 'Forja 2D',
  cube: 'Forja 3D',
  music: 'Music',
  image: 'Imagens',
  board: 'Kanban',
};
// Endereço de cada área. Os do painel anterior continuam abrindo a mesma função.
const slugs = { projects: 'projetos', library: 'biblioteca', sprite: '2d', cube: '3d', music: 'music', image: 'imagens', board: 'kanban' };
const pageOf = Object.fromEntries(Object.entries(slugs).map(([k, v]) => [v, k]));
const oldLinks = { '2d': 'sprite', '3d': 'cube', audio: 'music', music: 'music', imagens: 'image', projetos: 'board', kanban: 'board' };
const kindSlugs = { sprite: '2d', cube: '3d', music: 'audio', image: 'imagem', fx: 'fx', rig: 'rigs', file: 'outros' };
const sources = { both: 'com-comuns', common: 'comuns', all: 'todos' };
const known = (map, value) => Object.keys(map).find((k) => map[k] === value) || '';
const labels = { sprite: '2D', cube: '3D', music: 'Áudio', image: 'Imagens', fx: 'FX', rig: 'Rigs', file: 'Outros' };
// Efeitos e rigs são tipos da Biblioteca, mas abrem com o palco no centro, como nas outras áreas.
const area = () => (page !== 'library' ? page : { fx: 'fx', rig: 'cube' }[state.kind] || page);
const btn = (action, glyph, label = '', title = label, cls = '') =>
  `<button type="button" data-do="${html(action)}" class="${cls}" title="${html(title)}" aria-label="${html(title)}">${glyph ? icon(glyph) : ''}${label ? `<span>${html(label)}</span>` : ''}</button>`;
const options = (a, val) =>
  a
    .map(
      ([key, text]) =>
        `<option value="${html(key)}" ${key === val ? 'selected' : ''}>${html(text)}</option>`,
    )
    .join('');
const pretty = (id) =>
  id
    ? id
        .split('-')
        .map((s) => s.charAt(0).toUpperCase() + s.slice(1))
        .join(' ')
    : 'Comum';
const size = (n) => (n >= 1048576 ? (n / 1048576).toFixed(1) + ' MB' : Math.ceil(n / 1024) + ' KB');
const fold = (s) =>
  s
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
const num = (n) => n.toLocaleString('pt-BR');
const storage = 'a-forja.estudio.1.' + (demo ? 'demo.' : '');
function get(key, otherwise) {
  try {
    return JSON.parse(localStorage.getItem(storage + key)) ?? otherwise;
  } catch {
    return otherwise;
  }
}
function save(key, value) {
  try {
    localStorage.setItem(storage + key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}
let ids = [],
  entries = [],
  project = '',
  page = 'library',
  controller,
  op = [],
  job = 0,
  busy = false,
  failed = false,
  noteTimer,
  logo = 0;
const states = new Map();
let state,
  items = [],
  categories = [],
  chosen,
  compact = false,
  hidden = false,
  more = false,
  opening = false,
  address = null,
  pending = '',
  running = [];
const columns = ['A fazer', 'Fazendo', 'Em revisão', 'Feito'];
const ctx = () => project + ':' + page;
function context() {
  if (!states.has(ctx()))
    states.set(ctx(), {
      q: '',
      kind: '',
      source: 'own',
      format: '',
      list: get('modo.' + page, page === 'library' ? 'grade' : 'lista') === 'lista',
      id: '',
      zoom: 1,
      grid: false,
      star: false,
      aux: false,
      picked: false,
      scroll: 0,
    });
  state = states.get(ctx());
  if (['library', 'sprite', 'image'].includes(page) && !demo && !state.initialized) {
    state.initialized = true;
  }
  useOrder();
}
// A ordem escolhida vale para a área inteira e volta no outro dia.
function useOrder(sort, side) {
  const kept = get('ordem.' + page, {});
  const by = [sort, kept.por, ['library', 'sprite', 'image'].includes(page) && !demo ? 'visual' : 'recent'].find((x) => ordens[x]);
  Object.assign(state, { sort: by, side: [side, by === kept.por && kept.sentido].find((x) => x === 1 || x === -1) || ordens[by][1] });
}
const keyFor = (f) => project + '|' + f.path;
let starred = new Set(get('stars', []));
function samples() {
  const ds = ['vale-lunar', 'bruma', 'caderno'];
  const rows = [
    ['night', 'Cidadela da Lua', 'image'],
    ['blade', 'Lâmina do Norte', 'sprite'],
    ['forest', 'Bosque de jade', 'image'],
    ['gem', 'Cristal de mana', 'sprite'],
    ['bottle', 'Elixir violeta', 'sprite'],
    ['dawn', 'Último sol', 'image'],
    ['shield', 'Escudo da guarda', 'cube'],
    ['tide', 'Farol da enseada', 'image'],
    ['key', 'Chave de âmbar', 'sprite'],
    ['orb', 'Núcleo solar', 'cube'],
    ['night', 'Vigília', 'music'],
    ['forest', 'Clareira', 'music'],
  ];
  return {
    ids: ds,
    entries: [...rows, ...rows.slice(3, 8), ...rows.slice(7, 11)].map(([art, name, kind], i) => {
      const project = i < 12 ? ds[0] : i < 17 ? ds[1] : null;
      const format = { cube: 'glb', music: 'ogg' }[kind] || 'png';
      return {
        art,
        name: name + '.' + format,
        kind,
        format,
        project,
        size: (i + 1) * 31921,
        path: (project || 'comum') + '/' + kind + '/' + name + '.' + format,
        mtime: 1798000000000 - i * 1000,
      };
    }),
  };
}
function classify(f) {
  if (f.preview === 'audio') return 'music';
  if (f.preview === 'model' || f.format === 'bbmodel') return 'cube';
  if (f.preview === 'image') return f.path.includes('/2d/assets/ia/') ? 'image' : 'sprite';
  if (f.preview === 'tga') return 'sprite';
  if (f.category === 'FX' && f.format === 'tscn' && /\/effects?\//i.test(f.path)) return 'fx';
  return 'file';
}
function toast(text) {
  clearTimeout(noteTimer);
  $('#notice').textContent = text;
  noteTimer = setTimeout(() => ($('#notice').textContent = ''), 3900);
}
// O endereço guarda projeto, área, filtros e arquivo aberto. Cada janela tem o seu.
function addressOf() {
  if (!project || (page === 'projects' && !pending)) return '#/projetos' + (state?.q && page === 'projects' ? '?q=' + encodeURIComponent(state.q) : '');
  const q = new URLSearchParams();
  const put = (k, v) => v && q.set(k, v);
  put('q', state.q);
  put('tipo', kindSlugs[state.kind]);
  put('origem', sources[state.source]);
  put('formato', state.format);
  put('categoria', state.category);
  put('periodo', state.period);
  put('tamanho', state.bytes);
  put('pasta', state.folder);
  put('favoritos', state.star && '1');
  put('auxiliares', state.aux && '1');
  put('arquivo', state.picked && state.id);
  if (page === 'board') put('ver', state.quadro?.archived ? 'arquivados' : state.quadro?.type ? boardViews[state.quadro.type] : '');
  if (page === 'music') {
    put('aba', state.som?.aba);
    put('som', state.audioKind);
    put('etiquetas', [...(state.tags || [])].join(','));
  }
  if (area() === 'cube') {
    const m = state.modelo || {}, v = m.visual || {};
    put('aba', m.aba);
    put('vista', m.vista);
    put('variante', m.variante);
    put('visual', Object.entries(v).map(([k, x]) => k + '.' + (x === true ? 1 : x === false ? 0 : x)).join('~'));
  }
  if (page === 'sprite' || page === 'image') put('aba', state.imagem?.aba);
  return `#/p/${project}/${slugs[page]}` + (q.size ? '?' + q : '');
}
function syncAddress(push) {
  const next = addressOf();
  // Falhou antes da primeira leitura: o endereço pedido fica para a nova tentativa.
  if (next === address || (failed && address === null)) return;
  try {
    history[push ? 'pushState' : 'replaceState'](null, '', next);
  } catch {
    return;
  }
  address = next;
  if (project && page !== 'projects') sessionStorage.setItem(storage + 'ultimo', next);
}
// Devolve falso quando o endereço não diz onde abrir.
function openAddress(hash) {
  const old = /^#(2d|3d|audio|music|imagens|projetos|kanban)(?:\/(.*))?$/.exec(hash);
  const current = /^#\/p\/([a-z0-9][a-z0-9_-]{0,79})\/([a-z0-9]+)(?:\?(.*))?$/.exec(hash);
  pending = '';
  if (current && !ids.includes(current[1])) {
    page = 'projects';
    project = '';
    toast('O projeto ' + current[1] + ' não está disponível. Escolha outro.');
    return true;
  }
  if (old) {
    // O link antigo não diz o projeto. Sem um já escolhido nesta janela, a escolha é de quem abriu.
    pending = oldLinks[old[1]];
    if (!project) page = 'projects';
    else {
      page = pending;
      pending = '';
    }
    context();
    return true;
  }
  if (/^#\/projetos/.test(hash)) {
    page = 'projects';
    context();
    state.q = new URLSearchParams(hash.split('?')[1]).get('q') || '';
    return true;
  }
  if (!current || !pageOf[current[2]]) return false;
  project = current[1];
  page = pageOf[current[2]];
  context();
  const q = new URLSearchParams(current[3]);
  Object.assign(state, {
    q: q.get('q') || '',
    kind: known(kindSlugs, q.get('tipo')),
    source: known(sources, q.get('origem')) || 'own',
    format: q.get('formato') || '',
    category: q.get('categoria') || '',
    period: periodos[q.get('periodo')] ? q.get('periodo') : '',
    bytes: tamanhos[q.get('tamanho')] ? q.get('tamanho') : '',
    folder: q.get('pasta') || '',
    star: q.has('favoritos'),
    aux: q.has('auxiliares'),
    id: q.get('arquivo') || '',
    picked: q.has('arquivo'),
  });
  // Endereço sem filtro na primeira abertura: volta ao que estava em uso no outro dia.
  if (address === null && !current[3]) Object.assign(state, get('filtro.' + page, {}));
  if (['fx', 'rig'].includes(state.kind) && !q.get('origem')) Object.assign(state, { source: 'both', borrowed: true });
  if (area() === 'cube') state.modelo = modelFromAddress(q);
  if (state.id) opening = true;
  if (['sprite', 'image'].includes(page)) Object.assign(imageOptions(), { aba: ['visual', 'quadros', 'receita', 'gerar', 'arquivo'].find((x) => x === q.get('aba')) || '' });
  if (page === 'music') {
    state.som = { aba: ['ficha', 'camadas', 'gerar', 'partitura', 'arquivo'].find((x) => x === q.get('aba')) || '' };
    state.audioKind = ['musica', 'voz', 'efeito'].find((x) => x === q.get('som')) || '';
    state.tags = new Set((q.get('etiquetas') || '').split(',').filter(Boolean));
    // Endereço da mesa antiga: a chave é projeto/nome.
    state.wanted = (q.get('musica') || '').split('/').at(-1);
  }
  if (page === 'board') {
    const view = q.get('ver');
    state.quadro = { ...state.quadro, archived: view === 'arquivados', type: known(boardViews, view) };
  }
  // Os painéis antigos saíram: o endereço deles abre a peça na tela nova.
  if (q.get('painel') === 'imagens' && page === 'image') imageOptions().aba = 'gerar';
  return true;
}
// Só passam valores conhecidos. Os nomes de vista e de câmera do visualizador anterior continuam valendo.
function modelFromAddress(q) {
  const allowed = { camera: ['perspective', 'orthographic'], filtro: ['nearest', 'linear'], fundo: ['forja', 'neutro', 'claro', 'preto', 'nenhum'] };
  const visual = {};
  for (const part of (q.get('visual') || '').split('~')) {
    const [k, x] = part.split('.');
    if (allowed[k]?.includes(x)) visual[k] = x;
    else if (['luz', 'textura', 'malha', 'grade', 'eixos', 'osso', 'pivo'].includes(k) && /^[01]$/.test(x)) visual[k] = x === '1';
  }
  const orbit = (q.get('orbita') || '').split(',').map(Number);
  return {
    aba: ['animacoes', 'hierarquia', 'rig', 'textura', 'visual', 'medidas', 'gerar', 'arquivo'].find((x) => x === q.get('aba')) || '',
    vista: ['front', 'back', 'left', 'right', 'top', 'bottom'].find((x) => x === q.get('vista')) || '',
    variante: (q.get('variante') || '').slice(0, 80),
    visual,
    ...(orbit.length === 2 && orbit.every(Number.isFinite) && { orbita: orbit }),
  };
}
// Zoom, fundo, filtro e grade são de cada área e voltam depois de recarregar.
const imageOptions = () => (state.imagem ??= get('visao.' + page, {}));
function remember() {
  // A lista de arquivos guarda a própria posição enquanto rola.
  if (state && $('.scroll')) state.scroll = $('.scroll').scrollTop;
}
// Rascunhos ficam nesta aba até serem enviados ou descartados.
const draftKey = (key) => storage + 'rascunho.' + key;
const drafts = {
  read: (key) => {
    try {
      return JSON.parse(sessionStorage.getItem(draftKey(key)));
    } catch {
      return null;
    }
  },
  write: (key, value) => {
    try {
      sessionStorage.setItem(draftKey(key), JSON.stringify(value));
    } catch {}
  },
  clear: (key) => sessionStorage.removeItem(draftKey(key)),
};
let dirty = null; // { key, label } da área aberta fora de janela
function leave() {
  if (!dirty || !drafts.read(dirty.key)) return Promise.resolve(true);
  const { key, label } = dirty;
  openDialog(
    'Rascunho em ' + label,
    `<p>Há um texto que ainda não foi enviado em ${html(displayName(project))}.</p><div class="choices">${btn('leave:keep', 'check', 'Guardar e sair', undefined, 'primary')}${btn('leave:drop', 'close', 'Descartar')}${btn('leave:stay', 'back', 'Continuar aqui')}</div>`,
  );
  return new Promise((done) => {
    leave.done = (choice) => {
      leave.done = null;
      if (choice === 'drop') drafts.clear(key);
      if ($('#modal').open) $('#modal').close();
      done(choice === 'keep' || choice === 'drop');
    };
  });
}
// O servidor guarda o que está em curso, com o dono. Trocar de projeto ou recarregar não perde o resultado.
async function watchOperations() {
  if (!studio) return;
  clearTimeout(watchOperations.timer);
  try {
    const { items } = await fetch('/api/v1/operations').then((r) => r.json());
    for (const o of items)
      if (o.state !== 'running' && running.some((r) => r.id === o.id && r.state === 'running'))
        toast((o.state === 'done' ? 'Concluído' : 'Falhou') + ' · ' + operationName(o));
    running = items;
  } catch {}
  const count = running.filter((o) => o.state === 'running').length;
  const label = $('.ops span');
  if (label) label.textContent = 'Operações' + (count ? ' ' + count : '');
  if (count) watchOperations.timer = setTimeout(watchOperations, 2000);
}
const operationName = (o) => [displayName(o.project), { '2d': '2D', '3d': '3D', audio: 'Music', imagens: 'Imagens' }[o.engine] || o.engine, o.action, o.asset].filter(Boolean).join(' · ');
function record(text, owner = project) {
  op.unshift({ text, owner, time: new Date().toLocaleTimeString('pt-BR') });
  op = op.slice(0, 40);
}
function receive(data) {
  reading++;
  entries = data.entries.map((f, i) => ({ ...f, kind: f.kind || (f.support ? 'file' : classify(f)), index: i }));
  joinFormats();
}
// Relê sem bloquear a tela. Um painel ou uma janela aberta não é redesenhado por baixo de quem usa.
async function refreshQuietly() {
  try {
    const answer = await fetch('/api/library?apoio=1');
    if (!answer.ok) throw Error();
    receive(await answer.json());
    if ($('#modal').open) stale = true;
    else if (!busy && page !== 'board') {
      if ($('.scroll')) state.scroll = $('.scroll').scrollTop;
      redraw();
    }
  } catch {
    toast('A lista não foi atualizada. Use Atualizar catálogo.');
  }
}
// O servidor avisa o que mudou no acervo. Só a lista muda; o que está aberto fica como está, a não ser que o próprio arquivo mude.
let seenMark = null,
  version = '',
  late = false;
let online = true;
const liveText = () => (online ? 'Lista atualizada sozinha' : 'Sem contato com a Forja. Tentando de novo…');
function connection(on) {
  if (online === on) return;
  online = on;
  const el = $('.vivo');
  if (el) {
    el.textContent = liveText();
    el.classList.toggle('off', !on);
  }
  toast(on ? 'A Forja voltou a responder.' : 'A Forja parou de responder.');
}
async function watchChanges() {
  clearTimeout(watchChanges.timer);
  try {
    if (studio && !busy && !failed && !document.hidden) {
      const r = await fetch('/api/v1/changes' + (seenMark ? '?desde=' + seenMark : '')).then((x) => (x.ok ? x.json() : Promise.reject()));
      connection(true);
      if (version && r.version !== version) offerReload();
      version ||= r.version;
      const first = !seenMark;
      seenMark = r.mark;
      if (first) {
      } else if (r.all) await refreshQuietly();
      else if (r.changed.length || r.removed.length) applyChanges(r);
      else if (late) applyChanges({ changed: [], removed: [] });
    }
  } catch {
    connection(false);
  }
  watchChanges.timer = setTimeout(watchChanges, 2000);
}
function applyChanges({ changed, removed }) {
  const fresh = new Map(changed.map((f) => [f.path, f])), gone = (path) => removed.some((x) => path === x || path.startsWith(x + '/'));
  const same = (a, b) => a.mtime === b.mtime && a.size === b.size;
  let moved = late, open = late;
  const mine = (f) => state.source === 'all' || !f.project || f.project === project;
  const next = [];
  for (const f of entries) {
    const n = fresh.get(f.path);
    fresh.delete(f.path);
    if (n && !same(n, f)) {
      next.push({ ...n, kind: n.support ? 'file' : classify(n) });
      moved ||= mine(f);
      open ||= f.path === chosen?.path;
    } else if (gone(f.path)) {
      if (f.path === chosen?.path && state.picked) toast(`“${nameOf(f)}” saiu da biblioteca.`);
      moved ||= mine(f);
      open ||= f.path === chosen?.path;
    } else next.push(f);
  }
  for (const f of fresh.values()) {
    next.push({ ...f, kind: f.support ? 'file' : classify(f) });
    moved ||= mine(f);
  }
  if (!moved) return;
  entries = next.sort((a, b) => b.mtime - a.mtime || a.path.localeCompare(b.path));
  joinFormats();
  entries.forEach((f, i) => (f.index = i));
  reading++;
  const typing = document.activeElement?.closest?.('#main :is(input,select,textarea)');
  late = false;
  if (page === 'projects' || page === 'board') return void (stale = page !== 'projects');
  // Quem está digitando ou com uma janela aberta recebe a mudança depois.
  if ($('#modal').open || (open && typing)) return void (late = true);
  if ($('.scroll')) state.scroll = $('.scroll').scrollTop;
  if (open || !$('.files')) return redraw();
  const before = chosen?.path;
  filtered();
  chosen = items.find((f) => f.path === before);
  if (!chosen) return redraw();
  $('.counter').textContent = num(items.length) + ' arquivos';
  $('.files').outerHTML = filesSlot();
  mountList();
}
function offerReload() {
  if ($('#update')) return;
  const box = document.createElement('div');
  box.id = 'update';
  box.setAttribute('role', 'status');
  box.innerHTML = '<span>A Forja foi atualizada.</span><button type="button" class="primary">Recarregar</button>';
  box.querySelector('button').onclick = () => location.reload();
  document.body.append(box);
}
async function load(preferred) {
  if (busy) return;
  controller?.abort();
  busy = true;
  failed = false;
  $('#main').innerHTML = '<p role="status" class="empty">Lendo o catálogo local…</p>';
  try {
    const data = demo
      ? samples()
      : await fetch('/api/library?apoio=1').then((r) => {
          if (!r.ok) throw Error();
          return r.json();
        });
    if(!demo){
      const caps=await fetch('/api/capabilities').then(r=>r.ok?r.json():{}).catch(()=>({}))
      if(caps.editable===true){
        acervo=caps.acervo||''
        studio=await import(base+'operacoes.js')
        registry=await studio.projects()
        mode='Biblioteca local'
      } else {studio=null;registry=[];mode='Leitura'}
    }
    ids = studio?registry.filter(p=>p.state!=='archived').map(p=>p.projectId):data.ids
    receive(data);
    // Endereço válido vem primeiro, depois o último lugar desta aba. Sem nenhum, a escolha é de quem abriu.
    if (address === null) {
      const last = sessionStorage.getItem(storage + 'ultimo') || '';
      if (demo) project = ids[0];
      else if (/^#(?!\/)/.test(location.hash)) project = ids.find((id) => last.startsWith('#/p/' + id + '/')) || '';
      if (!openAddress(location.hash) && !demo && !(last && openAddress(last))) page = 'projects';
    }
    if (preferred) project = preferred;
    if (!ids.includes(project)) {
      project = '';
      page = 'projects';
    }
    record('Catálogo atualizado · ' + num(entries.length) + ' arquivos');
  } catch {
    failed = true;
    record('Erro de leitura');
  }
  busy = false;
  seenMark = null;
  await preparePlayer();
  if (page === 'music') await readSounds();
  render();
  watchChanges();
  watchSounds();
}
// Adapters get a snapshot of the owner. Late responses may never redirect writes.
function bindings() {
 const owner=project
 return {owner,page,drafts,saved:()=>{stale=true},leaveKey:(key,label)=>{dirty={key,label}},watchOperations,signal:controller.signal,entry:chosen,registry,entries,source:state.source,edit:canEdit()&&!foreign(chosen),
   toast,record,load,btn,html,icon,options,pretty,openDialog,empty,matches,displayName,
   reload:async(id)=>{if(owner===project)await load(id||owner)}
 }
}
// Algo novo foi salvo por um painel: o catálogo é relido ao voltar para os arquivos.
let stale = false;
function openDialog(title, body) {
  const el = $('#modal');
  el.innerHTML = `<div class="line"><h2 id="modalTitle">${html(title)}</h2>${btn('close', 'close', '', 'Fechar')}</div><div class="dialogBody">${body}</div>`;
  if (!el.open) el.showModal();
  el.querySelector('input,textarea,select')?.focus();
}
function viewOf(f) {
  return ['file', 'fx'].includes(f.kind) ? 'library' : f.kind;
}
async function change(next, id = project, file) {
  if (!(await leave())) return;
  remember();
  if(!id && next!=='projects'){toast('Escolha um projeto antes de continuar.');return}
  opening = false;
  more = false;
  document.body.classList.remove('focus', 'mobileInspect');
  if (id !== project) stopSound();
  project = id;
  page = next;
  if (pending && next === 'library') page = pending;
  pending = '';
  context();
  if (file) {
    Object.assign(state, {
      q: '',
      kind: '',
      category: '',
      folder: '',
      format: '',
      star: false,
      source: file.project ? 'own' : 'common',
      id: file.path,
      picked: true,
      aux: file.kind === 'file',
    });
    opening = true;
    hidden = false;
  }
  render(true);
  $('#main').focus({ preventScroll: true });
}
function render(push) {
  controller?.abort();
  controller = new AbortController();
  context();
  document.body.classList.toggle('collapsed', compact);
  document.title = nav[page] + ' · ' + (project && page !== 'projects' ? displayName(project) + ' · ' : '') + 'A Forja';
  $('#side').innerHTML =
    `<button class="brand" data-do="logo" title="Identidade visual" aria-label="A Forja · Identidade visual">${mark(logo)}<b>A Forja</b></button>
 <button class="switch" data-do="switch" title="Trocar projeto" aria-label="Trocar projeto"><i class="stamp">${html(project.slice(0, 2).toUpperCase()||'+')}</i><span><small>Projeto ativo</small><strong>${html(project?displayName(project):'Escolher projeto')}</strong></span>${icon('down')}</button>
 <nav>${Object.entries(nav)
   .map(
     ([k, v], i) =>
       (i === 2 ? '<small>Ferramentas</small>' : i === 6 ? '<small>Planejamento</small>' : '') +
       btn('nav:' + k, k, v, v, page === k ? 'active' : ''),
   )
   .join('')}</nav>
 <div class="spacer"></div>
 ${btn('help', 'info', 'Guia e atalhos')}${btn('compact', 'menu', 'Recolher barra', compact ? 'Expandir barra' : 'Recolher barra')}`;
  $('#side .active')?.setAttribute('aria-current', 'page');
  $('#bar').innerHTML =
    `${btn('menu', 'menu', '', 'Navegação', 'mobile')}<button data-do="switch" class="crumb">${html(project ? displayName(project) : 'Escolher projeto')}</button>${icon('next')}<h1>${nav[page]}</h1>
 <label class="search">${icon('search')}<input type="search" id="search" aria-label="Buscar nesta área" value="${html(state.q)}" placeholder="Buscar em ${nav[page]}"><kbd>/</kbd></label>
 <div class="spacer"></div><span class="mode">${demo ? 'Demonstração' : studio ? mode : 'Consulta'}</span>
 ${btn('refresh', 'reset', '', 'Atualizar catálogo')}${btn('ops', 'clock', 'Operações', 'Operações da sessão', 'ops')}`;
  redraw(push);
  watchOperations();
}
function matches(str) {
  const value = fold(str);
  return fold(state.q)
    .trim()
    .split(/\s+/)
    .every((t) => value.includes(t));
}
// Pacote do comum, ou pasta da peça no projeto.
let folders = [],
  tally = new Map();
function folderOf(f) {
  const segments = f.path.split('/').slice(0, -1);
  return segments.slice(0, f.project ? 6 : 2).join('/');
}
const dirOf = (f) => f.path.slice(0, f.path.lastIndexOf('/'));
const folderName = (path) => path.split('/').slice(path.startsWith('generated/') ? (state.source === 'all' ? 2 : 3) : 0).filter((s) => s !== 'assets').join(' / ');
// Pastas em árvore. Um degrau que só tem uma pasta dentro aparece junto dela.
const hasTree = () => tally.size > 1 || (tally.size === 1 && Boolean(state.q || state.folder));
function tree() {
  if (!get('pastas.' + page, false) || !hasTree()) return '';
  const root = { sub: new Map(), count: 0 }, skip = (path) => (path.startsWith('generated/') ? 3 : 0);
  for (const path of tally.keys()) {
    const parts = path.split('/');
    let node = root;
    root.count += tally.get(path);
    for (let i = skip(path); i < parts.length; i++) {
      if (!node.sub.has(parts[i])) node.sub.set(parts[i], { sub: new Map(), count: 0, path: parts.slice(0, i + 1).join('/'), name: parts[i] });
      node = node.sub.get(parts[i]);
      node.count += tally.get(path);
    }
  }
  // A busca abre os ramos para mostrar onde estão os resultados.
  if (state.q && state.searched !== state.q) state.closed = new Set();
  state.searched = state.q;
  const closed = state.closed || new Set();
  branches = [];
  const draw = (node, level) =>
    [...node.sub.values()]
      .sort((a, b) => a.name.localeCompare(b.name, 'pt-BR', { numeric: true }))
      .map((n) => {
        let name = n.name;
        while (n.sub.size === 1 && n.count === [...n.sub.values()][0].count) {
          n = [...n.sub.values()][0];
          name = name === 'assets' ? n.name : name + ' / ' + n.name;
        }
        const open = !closed.has(n.path), kids = n.sub.size > 0;
        if (kids) branches.push(n.path);
        return `<li><div class="ramo${state.folder === n.path ? ' on' : ''}" style="--nivel:${level}">${kids ? `<button type="button" data-do="${html('branch:' + n.path)}" class="dobra" aria-expanded="${open}" aria-label="${html((open ? 'Recolher ' : 'Abrir ') + name)}">${icon(open ? 'down' : 'next')}</button>` : '<i></i>'}<button type="button" data-do="${html('folder:' + n.path)}" aria-pressed="${state.folder === n.path}" title="${html(n.path)}"><span>${html(name)}</span><small>${num(n.count)}</small></button></div>${kids && open ? `<ul>${draw(n, level + 1)}</ul>` : ''}</li>`;
      })
      .join('');
  let body = draw(root, 0);
  if (!state.closed) {
    // Acervo grande começa recolhido.
    state.closed = closed;
    if (branches.length > 15) {
      for (const p of branches) closed.add(p);
      branches = [];
      body = draw(root, 0);
    }
  }
  const all = branches.length && branches.every((p) => closed.has(p));
  return `<nav class="arvore" aria-label="Pastas"><div class="linha"><button type="button" data-do="folder:" aria-pressed="${!state.folder}"><span>Todas as pastas</span><small>${num(root.count)}</small></button>${branches.length ? btn('branches', all ? 'plus' : 'minus', '', all ? 'Abrir todas as pastas' : 'Recolher todas as pastas') : ''}</div><ul>${body}</ul></nav>`;
}
let branches = [];
// Na Music cada música é uma peça só. As camadas e a partitura ficam dentro dela.
let sounds = { data: null, owner: '', mark: '', musicas: new Map(), partes: new Map() },
  music;
const songOf = (f) => (sounds.owner === project ? sounds.musicas.get(f.path) : undefined);
const described = new WeakMap();
function soundOf(f) {
  if (!described.has(f)) described.set(f, music.descrever(f, songOf(f)));
  return described.get(f);
}
const inMusic = (f) => Boolean(songOf(f)) || (f.kind === 'music' && !(sounds.owner === project && sounds.partes.has(f.path)) && !/^Sounds\/versilian_instrumentos\//.test(f.path));
async function readSounds() {
  if (!studio || !project) return false;
  const owner = project, all = state.source === 'all', data = await fetch('/api/audio' + (all ? '' : '?project=' + encodeURIComponent(owner))).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  if (!data || owner !== project) return false;
  const mark = owner + all + JSON.stringify([data.projetos, data.historico.map((r) => [r.id, r.estado, r.etapa])]);
  if (mark === sounds.mark) return false;
  sounds = { data, owner, all, mark, ...music.indexar(data) };
  for (const f of entries) described.delete(f);
  return true;
}
// Enquanto a Music está aberta, os selos e as etapas acompanham o gerador.
async function watchSounds() {
  clearTimeout(watchSounds.timer);
  if (page === 'music' && studio && !busy && !document.hidden && (await readSounds())) refreshSounds();
  watchSounds.timer = setTimeout(watchSounds, 2500);
}
function refreshSounds() {
  if (page !== 'music' || $('#modal').open) return void (stale = true);
  const before = chosen?.path;
  if (list?.el.clientHeight) state.scroll = list.el.scrollTop;
  // A música que só tinha partitura passa a ser o áudio gerado.
  if (!before || !musicViewer || !songOf(chosen) !== !musicViewer?.song || sounds.partes.has(before)) return redraw();
  filtered();
  chosen = items.find((f) => f.path === before);
  if (!chosen || !$('.files')) return redraw();
  $('.counter').textContent = num(items.length) + ' arquivos';
  $('.files').outerHTML = filesSlot();
  reading++;
  mountList();
  musicViewer.atualizar(songOf(chosen));
}
function tagBar() {
  if (page !== 'music' || !music) return '';
  // As etiquetas do projeto vêm primeiro.
  const count = new Map();
  for (const f of items) for (const t of soundOf(f).tags) count.set(t, (count.get(t) || 0) + (f.project ? 10000 : 1));
  const shown = [...new Set([...state.tags, ...[...count].sort((a, b) => b[1] - a[1]).map(([t]) => t)])].slice(0, 24);
  return `<div class="toolbar etiquetas" role="group" aria-label="Etiquetas">${shown.map((t) => `<button type="button" data-do="tag:${html(t)}" aria-pressed="${state.tags.has(t)}">${html(t)}</button>`).join('')}</div>`;
}
// Duração e dimensões vêm do índice, que já mediu os arquivos. Só são lidas quando alguém ordena por elas.
let measures = { reading: -1, map: new Map() };
const measured = () => ['duration', 'dimensions'].includes(state.sort);
async function readMeasures() {
  const now = reading;
  if (!studio || !measured() || measures.reading === now || measures.busy) return;
  measures.busy = true;
  const data = await fetch('/api/v1/medidas').then((r) => (r.ok ? r.json() : null)).catch(() => null);
  if (!data) {
    // O índice ainda está sendo feito: tenta de novo em pouco tempo.
    measures = { reading: -1, map: measures.map };
    toast('Medindo os arquivos. A ordem se ajusta sozinha em instantes.');
    return void setTimeout(readMeasures, 4000);
  }
  measures = { reading: now, map: new Map(Object.entries(data.itens)) };
  if (!measured() || page === 'projects' || page === 'board' || $('#modal').open) return;
  reading++;
  measures.reading = reading;
  const typing = document.activeElement?.closest?.('#main :is(input,select,textarea)')?.id;
  redraw();
  if (typing) $('#' + typing)?.focus();
}
// O índice guarda o tamanho do arquivo medido. Se ele mudou depois, a medida não vale mais.
function measureOf(f) {
  const m = measures.map.get(f.path);
  return m && m[0] === f.size ? { width: m[1], height: m[2], seconds: m[3] } : {};
}
function orderValue(f) {
  const by = state.sort;
  if (by === 'recent') return f.mtime;
  if (by === 'size') return f.size;
  if (by === 'format') return f.format;
  if (by === 'project') return f.project ? displayName(f.project) : '';
  if (by === 'duration') return (music && page === 'music' ? soundOf(f).segundos : 0) || measureOf(f).seconds;
  const { width, height } = measureOf(f);
  return width * height || undefined;
}
// Só aparece a ordem que faz sentido na área.
function orderChoices() {
  const sound = page === 'music' || (page === 'library' && ['', 'music'].includes(state.kind)), picture = ['sprite', 'image'].includes(page) || (page === 'library' && ['', 'sprite', 'image'].includes(state.kind));
  return Object.entries(ordens).filter(([k]) => (k !== 'duration' || (sound && !demo)) && (k !== 'dimensions' || (picture && !demo)) && (k !== 'project' || state.source !== 'own')).map(([k, v]) => [k, v[0]]);
}
function orderBar() {
  const [, , up, down] = ordens[state.sort], now = state.side === 1 ? up : down, other = state.side === 1 ? down : up;
  return `<span class="ordem"><label for="sort">Ordenar por</label><select id="sort">${options(orderChoices(), state.sort)}</select><button type="button" data-do="invert" title="Inverter a ordem: ${other}" aria-label="Ordem: ${now}. Inverter para ${other}"><b aria-hidden="true">${state.side === 1 ? '↑' : '↓'}</b><span>${now}</span></button></span>`;
}
// Cada filtro em uso vira uma etiqueta que sai com um clique.
const chips = { format: (v) => v.toUpperCase(), category: (v) => v, folder: folderName, period: (v) => periodos[v][0], bytes: (v) => tamanhos[v][0], star: () => 'Só favoritos', aux: () => 'Com auxiliares' };
function chipBar() {
  const on = Object.keys(chips).filter((k) => state[k]);
  return on.length ? `<div class="toolbar chips" role="group" aria-label="Filtros em uso">${on.map((k) => `<button type="button" data-do="unfilter:${k}" title="Tirar o filtro" aria-label="Tirar o filtro ${html(chips[k](state[k]))}">${html(chips[k](state[k]))}<b aria-hidden="true">×</b></button>`).join('')}${btn('unfilter', 'reset', 'Limpar', 'Limpar os filtros')}</div>` : '';
}
function filtered() {
  const scoped = entries.filter(
    (f) =>
      (state.source === 'all' || (f.project === project ? state.source !== 'common' : !f.project && state.source !== 'own')) &&
      (page === 'library'
        ? (state.aux || f.kind !== 'file') && (!state.kind || state.kind === f.kind || (state.kind === 'rig' && f.kind === 'cube' && f.category === 'Animations')) && (state.aux || !twins.has(f.path))
        : page === 'music' && music ? inMusic(f) && (!state.audioKind || soundOf(f).tipo === state.audioKind) && [...(state.tags ??= new Set())].every((t) => soundOf(f).tags.includes(t))
        : f.kind === page) &&
      (!state.star || starred.has(keyFor(f))) &&
      noPeriodo(f, state.period) &&
      naFaixa(f, state.bytes) &&
      matches(f.name + ' ' + f.path + ' ' + (f.category || '') + (f.clips ? ' ' + f.clips.join(' ').replaceAll('_', ' ') : '') + (page === 'music' && music ? ' ' + [soundOf(f).titulo, soundOf(f).busca, ...soundOf(f).tags].join(' ') : '')),
  );
  categories = [...new Set(scoped.map((f) => f.category).filter(Boolean))].sort();
  if (!categories.includes(state.category)) state.category = '';
  const typed = scoped.filter((f) => !state.category || f.category === state.category);
  folders = [...new Set(typed.map(folderOf))].sort((a, b) => a.localeCompare(b, 'pt-BR', { numeric: true }));
  // Uma pasta da árvore vale também para tudo o que está dentro dela.
  const inside = (path) => path === state.folder || path.startsWith(state.folder + '/');
  tally = new Map();
  for (const f of typed) tally.set(dirOf(f), (tally.get(dirOf(f)) || 0) + 1);
  if (![...tally.keys()].some(inside)) state.folder = '';
  const result = typed.filter((f) => !state.folder || inside(dirOf(f)));
  const formats = [...new Set(result.map((f) => f.format))].sort();
  if (!formats.includes(state.format)) state.format = '';
  items = result.filter((f) => !state.format || f.format === state.format);
  if (!orderChoices().some(([k]) => k === state.sort)) useOrder('recent');
  if (state.sort !== 'visual') items = ordenar(items, { por: state.sort, sentido: state.side, nome: nameOf, valor: orderValue });
  if (state.sort === 'visual') {
    const groups = new Map(),
      rank = new Map();
    const weight = (f) => (f.size > 2800000 ? (2800000 * 2800000) / f.size : f.size);
    items.sort((a, b) => weight(b) - weight(a));
    for (const f of items) {
      const folder = f.path.split('/').slice(0, -1).join('/');
      const count = groups.get(folder) || 0;
      groups.set(folder, count + 1);
      rank.set(
        f,
        (f.kind === 'image'
          ? 0
          : f.preview === 'image' && f.engine !== '3d'
            ? 1
            : f.kind === 'cube'
              ? 2
              : 3) *
          10000 +
          count * 100000,
      );
    }
    items.sort((a, b) => (rank.get(a) - rank.get(b)) * state.side);
  }
  return formats;
}
// Lista virtual: a barra de rolagem tem o tamanho de todos os itens, mas só as linhas perto da tela existem na página.
const spare = 3; // linhas prontas acima e abaixo
let list = null,
  reading = 0,
  modelTools;
const models = () => import('/model.js').then((m) => (modelTools = m));
const placeKey = () =>
  JSON.stringify([project, page, state.q, state.kind, state.source, state.format, state.category, state.folder, state.star, state.aux, state.period, state.bytes, state.sort, state.side]);
function mountList() {
  const slot = $('.files'),
    place = placeKey(),
    key = JSON.stringify([place, reading, items.length, state.list, cellSize()]);
  if (list?.key === key) {
    slot.replaceWith(list.el);
    for (const [index, tile] of list.tiles) {
      face(tile).setAttribute('aria-pressed', items[index] === chosen);
      const thumb = tile.querySelector('.thumb'),
        star = thumb.querySelector('.star'),
        on = starred.has(keyFor(items[index]));
      if (on && !star) thumb.insertAdjacentHTML('beforeend', starMark);
      if (!on) star?.remove();
    }
  } else {
    dropList();
    const el = slot,
      stop = new AbortController(),
      before = document.createElement('div'),
      after = document.createElement('div');
    before.className = after.className = 'gapfill';
    el.tabIndex = -1;
    el.append(before, after);
    list = { key, el, stop, before, after, tiles: new Map(), failed: new Set(), unit: 0 };
    el.addEventListener('scroll', () => {
      if (!el.clientHeight || !el.isConnected) return;
      state.scroll = el.scrollTop;
      fill();
    }, { signal: stop.signal, passive: true });
    const watch = new ResizeObserver(() => {
      if (!el.clientHeight || !el.isConnected) return;
      const size = el.clientWidth + 'x' + el.clientHeight;
      if (size === list.size) return;
      // Mudou a largura: a mesma peça continua no alto da tela.
      const first = list.unit ? Math.floor(state.scroll / list.unit) * list.cols : 0,
        inside = list.unit ? state.scroll % list.unit : 0,
        known = list.size;
      measure();
      if (known) state.scroll = Math.floor(first / list.cols) * list.unit + inside;
      fill(state.scroll);
      el.scrollTop = state.scroll;
      fill();
    });
    watch.observe(el);
    stop.signal.addEventListener('abort', () => watch.disconnect());
  }
  if (!list.el.clientHeight) return;
  if (!list.unit) measure();
  if (state.place !== place) {
    // Filtro, busca ou ordem nova volta ao topo. Um endereço com arquivo abre nele.
    const index = state.picked ? items.indexOf(chosen) : 0;
    state.scroll = index > 0 ? Math.max(0, Math.floor(index / list.cols) * list.unit - list.el.clientHeight / 3) : 0;
  }
  if (state.anchor !== undefined) {
    // Trocou grade por lista: a peça aberta, ou a primeira que estava à vista, continua à vista.
    const top = Math.floor(state.anchor / list.cols) * list.unit;
    state.scroll = Math.max(0, items[state.anchor] === chosen ? top - (list.el.clientHeight - list.unit) / 2 : top);
    delete state.anchor;
  }
  state.place = place;
  fill(state.scroll);
  list.el.scrollTop = state.scroll;
  fill();
}
function dropList() {
  if (!list) return;
  list.stop.abort();
  for (const tile of list.tiles.values()) tile.stop.abort();
  list = null;
}
function measure() {
  const { el, tiles } = list;
  const sample = tiles.values().next().value || el.insertBefore(makeTile(0, false), list.after);
  const grid = el.classList.contains('tiles'),
    css = getComputedStyle(el);
  const gap = grid ? parseFloat(css.rowGap) || 0 : 0;
  list.cols = grid ? css.gridTemplateColumns.split(' ').length : 1;
  list.gap = gap;
  list.unit = sample.getBoundingClientRect().height + gap;
  list.size = el.clientWidth + 'x' + el.clientHeight;
  if (![...tiles.values()].includes(sample)) sample.remove();
}
function makeTile(index, live = true) {
  const box = document.createElement('template'),
    f = items[index];
  box.innerHTML = tile(f).trim();
  const node = box.content.firstElementChild;
  node.stop = new AbortController();
  if (live) loadThumb(node, f);
  return node;
}
function loadThumb(node, f) {
  const signal = node.stop.signal,
    fail = () => {
      if (signal.aborted) return;
      node.dataset.failed = '';
      const symbol = node.querySelector('.symbol small');
      if (symbol) symbol.textContent = 'Prévia falhou';
      list?.failed.add(f.path);
      showRange();
    };
  const image = node.querySelector('.thumb img');
  if (image) return image.addEventListener('error', fail, { signal, once: true });
  if (demo || f.kind !== 'cube') return;
  // Quem passa rolando rápido não entra na fila.
  const wait = setTimeout(async () => {
    try {
      const src = await (await models()).modelThumbnail(f.url + '?v=' + f.mtime, signal);
      if (signal.aborted) return;
      if (!src) return fail();
      const img = new Image();
      img.alt = '';
      img.src = src;
      node.querySelector('.symbol')?.replaceWith(img);
    } catch {
      fail();
    }
  }, 90);
  signal.addEventListener('abort', () => clearTimeout(wait), { once: true });
}
function fill(top = list.el.scrollTop) {
  const { el, tiles, before, after, unit, cols, gap } = list;
  if (!el.clientHeight || !unit) return;
  const rows = Math.ceil(items.length / cols);
  const last = Math.min(rows, Math.ceil((top + el.clientHeight) / unit) + spare);
  const first = Math.max(0, Math.min(Math.floor(top / unit) - spare, last - 1));
  const from = first * cols,
    to = Math.min(items.length, last * cols);
  for (const [index, node] of tiles)
    if (index < from || index >= to) {
      // O foco espera na lista e volta para a peça quando ela reaparece.
      if (node.contains(document.activeElement)) {
        list.waiting = index;
        el.focus({ preventScroll: true });
      }
      node.stop.abort();
      node.remove();
      tiles.delete(index);
    }
  const space = (node, count) => {
    node.style.height = Math.max(0, count * unit - gap) + 'px';
    node.hidden = !count;
  };
  space(before, first);
  space(after, rows - last);
  let next = before.nextSibling;
  for (let index = from; index < to; index++) {
    let node = tiles.get(index);
    if (node && node === next) {
      next = next.nextSibling;
      continue;
    }
    if (!node) tiles.set(index, (node = makeTile(index)));
    el.insertBefore(node, next);
  }
  if (document.activeElement === el && tiles.has(list.waiting)) face(tiles.get(list.waiting)).focus({ preventScroll: true });
  showRange();
}
function showRange() {
  const label = $('.range');
  if (!label || !list?.unit) return;
  const { el, unit, cols } = list,
    first = Math.floor((el.scrollTop + unit / 2) / unit) * cols + 1,
    last = Math.min(items.length, Math.floor((el.scrollTop + el.clientHeight) / unit) * cols),
    end = el.scrollTop + el.clientHeight >= el.scrollHeight - 2;
  label.textContent = end && items.length > last - first + 1
    ? `Fim da lista · ${num(items.length)} arquivos`
    : `${num(first)}–${num(end ? items.length : Math.max(first, last))} de ${num(items.length)}`;
  const again = $('[data-do=thumbs]');
  if (again) again.hidden = !list.failed.size;
}
function anchorHere() {
  if (!list?.unit) return;
  const { el, unit, cols } = list, open = items.indexOf(chosen), top = Math.floor(open / cols) * unit;
  state.anchor = state.picked && top + unit > el.scrollTop && top < el.scrollTop + el.clientHeight ? open : Math.floor((el.scrollTop + unit / 2) / unit) * cols;
}
function reveal(index) {
  if (!list?.unit) return;
  const { el, unit, cols } = list,
    top = Math.floor(index / cols) * unit;
  if (top < el.scrollTop) el.scrollTop = top;
  else if (top + unit + 14 > el.scrollTop + el.clientHeight) el.scrollTop = top + unit + 14 - el.clientHeight;
  state.scroll = el.scrollTop;
  fill();
}
function redraw(push) {
  dirty = null;
  draw();
  syncAddress(push);
  if ($('.scroll') && state.scroll) $('.scroll').scrollTop = state.scroll;
}
function draw() {
  controller?.abort();
  controller = new AbortController();
  if (stale && !busy && page !== 'board') {
    stale = false;
    refreshQuietly();
  }
  const main = $('#main');
  if (failed) {
    main.innerHTML = empty(
      'Catálogo indisponível',
      'Verifique o servidor local e tente novamente.',
      btn('refresh', 'reset', 'Tentar novamente'),
    );
    return;
  }
  if (page === 'projects') {
    main.innerHTML = studio ? studio.projectTable(bindings(), registry) + footer(): projectsPage();
    return;
  }
  if (page === 'board' && studio) {
    main.innerHTML = '<div id="quadro" class="kb"></div>' + footer();
    return void mountBoard($('#quadro'), bindings());
  }
  if (page === 'board') {
    main.innerHTML = boardPage();
    return;
  }
  const formats = filtered(),
    lib = area() === 'library';
  if (state.kind === 'rig') readClips();
  save('filtro.' + page, { kind: state.kind, category: state.category, source: state.source });
  if (page === 'music') {
    if (state.wanted) state.id = items.find((f) => songOf(f)?.nome === state.wanted)?.path || state.id;
    if (sounds.owner === project) state.wanted = '';
    state.id = (sounds.owner === project && sounds.partes.get(state.id)) || state.id;
  }
  const ix = items.findIndex((f) => f.path === state.id);
  chosen = items[Math.max(0, ix)];
  state.id = chosen?.path || '';
  const group = page === 'library'
    ? `<div class="kinds">${[['', 'Todos'], ...Object.entries(labels).filter(([k]) => k !== 'file' || state.aux)].map(([k, v]) => btn('kind:' + k, '', v, v, state.kind === k ? 'on' : '')).join('')}</div>`
    : page === 'music' && music
      ? `<div class="kinds">${[['', 'Tudo'], ...Object.entries(music.tipos)].map(([k, v]) => btn('som:' + k, '', v, v, (state.audioKind || '') === k ? 'on' : '')).join('')}</div>`
      : '';
  const tools = `<div class="toolbar">${group}
 <select aria-label="Origem" id="source">${options(
   [
     ['own', 'Projeto'],
     ['both', 'Projeto + comuns'],
     ['common', 'Só comuns'],
     ...(ids.length > 1 ? [['all', 'Todos os projetos']] : []),
   ],
   state.source,
 )}</select>
 ${btn('filters', 'filter', 'Filtros', 'Filtros', more || state.tags?.size || Object.keys(chips).some((k) => state[k]) ? 'on' : '')}
 ${orderBar()}
 ${hasTree() ? btn('folders', 'projects', '', 'Pastas', get('pastas.' + page, false) ? 'on' : '') : ''}
 ${btn('starOnly', 'star', '', 'Só favoritos', state.star ? 'on' : '')}
 <span class="spacer"></span><small class="counter" role="status">${num(items.length)} arquivos</small>
 ${btn('grid', 'library', '', 'Grade', !state.list ? 'on' : '') + btn('list', 'list', '', 'Lista', state.list ? 'on' : '')}
 ${page === 'image' && !studio ? btn('estimate', 'spark', 'Simular', 'Simular pedido sem cobrança', 'primary') : ''}
 ${btn('inspect', 'layers', '', 'Alternar inspetor', hidden ? '' : 'on')}</div>
 ${
   more
     ? `<div class="toolbar filters"><select id="format" aria-label="Formato">${options([['', 'Todos os formatos'], ...formats.map((x) => [x, x.toUpperCase()])], state.format)}</select>
 ${categories.length ? `<select id="category" aria-label="Categoria">${options([['', 'Todas as categorias'], ...categories.map((x) => [x, x])], state.category)}</select>` : ''}
 ${folders.length > 1 ? `<select id="folder" aria-label="Pasta">${options([['', 'Todas as pastas'], ...[...new Set([...folders, state.folder])].filter(Boolean).map((x) => [x, folderName(x)])], state.folder)}</select>` : ''}
 <select id="period" aria-label="Alterado em">${options([['', 'Qualquer data'], ...Object.entries(periodos).map(([k, v]) => [k, v[0]])], state.period)}</select>
 <select id="bytes" aria-label="Tamanho do arquivo">${options([['', 'Qualquer tamanho'], ...Object.entries(tamanhos).map(([k, v]) => [k, v[0]])], state.bytes)}</select>
 ${state.list ? '' : `<select id="cell" aria-label="Tamanho das miniaturas">${options([['p', 'Miniaturas pequenas'], ['m', 'Miniaturas médias'], ['g', 'Miniaturas grandes']], cellSize())}</select>`}
 ${page === 'library' ? `<label><input id="aux" type="checkbox" ${state.aux ? 'checked' : ''}> Auxiliares</label>` : ''}</div>`
     : ''
 }${more || state.tags?.size ? tagBar() : ''}${chipBar()}`;
  main.innerHTML =
    tools +
    (studio ? studio.toolbar(bindings()):'')+
    (chosen
      ? `<div class="panes ${lib ? 'lib' : 'editor'} ${hidden ? 'noins' : ''} ${opening ? 'opening' : ''}">
 <section class="collection" aria-label="Arquivos">${tree()}${filesSlot()}
 <div class="pager"><span class="range">${num(items.length)} arquivos</span>${btn('thumbs', 'reset', 'Tentar prévias de novo')}</div></section>
 ${lib ? '' : `<div class="divisor" role="separator" tabindex="0" aria-orientation="vertical" aria-label="Largura da lista" title="Arraste para mudar a largura. Dois cliques voltam ao padrão"></div>` + stage(chosen)}${!hidden ? inspector(chosen, lib) : ''}</div>`
      : page === 'image' && canEdit() && !demo ? emptyGallery() : empty(
          'Nenhum arquivo encontrado',
          'Tente outra origem ou remova os filtros desta área.',
          btn('clear', 'reset', 'Limpar filtros') + btn('common', 'layers', 'Ver comuns'),
        )) +
    footer();
  if (page === 'cube' && studio) pendingModels();
  readMeasures();
  if (page === 'music' && (sounds.owner !== project || sounds.all !== (state.source === 'all'))) watchSounds();
  if (!chosen) {
    if ($('.painel') && page === 'image') mountRequest($('.painel'), controller.signal);
    return dropList();
  }
  $('[data-do=thumbs]').hidden = true;
  if (!lib) mountDivider();
  mountList();
  attachPreview(chosen, controller.signal);
}
async function pendingModels() {
  const { signal } = controller, { semModelo } = await import(base + 'paineis3d.js'), ids = await semModelo(project, entries);
  if (signal.aborted || !ids.length) return;
  const note = document.createElement('details');
  note.className = 'semModelo';
  note.innerHTML = `<summary>${num(ids.length)} ${ids.length === 1 ? 'peça ainda sem modelo' : 'peças ainda sem modelo'}</summary><p class="nota">Estão no registro do projeto, mas falta gerar. Abra uma para rodar a etapa Modelo.</p>${ids.map((id) => btn('lab:job:' + id, 'cube', id, 'Gerar ' + id, 'wide')).join('')}`;
  ($('.collection') || $('#main .empty'))?.append(note);
}
const cellSize = () => get('miniatura.' + page, 'm');
const filesSlot = () => `<div class="files ${state.list ? 'rows' : 'tiles cel-' + cellSize()}"></div>`;
// A largura da coluna é de cada área e de cada modo. A grade começa mais larga.
function mountDivider() {
  const panes = $('.panes'), column = $('.editor .collection'), bar = $('.divisor'), key = 'largura.' + area() + (state.list ? '.lista' : '.grade');
  const limit = (px) => Math.round(Math.max(190, Math.min(px, panes.clientWidth - (hidden ? 0 : ($('.inspect')?.offsetWidth || 0)) - 300)));
  const apply = (px) => {
    column.style.flexBasis = px ? limit(px) + 'px' : '';
    bar.setAttribute('aria-valuenow', column.offsetWidth);
  };
  panes.classList.toggle('emGrade', !state.list);
  apply(get(key, 0));
  bar.onpointerdown = (e) => {
    e.preventDefault();
    bar.setPointerCapture(e.pointerId);
    const start = e.clientX - column.offsetWidth;
    bar.onpointermove = (m) => apply(m.clientX - start);
    bar.onpointerup = bar.onpointercancel = () => {
      bar.onpointermove = bar.onpointerup = bar.onpointercancel = null;
      save(key, column.offsetWidth);
    };
  };
  bar.ondblclick = () => {
    save(key, 0);
    apply(0);
  };
  bar.onkeydown = (e) => {
    const step = { ArrowLeft: -24, ArrowRight: 24 }[e.key];
    if (!step) return;
    e.preventDefault();
    apply(column.offsetWidth + step);
    save(key, column.offsetWidth);
  };
}
// Sem imagem na lista, o pedido continua à mão no inspetor.
function emptyGallery() {
  const none = !entries.some((f) => f.project === project && f.kind === 'image');
  return `<div class="panes editor semImagem ${hidden ? 'noins' : ''}"><section class="stage">${empty(none ? 'Nenhuma imagem neste projeto ainda' : 'Nenhum arquivo encontrado', none ? 'Descreva a primeira no inspetor. O arquivo já nasce salvo aqui.' : 'Tente outra origem ou remova os filtros desta área.', none ? '' : btn('clear', 'reset', 'Limpar filtros'))}</section>${hidden ? '' : `<section class="inspect"><div class="toolbar"><b>Gerar imagem</b><span class="spacer"></span>${btn('hide', 'close', '', 'Fechar inspetor')}</div><div class="details painel"></div></section>`}</div>`;
}
// O que o pedido de imagem precisa da área. `vigente` evita que uma resposta tardia cubra outra aba.
function requestContext(f, signal, current = () => true) {
  const owner = project;
  return {
    owner, entry: f, signal, toast, record, drafts, copiar: copyText, edit: canEdit(), vigente: current, pedir: studio.request,
    enviar: (path, input) => studio.write(path, input),
    pronta: async (path, from) => {
      if (project === from && page === 'image') Object.assign(state, { id: path, picked: true, scroll: 0, q: '', format: '', folder: '', star: false, source: state.source === 'common' ? 'own' : state.source });
      await refreshQuietly();
    },
  };
}
async function mountRequest(body, signal) {
  const { painelGerar } = await import(base + 'pedido.js');
  if (!signal.aborted) painelGerar({ corpo: body, ctx: requestContext(null, signal) });
}
function empty(title, copy, actions = '') {
  return `<div class="empty">${icon('search')}<h2>${html(title)}</h2><p>${html(copy)}</p><div>${actions}</div></div>`;
}
function footer() {
  if(studio)return `<footer><i></i>Destino · ${html(project&&page!=='projects'?displayName(project):'escolha um projeto')}<span class="vivo ${online?'':'off'}" role="status">${liveText()}</span><span class="spacer"></span>${html(mode)}</footer>`
  return `<footer><i></i>${demo ? 'Exemplos fictícios' : 'Acervo local'}<span> / </span>${html(project)}<span class="spacer"></span>${page === 'board' ? 'Rascunho neste navegador' : 'Consulta'} · ${demo ? 'Sem serviços' : 'Sem escrita no acervo'}</footer>`;
}
function nameOf(f) {
  if (page === 'music' && music && f.project && songOf(f)) return soundOf(f).titulo;
  return /^(model\.bbmodel|texture.*\.png)$/i.test(f.name)
    ? f.path.split('/').at(-2) + ' · ' + f.name
    : f.name;
}
function poster(f) {
  if (f.art) return art(f.art);
  if (f.preview === 'image') return `<img decoding="async" src="${html(f.url)}" alt="">`;
  const ready = f.kind === 'cube' && modelTools?.readyThumbnail(f.url + '?v=' + f.mtime);
  if (ready) return `<img src="${ready}" alt="">`;
  if (music && songOf(f)) return music.capa(f.path);
  if (f.kind === 'music') return `<div class="symbol musicIcon">${icon('music')}</div>`;
  return `<div class="symbol">${icon(f.kind)}<small>${html(f.format.toUpperCase())}</small></div>`;
}
function wave(seed) {
  return `<div class="wave" aria-hidden="true">${series(70, (i) => `<i style="height:${9 + 80 * jitter(i + seed) * Math.abs(Math.sin(i / 10))}%"></i>`)}</div>`;
}
const starMark = `<span class="star">${icon('star')}</span>`;
const smallText = (f, length) => (!f.project ? 'Comum · ' : state.source === 'all' ? displayName(f.project) + ' · ' : '') + f.format.toUpperCase() + ' · ' + (length ? Math.floor(length / 60) + ':' + String(Math.floor(length % 60)).padStart(2, '0') : f.clips && state.kind === 'rig' ? num(f.clips.length) + (f.clips.length === 1 ? ' clipe' : ' clipes') : size(f.size)) + orderNote(f);
// Mostra na peça o dado que está mandando na ordem.
function orderNote(f) {
  if (state.sort === 'recent') return ' · ' + new Date(f.mtime).toLocaleDateString('pt-BR');
  const { width, height, seconds } = measured() ? measureOf(f) : {};
  if (state.sort === 'dimensions') return width ? ` · ${width} × ${height}` : '';
  return state.sort === 'duration' && seconds && page !== 'music' ? ' · ' + clock(seconds) : '';
}
const clock = (s) => (s < 10 ? s.toFixed(1).replace('.', ',') + ' s' : Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0'));
const playable = (f) => !demo && music && f.preview === 'audio';
function tile(f) {
  const song = music && page === 'music' ? songOf(f) : null, seal = song && music.selo(song), length = song && soundOf(f).segundos;
  const face = `<button data-do="pick:${f.index}" title="${html(f.path)}" aria-pressed="${f === chosen}" class="tile">
 <div class="thumb">${poster(f)}${starred.has(keyFor(f)) ? starMark : ''}</div>
 <div class="caption"><strong>${html(nameOf(f))}</strong><small>${html(smallText(f, length))}</small>${seal ? `<em class="selo ${seal[0]}">${html(seal[1])}</em>` : ''}</div></button>`;
  if (!playable(f)) return face;
  const on = player?.chave === f.path && player.tocando;
  return `<div class="par">${face}${btn('play:' + f.index, on ? 'pause' : 'play', '', (on ? 'Pausar ' : 'Tocar ') + nameOf(f), 'tocar')}</div>`;
}
const face = (node) => (node.matches('.tile') ? node : node.querySelector('.tile'));
const isPicture = (f) => f.preview === 'image' || f.preview === 'tga';
function preview(f) {
  if (!demo && isPicture(f)) return '<div id="imagem"></div>';
  if (!demo && f.kind === 'fx') return '<div id="efeito"></div>';
  if (!demo && f.kind === 'cube')
    return '<div id="model"></div>';
  if (f.kind === 'music' || page === 'music')
    return demo ? `<div class="player">${wave(f.index)}<p>Prévia silenciosa · demonstração</p></div>` : '<div id="music"></div>';
  return poster(f);
}
function stage(f) {
  return `<section class="stage"><div class="toolbar">${btn('return', 'back', '', 'Voltar à lista', 'mobile')}${icon(area())}<strong>${html(nameOf(f))}</strong><span class="spacer"></span>
 ${['sprite', 'image'].includes(page) ? btn('minus', 'minus', '', 'Reduzir') + btn('zoom', '', '100%', 'Ajustar à janela') + btn('plus', 'plus', '', 'Ampliar') + btn('checker', 'sprite', '', 'Trocar o fundo') : ''}
 ${area() === 'cube' && !demo ? btn('frame3d', 'alvo', '', 'Enquadrar o modelo') + btn('shot3d', 'camera', '', 'Baixar imagem do modelo') : ''}${btn('expand', 'expand', '', 'Alternar foco')}</div>
 <div class="viewport ${state.grid ? 'checker' : ''}" style="--zoom:${state.zoom}">${preview(f)}</div>
 <div class="stagefoot">${demo ? 'Ilustração de exemplo' : { cube: 'Arraste para orbitar · Roda para aproximar' }[area()] || ''}</div></section>`;
}
function inspector(f, lib) {
  const field = (k, v) => `<dt>${k}</dt><dd>${html(v)}</dd>`;
  return `<section class="inspect"><div class="toolbar"><b>Inspetor</b><span class="spacer"></span>${btn('favorite', 'star', '', 'Favoritar', starred.has(keyFor(f)) ? 'on' : '')}${btn('hide', 'close', '', 'Fechar inspetor')}</div>
 ${lib ? `<div class="big">${preview(f)}</div>` : ''}
 ${lib && (['cube', 'music', 'fx'].includes(f.kind) || isPicture(f)) && !demo ? '<div class="stagefoot" id="miniTempo"></div>' : ''}
 ${['cube', 'sprite', 'image', 'music', 'fx'].includes(area()) && !demo ? '<div class="abas" role="tablist" aria-label="Partes do inspetor"></div><div class="details painel" role="tabpanel"></div>' : ''}
 <div class="details" id="ficha"><h2>${html(nameOf(f))}</h2><div class="sub">${html(labels[f.kind])} · ${pretty(f.project)}</div>
 ${lib && isPicture(f) && !demo ? `<div class="actions">${btn('backdrop', 'layers', 'Trocar fundo')}${btn('repeat', 'reset', 'Repetir textura')}</div>` : ''}
 ${f.kind === 'fx' ? (lib ? btn('kind:fx:' + f.index, 'arrow', 'Abrir em FX', undefined, 'primary wide') : '') : page === 'library' && f.kind !== 'file' ? btn('open', 'arrow', 'Abrir em ' + nav[f.kind], undefined, 'primary wide') : ''}
 ${foreign(f) ? btn('home', 'arrow', 'Abrir no projeto ' + displayName(f.project), undefined, 'wide') : ''}
 <h3>Propriedades</h3><dl>${field('Formato', f.format.toUpperCase())}${field('Tamanho', size(f.size))}${field('Origem', pretty(f.project))}${field('Alterado em', new Date(f.mtime).toLocaleDateString('pt-BR'))}</dl>
 <div id="meta"></div><h3>Caminho</h3><code>${html(f.path)}</code>
 <div class="actions">${btn('copy', 'file', 'Copiar caminho')}${acervo ? btn('copyDisk', 'file', 'Copiar caminho do disco') : ''}${demo ? '' : `<a class="btn" download href="${html(f.url)}?download=1">Baixar</a>`}</div>
 ${related(f)}
 ${page !== 'library' ? btn('locate', 'library', 'Ver na Biblioteca') : ''}
 </div></section>`;
}
async function attachPreview(f, signal) {
  if (demo) return;
  const picture = $('#imagem');
  viewer2d = null;
  if (picture) mountPicture(picture, f, signal);
  const sound = $('#music');
  musicViewer = null;
  if (sound) mountMusic(sound, f, signal);
  const effect = $('#efeito');
  effectViewer = null;
  if (effect) mountEffect(effect, f, signal);
  const model = $('#model');
  if (model) mountModel(model, f, signal);
  const meta = $('#meta') || document.createElement('div');
  if (!model && !meta.isConnected) return;
  try {
    const r = await fetch('/api/metadata?' + new URLSearchParams({ path: f.path }), { signal });
    if (!r.ok) throw Error();
    const m = await r.json();
    meta.innerHTML =
      '<dl>' +
      Object.entries({
        Largura: m.width,
        Altura: m.height,
        Malhas: m.meshes,
        Materiais: m.materials,
        Clipes: m.clips?.length,
        Hz: m.sampleRate,
        Canais: { 1: 'Mono', 2: 'Estéreo' }[m.channels] || m.channels,
        Voz: f.category === 'Voices' ? /^.+?_\d+_([\w-]+)$/.exec(f.name.replace(/\.[^.]+$/, ''))?.[1] : null,
        Bits: m.bitDepth,
        Duração: m.duration === undefined ? null : m.duration.toFixed(1).replace('.', ',') + ' s',
        Quadros: f.columns ? f.columns * f.rows + ' em ' + f.columns + ' × ' + f.rows : null,
        Recurso: m.godotType,
      })
        .filter(([, v]) => v != null)
        .map(([k, v]) => `<dt>${k}</dt><dd>${html(v)}</dd>`)
        .join('') +
      '</dl>' +
      (m.references?.length ? `<details><summary>Dependências</summary><ul>${m.references.map((path) => `<li>${html(path)}</li>`).join('')}</ul></details>` : '') +
      (m.text ? `<details><summary>Prévia do texto</summary><pre>${html(m.text)}</pre>${m.truncated ? '<p class="nota">Só o começo aparece aqui. Baixe o arquivo para ler tudo.</p>' : ''}</details>` : '');
  } catch {
    if (!signal.aborted) meta.textContent = 'Sem metadados disponíveis.';
  }
}
// A cena continua viva entre um desenho e outro da tela. Aqui só entram as opções desta área.
let musicViewer, player;
// Uma faixa por música, com as camadas dela quando existirem.
function trackOf(f) {
  const song = songOf(f), about = soundOf(f), stamp = (url, mark) => url + '?v=' + Math.round(mark);
  return { chave: f.path, titulo: about.titulo, detalhe: [f.project ? displayName(f.project) : 'Acervo comum', ...about.tags.slice(0, 2)].join(' · '), tipo: about.tipo, url: stamp(f.url, f.mtime), camadas: song?.camadas.map((c) => ({ nome: c.nome, url: stamp(c.url, song.feito) })) || [] };
}
const playSound = (f) => player.tocar(trackOf(f), items.includes(f) ? items.filter(playable).slice(0, 2000).map(trackOf) : [trackOf(f)]);
function stopSound() {
  if (player?.chave) player.parar();
}
async function preparePlayer() {
  if (player || demo) return;
  music = await import(base + 'musica.js');
  const { criarTocador } = await import(base + 'tocador.js');
  let last = '';
  player = criarTocador({
    raiz: $('#tocador'), icon, aviso: toast, volume: get('volume', 1), guardarVolume: (v) => save('volume', v),
    capa: (t) => (sounds.musicas.has(t.chave) ? music.capa(t.chave) : icon('music')),
    abrir: (t) => {
      const f = entries.find((e) => e.path === t.chave);
      if (f) change('music', project, f);
    },
  });
  player.ouvir((p) => {
    const now = p.chave + p.tocando;
    if (now === last) return;
    last = now;
    for (const b of document.querySelectorAll('.par .tocar')) {
      const f = entries[b.dataset.do.slice(5)], on = f?.path === p.chave && p.tocando;
      b.innerHTML = icon(on ? 'pause' : 'play');
      b.title = (on ? 'Pausar ' : 'Tocar ') + (f ? nameOf(f) : '');
      b.setAttribute('aria-label', b.title);
      b.classList.toggle('on', f?.path === p.chave);
    }
  });
}
async function mountMusic(target, f, signal) {
  const lib = page === 'library';
  await preparePlayer();
  if (signal.aborted) return;
  const song = songOf(f);
  const viewer = await music.montarMusica({
    alvo: target, pe: lib ? $('#miniTempo') : $('.stagefoot'), abas: $('.abas'), corpo: lib ? null : $('.painel'), opcoes: (state.som ??= {}),
    ctx: {
      entry: f, musica: lib ? undefined : song, signal, icon, toast, tocador: player, tocar: playSound, owner: project, edit: canEdit() && !foreign(f), arquivo: $('#ficha'), record,
      guardar: () => syncAddress(false), copiar: copyText, comando: (command) => studio.command(command, watchOperations), nova: () => studio.action('job', '', bindings()),
      reler: async () => {
        await refreshQuietly();
        await readSounds();
        refreshSounds();
      },
    },
  });
  if (!signal.aborted) musicViewer = Object.assign(viewer, { song });
}
let viewer2d;
async function mountPicture(target, f, signal) {
  const lib = page === 'library', { montar2d } = await import(base + 'bancada2d.js');
  const request = studio && page === 'image' && !foreign(f) ? await import(base + 'pedido.js') : null;
  if (signal.aborted) return;
  const opcoes = lib ? (state.imagem ??= { fundo: 'escuro' }) : imageOptions();
  const viewer = await montar2d({
    alvo: target, pe: lib ? $('#miniTempo') : $('.stagefoot'), barra: lib ? null : $('.stage .toolbar'), abas: $('.abas'), corpo: lib ? null : $('.painel'), opcoes,
    ctx: {
      entry: f, entries, signal, icon, toast, owner: project, nome: nameOf(f), edit: canEdit() && !foreign(f), arquivo: $('#ficha'), record, gerador: Boolean(studio) && page === 'sprite',
      pedido: request && { ...request, para: (tab, o) => requestContext(f, signal, () => o.aba === tab) },
      guardar: () => {
        if (lib) return;
        const { zoom, fundo, filtro, repetir, grade, passo, ciclo } = opcoes;
        save('visao.' + page, { zoom, fundo, filtro, repetir, grade, passo, ciclo });
        syncAddress(false);
      },
      copiar: copyText, reler: refreshQuietly, comando: (command) => studio.command(command, watchOperations), origem: (engine) => studio.origem(engine),
    },
  });
  if (!signal.aborted) viewer2d = viewer;
}
async function copyText(text, note = 'Copiado') {
  try {
    await navigator.clipboard.writeText(text);
    toast(note);
  } catch {
    openDialog('Copiar', '<input readonly aria-label="Texto para copiar" value="' + html(text) + '">');
    $('#modal input').select();
  }
}
let effectViewer;
async function mountEffect(target, f, signal) {
  const lib = area() === 'library', { montarEfeito } = await import(base + 'efeito.js');
  if (signal.aborted) return;
  const viewer = await montarEfeito({ alvo: target, pe: lib ? $('#miniTempo') : $('.stagefoot'), abas: $('.abas'), corpo: lib ? null : $('.painel'), opcoes: (state.efeito ??= {}), ctx: { entry: f, entries, signal, icon } });
  if (!signal.aborted) effectViewer = viewer;
}
// Os nomes dos clipes entram na busca dos rigs.
let clipsFor;
async function readClips() {
  if (clipsFor === entries) return;
  const mine = (clipsFor = entries);
  await Promise.all(mine.filter((f) => f.kind === 'cube' && f.category === 'Animations').map(async (f) => {
    f.clips = (await fetch('/api/metadata?' + new URLSearchParams({ path: f.path })).then((r) => (r.ok ? r.json() : null)).catch(() => null))?.clips || [];
  }));
  if (mine !== entries || page !== 'library' || state.kind !== 'rig') return;
  if (state.q) return redraw();
  for (const tile of document.querySelectorAll('.tile')) {
    const f = entries[tile.dataset.do.slice(5)];
    if (f?.clips) tile.querySelector('small').textContent = smallText(f);
  }
}
let viewer3d;
async function mountModel(target, f, signal) {
  viewer3d = null;
  const lib = area() === 'library', here = state, rigs = state.kind === 'rig' && page === 'library';
  const refs = { alvo: target, tempo: lib ? $('#miniTempo') : $('.stagefoot'), abas: $('.abas'), corpo: lib ? null : $('.painel') };
  try {
    const { montar3d } = await import(base + 'paineis3d.js');
    if (signal.aborted) return;
    const viewer = await montar3d({
      ...refs,
      opcoes: (here.modelo ??= {}),
      ctx: {
        entry: f, entries, signal, icon, toast, owner: project, nome: nameOf(f), edit: canEdit() && !foreign(f), arquivo: $('#ficha'), record,
        guardar: () => syncAddress(false),
        abrirArquivo: (file) => change('cube', project, file),
        // Nos rigs, o clipe seguinte pode estar no próximo pacote.
        buscaClipe: rigs ? state.q : '',
        vizinho: rigs ? (step) => { const packs = items.filter((x) => !x.clips || x.clips.length), at = packs.indexOf(f); if (packs.length > 1) pick(packs[(at + step + packs.length) % packs.length]); return packs.length > 1; } : null,
        reler: refreshQuietly,
        comando: (command) => studio.command(command, watchOperations),
        origem: (engine) => studio.origem(engine),
        confirmar,
      },
    });
    if (!signal.aborted) viewer3d = viewer;
  } catch (error) {
    if (signal.aborted) return;
    const message = target.querySelector('.model-message');
    if (!message?.textContent) target.textContent = 'Prévia indisponível. Confira o WebGL.';
    // Sem modelo aberto, sobra a ficha do arquivo.
    if (refs.corpo) refs.corpo.hidden = true;
  }
}
function confirmar(title, text, yes) {
  openDialog(title, `<p>${html(text)}</p><div class="choices">${btn('confirm:yes', 'check', yes, undefined, 'primary')}${btn('close', 'back', 'Cancelar')}</div>`);
  return new Promise((done) => {
    confirmar.done = (answer) => {
      confirmar.done = null;
      if ($('#modal').open) $('#modal').close();
      done(answer);
    };
  });
}
// O mesmo modelo em outro formato. Fora de Auxiliares, a lista mostra só o preferido.
const preferred = ['glb', 'bbmodel', 'gltf', 'fbx', 'obj', 'blend'], stemOf = (f) => (f.project || '') + '|' + (/^Models|^Animations/.test(f.path) ? f.path.split('/').slice(0, 2).join('/') : dirOf(f)) + '|' + f.name.replace(/\.[^.]+$/, '').toLowerCase();
let twins = new Set(),
  formatsOf = new Map();
function joinFormats() {
  formatsOf = new Map();
  twins = new Set();
  for (const f of entries) if (preferred.includes(f.format)) formatsOf.set(stemOf(f), [...(formatsOf.get(stemOf(f)) || []), f]);
  for (const same of formatsOf.values()) {
    same.sort((a, b) => preferred.indexOf(a.format) - preferred.indexOf(b.format));
    if (!same[0].project && same[0].kind === 'cube') for (const f of same.slice(1)) if (f.format !== same[0].format) twins.add(f.path);
  }
}
function otherFormats(f) {
  const same = preferred.includes(f.format) ? (formatsOf.get(stemOf(f)) || []).filter((g) => g !== f && g.format !== f.format) : [];
  return same.length ? '<h3>Outros formatos</h3>' + same.map((g) => `<a class="btn wide track" download href="${html(g.url)}?download=1">Baixar ${html(g.format.toUpperCase())} · ${size(g.size)}</a>`).join('') : '';
}
function related(f) {
  if (demo) return '';
  return otherFormats(f) + neighbors(f);
}
function neighbors(f) {
  if (!f.project) return '';
  if (page === 'sprite') {
    const at = f.path.lastIndexOf('/') + 1, same = entries.filter((g) => g !== f && g.kind !== 'cube' && g.path.startsWith(f.path.slice(0, at)) && !g.path.includes('/', at));
    return same.length ? `<details class="vizinhos" open><summary>Outros arquivos da pasta (${num(same.length)})</summary>${same.slice(0, 60).map((g) => (g.kind === 'sprite' ? btn('peer:' + g.index, 'sprite', g.name, g.name, 'wide track') : `<a class="btn wide track" target="_blank" rel="noopener" href="${html(g.url)}">${html(g.name)}</a>`)).join('')}${same.length > 60 ? `<p class="nota">E mais ${num(same.length - 60)}. Use a busca para ver todos.</p>` : ''}</details>` : '';
  }
  if (f.kind !== 'music') return '';
  const folder = f.path.slice(0, f.path.lastIndexOf('/') + 1);
  const peers = entries.filter((g) => g !== f && g.path.startsWith(folder) && g.kind === 'music');
  return peers.length
    ? '<h3>Outras faixas da pasta</h3>' +
        peers
          .map((g) => btn('track:' + g.index, 'music', g.name.split('__').at(-1), g.name, 'wide track'))
          .join('')
    : '';
}
function projectsPage() {
  const view = ids.filter((id) => matches(pretty(id) + ' ' + id));
  return (
    `<div class="toolbar"><b>Projetos do acervo</b><span class="spacer"></span><small>${view.length} projetos</small></div>` +
    (view.length
      ? `<section class="scroll"><table><thead><tr><th>Projeto</th><th>2D</th><th>3D</th><th>Music</th><th>Imagens</th><th>Arquivos</th><th>Acesso</th></tr></thead><tbody>${view
          .map((id) => {
            const group = entries.filter((f) => f.project === id);
            return `<tr class="${id === project ? 'here' : ''}"><td><strong>${pretty(id)}</strong><small>${id}</small></td>${['sprite', 'cube', 'music', 'image'].map((k) => `<td>${btn('area:' + id + ':' + k, k, num(group.filter((f) => f.kind === k).length), pretty(id) + ' · ' + nav[k])}</td>`).join('')}<td>${num(group.length)}</td><td>${btn('project:' + id, 'arrow', id === project ? 'Continuar' : 'Abrir')}</td></tr>`;
          })
          .join(
            '',
          )}</tbody></table><p class="hint">Contagens por tipo de prévia. O total inclui arquivos auxiliares.</p></section>`
      : empty('Nenhum projeto encontrado', 'Revise a busca.', btn('clear', 'reset', 'Limpar'))) +
    footer()
  );
}
function board() {
  return get('board.' + project, {
    rev: 0,
    cards: demo
      ? [
          'Revisar paleta da floresta',
          'Preparar inventário de itens',
          'Conferir silhueta',
          'Escolher referências',
        ].map((title, i) => ({
          title,
          status: i,
          id: i + 1,
          body: '',
          priority: i === 1 ? 'Alta' : 'Normal',
        }))
      : [],
  });
}
let boardViewer;
const boardViews = { epic: 'epicos', task: 'tarefas', subtask: 'subtarefas' };
async function mountBoard(target, params) {
  boardViewer = null;
  $('#search').placeholder = 'Buscar no quadro';
  try {
    if (!canEdit()) throw Error('Este projeto está arquivado. Restaure em Projetos para usar o quadro.');
    const { montarQuadro } = await import(base + 'quadro.js');
    if (params.signal.aborted) return;
    const viewer = await montarQuadro(target, {
      ...params, estado: (state.quadro ??= {}), confirmar, enviar: (path, input) => studio.write(path, input), busca: () => state.q,
      limparBusca: () => { state.q = $('#search').value = ''; }, guardar: () => syncAddress(false),
    });
    if (!params.signal.aborted) boardViewer = viewer;
  } catch (error) {
    if (!params.signal.aborted) target.innerHTML = empty('O quadro não abriu', error.message, btn('retry', 'reset', 'Tentar novamente'));
  }
}
function boardPage() {
  const b = board();
  return (
    `<div class="toolbar"><b>Rascunho local</b><small>Sem vínculo com o quadro ativo</small><span class="spacer"></span>${btn('card:new', 'plus', 'Novo card', undefined, 'primary')}</div><div class="boards">${columns
      .map((label, i) => {
        const list = b.cards.filter((c) => c.status === i && matches(c.title + ' ' + c.body));
        return `<section><div class="toolbar"><i class="dot d${i}"></i><b>${label}</b><small>${list.length}</small><span class="spacer"></span>${btn('card:new:' + i, 'plus', '', 'Adicionar em ' + label)}</div>${list.map((c) => `<button class="ticket" data-do="card:${c.id}"><small>#${c.id} · ${html(c.priority)}</small><strong>${html(c.title)}</strong><span>${html(c.body.slice(0, 120))}</span></button>`).join('') || '<p class="hint">Sem cards</p>'}</section>`;
      })
      .join('')}</div>` + footer()
  );
}
function editCard(id, column) {
  const b = board(),
    c = b.cards.find((item) => item.id === Number(id)) || {
      id: b.cards.length + 1,
      title: '',
      body: '',
      status: Number(column || 0),
      priority: 'Normal',
    };
  openDialog(
    'Rascunho · ' + pretty(project),
    `<form id="card"><label>Título<input name="title" required maxlength="150" value="${html(c.title)}"></label><label>Descrição<textarea name="body" rows="4" maxlength="2000">${html(c.body)}</textarea></label><label>Coluna<select name="status">${options(
      columns.map((v, i) => [i, v]),
      c.status,
    )}</select></label><label>Prioridade<select name="priority">${options(
      ['Baixa', 'Normal', 'Alta'].map((v) => [v, v]),
      c.priority,
    )}</select></label><p role="alert"></p><button class="primary">Salvar neste navegador</button></form>`,
  );
  $('#card').onsubmit = (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    const error = (msg) => ($('#card p').textContent = msg);
    if (!data.title.trim()) return error('Digite um título.');
    if (board().rev !== b.rev)
      return error('Outro editor alterou o rascunho. Copie o texto e reabra o card.');
    Object.assign(c, data, { status: Number(data.status) });
    if (id === 'new') b.cards.push(c);
    b.rev++;
    if (!save('board.' + project, b)) return error('O navegador bloqueou o armazenamento local.');
    $('#modal').close();
    record('Rascunho #' + c.id + ' salvo');
    redraw();
    toast('Salvo somente neste navegador.');
  };
}
function simulate() {
  const owner = project;
  openDialog(
    'Pedido simulado · ' + pretty(owner),
    `<form id="estimate"><label>Descrição<textarea name="prompt" maxlength="1000" required rows="4"></textarea></label><label>Resolução<select name="res"><option>1K</option><option>2K</option><option>4K</option></select></label><p>Uma imagem fictícia · US$ 0,00 · Sem envio de dados</p><button class="primary">Simular operação</button></form>`,
  );
  $('#estimate').onsubmit = (e) => {
    e.preventDefault();
    $('#modal').close();
    const n = ++job;
    record('Simulação ' + n + ' iniciada', owner);
    toast('Simulação em curso · ' + pretty(owner));
    setTimeout(() => {
      record('Simulação ' + n + ' concluída sem gerar arquivo', owner);
      toast('Simulação concluída · ' + pretty(owner));
    }, 4000);
  };
}
function logoDialog() {
  openDialog(
    'Identidade · A Forja',
    `<p>Experimente uma assinatura nesta sessão.</p><div class="marks">${['Bigorna e faísca', 'Monograma A', 'Bloco modular'].map((l, i) => `<button class="${logo === i ? 'on' : ''}" data-do="logo:${i}">${mark(i)}${l}</button>`).join('')}</div>`,
  );
}
function pick(f) {
  state.id = f.path;
  state.picked = true;
  opening = true;
  document.body.classList.remove('mobileInspect');
  if (page === 'library') hidden = false;
  remember();
  redraw();
  const destination =
    innerWidth <= 760 ? $('.lib .inspect button,.stage .mobile') : $('.tile[aria-pressed=true]');
  destination?.focus({ preventScroll: true });
}
document.addEventListener('click', async (e) => {
  const el = e.target.closest('[data-do]');
  if (!el) return;
  const [a, v, w] = el.dataset.do.split(':');
  if (a === 'leave') return leave.done?.(v);
  if (a === 'confirm') return confirmar.done?.(true);
  if (a === 'frame3d') return viewer3d?.enquadrar();
  if (a === 'shot3d') return viewer3d?.capturar();
  if (a === 'thumbs') {
    const failed = list.failed;
    list.failed = new Set();
    for (const [index, node] of list.tiles)
      if (failed.has(items[index].path)) {
        const fresh = makeTile(index);
        node.stop.abort();
        node.replaceWith(fresh);
        list.tiles.set(index, fresh);
      }
    return showRange();
  }
  if (a === 'close') return $('#modal').close();
  if (a === 'refresh') {
    if ($('#modal').open) $('#modal').close();
    return load();
  }
  if (busy) return;
  if (a === 'menu') return document.body.classList.toggle('menuOpen');
  document.body.classList.remove('menuOpen');
  if(studio){
    if(a==='retry')return render()
    if(a==='pedido'){
      imageOptions().aba='gerar';hidden=false;opening=Boolean(chosen)
      redraw(true)
      if(matchMedia('(max-width:1000px)').matches)document.body.classList.add('mobileInspect')
      return
    }
    if(a==='lab'){
      try{await studio.action(v,w,bindings())}catch(error){toast(error.message)}
      return
    }
  }
  if (a === 'nav') return change(v);
  if (a === 'switch')
    return openDialog(
      'Trocar projeto',
      ids
        .map((id) => btn('switchTo:' + id, id === project ? 'check' : 'projects', displayName(id), id, 'wide'))
        .join('')+(studio?btn('lab:project','plus','Novo projeto'):''),
    );
  if (a === 'switchTo' || a === 'project' || a === 'area') {
    $('#modal').close();
    return change(a === 'area' ? w : a === 'project' || page === 'projects' ? 'library' : page, v);
  }
  if (a === 'compact') {
    compact = !compact;
    document.body.classList.toggle('collapsed', compact);
    el.title = compact ? 'Expandir barra' : 'Recolher barra';
    el.setAttribute('aria-label', el.title);
    return;
  }
  if (a === 'logo') {
    if (v === undefined) return logoDialog();
    logo = Number(v);
    $('#modal').close();
    return render();
  }
  if (a === 'help')
    return openDialog(
      'Guia e atalhos',
      `<p>Use / para buscar, Tab para navegar, Enter para abrir e Esc para sair. Clique no símbolo para experimentar outras marcas.</p><p>${demo ? 'Exemplos fictícios, sem áudio ou modelos reais.' : studio ? 'Projetos, arquivos, comandos e quadros mudam na biblioteca desta pasta.' : 'Esta entrada permite consulta e download. Favoritos e cards ficam neste navegador.'}${studio ? ' Gerar imagem é pago e sempre pede confirmação.' : ' Não há chamadas pagas.'}</p>${location.protocol !== 'file:' ? `<a class="btn" href="${demo ? location.pathname : '?demo'}">${demo ? 'Voltar ao servidor' : 'Abrir demonstração'}</a>` : ''}`,
    );
  if (a === 'ops')
    return openDialog(
      'Operações da sessão',
      (running.length ? `<h3>Comandos</h3>${running.map((o) => `<div class="log" data-state="${o.state}"><small>${new Date(o.started).toLocaleTimeString('pt-BR')} · ${{ running: 'Em andamento', done: 'Concluído', failed: 'Falhou' }[o.state]}</small>${html(operationName(o))}${o.state === 'failed' && o.message ? `<pre>${html(o.message)}</pre>` : ''}</div>`).join('')}<h3>Nesta janela</h3>` : '') + op
        .map((o) => `<div class="log"><small>${o.time} · ${pretty(o.owner)}</small>${html(o.text)}</div>`)
        .join('') + (sounds.owner === project && music.ultimas(sounds.data, project).length ? '<h3>Gerações de áudio</h3>' + music.ultimas(sounds.data, project).map((o) => `<div class="log" data-state="${o.estado}"><small>${new Date(o.quando).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })} · ${html(o.detalhe)}</small>${html(o.titulo)}${o.erro ? `<pre>${html(o.erro)}</pre>` : ''}</div>`).join('') : '') + (sounds.owner === project && page === 'music' ? '<h3>Músicas de referência</h3>' + music.referencia(sounds.data).map(([n, t]) => `<div class="log"><small>${html(t)}</small>${html(n)}</div>`).join('') : '') + (studio ? '' : btn('error', 'info', 'Simular erro de leitura')),
    );
  if (a === 'error') {
    $('#modal').close();
    failed = true;
    record('Erro simulado');
    return redraw();
  }
  if (a === 'estimate') return simulate();
  if (a === 'card') return editCard(v, w);
  if (a === 'track') return change('music', project, entries[Number(v)]);
  if (a === 'pick') {
    if (e.detail > 1 && area() === 'library' && chosen.kind !== 'file')
      return change(viewOf(chosen), project, chosen);
    // O aviso de rolagem pode não ter chegado ainda: vale a posição que está na tela.
    if (list?.el.clientHeight) state.scroll = list.el.scrollTop;
    return pick(entries[Number(v)]);
  }
  if (a === 'open' || a === 'locate')
    return change(a === 'open' ? viewOf(chosen) : 'library', project, chosen);
  if (a === 'play') return playSound(entries[Number(v)]);
  if (a === 'home') return change(page, chosen.project, chosen);
  if (a === 'peer') return pick(entries[Number(v)]);
  if (a === 'copy') return copyText(chosen.path, 'Caminho copiado');
  if (a === 'copyDisk') return copyText(acervo.includes('\\') ? (acervo + '/' + chosen.path).replaceAll('/', '\\') : acervo + '/' + chosen.path, 'Caminho do disco copiado');
  if (a === 'repeat' || a === 'backdrop') {
    if (a === 'repeat') el.setAttribute('aria-pressed', String(Boolean(viewer2d?.repetir())));
    else viewer2d?.fundo();
    return;
  }
  if (a === 'expand') {
    document.body.classList.toggle('focus');
    return;
  }
  if (viewer2d && ['minus', 'plus', 'zoom', 'checker'].includes(a)) return viewer2d[{ minus: 'menos', plus: 'mais', zoom: 'ajustar', checker: 'fundo' }[a]]();
  // Na demonstração a imagem é um desenho fixo.
  if (a === 'minus' || a === 'plus' || a === 'zoom' || a === 'checker') {
    if (a === 'checker') state.grid = !state.grid;
    else state.zoom = a === 'zoom' ? 1 : Math.max(0.25, Math.min(8, state.zoom * (a === 'plus' ? 2 : 0.5)));
    $('.viewport').style.setProperty('--zoom', state.zoom);
    $('.viewport').classList.toggle('checker', state.grid);
    $('[data-do=checker]').classList.toggle('on', state.grid);
    $('[data-do=zoom] span').textContent = Math.round(state.zoom * 100) + '%';
    return;
  }
  if (a === 'clear' || a === 'common') {
    states.delete(ctx());
    context();
    if (a === 'common') state.source = 'common';
    return render();
  }
  if (a === 'folders') save('pastas.' + page, !get('pastas.' + page, false));
  if (a === 'branch' || a === 'branches') {
    const path = el.dataset.do.slice(7), closed = state.closed;
    if (a === 'branches') state.closed = new Set(branches.every((p) => closed.has(p)) ? [] : branches);
    else if (!closed.delete(path)) closed.add(path);
    // Só a árvore muda: o palco continua como está.
    const nav = $('.arvore'), top = nav.scrollTop;
    nav.outerHTML = tree();
    $('.arvore').scrollTop = top;
    return document.querySelector(a === 'branches' ? '[data-do=branches]' : '[data-do="' + CSS.escape(el.dataset.do) + '"]')?.focus({ preventScroll: true });
  }
  if (a === 'folder') {
    const path = el.dataset.do.slice(7);
    state.folder = state.folder === path ? '' : path;
    state.picked = false;
    state.id = '';
    opening = false;
  }
  if (a === 'filters') more = !more;
  if (a === 'invert') setOrder(state.sort, -state.side);
  if (a === 'unfilter') {
    for (const k of v ? [v] : Object.keys(chips)) state[k] = ['star', 'aux'].includes(k) ? false : '';
    if (!state.picked) state.id = '';
    redraw();
    return ($('.chips button') || $('[data-do=filters]'))?.focus({ preventScroll: true });
  }
  if (a === 'inspect') {
    hidden = !hidden;
    opening = false;
    if (
      matchMedia('(max-width:760px)').matches ||
      (area() !== 'library' && matchMedia('(max-width:1000px)').matches)
    ) {
      opening = true;
      hidden = false;
      document.body.classList.toggle('mobileInspect');
      if (!document.body.classList.contains('mobileInspect')) opening = false;
    }
  }
  if (a === 'hide' || a === 'return') {
    hidden = a === 'hide';
    opening = area() !== 'library' && a !== 'return';
    if (opening && innerWidth > 760) opening = false;
    document.body.classList.remove('mobileInspect');
  }
  if (a === 'favorite') {
    const key = keyFor(chosen);
    if (starred.has(key)) starred.delete(key);
    else starred.add(key);
    if (!save('stars', [...starred])) toast('Favorito mantido apenas nesta sessão.');
  }
  if (a === 'kind') {
    // Efeitos e rigs costumam estar no acervo comum. Ao sair, a origem anterior volta.
    const shared = ['fx', 'rig'].includes(v);
    if (shared && state.source === 'own') Object.assign(state, { source: 'both', borrowed: true });
    else if (!shared && state.borrowed) Object.assign(state, { source: 'own', borrowed: false });
    state.kind = v;
    state.format = '';
    state.category = '';
    state.id = w ? entries[Number(w)].path : '';
    state.picked = Boolean(w);
    opening = false;
  }
  if (a === 'som') state.audioKind = v;
  if (a === 'tag') {
    const tag = el.dataset.do.slice(4);
    if (!state.tags.delete(tag)) state.tags.add(tag);
  }
  if (a === 'som' || a === 'tag') {
    state.picked = false;
    state.id = '';
    opening = false;
  }
  if (a === 'starOnly') {
    state.star = !state.star;
    state.picked = false;
    state.id = '';
  }
  if ((a === 'grid' || a === 'list') && state.list !== (a === 'list')) {
    anchorHere();
    state.list = a === 'list';
    save('modo.' + page, state.list ? 'lista' : 'grade');
  }
  redraw();
  document.querySelector('[data-do="' + CSS.escape(el.dataset.do) + '"]')?.focus({ preventScroll: true });
});
// Reordenar mantém a peça aberta. Sem peça aberta, vale a primeira da ordem nova.
function setOrder(sort, side) {
  useOrder(sort, side);
  save('ordem.' + page, { por: state.sort, sentido: state.side });
  if (!state.picked) state.id = '';
}
document.addEventListener('input', (e) => {
  if (e.target.id !== 'search' || busy) return;
  state.q = e.target.value;
  if (page === 'board' && studio) {
    boardViewer?.buscar();
    return syncAddress(false);
  }
  state.picked = false;
  state.id = '';
  opening = false;
  redraw();
});
document.addEventListener('change', (e) => {
  const id = e.target.id;
  if (id === 'cell') {
    anchorHere();
    save('miniatura.' + page, e.target.value);
    redraw();
    return $('#cell')?.focus();
  }
  if (id === 'sort') {
    setOrder(e.target.value, ordens[e.target.value][1]);
    redraw();
    return $('#sort')?.focus();
  }
  if (!['source', 'format', 'category', 'folder', 'aux', 'period', 'bytes'].includes(id)) return;
  state[id] = id === 'aux' ? e.target.checked : e.target.value;
  if (id === 'aux' && !state.aux && state.kind === 'file') state.kind = '';
  state.picked = false;
  state.id = '';
  redraw();
  $('#' + id)?.focus();
});
document.addEventListener('keydown', (e) => {
  if ($('#modal').open || e.target.closest('dialog')) return;
  if (e.key === 'Escape') {
    if (document.body.classList.contains('focus')) {
      document.body.classList.remove('focus');
      return;
    }
    document.body.classList.remove('menuOpen', 'mobileInspect');
    if (opening) {
      opening = false;
      redraw();
      $('.tile[aria-pressed=true]')?.focus();
    }
    return;
  }
  if (e.target.matches('input,textarea,select')) return;
  if (e.key === '/' && !$('#search')?.disabled) {
    e.preventDefault();
    $('#search')?.focus();
  }
  if (viewer2d && ['sprite', 'image'].includes(page) && !e.ctrlKey && !e.metaKey && !e.altKey && !(e.key === ' ' && e.target.closest('button,summary,a')) && viewer2d.tecla(e)) return e.preventDefault();
  if (e.key === ' ' && effectViewer && area() === 'fx' && !e.target.closest('button,summary,a,input,select')) {
    e.preventDefault();
    effectViewer.alternar();
  }
  if (e.key === ' ' && musicViewer && page === 'music' && !e.target.closest('button,summary,a')) {
    e.preventDefault();
    musicViewer.alternar();
  }
  if (e.key === ' ' && viewer3d && area() === 'cube' && !e.target.closest('button,summary,a')) {
    e.preventDefault();
    viewer3d.alternar();
  }
  if (e.target.matches('.tile,.files') && list?.unit && ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) {
    e.preventDefault();
    const { cols } = list,
      step = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cols, ArrowDown: cols }[e.key];
    const here = e.target.matches('.tile') ? items.indexOf(entries[e.target.dataset.do.split(':')[1]]) : (list.waiting ?? items.indexOf(chosen));
    const index = e.key === 'Home' ? 0 : e.key === 'End' ? items.length - 1 : here + step;
    if (index >= 0 && index < items.length) {
      pick(items[index]);
      reveal(index);
      if (innerWidth > 760 && list.tiles.has(index)) face(list.tiles.get(index)).focus({ preventScroll: true });
    }
  }
  if (
    e.key === 'Enter' &&
    e.target.matches('.tile[aria-pressed=true]') &&
    page === 'library' &&
    chosen.kind !== 'file'
  ) {
    e.preventDefault();
    change(viewOf(chosen), project, chosen);
  }
});
window.addEventListener('popstate', async () => {
  const wanted = location.hash,
    from = address;
  if (wanted === from) return;
  if (busy) return;
  if (!(await leave())) return history.pushState(null, '', from);
  if ($('#modal').open) $('#modal').close();
  remember();
  document.body.classList.remove('focus', 'mobileInspect', 'menuOpen');
  opening = false;
  address = wanted;
  const before = project;
  if (!openAddress(wanted)) page = project ? page : 'projects';
  if (project !== before) stopSound();
  render();
});
$('#modal').addEventListener('close', () => {
  leave.done?.('stay');
  confirmar.done?.(false);
});
window.addEventListener('storage', (e) => {
  if (page === 'board' && e.key === storage + 'board.' + project && !$('#modal').open) redraw();
});
document.addEventListener(
  'error',
  (e) => {
    if (e.target.matches?.('img,audio'))
      e.target.replaceWith(document.createTextNode('Prévia indisponível'));
  },
  true,
);
load();
