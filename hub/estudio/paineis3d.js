// Inspetor e barra de tempo da Forja 3D. A cena fica em cena3d.js.
import { abrirCena, filhosDe, nomesDeTipo, tipoDe, visualPadrao, vistas } from './cena3d.js';
import { cenasMontadas } from './bancada2d.js';
import { h, bloco, botao, ficha, chave, escolha, segmentos, regua, campoNumero, numero, segundos, baixar, nomeDeArquivo } from './ui.js';

export const abas3d = [['animacoes', 'Animações'], ['hierarquia', 'Hierarquia'], ['rig', 'Rig'], ['textura', 'Textura'], ['visual', 'Visual'], ['medidas', 'Medidas'], ['gerar', 'Gerar'], ['arquivo', 'Arquivo']];
const repeticoes = [['original', 'Como no arquivo'], ['loop', 'Contínua'], ['once', 'Uma vez']];
const velocidades = [0.25, 0.5, 0.75, 1, 1.25, 1.5, 2].map((v) => [v, numero(v) + '×']);
const por = (el, ...filhos) => el.replaceChildren(...filhos.flat().filter((x) => x !== false && x !== null && x !== undefined && x !== '' && x !== 0));
const eBB = (f) => f.format === 'bbmodel';
const fps = (clipe) => clipe?.snapping || 24;

// project.json do 3D: peças, variantes e filtro de textura de cada uma.
const registros = new Map();
async function registroDe(projeto, entries) {
  const arquivo = entries.find((e) => e.path === `generated/projects/${projeto}/3d/project.json`);
  if (!arquivo) return null;
  const versao = arquivo.path + arquivo.mtime;
  if (!registros.has(versao)) registros.set(versao, fetch(arquivo.url).then((r) => r.json()).catch(() => { registros.delete(versao); return {}; }));
  return (await registros.get(versao)).assets || {};
}
// Peças registradas que ainda não têm modelo gravado.
export async function semModelo(projeto, entries) {
  const raiz = `generated/projects/${projeto}/3d/assets/`, prontas = new Set(entries.filter((e) => e.kind === 'cube' && e.path.startsWith(raiz)).map((e) => e.path.slice(raiz.length).split('/')[0]));
  return Object.keys((await registroDe(projeto, entries)) || {}).filter((id) => !prontas.has(id)).sort();
}
export async function pecaDe(entry, entries) {
  const raiz = `generated/projects/${entry.project}/3d/`;
  if (!entry.project || !entry.path.startsWith(raiz + 'assets/')) return null;
  const id = entry.path.slice(raiz.length + 7).split('/')[0], pecas = await registroDe(entry.project, entries);
  if (!pecas) return { id, raiz };
  const dados = pecas[id];
  return { id, raiz, cadastrada: Boolean(dados), dados: dados || {} };
}

export async function montar3d({ alvo, tempo, abas, corpo, ctx, opcoes }) {
  const { entry, entries, signal } = ctx, completo = Boolean(corpo);
  const peca = await pecaDe(entry, entries);
  const variantes = eBB(entry) ? Object.entries(peca?.dados?.variants || {}).map(([id, v]) => ({ id, arquivo: entries.find((e) => e.path === peca.raiz + v.path) })) : [];
  if (!variantes.some((v) => v.id === opcoes.variante && v.arquivo)) opcoes.variante = '';
  const cena = await abrirCena(alvo);
  if (signal.aborted) return;
  const vivo = {};
  cena.painel = null;
  cena.selecao = cena.tempo = cena.mudou = null;
  const visual = cena.visual;
  Object.assign(visual, opcoes.visual);
  const guardar = () => {
    opcoes.visual = Object.fromEntries(Object.entries(visual).filter(([k, v]) => v !== visualPadrao[k]));
    ctx.guardar();
  };
  const aplicar = (mudanca) => { Object.assign(visual, mudanca); cena.aplicarVisual(); guardar(); };
  const variante = () => variantes.find((v) => v.id === opcoes.variante)?.arquivo;
  const abrir = () => {
    const v = variante();
    return cena.abrir({ chave: entry.path, versao: [entry.mtime, v?.path, v?.mtime].join('|'), url: entry.url, bbmodel: eBB(entry), nome: ctx.nome, textura: v?.url, filtro: peca?.dados?.texture_filter, identidade: JSON.stringify([entry.path, opcoes.variante]) }, signal);
  };

  // Barra de tempo, embaixo do palco.
  function barraDeTempo() {
    const clips = cena.modelo?.clips;
    tempo.classList.toggle('tempo', Boolean(clips?.names.length));
    if (!clips?.names.length) {
      tempo.textContent = completo ? 'Arraste para girar · Roda para aproximar · Botão direito para mover' : '';
      return;
    }
    const ico = (nome, texto, acao) => h('button', { type: 'button', title: texto, 'aria-label': texto, svg: ctx.icon(nome), onclick: acao });
    const tocar = ico('play', 'Tocar', () => alternar());
    const alternar = () => (clips.playing ? clips.pause() : (clips.clip || clips.select(clips.names[0]), clips.play()));
    const linha = h('input', { type: 'range', min: '0', step: '0.001', 'aria-label': 'Linha do tempo', onpointerdown: () => { vivo.arrasto = clips.playing; clips.pause(); }, oninput: (e) => clips.seek(e.target.valueAsNumber), onchange: () => { if (vivo.arrasto) clips.play(); vivo.arrasto = false; } });
    const mover = (delta) => { clips.pause(); clips.seek(clips.time + delta); };
    linha.addEventListener('keydown', (e) => {
      const passo = { ArrowLeft: -0.05, ArrowRight: 0.05 }[e.key];
      if (passo) { e.preventDefault(); mover(passo); }
    });
    const relogio = h('span', { class: 'relogio' });
    const clipe = h('select', { 'aria-label': 'Animação', onchange: (e) => (e.target.value ? (clips.select(e.target.value), clips.play()) : clips.basePose()) }, h('option', { value: '' }, 'Pose base'), clips.names.map((n) => h('option', { value: n }, n)));
    const quadro = () => 1 / fps(clips.clip);
    tempo.replaceChildren(
      ico('inicio', 'Voltar ao início', () => clips.seek(0)), ico('back', 'Quadro anterior', () => mover(-quadro())), tocar, ico('arrow', 'Próximo quadro', () => mover(quadro())), linha, relogio,
      ...(completo ? [
        h('select', { 'aria-label': 'Velocidade', title: 'Velocidade', onchange: (e) => { cena.tocador.speed = clips.speed = Number(e.target.value); vivo.sincronizar?.(); } }, velocidades.map(([v, t]) => h('option', { value: String(v) }, t))),
        h('select', { 'aria-label': 'Repetição', title: 'Repetição', onchange: (e) => { cena.tocador.repeat = clips.repeat = e.target.value; vivo.sincronizar?.(); } }, repeticoes.map(([v, t]) => h('option', { value: v }, t))),
      ] : [clipe]),
    );
    const [vel, rep] = completo ? tempo.querySelectorAll('select') : [];
    let ultimo;
    cena.tempo = () => {
      const { time, length, playing, clip } = clips, estado = playing + '|' + clip?.name;
      linha.max = String(length || 0);
      linha.value = String(time);
      linha.disabled = !clip;
      relogio.textContent = `${segundos(time)} / ${segundos(length)} s · q ${Math.round(time * fps(clip))}`;
      if (vel) { vel.value = String(clips.speed); rep.value = clips.repeat; } else clipe.value = clip?.name || '';
      vivo.tempo?.();
      if (estado === ultimo) return;
      ultimo = estado;
      tocar.innerHTML = ctx.icon(playing ? 'pause' : 'play');
      tocar.title = playing ? 'Pausar' : 'Tocar';
      tocar.setAttribute('aria-label', tocar.title);
      vivo.clipe?.();
    };
    vivo.alternar = alternar;
    cena.tempo();
  }

  const paineis = {
    animacoes() {
      const { clips } = cena.modelo, dados = cena.modelo.modelData?.animations || cena.modelo.gltf?.animations || [];
      if (!clips.names.length) return por(corpo, h('p', { class: 'nota' }, 'Este modelo não tem animações.'));
      const lista = h('div', { class: 'lista clipes' }), busca = h('input', { type: 'search', placeholder: 'Buscar animação', 'aria-label': 'Buscar animação', oninput: () => listar() });
      const achar = (t) => dados.filter((c) => c.name.replaceAll('_', ' ').toLocaleLowerCase().includes(t.replaceAll('_', ' ').trim().toLocaleLowerCase()));
      if (ctx.buscaClipe && achar(ctx.buscaClipe).length) busca.value = ctx.buscaClipe;
      // Anterior e próximo seguem para o outro pacote quando há mais de um na lista.
      const vizinho = (passo) => {
        const i = clips.names.indexOf(clips.clip?.name), novo = i < 0 ? (passo > 0 ? 0 : clips.names.length - 1) : i + passo;
        if (!clips.names[novo]) {
          opcoes.entrada = passo;
          if (ctx.vizinho?.(passo)) return;
          opcoes.entrada = 0;
        }
        clips.select(clips.names[(novo + clips.names.length) % clips.names.length]);
        clips.play();
      };
      const avancar = chave('Avançar sozinho', opcoes.avancar, (v) => { opcoes.avancar = v; clips.repeat = v ? 'once' : cena.tocador.repeat; cena.tempo(); });
      const listar = () => {
        lista.replaceChildren(...achar(busca.value).map((c) => {
          const nome = c.name;
          // Um clique em qualquer parte da linha toca. Outro clique na mesma linha pausa.
          const tocar = () => { if (clips.clip?.name === nome && clips.playing) return clips.pause(); if (clips.clip?.name !== nome) clips.select(nome); clips.play(); };
          return h('div', { class: 'item', 'data-clipe': nome }, h('button', { type: 'button', class: 'mini', svg: ctx.icon('play'), 'aria-label': 'Tocar ' + nome, onclick: tocar }), botao(nome, tocar, { class: 'nome' }), h('small', {}, segundos(c.length ?? c.duration) + ' s'));
        }));
        if (!lista.childElementCount) lista.append(h('p', { class: 'nota' }, 'Nenhuma animação com esse nome.'));
        vivo.clipe();
      };
      vivo.clipe = () => {
        for (const item of lista.querySelectorAll('.item')) {
          const atual = item.dataset.clipe === clips.clip?.name;
          item.classList.toggle('on', atual);
          item.querySelector('.nome').setAttribute('aria-pressed', String(atual));
          const mini = item.querySelector('.mini'), tocando = atual && clips.playing;
          mini.innerHTML = ctx.icon(tocando ? 'pause' : 'play');
          mini.setAttribute('aria-label', (tocando ? 'Pausar ' : 'Tocar ') + item.dataset.clipe);
        }
      };
      const posicao = campoNumero('Posição em segundos', clips.time, { passo: 0.05, min: 0, mudar: (v) => { clips.pause(); clips.seek(v); } });
      const estado = h('p', { class: 'nota', role: 'status' });
      vivo.tempo = () => {
        if (document.activeElement !== posicao || clips.playing) posicao.receber(Number(clips.time.toFixed(3)));
        const fim = clips.clip && !clips.playing && clips.length > 0 && clips.time >= clips.length - 1e-4;
        // O tocador pausa um instante antes de marcar o fim. Só conta como fim o que vinha tocando.
        if (clips.playing) vivo.tocava = performance.now();
        else if (fim && opcoes.avancar && performance.now() - vivo.tocava < 150) { vivo.tocava = 0; queueMicrotask(() => vizinho(1)); }
        const texto = clips.clip ? (clips.playing ? 'Tocando ' : 'Parada em ') + clips.clip.name : 'Pose base, sem animação';
        if (estado.textContent !== texto) estado.textContent = texto;
      };
      const vel = escolha('Velocidade', velocidades, clips.speed, (v) => { cena.tocador.speed = clips.speed = Number(v); cena.tempo(); }), rep = escolha('Repetição', repeticoes, clips.repeat, (v) => { cena.tocador.repeat = clips.repeat = v; cena.tempo(); });
      vivo.sincronizar = () => { vel.querySelector('select').value = String(clips.speed); rep.querySelector('select').value = clips.repeat; };
      por(corpo, 
        bloco('', h('div', { class: 'linha' }, h('b', {}, clips.names.length + (clips.names.length === 1 ? ' animação' : ' animações')), botao('Pose base', () => clips.basePose())), busca, lista),
        bloco('Reprodução', h('div', { class: 'dois' }, botao('Anterior', () => vizinho(-1), { 'aria-label': 'Animação anterior' }), botao('Próxima', () => vizinho(1), { 'aria-label': 'Próxima animação' })), avancar, h('div', { class: 'dois' }, vel, rep), h('label', { class: 'campo' }, h('span', {}, 'Posição (s)'), posicao), h('div', { class: 'dois' }, botao('− 0,05 s', () => { clips.pause(); clips.seek(clips.time - 0.05); }), botao('+ 0,05 s', () => { clips.pause(); clips.seek(clips.time + 0.05); })), estado),
      );
      listar();
      if (opcoes.avancar) clips.repeat = 'once';
      if (/^Animations\//.test(entry.path)) corpo.append(bloco('Pacote', ficha([['Movimento de raiz', /(?:^|_)RM\./i.test(entry.name) ? 'Incluído' : 'Sem, é a versão parada'], ['Modelo', 'Rig original do pacote']])));
      if (opcoes.entrada) {
        const nome = opcoes.entrada > 0 ? clips.names[0] : clips.names.at(-1);
        opcoes.entrada = 0;
        clips.select(nome);
        clips.play();
      }
      vivo.tempo();
    },
    hierarquia() {
      const raiz = cena.modelo.object, arvore = h('div', { class: 'lista arvore', role: 'tree', 'aria-label': 'Hierarquia' });
      const aberto = (cena.uso.abertos ??= new Set([raiz])), limite = new Map();
      const busca = h('input', { type: 'search', placeholder: 'Buscar parte', 'aria-label': 'Buscar parte', oninput: () => listar() });
      const nos = new Map();
      const pai = (no) => { let p = no.parent; while (p && p !== raiz && p.userData?.internal) p = p.parent; return p; };
      const listar = (foco) => {
        const q = busca.value.trim().toLocaleLowerCase();
        let achados = null;
        if (q) {
          achados = new Set();
          raiz.traverse((n) => { if (!n.userData?.internal && (n.name || '').toLocaleLowerCase().includes(q)) for (let p = n; p; p = p === raiz ? null : pai(p)) achados.add(p); });
        }
        nos.clear();
        const linhas = [];
        const descer = (no, nivel) => {
          if (achados && !achados.has(no)) return;
          const filhos = filhosDe(no).filter((f) => !achados || achados.has(f)), mostra = achados ? true : aberto.has(no), tipo = tipoDe(no), nome = no.name || nomesDeTipo[tipo] || tipo;
          const abrirNo = (sim) => { aberto[sim ? 'add' : 'delete'](no); listar(no); };
          const linha = h('div', { class: 'item no' + (no.visible ? '' : ' oculto'), role: 'treeitem', tabIndex: -1, 'aria-level': String(nivel + 1), 'aria-selected': String(no === cena.escolhido), 'aria-expanded': filhos.length ? String(mostra) : undefined, style: '--nivel:' + Math.min(nivel, 12), title: nome + ' · ' + (nomesDeTipo[tipo] || tipo), onclick: () => cena.escolher(no), ondblclick: () => filhos.length && abrirNo(!mostra) },
            h('button', { type: 'button', tabIndex: -1, class: 'seta' + (mostra ? ' aberta' : ''), style: filhos.length ? '' : 'visibility:hidden', 'aria-label': (mostra ? 'Fechar ' : 'Abrir ') + nome, svg: ctx.icon('next'), onclick: (e) => { e.stopPropagation(); abrirNo(!mostra); } }),
            h('span', { class: 'tipo', svg: ctx.icon({ bone: 'osso', armature: 'osso', group: 'projects' }[tipo] || 'cube') }), h('span', { class: 'nome' }, nome),
            h('button', { type: 'button', tabIndex: -1, class: 'mini olho', 'aria-label': (no.visible ? 'Ocultar ' : 'Mostrar ') + nome, 'aria-pressed': String(no.visible), svg: ctx.icon(no.visible ? 'olho' : 'olhoFechado'), onclick: (e) => { e.stopPropagation(); no.visible = !no.visible; listar(no); } }));
          linha.addEventListener('keydown', (e) => {
            if (e.target !== linha) return;
            const vizinho = { ArrowDown: 1, ArrowUp: -1 }[e.key];
            if (vizinho) { e.preventDefault(); const todas = [...arvore.querySelectorAll('.no')]; todas[todas.indexOf(linha) + vizinho]?.focus(); }
            else if (e.key === 'Enter') cena.escolher(no);
            else if (e.key === 'ArrowRight' && filhos.length && !mostra) { e.preventDefault(); abrirNo(true); }
            else if (e.key === 'ArrowLeft') { e.preventDefault(); if (mostra && filhos.length && !achados) abrirNo(false); else nos.get(pai(no))?.focus(); }
          });
          nos.set(no, linha);
          linhas.push(linha);
          if (!mostra) return;
          const max = limite.get(no) || 75;
          for (const f of filhos.slice(0, max)) descer(f, nivel + 1);
          if (filhos.length > max) linhas.push(botao(`Mostrar mais (${filhos.length - max})`, () => { limite.set(no, max + 75); listar(no); }, { class: 'mais' }));
        };
        descer(raiz, 0);
        arvore.replaceChildren(...(linhas.length ? linhas : [h('p', { class: 'nota' }, 'Nenhuma parte com esse nome.')]));
        const ativo = nos.get(foco) || nos.get(cena.escolhido) || linhas[0];
        if (ativo?.matches?.('.no')) { ativo.tabIndex = 0; if (foco) ativo.focus({ preventScroll: true }); }
      };
      vivo.escolha = (no, doPalco) => {
        if (no && doPalco) {
          busca.value = '';
          for (let f = no, p = pai(no); p; f = p, p = p === raiz ? null : pai(p)) { aberto.add(p); const i = filhosDe(p).indexOf(f); if (i >= (limite.get(p) || 75)) limite.set(p, i + 1); }
          listar();
          nos.get(no)?.scrollIntoView({ block: 'nearest' });
        } else for (const [n, linha] of nos) { linha.setAttribute('aria-selected', String(n === no)); linha.tabIndex = n === no ? 0 : -1; }
        transformacao();
      };
      const detalhe = h('div', { class: 'transformacao' });
      const transformacao = () => {
        const no = cena.escolhido;
        if (!no) return detalhe.replaceChildren(h('p', { class: 'nota' }, 'Clique numa parte da lista ou do modelo para ver posição e rotação.'));
        const eixos = (v, f = 1) => ['x', 'y', 'z'].map((e) => numero(v[e] * f, 2)).join(' / ');
        detalhe.replaceChildren(h('b', {}, no.name || nomesDeTipo[tipoDe(no)]), ficha([['Tipo', nomesDeTipo[tipoDe(no)] || tipoDe(no)], ['Posição', eixos(no.position)], ['Rotação (°)', eixos(no.rotation, 180 / Math.PI)], ['Partes dentro', filhosDe(no).length]]));
      };
      let texto;
      vivo.quadro = () => {
        const no = cena.escolhido, novo = no && [no.position.toArray(), no.rotation.toArray()].join();
        if (novo !== texto) { texto = novo; transformacao(); }
      };
      const mostrarTudo = () => { raiz.traverse((n) => { if (n.userData?.uuid || n === raiz) n.visible = true; }); listar(); };
      por(corpo, bloco('', busca, arvore, h('div', { class: 'dois' }, botao('Mostrar tudo', mostrarTudo), botao('Limpar seleção', () => cena.escolher(null)))), bloco('Seleção', detalhe), bloco('Apoio no modelo', chave('Esqueleto', visual.osso, (v) => aplicar({ osso: v })), chave('Pivôs', visual.pivo, (v) => aplicar({ pivo: v }))));
      listar();
      if (cena.escolhido) vivo.escolha(cena.escolhido, true);
      transformacao();
    },
    rig: () => painelDoRig({ cena, corpo, vivo, ctx, entry, textura: variante()?.url }),
    textura() {
      const mesmos = peca ? entries.filter((e) => e.kind === 'cube' && e.path.startsWith(peca.raiz + 'assets/' + peca.id + '/')) : [];
      const dados = cena.modelo.modelData, folhas = cena.modelo.parser?.textureList || [];
      const imagens = h('div', { class: 'texturas' });
      if (dados) (dados.textures || []).forEach((t, i) => {
        const img = folhas[i]?.image || (i === 0 && folhas[0]?.image);
        imagens.append(h('figure', {}, img ? h('img', { src: img.currentSrc || img.src, alt: 'Textura ' + (t.name || i + 1) }) : h('span', { class: 'falta' }, 'Imagem ausente'), h('figcaption', {}, (t.name || 'Textura ' + (i + 1)) + (img ? ` · ${img.width} × ${img.height}` : ''))));
      });
      else {
        const vistas = new Set();
        cena.modelo.object.traverse((n) => [n.userData?.originalMaterial || n.material].flat().filter(Boolean).forEach((m) => { const t = m.userData.forgeTexture || m.map; if (t?.image) vistas.add(t); }));
        for (const t of vistas) {
          const tela = h('canvas', { width: t.image.width, height: t.image.height, role: 'img', 'aria-label': 'Textura ' + (t.name || '') });
          tela.getContext('2d').drawImage(t.image, 0, 0);
          imagens.append(h('figure', {}, tela, h('figcaption', {}, [t.name, `${t.image.width} × ${t.image.height}`].filter(Boolean).join(' · '))));
        }
      }
      por(corpo, 
        mesmos.length > 1 && bloco('Versão da peça', escolha('Arquivo', mesmos.map((e) => [e.path, eBB(e) ? 'BBModel, o editável' : e.format.toUpperCase() + ' · ' + e.name]), entry.path, (p) => ctx.abrirArquivo(entries.find((e) => e.path === p)))),
        variantes.length && bloco('Variante de textura', escolha('Variante', [['', 'A do BBModel'], ...variantes.map((v) => [v.id, v.id + (v.arquivo ? '' : ' (ainda não gerada)')])], opcoes.variante || '', (v) => { opcoes.variante = v; ctx.guardar(); abrir().then((m) => m && mostrar(), () => {}); })),
        bloco('Imagens', imagens.childElementCount ? imagens : h('p', { class: 'nota' }, 'Este modelo não usa textura.')),
        bloco('Exibição', chave('Texturas', visual.textura, (v) => aplicar({ textura: v })), chave('Suavizar pixels', (visual.filtro || cena.filtroPadrao) === 'linear', (v) => aplicar({ filtro: v ? 'linear' : 'nearest' }))),
      );
      for (const o of corpo.querySelectorAll('select[aria-label=Variante] option')) if (/ainda não/.test(o.textContent)) o.disabled = true;
    },
    visual() {
      const ref = cena.referencia, deslocar = (i) => campoNumero('Deslocamento ' + 'XYZ'[i], ref.offset[i], { mudar: (v) => { ref.offset[i] = v; ref.update(); } });
      const controles = h('div', { class: 'grupo' });
      const referencia = () => {
        controles.replaceChildren(...(ref.texture ? [
          chave('Mostrar', ref.visible, (v) => { ref.visible = v; ref.update(); }),
          h('div', { class: 'dois' }, escolha('Lugar', [['backdrop', 'Atrás'], ['overlay', 'Na frente']], ref.mode, (v) => ref.setMode(v)), escolha('Vista', vistas.slice(1), ref.view, (v) => ref.setView(v))),
          regua('Opacidade', { min: 0, max: 100, step: 1, valor: Math.round(ref.opacity * 100), mostrar: (v) => v + '%', mudar: (v) => ref.setOpacity(v / 100) }),
          regua('Escala', { min: 0.1, max: 3, step: 0.05, valor: ref.scale, mostrar: (v) => numero(v, 2) + '×', mudar: (v) => ref.setScale(v) }),
          h('fieldset', { class: 'vetor' }, h('legend', {}, 'Deslocamento'), [0, 1, 2].map((i) => h('label', {}, 'XYZ'[i], deslocar(i)))),
          botao('Remover imagem', () => { ref.remove(); referencia(); }),
        ] : [h('p', { class: 'nota' }, 'Coloque um desenho ou foto junto do modelo para comparar. A imagem não é enviada nem guardada.')]));
      };
      const camera = segmentos('Câmera', [['perspective', 'Perspectiva'], ['orthographic', 'Ortográfica']], visual.camera, (v) => { cena.trocarCamera(v); guardar(); });
      const vista = h('div', { class: 'vistas' }, vistas.map(([v, t]) => botao(t, () => { cena.enquadrar(v); opcoes.vista = v === 'iso' ? '' : v; for (const b of camera.children) b.setAttribute('aria-pressed', String(b.dataset.valor === visual.camera)); guardar(); })));
      por(corpo, 
        bloco('Câmera', camera, vista),
        bloco('Modelo', chave('Iluminação', visual.luz, (v) => aplicar({ luz: v })), chave('Texturas', visual.textura, (v) => aplicar({ textura: v })), chave('Suavizar pixels', (visual.filtro || cena.filtroPadrao) === 'linear', (v) => aplicar({ filtro: v ? 'linear' : 'nearest' })), chave('Malha em linhas', visual.malha, (v) => aplicar({ malha: v }))),
        bloco('Palco', chave('Grade', visual.grade, (v) => aplicar({ grade: v })), h('p', { class: 'nota' }, 'Cada quadrado mede ' + numero(cena.quadrado) + (cena.modelo.kind === 'glb' ? ' m.' : ' unidades do BBModel.')), chave('Eixos', visual.eixos, (v) => aplicar({ eixos: v })), escolha('Fundo', [['forja', 'Forja'], ['neutro', 'Cinza'], ['claro', 'Claro'], ['preto', 'Preto'], ['nenhum', 'Transparente']], visual.fundo, (v) => aplicar({ fundo: v }))),
        bloco('Imagem de referência', h('label', { class: 'btn escolher' }, 'Escolher imagem', h('input', { type: 'file', class: 'arquivoEscondido', accept: 'image/*', 'aria-label': 'Escolher imagem de referência', onchange: async (e) => { const f = e.target.files[0]; if (!f) return; const url = URL.createObjectURL(f); if (!(await ref.load(url))) ctx.toast('A imagem não abriu.'); URL.revokeObjectURL(url); ref.update(cena.modelo?.bbox); referencia(); } })), controles),
        bloco('', botao('Voltar ao padrão', () => { Object.assign(visual, visualPadrao); opcoes.vista = ''; aplicar({}); cena.enquadrar(); paineis.visual(); })),
      );
      referencia();
    },
    medidas() {
      const m = cena.modelo, bb = eBB(entry), s = modelStatistics(m), dados = bb ? m.modelData : m.gltf?.parser?.json || {}, trio = (v, sep) => v?.map((n) => numero(n)).join(sep);
      const json = h('pre'), texturas = dados.textures || [];
      por(corpo, 
        bloco('Geometria', ficha([['Vértices', s.vertices], ['Arestas', s.edges], ['Polígonos', s.faces], ['Triângulos', s.triangles]]), h('p', { class: 'nota' }, bb ? 'Arestas do contorno de cada polígono.' : 'No GLB, as arestas incluem as diagonais dos triângulos.')),
        bloco('Topologia', ficha([['Faces de 3 lados', s.triangularFaces], ['Faces de 4 lados', s.quads], ['Faces de 5 ou mais', s.ngons], ['Vértices no buffer', s.bufferVertices]])),
        bloco('Dimensões', ficha([['Tamanho X × Y × Z', trio(m.bbox.size, ' × ')], ['Centro', trio(m.bbox.center, ' / ')], ['Mínimo', trio(m.bbox.min, ' / ')], ['Máximo', trio(m.bbox.max, ' / ')]])),
        bloco('Estrutura', ficha([['Malhas', s.meshes], ['Cubos', bb ? s.cubes : null], ['Grupos', bb ? s.groups : null], ['Nós', dados.nodes?.length], ['Cenas', dados.scenes?.length], ['Armações', bb ? s.armatures : dados.skins?.length], ['Ossos', s.bones], ['Malhas com pele', s.skinnedMeshes], ['Linhas', s.lines || null], ['Pontos', s.points || null]])),
        bloco('Arquivo', ficha([['Nome', dados.name || entry.name], ['Formato', entry.format.toUpperCase()], ['Versão', dados.meta?.format_version ?? dados.asset?.version], ['Tipo', dados.meta?.model_format], ['Identificador', dados.model_identifier], ['Gerador', dados.asset?.generator], ['Direitos', dados.asset?.copyright], ['Bytes', entry.size], ['Alterado em', new Date(entry.mtime).toLocaleString('pt-BR')]])),
        bloco('Materiais e texturas', ficha([['Materiais em uso', s.materials], ['Texturas', texturas.length], ['Imagens', bb ? null : dados.images?.length || 0], ['Área de UV', dados.resolution && `${dados.resolution.width} × ${dados.resolution.height}`], ['Variante', opcoes.variante], ...texturas.map((t, i) => ['Textura ' + (i + 1), t.name || dados.images?.[t.source]?.name || 'Sem nome'])])),
        bloco('Animações', ficha([['Quantidade', m.clips.names.length], ...(m.clips.animations || []).map((c) => [c.name, segundos(c.length ?? c.duration) + ' s' + (c.loop ? ' · ' + ({ loop: 'contínua', once: 'uma vez', hold: 'segura no fim' }[c.loop] || c.loop) : '')])])),
        h('details', { ontoggle: (e) => { if (e.target.open && !json.textContent) json.textContent = JSON.stringify(sourceMetadata(m), (_, v) => (typeof v === 'string' && v.startsWith('data:') ? '[dados incorporados]' : v), 2); } }, h('summary', {}, 'Dados originais em JSON'), json),
      );
    },
    gerar: () => painelDeGeracao({ corpo, ctx, entry, entries, peca, signal, opcoes }),
    arquivo() {},
  };

  const mostrar = () => {
    if (!cena.modelo || signal.aborted) return;
    barraDeTempo();
    if (!completo) return;
    for (const k of ['tempo', 'clipe', 'quadro', 'escolha', 'sincronizar', 'junta', 'sair']) { if (k === 'sair') vivo.sair?.(); vivo[k] = null; }
    const aba = opcoes.aba || (cena.modelo.clips.names.length ? 'animacoes' : 'hierarquia');
    for (const b of abas.children) { const atual = b.dataset.aba === aba; b.setAttribute('aria-selected', String(atual)); b.tabIndex = atual ? 0 : -1; }
    corpo.hidden = aba === 'arquivo';
    ctx.arquivo.hidden = aba !== 'arquivo';
    corpo.setAttribute('aria-label', abas3d.find(([k]) => k === aba)[1]);
    corpo.scrollTop = 0;
    paineis[aba]();
  };
  if (completo) {
    abas.replaceChildren(...abas3d.map(([k, nome]) => h('button', { type: 'button', role: 'tab', 'data-aba': k, onclick: () => { opcoes.aba = k; ctx.guardar(); mostrar(); } }, nome)));
    abas.onkeydown = (e) => {
      const passo = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!passo) return;
      e.preventDefault();
      const lista = [...abas.children], novo = lista[(lista.indexOf(document.activeElement) + passo + lista.length) % lista.length];
      novo.click();
      novo.focus();
    };
  }
  cena.painel = { quadro: () => vivo.quadro?.(), junta: (id) => vivo.junta?.(id) };
  cena.selecao = (no, doPalco) => {
    cena.ficha.hidden = !no || !completo;
    if (no) cena.ficha.replaceChildren(h('span', {}, no.name || nomesDeTipo[tipoDe(no)]), botao('Ver na hierarquia', () => { opcoes.aba = 'hierarquia'; ctx.guardar(); mostrar(); }), botao('✕', () => cena.escolher(null), { 'aria-label': 'Limpar seleção' }));
    vivo.escolha?.(no, doPalco);
  };
  cena.mudou = () => { cena.uso.abertos = null; mostrar(); };
  signal.addEventListener('abort', () => {
    vivo.sair?.();
    vivo.sair = null;
    if (cena.painel && cena.dono === signal) { cena.painel = null; cena.selecao = cena.tempo = cena.mudou = null; }
  }, { once: true });
  cena.dono = signal;
  const antes = cena.modelo && cena.chave === entry.path;
  const pronto = await abrir();
  if (!pronto || signal.aborted) return;
  cena.aplicarVisual();
  cena.selecao(cena.escolhido);
  if (!antes) {
    if (opcoes.orbita) cena.orbitar(...opcoes.orbita);
    else if (opcoes.vista) cena.enquadrar(opcoes.vista);
  }
  mostrar();
  return {
    alternar: () => vivo.alternar?.(),
    enquadrar: () => { opcoes.vista = ''; cena.enquadrar(); guardar(); },
    capturar: () => baixar(nomeDeArquivo(ctx.nome.split(' · ')[0].replace(/\.\w+$/, '')) + '_render.png', cena.capturar()),
  };
}

// Pose e repouso das juntas. O rascunho fica nesta aba do navegador; o arquivo original não muda.
function painelDoRig({ cena, corpo, vivo, ctx, textura }) {
  const rig = cena.rig, clips = cena.modelo.clips, padrao = { position: [0, 0, 0], rotation: [0, 0, 0], scale: [1, 1, 1] };
  if (!rig.entries.size) return por(corpo, h('p', { class: 'nota' }, 'Este modelo não tem juntas.'));
  let modo = cena.uso.modoRig || 'pose';
  if (!rig.entries.has(cena.uso.junta3d)) cena.uso.junta3d = rig.entries.keys().next().value;
  const estado = h('p', { class: 'nota', role: 'status' }, rig.sourceChanged ? 'O rig do arquivo mudou desde o último rascunho. O rascunho antigo foi ignorado.' : '');
  const guardar = (texto = '') => { estado.textContent = rig.saveDraft() ? texto : 'O navegador não guardou o rascunho. Baixe o BBModel para não perder.'; marca(); };
  const alterado = () => rig.rest.size || rig.library.length || [...(rig.pose?.values() || [])].some((v) => Object.keys(v).length);
  const aviso = h('p', { class: 'alerta', hidden: true }, 'Há edição sua neste rig, guardada só nesta aba. O arquivo do projeto não mudou.');
  const marca = () => { aviso.hidden = !rig.editavel || !(rig.rest.size || rig.library.length || cena.uso.mexeu && alterado()); };
  const antes = { clipe: clips.clip?.name, tempo: clips.time, tocando: clips.playing };
  const doQuadro = rig.editavel && clips.clip ? rig.capturePose() : null;
  const ver = () => rig.previewPose(modo === 'pose' ? rig.pose : null);
  if (rig.editavel) { rig.pose ??= new Map(); clips.basePose(); ver(); }
  vivo.sair = () => {
    cena.sobre.hidden = true;
    if (rig.editavel && cena.rig === rig) {
      clips.basePose();
      if (antes.clipe) { clips.select(antes.clipe); clips.seek(antes.tempo); if (antes.tocando) clips.play(); }
    }
  };
  // A barra de tempo manda: tocar uma animação encerra a prévia da pose até a próxima edição.
  let mostrarJuntas = true;
  vivo.quadro = () => (mostrarJuntas ? cena.rigTela.draw(rig, cena.uso.junta3d) : cena.rigTela.hide());
  const busca = h('input', { type: 'search', placeholder: 'Buscar junta', 'aria-label': 'Buscar junta', oninput: () => listar() }), lista = h('div', { class: 'lista juntas' }), campos = h('div', { class: 'grupo' });
  const listar = () => {
    const q = busca.value.trim().toLocaleLowerCase();
    lista.replaceChildren(...[...rig.entries.values()].filter((j) => (j.path || j.id).toLocaleLowerCase().includes(q)).map((j) => botao(j.object.name || 'Junta', () => vivo.junta(j.id), { class: 'item', 'data-junta': j.id, title: j.path, style: '--nivel:' + Math.min(j.depth, 9), 'aria-pressed': String(j.id === cena.uso.junta3d) })));
    if (!lista.childElementCount) lista.append(h('p', { class: 'nota' }, 'Nenhuma junta com esse nome.'));
  };
  vivo.junta = (id) => {
    cena.uso.junta3d = id;
    for (const b of lista.querySelectorAll('.item')) { const a = b.dataset.junta === id; b.setAttribute('aria-pressed', String(a)); if (a) b.scrollIntoView({ block: 'nearest' }); }
    editar();
  };
  const pararClipe = () => { if (clips.clip) clips.basePose(); };
  const vetor = (titulo, canal, valores, j, travado) => {
    const mudar = (eixo, valor, fim = true) => {
      cena.uso.mexeu = true;
      pararClipe();
      if (modo === 'rest') {
        const v = [...rig.restValues(j)[canal]];
        v[eixo] = valor;
        rig.rest.set(j.id, { ...rig.rest.get(j.id), [canal]: v });
        rig.applyRest();
      } else {
        const v = [...(rig.pose.get(j.id)?.[canal] || padrao[canal])];
        v[eixo] = valor;
        rig.pose.set(j.id, { ...rig.pose.get(j.id), [canal]: v });
        ver();
      }
      if (fim) guardar();
    };
    return h('fieldset', { class: 'vetor' }, h('legend', {}, titulo), [0, 1, 2].map((eixo) => {
      const nome = titulo + ' ' + 'XYZ'[eixo], gira = canal === 'rotation';
      const campo = campoNumero(nome, valores[eixo], { passo: gira ? 1 : 0.1, disabled: travado || j.locked, mudar: (v) => { if (barra) barra.value = String(v); mudar(eixo, v); } });
      const barra = modo === 'pose' && gira ? h('input', { type: 'range', min: '-180', max: '180', step: '1', disabled: j.locked, 'aria-label': 'Girar ' + 'XYZ'[eixo], oninput: (e) => { campo.receber(e.target.valueAsNumber); mudar(eixo, e.target.valueAsNumber, false); }, onchange: () => guardar() }) : null;
      if (barra) barra.value = String(valores[eixo]);
      return h('label', {}, 'XYZ'[eixo], campo, barra);
    }));
  };
  const arredondar = (v) => v?.map((n) => Number(Number(n).toFixed(5)));
  const editar = () => {
    const j = rig.entries.get(cena.uso.junta3d), titulo = h('div', { class: 'linha' }, h('b', { title: j.path }, j.object.name || 'Junta'), h('small', {}, j.control && !j.native ? 'Grupo' : 'Osso'));
    if (!rig.editavel) return campos.replaceChildren(titulo, h('p', { class: 'nota' }, 'No GLB o rig é só para ver. Abra o BBModel da peça para editar.'));
    const repouso = rig.restValues(j), pose = rig.pose.get(j.id) || {}, liga = modo === 'rest' && j.native && j.parent?.native;
    campos.replaceChildren(...[titulo, j.locked && h('p', { class: 'alerta' }, 'Esta junta está bloqueada no arquivo.'),
      vetor(modo === 'rest' ? 'Pivô local' : 'Deslocamento', 'position', modo === 'rest' ? repouso.position : arredondar(pose.position) || padrao.position, j, liga && repouso.connected),
      vetor('Rotação (°)', 'rotation', modo === 'rest' ? repouso.rotation : arredondar(pose.rotation) || padrao.rotation, j),
      modo === 'pose' && vetor('Escala', 'scale', pose.scale || padrao.scale, j),
      modo === 'rest' && j.native && h('label', { class: 'campo' }, h('span', {}, 'Comprimento'), campoNumero('Comprimento', repouso.length, { min: 0.00000001, disabled: j.locked, mudar: (v) => mudarRepouso(j, { length: v }) })),
      liga && chave('Encaixar na ponta do pai', repouso.connected, (v) => { mudarRepouso(j, { connected: v, position: rig.restValues(j).position }); editar(); }, { disabled: j.locked }),
      !j.locked && botao('Restaurar junta', () => { pararClipe(); if (modo === 'rest') { rig.rest.delete(j.id); rig.applyRest(); } else { rig.pose.delete(j.id); ver(); } guardar('Junta restaurada.'); editar(); })].filter(Boolean));
  };
  const mudarRepouso = (j, m) => { pararClipe(); rig.rest.set(j.id, { ...rig.rest.get(j.id), ...m }); rig.applyRest(); guardar(); };
  const usar = (pose, texto) => { cena.uso.mexeu = true; pararClipe(); rig.pose = new Map(pose); ver(); guardar(texto); editar(); };
  const poses = h('div', { class: 'grupo' });
  const listarPoses = (atual) => {
    poses.parentNode && (poses.parentNode.hidden = modo !== 'pose');
    if (modo !== 'pose') return poses.replaceChildren();
    const nome = h('input', { maxlength: '60', placeholder: 'Nome da pose', 'aria-label': 'Nome da pose', onkeydown: (e) => { if (e.key === 'Enter') salvar(); } });
    const salvar = () => {
      const n = nome.value.trim();
      if (!n) { estado.textContent = 'Dê um nome para a pose.'; return nome.focus(); }
      if (rig.library.some((p) => p.name.toLocaleLowerCase() === n.toLocaleLowerCase())) { estado.textContent = 'Já existe uma pose com esse nome.'; return nome.select(); }
      pararClipe();
      ver();
      const id = crypto.randomUUID();
      rig.library.push({ id, name: n, frame: [...rig.capturePose()] });
      guardar(`Pose “${n}” guardada.`);
      listarPoses(id);
    };
    const select = h('select', { 'aria-label': 'Poses guardadas' }, rig.library.map((p) => h('option', { value: p.id }, p.name)));
    if (atual) select.value = atual;
    const pose = () => rig.library.find((p) => p.id === select.value);
    poses.replaceChildren(
      h('div', { class: 'dois' }, botao('Zerar pose', () => usar(new Map(), 'Pose zerada.')), botao('Usar o quadro', () => usar(doQuadro, 'Pose copiada do quadro da animação.'), { disabled: !doQuadro, title: 'Copia o quadro em que a animação estava' })),
      h('div', { class: 'linha' }, nome, botao('Guardar', salvar)),
      rig.library.length ? h('div', { class: 'linha' }, select, botao('Aplicar', () => usar(new Map(pose().frame), `Pose “${pose().name}” aplicada.`)), botao('Remover', () => { const p = pose(); rig.library = rig.library.filter((x) => x !== p); guardar(`Pose “${p.name}” removida.`); listarPoses(); })) : '',
    );
  };
  const exportar = botao('Baixar BBModel com as edições', async () => {
    exportar.disabled = true;
    estado.textContent = 'Preparando o BBModel…';
    try {
      const modelo = rig.compile(), faltam = await embedRigTextures(modelo, textura);
      baixar(nomeDeArquivo(modelo.name) + '-rig.bbmodel', new Blob([JSON.stringify(modelo, null, 2)], { type: 'application/json' }));
      estado.textContent = faltam ? `Cópia baixada sem ${faltam} textura(s).` : 'Cópia baixada. O arquivo do projeto continua igual.';
    } catch (erro) { estado.textContent = 'O BBModel não foi baixado. ' + erro.message; }
    exportar.disabled = false;
  }, { class: 'primary' });
  por(corpo, ...[
    aviso,
    rig.editavel && segmentos('Modo do rig', [['pose', 'Pose'], ['rest', 'Repouso']], modo, (m) => { modo = cena.uso.modoRig = m; pararClipe(); ver(); editar(); listarPoses(); }),
    bloco('', h('div', { class: 'linha' }, h('b', {}, rig.entries.size + (rig.entries.size === 1 ? ' junta' : ' juntas'))), busca, lista, chave('Mostrar juntas no modelo', true, (v) => (mostrarJuntas = v))),
    bloco('', campos), rig.editavel && bloco('Poses', poses), rig.editavel && exportar, estado,
  ].filter(Boolean));
  listar();
  editar();
  listarPoses();
  marca();
}

const etapas = [['model', 'Modelo'], ['uv', 'UV'], ['texture', 'Textura'], ['animation', 'Animação']];
function painelDeGeracao({ corpo, ctx, entry, entries, peca, signal, opcoes }) {
  if (!peca || entry.project !== ctx.owner) return por(corpo, h('p', { class: 'nota' }, 'Este arquivo veio pronto. Só peças criadas no projeto têm etapas de geração.'));
  if (!ctx.edit) return por(corpo, h('p', { class: 'nota' }, 'Esta entrada é só de consulta.'));
  if (!peca.cadastrada) return por(corpo, h('p', { class: 'nota' }, `“${peca.id}” não está no registro de peças do projeto, então não há receita para rodar.`));
  const receita = (e) => entries.find((f) => f.path === `${peca.raiz}${peca.dados.scripts || 'scripts/' + peca.id}/generate_${e}.py`);
  const saida = h('pre', { class: 'saida', hidden: true }), estado = h('p', { class: 'nota', role: 'status' }), alerta = h('p', { class: 'alerta', hidden: true });
  const botoes = [];
  let manual = false;
  const rodar = async (acao, nome, extra) => {
    if (acao === 'model' && !(await ctx.confirmar('Gerar o modelo de novo', manual ? 'Esta peça tem a geometria marcada como editada à mão. Gerar de novo apaga essas edições.' : 'A receita vai recriar a geometria e substituir o model.bbmodel desta peça. Mudanças feitas à mão no arquivo se perdem.', 'Gerar mesmo assim'))) return;
    for (const b of botoes) b.disabled = true;
    opcoes.resultado = { peca: peca.id, estado: nome + ' em andamento…', saida: '' };
    contar();
    let texto = '', ok = true;
    try {
      const r = await ctx.comando({ engine: '3d', project: ctx.owner, action: acao, asset: peca.id, ...extra });
      texto = (r.stdout || '') + (r.stderr ? '\n' + r.stderr : '');
      ok = r.ok !== false;
    } catch (erro) { ok = false; texto = erro.message; }
    // A lista é relida depois de gerar e a aba é remontada: o resultado fica guardado para reaparecer.
    opcoes.resultado = { peca: peca.id, estado: acao === 'status' ? 'Estado consultado.' : nome + (ok ? ' concluído.' : ' não terminou. Veja o motivo abaixo.'), saida: texto.trim().slice(-4000) };
    ctx.record(`${ctx.owner} · ${nome} de ${peca.id} ${ok ? 'concluído' : 'falhou'}`, ctx.owner);
    opcoes.contar();
    if (signal.aborted) return void ctx.toast(nome + (ok ? ' concluído' : ' falhou') + ' · ' + peca.id);
    for (const b of botoes) b.disabled = 'sem' in b.dataset;
    if (ok && acao !== 'status') ctx.reler();
  };
  const contar = () => {
    if (opcoes.resultado?.peca !== peca.id) return;
    estado.textContent = opcoes.resultado.estado;
    saida.textContent = opcoes.resultado.saida;
    saida.hidden = !saida.textContent;
  };
  contar();
  // A aba pode ser remontada no meio do comando: o resultado aparece na que estiver aberta.
  opcoes.contar = contar;
  const acao = (a, nome, extra, atributos) => { const b = botao(nome, () => rodar(a, nome, extra?.()), atributos); botoes.push(b); return b; };
  const formato = escolha('Formato', [['glb', 'GLB, para o jogo'], ['bbmodel', 'BBModel, editável'], ['png', 'PNG, a textura']], 'glb', () => destino()), caminho = h('code');
  const destino = () => { caminho.textContent = `${peca.raiz}assets/${peca.id}/exports/${peca.id}.${formato.querySelector('select').value}`; };
  destino();
  por(corpo, 
    alerta,
    bloco('Peça', ficha([['Identificador', peca.id], ['Receita', peca.dados.scripts || 'scripts/' + peca.id], ['Filtro', peca.dados.texture_filter === 'linear' ? 'Suave' : 'Pixel']]), acao('status', 'Verificar', null, { class: 'wide' })),
    bloco('Etapas da receita', h('div', { class: 'dois' }, etapas.map(([k, n]) => acao(k, n, null, { disabled: !receita(k), 'data-sem': receita(k) ? undefined : '', title: receita(k) ? 'Roda ' + receita(k).name : 'Esta peça não tem receita desta etapa' }))), acao('preview', 'Prévia', null, { class: 'wide' })),
    bloco('Exportar', formato, h('span', { class: 'nota' }, 'Destino'), caminho, acao('export', 'Exportar', () => ({ format: formato.querySelector('select').value }), { class: 'primary wide' })),
    estado, saida, cenasMontadas(ctx, '3d'),
  );
  const modelo = receita('model');
  if (modelo) fetch(modelo.url, { signal }).then((r) => r.text()).then((t) => {
    manual = /^ASSET_BUILD_GEOMETRY\s*=\s*['"]manual['"]/m.test(t);
    alerta.hidden = !manual;
    alerta.textContent = 'Geometria editada à mão. As etapas UV, Textura e Animação respeitam a edição. “Modelo” apaga.';
  }).catch(() => {});
}
