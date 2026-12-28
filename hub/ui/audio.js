// Forja Music: biblioteca com player, detalhe de cada música e o andamento do trabalho do agente.
const colors = ['#b7f478', '#7cc7ff', '#ffb86b', '#e59bff', '#ff8f8f', '#6fe3c4'];
const origins = { edicao: 'Edição de áudio', codigo: 'Por código', suno: 'Suno', elevenlabs: 'ElevenLabs', 'voz-local': 'Voz local' };
const kinds = { musica: 'Músicas', voz: 'Vozes', efeito: 'Efeitos' };
const commands = { tocar: 'Gerar música', novo: 'Criar partitura', editar: 'Modificar áudio', falar: 'Voz local',
  registrar: 'Guardar áudio de IA', bench: 'Bench', importar: 'Importar instrumentos', 'instalar-voz': 'Instalar voz local' };
const folders = { Miscellaneous: 'diversas', Grunting: 'esforço', Death: 'morte', Damage: 'dano', Refusal: 'recusa', Farewell: 'despedida', Greeting: 'saudação',
  Confirmation: 'confirmação', Completion: 'conclusão', Shouting: 'grito', Male: 'masculina', Female: 'feminina', Footsteps: 'passos', 'Combat and Gore': 'combate',
  Weapons: 'armas', Environment: 'ambiente', Items: 'itens', Machines: 'máquinas', Materials: 'materiais', 'Card and Board': 'cartas e tabuleiro',
  Human: 'humano', 'Musical Effects': 'efeito musical', Retro: 'retrô', UI: 'interface', Other: 'outros' };
const clock = seconds => `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, '0')}`;
const pageSize = 40;

// Capa em rosácea, desenhada a partir do nome: a mesma música tem sempre a mesma capa.
function cover(key) {
  let seed = 7;
  for (const letter of key) seed = (seed * 31 + letter.charCodeAt(0)) >>> 0;
  const hue = seed % 360;
  const petals = 6 + (seed >>> 9) % 7;
  const ring = (radius, size, light, turn) => Array.from({ length: petals }, (_, index) =>
    `<ellipse cx="50" cy="${50 - radius}" rx="${size}" ry="${size * 1.7}" transform="rotate(${(index + turn) * 360 / petals} 50 50)" fill="hsl(${(hue + 28) % 360} 45% ${light}%)" fill-opacity=".75" stroke="hsl(${hue} 40% 12%)"/>`).join('');
  return `<svg class="art" viewBox="0 0 100 100" aria-hidden="true"><rect width="100" height="100" fill="hsl(${hue} 38% 22%)"/>
    <circle cx="50" cy="50" r="41" fill="hsl(${hue} 42% 14%)" stroke="hsl(${(hue + 28) % 360} 45% 58%)" stroke-width="1.5"/>
    ${ring(26, 7 + (seed >>> 14) % 3, 48, 0)}${ring(13, 4, 66, .5)}<circle cx="50" cy="50" r="5" fill="hsl(${(hue + 28) % 360} 55% 74%)"/></svg>`;
}

export async function audioForge(target, { api, post, esc, svg, announce, entries, route: given }, signal) {
  let data = await api('/api/audio', { signal });
  let notes = null;
  let kind = '';
  let search = '';
  let limit = pageSize;
  let context;
  let volume = Number(localStorage.getItem('forge-audio-volume') ?? 1);
  let repeat = false;
  let player = null; // { item, layers, buffers, length, offset, start, playing, sources, gains }
  let request = 0;
  const chosenTags = new Set();
  const muted = new Set();
  const running = item => data.historico.find(run => run.estado === 'fazendo' && run.jogo === item.project && run.alvo === item.nome);
  const problems = item => (item.ficha?.conferencia || []).flatMap(report => report.falhas.map(text => `${report.arquivo}: ${text}`));

  function describe(project, item) {
    const sheet = item.ficha || {};
    const type = kinds[sheet.tipo] ? sheet.tipo : 'musica';
    const tags = [...(sheet.tags || []), origins[sheet.origem] || (item.partitura ? 'Por código' : 'origem não anotada'),
      ...(item.camadas.length > 1 ? ['em camadas'] : []), ...(sheet.loop ? ['loop'] : []),
      ...(sheet.pode_vender === false ? ['rascunho'] : sheet.licenca ? ['pode vender'] : [])];
    return { ...item, project, key: `${project}/${item.nome}`, title: sheet.titulo || item.nome.replaceAll('_', ' '), type, tags,
      words: (sheet.instrumentos || []).join(' ').replaceAll('_', ' '), seconds: sheet.segundos };
  }
  // O acervo entra como faixa simples. As notas soltas dos instrumentos ficam de fora.
  const shared = entries.filter(file => !file.project && file.preview === 'audio' && !/^Sounds\/versilian_instrumentos\//.test(file.path)).map(file => {
    const tags = file.path.split('/').slice(1, -1).map(part => part.replace(/^\d+ - /, '')).map(part => folders[part] || part.replaceAll('_', ' ').toLowerCase());
    return { key: file.path, title: file.name.replace(/\.[^.]+$/, '').replaceAll('_', ' '), type: file.category === 'Voices' ? 'voz' : 'efeito',
      tags: [...new Set([...tags, 'acervo'])], words: '', audio: file.url, camadas: [] };
  });
  let made = [];
  const refreshItems = () => { made = data.projetos.flatMap(project => project.itens.map(item => describe(project.id, item))); };
  refreshItems();
  // O front novo traz o próprio endereço. No painel antigo, a música aberta fica em #audio/<chave>.
  const route = given ?? {
    read: () => { try { return decodeURIComponent(location.hash.replace(/^#audio\/?/, '')); } catch { return ''; } },
    go: key => history.pushState(null, '', '#audio' + (key ? '/' + encodeURIComponent(key) : '')),
    active: () => /^#audio/.test(location.hash),
    changed: update => window.addEventListener('popstate', () => { if (route.active()) update(); }, { signal }),
  };
  const openKey = route.read;
  const opened = () => made.find(item => item.key === openKey());

  function status(item) {
    if (running(item)) return ['doing', running(item).etapa];
    if (!item.audio) return ['wait', 'só partitura'];
    if (item.desatualizada) return ['wait', 'partitura mudou'];
    if (problems(item).length) return ['bad', 'conferir'];
    return null;
  }

  let scope = '';
  const inScope = item => !scope || (item.project ? scope === 'project/' + item.project
    : scope === 'shared' || ('shared/' + item.key).startsWith(scope + '/'));
  const foldersByPath = new Map();
  for (const item of shared) {
    let path = 'shared';
    for (const part of item.key.split('/').slice(0, -1)) {
      if (!foldersByPath.has(path)) foldersByPath.set(path, new Map());
      const children = foldersByPath.get(path);
      path += '/' + part;
      children.set(part, (children.get(part) || 0) + 1);
    }
  }

  function explorer() {
    const nav = target.querySelector('#af-tree');
    const expanded = new Set([...nav.querySelectorAll('details[open]')].map(d => d.dataset.path));
    const active = opened();
    const current = active ? 'project/' + active.project : scope;
    const projects = data.projetos.filter(p => p.itens.length);
    const row = (path, label, count) => '<button type="button" data-scope="' + esc(path) + '" aria-pressed="' +
      (!active && path === scope) + '">' + svg(path ? 'folder' : 'grid') + '<span>' + esc(label) + '</span><small>' + count + '</small></button>';
    function branch(path, label, count, content) {
      const open = expanded.has(path) || current === path || current.startsWith(path + '/') ||
        (!nav.childElementCount && path.startsWith('project/'));
      return '<details data-path="' + esc(path) + '"' + (open ? ' open' : '') + '><summary>' +
        row(path, label, count) + '</summary><div>' + content + '</div></details>';
    }
    function sharedTree(path) {
      return [...(foldersByPath.get(path) || [])].sort(([a],[b]) => a.localeCompare(b,'pt-BR')).map(([part,count]) => {
        const child = path + '/' + part;
        const label = ({Sounds:'Sons', Voices:'Vozes'})[part] || part.replaceAll('_',' ');
        return foldersByPath.has(child) ? branch(child,label,count,sharedTree(child)) : row(child,label,count);
      }).join('');
    }
    const top = nav.scrollTop;
    nav.innerHTML = row('', 'Todos os áudios', made.length + shared.length) + projects.map(p => {
      const files = made.filter(item => item.project === p.id).map(item =>
        '<button type="button" data-open="' + esc(item.key) + '" aria-pressed="' + (active?.key === item.key) +
        '">' + svg('sound') + '<span>' + esc(item.title) + '</span></button>').join('');
      return branch('project/' + p.id, p.id, p.itens.length, files);
    }).join('') + branch('shared','Acervo compartilhado',shared.length,sharedTree('shared'));
    nav.scrollTop = top;
    const picker = target.querySelector('#af-project');
    picker.innerHTML = '<option value="">Todos os áudios</option>' + projects.map(p =>
      '<option value="project/' + esc(p.id) + '">' + esc(p.id) + '</option>').join('') +
      '<option value="shared">Acervo compartilhado</option>';
    picker.value = current.startsWith('shared') ? 'shared' : current;
  }

  async function selectFolder(path) {
    scope = path;
    search = kind = '';
    limit = pageSize;
    chosenTags.clear();
    if (opened()) route.go('');
    await show();
  }

  const matches = item => inScope(item) && (!kind || item.type === kind) && [...chosenTags].every(tag => item.tags.includes(tag))
    && search.toLowerCase().split(/\s+/).every(word => `${item.title} ${item.tags.join(' ')} ${item.words} ${item.project || ''}`.toLowerCase().includes(word));
  const queue = () => [...made, ...shared].filter(item => item.audio && matches(item));

  function halt() {
    for (const source of player?.sources || []) { source.onended = null; source.stop(); }
    if (player) player.sources = [];
  }
  function position() {
    if (!player) return 0;
    const at = player.playing ? player.offset + Math.max(0, context.currentTime - player.start) : player.offset;
    return repeat && player.length ? at % player.length : Math.min(at, player.length);
  }
  // Todas as camadas começam no mesmo instante: ligar e desligar só muda o volume, como no jogo.
  function startAt(offset) {
    halt();
    Object.assign(player, { offset, start: context.currentTime + .05, playing: true, gains: new Map() });
    player.sources = player.layers.map((layer, index) => {
      const source = context.createBufferSource();
      const gain = context.createGain();
      source.buffer = player.buffers[index];
      source.loop = repeat;
      gain.gain.value = muted.has(layer.nome) ? 0 : 1;
      source.connect(gain).connect(player.output);
      source.start(player.start, offset);
      player.gains.set(layer.nome, gain);
      return source;
    });
    if (player.sources[0]) player.sources[0].onended = () => {
      Object.assign(player, { playing: false, offset: 0, sources: [] });
      if (player.item.type === 'musica') step(1, true);
      else sync();
    };
    sync();
  }
  async function play(item) {
    if (player?.item.key === item.key && player.length) return toggle();
    halt();
    const turn = ++request;
    context ||= new AudioContext();
    context.resume();
    const output = context.createGain();
    output.gain.value = volume;
    output.connect(context.destination);
    muted.clear();
    const mine = player = { item, output, layers: item.camadas.length > 1 ? item.camadas : [{ nome: '', url: item.audio }], buffers: [], sources: [], gains: new Map(), length: 0, offset: 0, playing: false };
    sync();
    if (opened()) renderView();
    try {
      mine.buffers = await Promise.all(mine.layers.map(async layer => {
        const response = await fetch(layer.url, { signal });
        if (!response.ok) throw new Error('Não achei este áudio.');
        return context.decodeAudioData(await response.arrayBuffer());
      }));
      if (turn !== request) return;
      mine.length = mine.buffers[0].duration;
      startAt(0);
    } catch (error) {
      if (turn !== request || signal.aborted) return;
      player = null;
      sync();
      announce(error.name === 'EncodingError' ? 'O navegador não abre este formato de áudio.' : error.message);
    }
  }
  function toggle() {
    if (!player?.length) return;
    if (player.playing) {
      player.offset = position();
      player.playing = false;
      halt();
      sync();
    } else startAt(player.offset >= player.length ? 0 : player.offset);
  }
  function step(direction, automatic = false) {
    const list = queue().filter(item => !automatic || item.type === 'musica');
    const index = list.findIndex(item => item.key === player?.item.key);
    const following = list[index + direction];
    if (following && (index >= 0 || !automatic)) play(following);
    else sync();
  }

  // Cada trilha é uma faixa: a altura mostra a nota, a cor mostra a camada.
  function score(item) {
    if (!notes || !item.ficha?.bpm) return '';
    const [top, bottom] = item.ficha.compasso.split('/').map(Number);
    const total = item.ficha.compassos * top * 4 / bottom;
    const layers = item.ficha.camadas;
    return notes.map(track => {
      const pitches = [...new Set(track.notas.map(note => note[2]))];
      const drums = pitches.some(pitch => typeof pitch === 'string');
      const low = drums ? 0 : Math.min(...pitches) - 1;
      const high = drums ? pitches.length : Math.max(...pitches) + 1;
      const color = colors[layers.indexOf(track.camada) % colors.length];
      const bars = track.notas.map(([start, length, pitch, force]) => {
        const row = drums ? pitches.indexOf(pitch) + .5 : pitch;
        return `<rect x="${start}" width="${Math.max(drums ? .12 : length * .94, .1)}" y="${((high - row) / (high - low) * 34 + 1).toFixed(2)}" height="3" opacity="${(.35 + force * .65).toFixed(2)}"/>`;
      }).join('');
      return `<div class="af-track${isMuted(item, track.camada) ? ' off' : ''}"><span title="${esc(track.instrumento)}">${esc(track.nome)}<small>${esc(track.instrumento.replaceAll('_', ' '))}</small></span>
        <svg viewBox="0 0 ${total} 40" preserveAspectRatio="none" fill="${color}" aria-hidden="true">${bars}</svg></div>`;
    }).join('');
  }

  function steps(item) {
    const list = item.partitura ? [
      ['Partitura escrita', 'good', ''],
      ['Instrumentos tocados', running(item) ? 'doing' : item.audio ? item.desatualizada ? 'wait' : 'good' : 'wait',
        running(item) ? running(item).etapa : item.desatualizada ? 'a partitura mudou depois do áudio' : item.feito ? new Date(item.feito).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' }) : 'ainda não'],
      ['Conferência', !item.audio ? 'wait' : problems(item).length ? 'bad' : 'good', problems(item).length ? `${problems(item).length} para olhar` : item.audio ? 'passou' : ''],
    ] : [
      [`Gerado: ${origins[item.ficha?.origem] || 'origem não anotada'}`, 'good', item.ficha?.modelo || ''],
      ['Receita guardada', item.ficha ? 'good' : 'bad', item.ficha?.guardado || ''],
      ['Licença', item.ficha?.pode_vender ? 'good' : 'wait', item.ficha?.licenca || 'não anotada'],
    ];
    return `<ol class="af-steps">${list.map(([name, kind, detail]) => `<li class="${kind}"><strong>${esc(name)}</strong><small>${esc(detail)}</small></li>`).join('')}</ol>`;
  }

  const isMuted = (item, layer) => player?.item.key === item.key && muted.has(layer);
  const playButton = item => {
    const on = player?.item.key === item.key && player.playing;
    return `<button type="button" class="af-round" data-play-audio="${esc(item.key)}" aria-label="${on ? 'Pausar' : 'Tocar'} ${esc(item.title)}">${svg(on ? 'pause' : 'play')}</button>`;
  };
  const tagList = tags => `<div class="af-tags">${tags.map(tag => `<span>${esc(tag)}</span>`).join('')}</div>`;

  function card(item) {
    const note = status(item);
    return `<article class="af-card" data-item="${esc(item.key)}"><div class="af-cover">${cover(item.key)}${note ? `<em class="af-badge ${note[0]}">${esc(note[1])}</em>` : ''}${item.audio ? playButton(item) : ''}</div>
      <button type="button" class="af-name" data-open="${esc(item.key)}">${esc(item.title)}</button>
      <small class="sub">${esc(item.project)}${item.seconds ? ` · ${clock(item.seconds)}` : ''}</small>${tagList(item.tags)}</article>`;
  }
  const row = item => `<div class="af-row" data-item="${esc(item.key)}">${playButton(item)}<div><span class="af-name">${esc(item.title)}</span>${tagList(item.tags)}</div>
    <a class="btn" href="${esc(item.audio)}?download=1" download>Baixar</a></div>`;

  function results() {
    const songs = made.filter(matches);
    const sounds = shared.filter(matches);
    const holder = target.querySelector('#af-results');
    holder.innerHTML = `${songs.length ? `<section><h2>Dos seus jogos</h2><div class="af-cards">${songs.map(card).join('')}</div></section>` : ''}
      ${sounds.length ? `<section><h2>Acervo <small class="sub">${sounds.length.toLocaleString('pt-BR')} sons</small></h2><div class="af-rows">${sounds.slice(0, limit).map(row).join('')}</div>
        ${sounds.length > limit ? '<button type="button" class="btn" data-more>Mostrar mais</button>' : ''}</section>` : ''}
      ${songs.length + sounds.length ? '' : '<div class="empty">Nada com esses filtros. Tire uma tag ou mude a busca.</div>'}`;
    sync();
  }
  function filters() {
    // As tags dos jogos vêm primeiro, depois as mais usadas do acervo.
    const count = new Map();
    for (const item of [...made, ...shared]) if (matches(item)) for (const tag of item.tags) count.set(tag, (count.get(tag) || 0) + (item.project ? 10000 : 1));
    const shown = [...new Set([...chosenTags, ...[...count].sort((a, b) => b[1] - a[1]).map(([tag]) => tag)])].slice(0, 24);
    target.querySelector('#af-tags').innerHTML = shown.map(tag => `<button type="button" class="chip" data-tag="${esc(tag)}" aria-pressed="${chosenTags.has(tag)}">${esc(tag)}</button>`).join('');
  }

  const activity = () => data.historico.length ? data.historico.slice(0, 12).map(run => {
    const kind = { fazendo: 'doing', pronto: 'good', falhou: 'bad' }[run.estado];
    return `<li class="${kind}"><strong>${esc(commands[run.comando] || run.comando)}${run.alvo ? `: ${esc(run.alvo)}` : ''}</strong>
      <small>${esc(run.etapa)} · ${new Date(run.quando).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })} · ${run.segundos.toLocaleString('pt-BR')} s</small>
      ${run.detalhe ? `<small class="error">${esc(run.detalhe)}</small>` : ''}</li>`;
  }).join('') : '<li class="wait"><small>Nada rodou neste computador ainda.</small></li>';

  const bench = () => Object.entries(data.bench).map(([name, value]) =>
    `<li class="good"><strong>${esc(name)}</strong><small>${value.lufs} LUFS · afinação até ${value.afinacao} cents fora · ${clock(value.segundos)}</small></li>`).join('');

  function libraryView() {
    const busy = data.historico.some(run => run.estado === 'fazendo');
    return `<div class="page-head"><div><h1>Forja Music</h1><p class="sub">Músicas, vozes e efeitos dos seus jogos e do acervo.</p></div></div>
      <nav class="tabs" aria-label="Tipos de áudio">${[['', 'Tudo'], ...Object.entries(kinds)].map(([id, name]) =>
        `<button type="button" data-kind="${id}"${kind === id ? ' aria-current="page"' : ''}>${name}</button>`).join('')}</nav>
      <div class="toolbar"><label class="search">${svg('search')}<input id="af-search" type="search" placeholder="Buscar por nome, tag ou instrumento…" aria-label="Buscar áudio" value="${esc(search)}"></label></div>
      <div class="af-filters" id="af-tags" role="group" aria-label="Tags"></div><div id="af-results"></div>
      <details id="af-work"${busy ? ' open' : ''}><summary>Andamento e bench</summary><div class="af-jobs">
        <section class="panel"><header class="panel-title"><h2>Andamento</h2></header><ul class="af-feed" id="af-activity" aria-live="polite">${activity()}</ul></section>
        <section class="panel"><header class="panel-title"><h2>Bench medieval</h2></header><ul class="af-feed">${bench()}</ul></section></div></details>`;
  }

  function detailView(item) {
    const sheet = item.ficha || {};
    const measure = sheet.conferencia?.[0]?.medidas || {};
    const facts = [['Instrumentos', sheet.instrumentos?.join(', ').replaceAll('_', ' ')], ['Andamento', sheet.bpm && `${sheet.bpm} bpm, ${sheet.compasso}`], ['Tom', sheet.tom],
      ['Volume', measure.lufs && `${measure.lufs} LUFS`], ['Pico', measure.pico_db && `${measure.pico_db} dB`],
      ['Pedido', sheet.pedido], ['Voz', sheet.voz], ['Plano', sheet.plano], ['Licença', sheet.licenca]].filter(([, value]) => value);
    const warnings = [...problems(item), ...(sheet.avisos || [])];
    return `<button type="button" class="btn" data-back>Voltar à biblioteca</button>
      <header class="af-hero"><div class="af-cover">${cover(item.key)}</div><div><h1>${esc(item.title)}</h1>
        <p class="sub">${esc(item.project)}${item.seconds ? ` · ${clock(item.seconds)}` : ''}</p>${tagList(item.tags)}
        <div class="actions">${item.audio ? `${playButton(item)}<a class="btn" href="${esc(item.audio)}?download=1" download>Baixar</a>` : ''}
        ${item.midi ? `<a class="btn" href="${esc(item.midi)}?download=1" download>MIDI</a>` : ''}
        ${item.partitura ? `<button type="button" class="btn" data-render${running(item) ? ' disabled' : ''}>${svg('refresh')} Gerar de novo</button>` : ''}</div></div></header>
      ${steps(item)}
      ${item.camadas.length > 1 ? `<div class="af-layers" role="group" aria-label="Camadas">${item.camadas.map((layer, index) =>
        `<button type="button" class="chip" data-layer="${esc(layer.nome)}" aria-pressed="${!isMuted(item, layer.nome)}"><i style="background:${colors[index % colors.length]}"></i>${esc(layer.nome.replaceAll('_', ' '))}</button>`).join('')}
        <small class="sub">Ligue e desligue com a música tocando.</small></div>` : ''}
      <div class="af-score">${score(item)}<div class="af-lane"><div class="af-cursor" hidden></div></div></div>
      ${warnings.length ? `<ul class="af-warnings">${warnings.map(text => `<li>${esc(text)}</li>`).join('')}</ul>` : ''}
      <dl class="metadata">${facts.map(([name, value]) => `<dt>${esc(name)}</dt><dd>${esc(value)}</dd>`).join('')}</dl>
      ${item.partitura ? `<details><summary>Ver a partitura em código</summary><pre class="log">${esc(item.partitura)}</pre></details>` : ''}`;
  }

  function renderView() {
    explorer();
    const item = opened();
    target.querySelector('#af-view').innerHTML = item ? detailView(item) : libraryView();
    if (!item) { filters(); results(); }
    sync();
  }
  async function loadNotes() {
    const item = opened();
    notes = null;
    if (!item?.notas) return;
    const loaded = await fetch(item.notas, { signal }).then(response => response.ok ? response.json() : null).catch(() => null);
    if (opened()?.key === item.key) notes = loaded;
  }
  async function show() {
    await loadNotes();
    if (signal.aborted || !route.active()) return;
    renderView();
    window.scrollTo(0, 0);
  }

  // Atualiza só o que depende do player, sem redesenhar a lista.
  function sync() {
    const bar = target.querySelector('.af-bar');
    bar.hidden = !player;
    bar.toggleAttribute('data-playing', Boolean(player?.playing));
    target.querySelectorAll('[data-item]').forEach(element => element.classList.toggle('af-on', element.dataset.item === player?.item.key));
    target.querySelectorAll('[data-play-audio]').forEach(button => {
      const on = button.dataset.playAudio === player?.item.key && player.playing;
      button.innerHTML = svg(on ? 'pause' : 'play');
      button.setAttribute('aria-label', button.getAttribute('aria-label').replace(/^\S+/, on ? 'Pausar' : 'Tocar'));
    });
    if (!player) return;
    const { item } = player;
    if (bar.dataset.key !== item.key) {
      bar.dataset.key = item.key;
      bar.querySelector('.af-now').innerHTML = `<div class="af-cover">${cover(item.key)}</div><div>${item.project
        ? `<button type="button" class="af-name" data-open="${esc(item.key)}" title="Ver detalhe">${esc(item.title)}</button>` : `<span class="af-name">${esc(item.title)}</span>`}<small>${esc(item.tags.slice(0, 3).join(', '))}</small></div>`;
    }
    const button = bar.querySelector('[data-toggle]');
    button.innerHTML = svg(player.playing ? 'pause' : 'play');
    button.setAttribute('aria-label', player.playing ? 'Pausar' : 'Continuar');
    bar.querySelector('[data-repeat]').setAttribute('aria-pressed', String(repeat));
    draw();
  }
  let frame;
  function draw() {
    cancelAnimationFrame(frame);
    if (!player || signal.aborted) return;
    const at = position();
    const seek = target.querySelector('#af-seek');
    if (!seek.matches(':active')) seek.value = player.length ? at / player.length * 1000 : 0;
    seek.setAttribute('aria-valuetext', clock(at));
    target.querySelector('#af-at').textContent = clock(at);
    target.querySelector('#af-total').textContent = player.length ? clock(player.length) : '…';
    const cursor = target.querySelector('.af-cursor');
    if (cursor) {
      cursor.hidden = player.item.key !== opened()?.key;
      cursor.style.left = `${player.length ? at / player.length * 100 : 0}%`;
    }
    if (player.playing) frame = requestAnimationFrame(draw);
  }

  target.classList.add('af-page');
  target.innerHTML = `<aside class="af-explorer"><label for="af-project">Ir para projeto</label>
    <select id="af-project" aria-label="Projeto"></select>
    <nav id="af-tree" aria-label="Projetos, pastas e faixas"></nav></aside><div id="af-view"></div><section class="af-bar" aria-label="Player" hidden><div class="af-now"></div>
    <div class="af-controls"><div class="row"><button type="button" class="btn icon-only" data-step="-1" aria-label="Anterior">${svg('previous')}</button>
      <button type="button" class="af-round" data-toggle></button><button type="button" class="btn icon-only" data-step="1" aria-label="Próxima">${svg('next')}</button>
      <button type="button" class="btn icon-only" data-repeat aria-label="Repetir" title="Repetir" aria-pressed="false">${svg('repeat')}</button></div>
      <div class="af-seek"><span id="af-at">0:00</span><input type="range" id="af-seek" min="0" max="1000" value="0" aria-label="Posição"><span id="af-total"></span></div></div>
    <label class="af-volume">${svg('sound')}<input type="range" id="af-volume" min="0" max="1" step=".01" value="${volume}" aria-label="Volume"></label></section>`;
  target.querySelector('#af-project').addEventListener('change', event => selectFolder(event.target.value), { signal });
  await show();
  if (signal.aborted) return;

  target.addEventListener('click', async event => {
    const button = event.target.closest('button');
    if (!button) return;
    const { playAudio, open, layer, tag, kind: type, step: direction } = button.dataset;
    if (button.hasAttribute('data-scope')) {
      event.preventDefault();
      await selectFolder(button.dataset.scope);
    } else if (playAudio) {
      const item = [...made, ...shared].find(candidate => candidate.key === playAudio);
      if (item) await play(item);
    } else if (open) {
      if (button.closest('#af-tree')) {
        scope = 'project/' + open.split('/')[0];
        kind = search = '';
        chosenTags.clear();
      }
      if (open !== openKey()) route.go(open);
      await show();
    } else if (button.hasAttribute('data-back')) {
      route.go('');
      await show();
    } else if (button.hasAttribute('data-toggle')) toggle();
    else if (direction) step(Number(direction));
    else if (button.hasAttribute('data-repeat')) {
      const at = position();
      repeat = !repeat;
      if (player?.playing) startAt(at);
      else sync();
    } else if (type !== undefined) {
      kind = type;
      chosenTags.clear();
      limit = pageSize;
      renderView();
    } else if (tag) {
      if (!chosenTags.delete(tag)) chosenTags.add(tag);
      limit = pageSize;
      filters();
      results();
    } else if (button.hasAttribute('data-more')) {
      limit += pageSize;
      results();
    } else if (layer !== undefined) {
      const item = opened();
      if (player?.item.key !== item.key) await play(item);
      if (player?.item.key !== item.key) return;
      if (!muted.delete(layer)) muted.add(layer);
      target.querySelector(`[data-layer="${CSS.escape(layer)}"]`)?.setAttribute('aria-pressed', String(!muted.has(layer)));
      player.gains.get(layer)?.gain.setTargetAtTime(muted.has(layer) ? 0 : 1, context.currentTime, .12);
      target.querySelectorAll('.af-track').forEach((track, index) => track.classList.toggle('off', muted.has(notes[index].camada)));
    } else if (button.hasAttribute('data-render')) {
      const item = opened();
      button.disabled = true;
      try {
        const result = await post('/api/job', { engine: 'audio', action: 'tocar', project: item.project, asset: item.nome });
        announce(result.ok ? 'Música gerada e conferida.' : (result.stderr || result.stdout).trim().split('\n').at(-1));
      } catch (error) { announce(error.message); }
      button.disabled = false;
    }
  }, { signal });
  target.addEventListener('input', event => {
    if (event.target.id === 'af-search') {
      search = event.target.value.trim();
      limit = pageSize;
      filters();
      results();
    } else if (event.target.id === 'af-volume') {
      volume = Number(event.target.value);
      localStorage.setItem('forge-audio-volume', volume);
      if (player) player.output.gain.value = volume;
    }
  }, { signal });
  target.addEventListener('change', event => {
    if (event.target.id !== 'af-seek' || !player?.length) return;
    const at = event.target.value / 1000 * player.length;
    if (player.playing) startAt(at);
    else { player.offset = at; sync(); }
  }, { signal });
  route.changed(show);

  let last = JSON.stringify(data);
  const timer = setInterval(async () => {
    if (document.hidden) return;
    const fresh = await api('/api/audio', { signal }).catch(() => null);
    if (!fresh || signal.aborted || JSON.stringify(fresh) === last) return;
    const before = JSON.stringify([made, opened() && running(opened())]);
    last = JSON.stringify(fresh);
    data = fresh;
    refreshItems();
    const list = target.querySelector('#af-activity');
    if (list) {
      explorer();
      list.innerHTML = activity();
      if (data.historico.some(run => run.estado === 'fazendo')) target.querySelector('#af-work').open = true;
      filters();
      results();
    } else if (JSON.stringify([made, opened() && running(opened())]) !== before) {
      await loadNotes();
      renderView();
    }
  }, 2000);
  signal.addEventListener('abort', () => {
    clearInterval(timer);
    cancelAnimationFrame(frame);
    request++;
    halt();
    context?.close();
  }, { once: true });
}
