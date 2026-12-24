// Tela da Forja de Áudio: o que o agente está fazendo, cada música com suas camadas e a partitura.
const colors = ['#b7f478', '#7cc7ff', '#ffb86b', '#e59bff', '#ff8f8f', '#6fe3c4'];
const origins = { codigo: 'Por código', suno: 'Suno', elevenlabs: 'ElevenLabs', 'voz-local': 'Voz local' };
const commands = { tocar: 'Gerar música', novo: 'Criar partitura', editar: 'Modificar áudio', falar: 'Voz local', resmungar: 'Voz por código',
  registrar: 'Guardar áudio de IA', bench: 'Bench', importar: 'Importar instrumentos', 'criar-coro': 'Criar coro', 'instalar-voz': 'Instalar voz local' };
const clock = seconds => `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, '0')}`;

export async function audioForge(target, { api, post, esc, svg, announce }, signal) {
  let data = await api('/api/audio', { signal });
  let chosen = localStorage.getItem('forge-audio') || '';
  let notes = null;
  let player = null;
  const muted = new Set();
  const all = () => data.projetos.flatMap(project => project.itens.map(item => ({ ...item, project: project.id, key: `${project.id}/${item.nome}` })));
  const current = () => all().find(item => item.key === chosen) || all()[0];
  const running = item => data.historico.find(run => run.estado === 'fazendo' && run.jogo === item.project && run.alvo === item.nome);
  const problems = item => (item.ficha?.conferencia || []).flatMap(report => report.falhas.map(text => `${report.arquivo}: ${text}`));

  function status(item) {
    if (running(item)) return ['doing', running(item).etapa];
    if (!item.audio) return ['wait', 'só partitura'];
    if (item.desatualizada) return ['wait', 'partitura mudou'];
    if (problems(item).length) return ['bad', 'conferir'];
    return item.ficha?.pode_vender === false ? ['wait', 'rascunho'] : ['good', 'pronta'];
  }

  function stop() {
    player?.context.close();
    player = null;
    const button = target.querySelector('.af-play');
    if (button) { button.setAttribute('aria-pressed', 'false'); button.innerHTML = `${svg('play')} Ouvir`; }
  }

  async function play(item) {
    if (player) return stop();
    const context = new AudioContext();
    const mine = player = { context, gains: new Map(), key: item.key };
    const button = target.querySelector('.af-play');
    button.setAttribute('aria-pressed', 'true');
    button.innerHTML = 'Carregando…';
    try {
      const layers = item.camadas.length > 1 ? item.camadas : [{ nome: '', url: item.audio }];
      const buffers = await Promise.all(layers.map(async layer => {
        const response = await fetch(layer.url, { signal });
        if (!response.ok) throw new Error('Não achei o áudio desta música.');
        return context.decodeAudioData(await response.arrayBuffer());
      }));
      if (player !== mine) return;
      // Todas as camadas começam no mesmo instante: ligar e desligar só muda o volume, como no jogo.
      mine.start = context.currentTime + .06;
      mine.length = buffers[0].duration;
      mine.loop = item.ficha?.loop === true;
      layers.forEach((layer, index) => {
        const source = context.createBufferSource();
        const gain = context.createGain();
        source.buffer = buffers[index];
        source.loop = mine.loop;
        gain.gain.value = muted.has(layer.nome) ? 0 : 1;
        source.connect(gain).connect(context.destination);
        source.start(mine.start);
        mine.gains.set(layer.nome, gain);
        if (!index) source.onended = () => { if (player === mine) stop(); };
      });
      button.innerHTML = `${svg('pause')} Parar`;
      const draw = () => {
        if (player !== mine) return;
        const passed = Math.max(0, context.currentTime - mine.start);
        const at = mine.loop ? passed % mine.length : Math.min(passed, mine.length);
        const cursor = target.querySelector('.af-cursor');
        if (cursor) cursor.style.left = `${at / mine.length * 100}%`;
        const label = target.querySelector('.af-time');
        if (label) label.textContent = `${clock(at)} / ${clock(mine.length)}`;
        requestAnimationFrame(draw);
      };
      draw();
    } catch (error) {
      if (player === mine) stop();
      if (!signal.aborted) announce(error.message);
    }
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
      return `<div class="af-track${muted.has(track.camada) ? ' off' : ''}"><span title="${esc(track.instrumento)}">${esc(track.nome)}<small>${esc(track.instrumento.replaceAll('_', ' '))}</small></span>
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

  function detail(item) {
    if (!item) return '<div class="empty">Nenhuma música ainda. Peça uma ao agente, ou crie com <code>npm run forge -- audio novo &lt;jogo&gt; &lt;nome&gt;</code>.</div>';
    const sheet = item.ficha || {};
    const measure = sheet.conferencia?.[0]?.medidas || {};
    const facts = [['Origem', origins[sheet.origem]], ['Andamento', sheet.bpm && `${sheet.bpm} bpm, ${sheet.compasso}`], ['Tom', sheet.tom],
      ['Duração', sheet.segundos && clock(sheet.segundos)], ['Repete', sheet.loop === undefined ? null : sheet.loop ? 'sim, sem emenda' : 'não'],
      ['Volume', measure.lufs && `${measure.lufs} LUFS`], ['Pico', measure.pico_db && `${measure.pico_db} dB`],
      ['Pedido', sheet.pedido], ['Voz', sheet.voz], ['Plano', sheet.plano], ['Licença', sheet.licenca]].filter(([, value]) => value);
    const warnings = [...problems(item), ...(sheet.avisos || [])];
    return `<header class="panel-title"><h2>${esc(sheet.titulo || item.nome)}</h2><div class="actions">
        <span class="af-time sub">${sheet.segundos ? clock(sheet.segundos) : ''}</span>
        ${item.audio ? `<button type="button" class="btn primary af-play" aria-pressed="false">${svg('play')} Ouvir</button><a class="btn" href="${esc(item.audio)}?download=1" download>Baixar</a>` : ''}
        ${item.midi ? `<a class="btn" href="${esc(item.midi)}?download=1" download>MIDI</a>` : ''}
        ${item.partitura ? `<button type="button" class="btn af-render"${running(item) ? ' disabled' : ''}>${svg('refresh')} Gerar de novo</button>` : ''}</div></header>
      <div class="panel-content">${steps(item)}
      ${item.camadas.length > 1 ? `<div class="af-layers" role="group" aria-label="Camadas">${item.camadas.map((layer, index) =>
        `<button type="button" class="chip" data-layer="${esc(layer.nome)}" aria-pressed="${!muted.has(layer.nome)}"><i style="background:${colors[index % colors.length]}"></i>${esc(layer.nome.replaceAll('_', ' '))}</button>`).join('')}
        <small class="sub">Ligue e desligue com a música tocando.</small></div>` : ''}
      <div class="af-score">${score(item)}<div class="af-lane"><div class="af-cursor"></div></div></div>
      ${warnings.length ? `<ul class="af-warnings">${warnings.map(text => `<li>${esc(text)}</li>`).join('')}</ul>` : ''}
      <dl class="metadata">${facts.map(([name, value]) => `<dt>${esc(name)}</dt><dd>${esc(value)}</dd>`).join('')}</dl>
      ${item.partitura ? `<details><summary>Ver a partitura em código</summary><pre class="log">${esc(item.partitura)}</pre></details>` : ''}</div>`;
  }

  const list = () => data.projetos.map(project => `<h3>${esc(project.id)}</h3>${project.itens.map(item => {
    const full = { ...item, project: project.id, key: `${project.id}/${item.nome}` };
    const [kind, text] = status(full);
    return `<button type="button" data-song="${esc(full.key)}"${full.key === current()?.key ? ' aria-current="true"' : ''}><span>${esc(item.ficha?.titulo || item.nome)}<small>${esc(origins[item.ficha?.origem] || 'Por código')}</small></span><em class="af-badge ${kind}">${esc(text)}</em></button>`;
  }).join('')}`).join('');

  const activity = () => data.historico.length ? data.historico.slice(0, 12).map(run => {
    const kind = { fazendo: 'doing', pronto: 'good', falhou: 'bad' }[run.estado];
    return `<li class="${kind}"><strong>${esc(commands[run.comando] || run.comando)}${run.alvo ? `: ${esc(run.alvo)}` : ''}</strong>
      <small>${esc(run.etapa)} · ${new Date(run.quando).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })} · ${run.segundos.toLocaleString('pt-BR')} s</small>
      ${run.detalhe ? `<small class="error">${esc(run.detalhe)}</small>` : ''}</li>`;
  }).join('') : '<li class="wait"><small>Nada rodou neste computador ainda.</small></li>';

  const bench = () => Object.entries(data.bench).map(([name, value]) =>
    `<li class="good"><strong>${esc(name)}</strong><small>${value.lufs} LUFS · afinação até ${value.afinacao} cents fora · ${clock(value.segundos)}</small></li>`).join('');

  function renderDetail() { target.querySelector('#af-detail').innerHTML = detail(current()); }
  function renderSides() {
    target.querySelector('#af-list').innerHTML = list();
    target.querySelector('#af-activity').innerHTML = activity();
    target.querySelector('#af-bench').innerHTML = bench();
  }
  async function loadNotes() {
    const item = current();
    notes = null;
    if (!item?.notas) return;
    const loaded = await fetch(item.notas, { signal }).then(response => response.ok ? response.json() : null).catch(() => null);
    if (current()?.key === item.key) notes = loaded;
  }

  target.innerHTML = `<div class="page-head"><div><h1>Forja de Áudio</h1><p class="sub">Músicas por código, vozes e áudios do Suno e do ElevenLabs. O agente trabalha e o processo aparece aqui.</p></div></div>
    <div class="af-layout"><nav class="panel recipe-list" id="af-list" aria-label="Músicas"></nav>
      <section class="panel" id="af-detail" aria-label="Música"></section>
      <aside class="panel"><header class="panel-title"><h2>Andamento</h2></header><ul class="af-feed" id="af-activity" aria-live="polite"></ul>
        <header class="panel-title"><h2>Bench medieval</h2></header><ul class="af-feed" id="af-bench"></ul></aside></div>`;
  renderSides();
  await loadNotes();
  if (signal.aborted) return;
  renderDetail();

  target.addEventListener('click', async event => {
    const button = event.target.closest('button');
    if (!button) return;
    const item = current();
    if (button.dataset.song) {
      stop();
      muted.clear();
      chosen = button.dataset.song;
      localStorage.setItem('forge-audio', chosen);
      renderSides();
      await loadNotes();
      renderDetail();
    } else if (button.dataset.layer !== undefined) {
      const layer = button.dataset.layer;
      if (!muted.delete(layer)) muted.add(layer);
      button.setAttribute('aria-pressed', String(!muted.has(layer)));
      const gain = player?.gains.get(layer)?.gain;
      gain?.setTargetAtTime(muted.has(layer) ? 0 : 1, player.context.currentTime, .12);
      target.querySelectorAll('.af-track').forEach((row, index) => row.classList.toggle('off', muted.has(notes[index].camada)));
    } else if (button.classList.contains('af-play')) await play(item);
    else if (button.classList.contains('af-render')) {
      button.disabled = true;
      try {
        const result = await post('/api/job', { engine: 'audio', action: 'tocar', project: item.project, asset: item.nome });
        announce(result.ok ? 'Música gerada e conferida.' : (result.stderr || result.stdout).trim().split('\n').at(-1));
      } catch (error) { announce(error.message); }
      button.disabled = false;
    }
  }, { signal });

  let last = JSON.stringify(data);
  const timer = setInterval(async () => {
    if (document.hidden) return;
    const fresh = await api('/api/audio', { signal }).catch(() => null);
    if (!fresh || signal.aborted || JSON.stringify(fresh) === last) return;
    const before = JSON.stringify(current());
    last = JSON.stringify(fresh);
    data = fresh;
    renderSides();
    if (JSON.stringify(current()) !== before || current() && Boolean(running(current())) !== Boolean(target.querySelector('.af-steps .doing'))) {
      stop();
      await loadNotes();
      renderDetail();
    }
  }, 2000);
  signal.addEventListener('abort', () => { clearInterval(timer); stop(); }, { once: true });
}
