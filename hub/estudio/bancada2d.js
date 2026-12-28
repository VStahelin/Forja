// Palco e inspetor de imagem: Forja 2D, Imagens e a prévia da Biblioteca.
import { abrirImagem, recortar } from './midia.js';
import { h, bloco, botao, ficha, chave, escolha, segmentos, campoNumero, numero, regua as reguaDe } from './ui.js';

export const abas2d = [['visual', 'Visual'], ['quadros', 'Quadros'], ['receita', 'Receita'], ['gerar', 'Gerar'], ['arquivo', 'Arquivo']];
export const fundos2d = [['quadriculado', 'Quadriculado'], ['escuro', 'Escuro'], ['claro', 'Claro'], ['preto', 'Preto']];
const MIN = 0.1, MAX = 8, porcento = (z) => Math.round(z * 100) + '%';

// opcoes: { zoom (0 = ajustar), fundo, filtro, repetir, grade, passo, aba, fps, ciclo }. Vale para a área inteira.
export async function montar2d({ alvo, pe, barra, abas, corpo, ctx, opcoes }) {
  const { entry, entries, signal } = ctx, completo = Boolean(corpo);
  const aviso = h('p', { class: 'model-message', role: 'status' }, 'Abrindo imagem…'), prancha = h('div', { class: 'prancha' }), tela = h('canvas', { 'aria-label': 'Imagem ' + ctx.nome, role: 'img' }), reticula = h('div', { class: 'reticula', hidden: true });
  prancha.append(tela, reticula);
  alvo.replaceChildren(prancha, aviso);
  alvo.classList.add('palco2d');
  let aberto;
  try { aberto = await abrirImagem(entry, entries, signal); } catch (erro) {
    if (signal.aborted) return;
    aviso.textContent = 'A imagem não abriu. ' + (erro.message || '');
    if (completo) { corpo.hidden = true; abas.replaceChildren(); }
    return;
  }
  if (signal.aborted) return;
  aviso.remove();
  const pintor = tela.getContext('2d', { willReadFrequently: true });
  // Cada peça tem seus quadros. Uma folha montada abre inteira.
  const corte = () => (opcoes.corte?.peca === entry.path ? opcoes.corte.vezes : null);
  if (corte() && aberto.tipo !== 'sequencia') Object.assign(aberto, { quadros: recortar(aberto.folha, ...corte()), tipo: 'atlas', colunas: corte()[0], linhas: corte()[1] });
  let quadros = aberto.quadros, indice = 0, inteira = !quadros.length || aberto.tipo === 'montagem', tocando = false, trecho = null, fps = aberto.fps, ultimo = 0, marca;
  let x = 0, y = 0, ampliacao = 1;
  const reduzido = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const atual = () => (inteira ? { imagem: aberto.folha, x: 0, y: 0, w: aberto.folha.width, h: aberto.folha.height } : quadros[indice]);
  const desenhar = () => {
    const q = atual();
    if (tela.width !== q.w || tela.height !== q.h) { tela.width = q.w; tela.height = q.h; }
    pintor.clearRect(0, 0, q.w, q.h);
    pintor.drawImage(q.imagem, q.x, q.y, q.w, q.h, 0, 0, q.w, q.h);
    if (opcoes.repetir) alvo.style.setProperty('--ladrilho', `url("${tela.toDataURL()}")`);
  };
  const ajuste = () => {
    const f = Math.min((alvo.clientWidth - 24) / tela.width, (alvo.clientHeight - 24) / tela.height);
    return Math.max(0.01, Math.min(f, 32));
  };
  // Peça minúscula ajustada à janela passa de 800%, e o botão de ampliar não pode encolher.
  const prender = (z) => Math.max(MIN, Math.min(Math.max(MAX, ajuste()), z));
  const posicionar = () => {
    if (!alvo.clientWidth) return;
    ampliacao = opcoes.zoom || ajuste();
    if (!opcoes.zoom) x = y = 0;
    const w = tela.width * ampliacao, a = tela.height * ampliacao;
    // Pelo menos um pedaço da imagem fica sempre à vista.
    const lim = (v, area, t) => Math.max(-(area + t) / 2 + 40, Math.min((area + t) / 2 - 40, v));
    x = lim(x, alvo.clientWidth, w);
    y = lim(y, alvo.clientHeight, a);
    const px = Math.round((alvo.clientWidth - w) / 2 + x), py = Math.round((alvo.clientHeight - a) / 2 + y);
    Object.assign(prancha.style, { width: w + 'px', height: a + 'px', transform: `translate(${px}px,${py}px)` });
    const suave = opcoes.filtro === 'suave', nitido = !suave && (opcoes.filtro === 'nitido' || ampliacao >= 1);
    prancha.style.filter = suave ? `blur(${opcoes.suavidade || 1.2}px)` : '';
    alvo.style.setProperty('--nitidez', nitido ? 'pixelated' : 'auto');
    alvo.classList.toggle('repetida', Boolean(opcoes.repetir));
    Object.assign(alvo.style, { backgroundSize: opcoes.repetir ? `${w}px ${a}px` : '', backgroundPosition: opcoes.repetir ? `${px}px ${py}px` : '' });
    const passo = Math.max(1, opcoes.passo || 1) * ampliacao;
    reticula.hidden = !opcoes.grade || passo < 4;
    reticula.style.backgroundSize = `${passo}px ${passo}px`;
    alvo.dataset.fundo = opcoes.fundo || 'quadriculado';
    const zoom = barra?.querySelector('[data-do=zoom] span');
    if (zoom) zoom.textContent = porcento(ampliacao);
    vivo.zoom?.();
  };
  const vivo = {};
  const guardar = () => ctx.guardar();
  // O ponto debaixo do ponteiro fica parado enquanto a imagem cresce.
  const ampliar = (z, em) => {
    const antes = ampliacao, novo = z ? prender(z) : 0;
    opcoes.zoom = novo;
    if (novo && em) {
      const r = alvo.getBoundingClientRect(), cx = em.clientX - r.left - r.width / 2, cy = em.clientY - r.top - r.height / 2;
      x = cx - ((cx - x) * novo) / antes;
      y = cy - ((cy - y) * novo) / antes;
    } else if (novo) { x *= novo / antes; y *= novo / antes; }
    posicionar();
    guardar();
  };
  const centrar = () => { x = y = 0; posicionar(); };
  const alternarZoom = (e) => ampliar(opcoes.zoom === 1 ? 0 : 1, e);

  const legenda = h('span', { class: 'legenda' });
  const medir = (e) => {
    const w = tela.width, a = tela.height;
    let texto = `${numero(w)} × ${numero(a)} px`;
    if (e) {
      const r = prancha.getBoundingClientRect();
      let px = Math.floor((e.clientX - r.left) / ampliacao), py = Math.floor((e.clientY - r.top) / ampliacao);
      if (opcoes.repetir) { px = ((px % w) + w) % w; py = ((py % a) + a) % a; }
      if (px >= 0 && py >= 0 && px < w && py < a) texto = `X ${px}   Y ${py}   ·   #${Array.from(pintor.getImageData(px, py, 1, 1).data, (v) => v.toString(16).padStart(2, '0')).join('').toUpperCase()}   ·   ${texto}`;
    }
    legenda.textContent = texto;
  };
  const ouvir = (tipo, f, extra) => alvo.addEventListener(tipo, f, { signal, ...extra });
  let arrasto;
  if (completo) ouvir('wheel', (e) => { e.preventDefault(); ampliar(ampliacao * (e.deltaY < 0 ? 1.2 : 1 / 1.2), e); }, { passive: false });
  ouvir('pointerdown', (e) => {
    if (!completo || e.button > 1) return;
    arrasto = { x: e.clientX - x, y: e.clientY - y };
    alvo.setPointerCapture(e.pointerId);
    alvo.focus({ preventScroll: true });
  });
  ouvir('pointermove', (e) => {
    if (arrasto) {
      if (!opcoes.zoom && Math.hypot(e.clientX - arrasto.x - x, e.clientY - arrasto.y - y) < 4) return;
      // Arrastar solta o ajuste automático no tamanho em que estava.
      opcoes.zoom ||= prender(ampliacao);
      x = e.clientX - arrasto.x;
      y = e.clientY - arrasto.y;
      posicionar();
    } else medir(e);
  });
  const soltar = () => { if (arrasto) { arrasto = null; guardar(); } };
  ouvir('pointerup', soltar);
  ouvir('pointercancel', soltar);
  ouvir('pointerleave', () => medir());
  if (completo) ouvir('dblclick', alternarZoom);
  if (completo) alvo.tabIndex = 0;
  if (completo) alvo.setAttribute('aria-label', 'Palco da imagem. Mais e menos ampliam, 0 mostra 100%, F ajusta, R centraliza e B troca o filtro.');
  const vigia = new ResizeObserver(posicionar);
  vigia.observe(alvo);

  // Quadros
  const lista = () => (trecho ? trecho.quadros : quadros.map((_, i) => i));
  const ir = (n) => {
    const l = lista(), i = ((n % l.length) + l.length) % l.length;
    inteira = false;
    indice = l[i];
    desenhar();
    posicionar();
    vivo.tempo?.();
  };
  const passo = () => lista().indexOf(indice);
  const tocar = (sim = !tocando) => {
    if (!quadros.length) return;
    tocando = sim;
    if (sim && (inteira || (opcoes.ciclo === 'uma' && passo() === lista().length - 1))) ir(0);
    ultimo = performance.now();
    cancelAnimationFrame(marca);
    if (sim) marca = requestAnimationFrame(andar);
    vivo.tempo?.();
  };
  const andar = (agora) => {
    if (!tocando || signal.aborted) return;
    marca = requestAnimationFrame(andar);
    const duracao = 1000 / fps;
    if (agora - ultimo < duracao) return;
    const saltos = Math.floor((agora - ultimo) / duracao);
    ultimo += saltos * duracao;
    const l = lista(), n = passo() + saltos;
    if (opcoes.ciclo === 'uma' && n >= l.length - 1) { ir(l.length - 1); return tocar(false); }
    ir(n);
  };
  const mudarFps = (v) => { fps = Math.max(1, Math.min(60, v)); vivo.tempo?.(); vivo.duracao?.(); };
  function barraDeTempo() {
    pe.classList.toggle('tempo', quadros.length > 1);
    vivo.tempo = null;
    if (quadros.length < 2) return pe.replaceChildren(completo ? legenda : '');
    const ico = (nome, texto, acao) => h('button', { type: 'button', title: texto, 'aria-label': texto, svg: ctx.icon(nome), onclick: acao });
    const play = ico('play', 'Tocar', () => tocar()), linha = h('input', { type: 'range', min: '0', step: '1', 'aria-label': 'Quadro', oninput: (e) => { tocar(false); ir(e.target.valueAsNumber); } }), relogio = h('span', { class: 'relogio' });
    const taxa = campoNumero('Quadros por segundo', fps, { passo: 1, min: 1, mudar: (v) => { mudarFps(Math.min(60, v)); taxa.receber(fps); } });
    taxa.max = '60';
    pe.replaceChildren(ico('inicio', 'Voltar ao início', () => ir(0)), ico('back', 'Quadro anterior', () => { tocar(false); ir(passo() - 1); }), play, ico('arrow', 'Próximo quadro', () => { tocar(false); ir(passo() + 1); }), linha, relogio, h('label', { class: 'fps' }, taxa, ' fps'), ...(completo ? [legenda] : []));
    let estado;
    vivo.tempo = () => {
      const l = lista();
      linha.max = String(l.length - 1);
      linha.value = String(Math.max(0, passo()));
      relogio.textContent = inteira ? 'Folha inteira' : `${passo() + 1} / ${l.length}`;
      if (document.activeElement !== taxa) taxa.receber(fps);
      vivo.quadro?.();
      if (estado === tocando) return;
      estado = tocando;
      play.innerHTML = ctx.icon(tocando ? 'pause' : 'play');
      play.title = tocando ? 'Pausar' : 'Tocar';
      play.setAttribute('aria-label', play.title);
    };
    vivo.tempo();
  }

  const paineis = {
    visual() {
      const regua = h('input', { type: 'range', min: '10', max: '800', step: '5', 'aria-label': 'Zoom', oninput: (e) => ampliar(e.target.valueAsNumber / 100) }), valor = h('output');
      const niveis = h('div', { class: 'vistas' }, [['Ajustar', 0], ['25%', 0.25], ['50%', 0.5], ['100%', 1], ['200%', 2], ['400%', 4], ['800%', 8]].map(([t, z]) => botao(t, () => ampliar(z), { 'data-zoom': String(z) })), botao('Centralizar', centrar));
      vivo.zoom = () => {
        valor.textContent = porcento(ampliacao);
        regua.value = String(ampliacao * 100);
        for (const b of niveis.querySelectorAll('[data-zoom]')) b.setAttribute('aria-pressed', String(Number(b.dataset.zoom) === (opcoes.zoom || 0)));
      };
      corpo.replaceChildren(
        bloco('Zoom', h('label', { class: 'campo regua' }, h('span', {}, 'Tamanho', valor), regua), niveis),
        bloco('Fundo', segmentos('Fundo', fundos2d, opcoes.fundo || 'quadriculado', (v) => { opcoes.fundo = v; posicionar(); guardar(); })),
        bloco('Pixels', segmentos('Filtro', [['auto', 'Automático'], ['nitido', 'Sempre nítido'], ['suave', 'Suavizado']], opcoes.filtro || 'auto', (v) => { opcoes.filtro = v; posicionar(); guardar(); mostrar(); }),
          opcoes.filtro === 'suave' ? reguaDe('Força', { min: 1, max: 6, step: 0.2, valor: opcoes.suavidade || 1.2, mudar: (v) => { opcoes.suavidade = v; posicionar(); }, fim: guardar }) : '', h('p', { class: 'nota' }, 'No automático, a imagem reduzida é suavizada e a ampliada fica nítida.'),
          chave('Grade', opcoes.grade, (v) => { opcoes.grade = v; posicionar(); guardar(); }),
          h('label', { class: 'campo' }, h('span', {}, 'Espaço da grade em pixels'), campoNumero('Espaço da grade em pixels', opcoes.passo || 1, { passo: 1, min: 1, mudar: (v) => { opcoes.passo = Math.round(v); posicionar(); guardar(); } })),
          h('p', { class: 'nota' }, 'A grade aparece quando cada quadrado tem pelo menos 4 pontos na tela.')),
        bloco('Textura', chave('Repetir lado a lado', opcoes.repetir, (v) => { opcoes.repetir = v; desenhar(); posicionar(); guardar(); }), h('p', { class: 'nota' }, 'Mostra se as bordas emendam.')),
        h('p', { class: 'nota' }, 'Arraste para mover, use a roda para ampliar e dois cliques para alternar entre 100% e ajustar.'),
      );
      vivo.zoom();
    },
    quadros() {
      const tamanho = (c, l) => { quadros = c * l > 1 ? recortar(aberto.folha, c, l) : []; trecho = null; tocando = false; inteira = !quadros.length; indice = 0; desenhar(); posicionar(); barraDeTempo(); paineis.quadros(); };
      const cortar = () => {
        if (aberto.tipo === 'sequencia') return bloco('Sequência', h('p', { class: 'nota' }, `${quadros.length} arquivos numerados, na ordem do nome.`));
        const c = campoNumero('Colunas', corte()?.[0] || aberto.colunas || 1, { passo: 1, min: 1, mudar: () => {} }), l = campoNumero('Linhas', corte()?.[1] || aberto.linhas || 1, { passo: 1, min: 1, mudar: () => {} });
        return bloco('Dividir a folha', h('div', { class: 'dois' }, h('label', { class: 'campo' }, h('span', {}, 'Colunas'), c), h('label', { class: 'campo' }, h('span', {}, 'Linhas'), l)), botao('Dividir', () => {
          const [a, b] = [Math.round(c.valueAsNumber), Math.round(l.valueAsNumber)];
          if (!(a >= 1 && b >= 1 && a <= aberto.folha.width && b <= aberto.folha.height && a * b <= 1024)) return ctx.toast('Use até 1.024 quadros, sem passar do tamanho da imagem.');
          opcoes.corte = { peca: entry.path, vezes: [a, b] };
          tamanho(a, b);
        }), h('p', { class: 'nota' }, 'Só muda a prévia. O arquivo continua igual.'));
      };
      if (!quadros.length) return corpo.replaceChildren(bloco('', h('p', { class: 'nota' }, 'Esta imagem não tem quadros declarados. Se for uma folha de animação, diga como ela é dividida.')), cortar());
      const tiras = h('div', { class: 'quadros', role: 'group', 'aria-label': 'Quadros' });
      lista().forEach((q, n) => {
        const f = quadros[q], m = h('canvas', { width: 48, height: 48 }), e = Math.min(48 / f.w, 48 / f.h), p = m.getContext('2d');
        p.imageSmoothingEnabled = e < 1;
        p.drawImage(f.imagem, f.x, f.y, f.w, f.h, (48 - f.w * e) / 2, (48 - f.h * e) / 2, f.w * e, f.h * e);
        tiras.append(h('button', { type: 'button', title: f.nome || 'Quadro ' + (n + 1), 'aria-label': 'Quadro ' + (n + 1), 'data-q': String(q), onclick: () => { tocar(false); ir(n); } }, m, h('small', {}, n + 1)));
      });
      vivo.quadro = () => { for (const b of tiras.children) b.setAttribute('aria-pressed', String(!inteira && Number(b.dataset.q) === indice)); };
      const dados = h('div');
      vivo.duracao = () => dados.replaceChildren(ficha([['Quadro', `${numero(quadros[0].w)} × ${numero(quadros[0].h)} px`], ['Duração', numero(lista().length / fps, 2) + ' s a ' + fps + ' fps']]));
      vivo.duracao();
      const nomes = Array.isArray(aberto.animacoes) ? aberto.animacoes.map((a) => [a.name, a]) : Object.entries(aberto.animacoes || {});
      const quadrosDe = (a) => {
        const f = Array.isArray(a) ? a : a.frames;
        const todos = Array.isArray(f) ? f.map((v) => (typeof v === 'string' ? quadros.findIndex((q) => q.nome === v) : v)) : Number.isFinite(a.from ?? a.start) ? Array.from({ length: (a.to ?? a.end) - (a.from ?? a.start) + 1 }, (_, i) => (a.from ?? a.start) + i) : [];
        return todos.filter((i) => quadros[i]);
      };
      corpo.replaceChildren(
        bloco('', h('div', { class: 'linha' }, h('b', {}, quadros.length + ' quadros'), aberto.tipo !== 'sequencia' && botao('Ver folha inteira', () => { tocar(false); inteira = true; desenhar(); posicionar(); vivo.tempo?.(); })), nomes.length > 0 && escolha('Animação', [['', 'Todos os quadros'], ...nomes.map(([n]) => [n, n])], trecho?.nome || '', (v) => { const a = nomes.find(([n]) => n === v)?.[1], l = a && quadrosDe(a); trecho = l?.length ? { nome: v, quadros: l } : null; if (a?.fps) mudarFps(a.fps); ir(0); paineis.quadros(); }), tiras),
        bloco('Reprodução', segmentos('Repetição', [['', 'Contínua'], ['uma', 'Uma vez']], opcoes.ciclo || '', (v) => { opcoes.ciclo = v; guardar(); }), dados),
        aberto.tipo !== 'tira' && aberto.tipo !== 'montagem' && cortar() || '',
      );
      vivo.quadro();
    },
    receita: () => ctx.pedido.painelReceita({ corpo, ctx: ctx.pedido.para('receita', opcoes), irGerar: () => { opcoes.aba = 'gerar'; guardar(); mostrar(); } }),
    gerar: () => (ctx.pedido ? ctx.pedido.painelGerar({ corpo, ctx: ctx.pedido.para('gerar', opcoes) }) : painelDeReceita({ corpo, ctx, opcoes, entry, entries, signal })),
    arquivo() {},
  };
  const disponiveis = abas2d.filter(([k]) => (k === 'receita' ? ctx.pedido : k !== 'gerar' || ctx.gerador || ctx.pedido));
  const mostrar = () => {
    if (!completo) return;
    vivo.zoom = vivo.quadro = vivo.duracao = null;
    const aba = disponiveis.some(([k]) => k === opcoes.aba) ? opcoes.aba : 'visual';
    for (const b of abas.children) { const a = b.dataset.aba === aba; b.setAttribute('aria-selected', String(a)); b.tabIndex = a ? 0 : -1; }
    corpo.hidden = aba === 'arquivo';
    ctx.arquivo.hidden = aba !== 'arquivo';
    corpo.setAttribute('aria-label', disponiveis.find(([k]) => k === aba)[1]);
    corpo.scrollTop = 0;
    paineis[aba]();
  };
  if (completo) montarAbas(abas, disponiveis, (k) => { opcoes.aba = k; guardar(); mostrar(); });
  desenhar();
  medir();
  posicionar();
  barraDeTempo();
  mostrar();
  if (quadros.length > 1 && !inteira && !reduzido && !completo) tocar(true);
  signal.addEventListener('abort', () => { vigia.disconnect(); tocando = false; cancelAnimationFrame(marca); }, { once: true });
  return {
    mais: () => ampliar(ampliacao * 2), menos: () => ampliar(ampliacao / 2), ajustar: () => ampliar(0), alternar: () => tocar(),
    fundo: () => { const i = fundos2d.findIndex(([k]) => k === (opcoes.fundo || 'quadriculado')); opcoes.fundo = fundos2d[(i + 1) % 4][0]; posicionar(); guardar(); if (opcoes.aba !== 'quadros') mostrar(); },
    repetir: () => { opcoes.repetir = !opcoes.repetir; desenhar(); posicionar(); guardar(); return opcoes.repetir; },
    tecla(e) {
      const acao = { '+': () => ampliar(ampliacao * 1.25), '=': () => ampliar(ampliacao * 1.25), '-': () => ampliar(ampliacao / 1.25), 0: () => ampliar(1), f: () => ampliar(0), r: centrar, b: () => { opcoes.filtro = opcoes.filtro === 'nitido' ? 'auto' : 'nitido'; posicionar(); guardar(); ctx.toast(opcoes.filtro === 'nitido' ? 'Filtro: sempre nítido' : 'Filtro: automático'); mostrar(); }, ' ': () => tocar() }[e.key.toLowerCase()];
      if (!acao || (e.key === ' ' && quadros.length < 2)) return false;
      acao();
      return true;
    },
  };
}
export function montarAbas(abas, itens, escolher) {
  abas.replaceChildren(...itens.map(([k, nome]) => h('button', { type: 'button', role: 'tab', 'data-aba': k, onclick: () => escolher(k) }, nome)));
  abas.onkeydown = (e) => {
    const passo = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!passo) return;
    e.preventDefault();
    const lista = [...abas.children], novo = lista[(lista.indexOf(document.activeElement) + passo + lista.length) % lista.length];
    novo.click();
    novo.focus();
  };
}
// Resultado de um comando do gerador. A lista é relida depois e a aba é remontada, então ele fica guardado na área.
export function executor({ ctx, opcoes, peca, signal, botoes, estado, saida }) {
  const contar = () => {
    if (opcoes.resultado?.peca !== peca) return;
    estado.textContent = opcoes.resultado.estado;
    saida.textContent = opcoes.resultado.saida;
    saida.hidden = !saida.textContent;
  };
  contar();
  // A aba pode ser remontada no meio do comando: o resultado aparece na que estiver aberta.
  opcoes.contar = contar;
  return async (nome, pedido, { so_leitura = false } = {}) => {
    for (const b of botoes) b.disabled = true;
    opcoes.resultado = { peca, estado: nome + ' em andamento…', saida: '' };
    contar();
    let texto = '', ok = true;
    try {
      const r = await ctx.comando({ project: ctx.owner, ...pedido });
      texto = (r.stdout || '') + (r.stderr ? '\n' + r.stderr : '');
      ok = r.ok !== false;
    } catch (erro) { ok = false; texto = erro.message; }
    opcoes.resultado = { peca, estado: nome + (ok ? ' concluído.' : ' não terminou. Veja o motivo abaixo.'), saida: texto.trim().slice(-4000) };
    ctx.record(`${ctx.owner} · ${nome} · ${peca} ${ok ? 'concluído' : 'falhou'}`, ctx.owner);
    opcoes.contar();
    if (signal.aborted) return void ctx.toast(nome + (ok ? ' concluído' : ' falhou') + ' · ' + peca);
    for (const b of botoes) b.disabled = 'sem' in b.dataset;
    if (ok && !so_leitura) ctx.reler();
  };
}
export function cenasMontadas(ctx, motor) {
  const base = `generated/projects/${ctx.owner}/${motor}/sandboxes/`, nomes = [...new Set(ctx.entries.filter((e) => e.path.startsWith(base)).map((e) => e.path.slice(base.length).split('/')).filter((p) => p.length > 1).map((p) => p[0]))].sort();
  if (!nomes.length) return '';
  return bloco('Cenas montadas', h('p', { class: 'nota' }, 'Páginas de teste deste projeto. Abrem em outra aba.'), ...nomes.map((n) => botao(n, async () => {
    const janela = window.open('', '_blank');
    try {
      const url = await ctx.origem(motor);
      const [projeto, cena] = [ctx.owner, n].map(encodeURIComponent);
      url.pathname = motor === '3d' ? `/sandbox/${projeto}/${cena}/` : `/projects/${projeto}/sandboxes/${cena}/`;
      if (janela) { janela.opener = null; janela.location = url; } else ctx.toast('O navegador impediu a nova aba.');
    } catch (erro) { janela?.close(); ctx.toast('A cena não abriu. ' + erro.message); }
  }, { class: 'wide' })));
}
function painelDeReceita({ corpo, ctx, opcoes, entry, entries, signal }) {
  const base = `generated/projects/${ctx.owner}/2d/`;
  if (!ctx.edit) return corpo.replaceChildren(h('p', { class: 'nota' }, 'Esta entrada é só de consulta.'));
  const dentro = entry.path.startsWith(base + 'assets/') ? entry.path.slice(base.length + 7).replace(/\.\w+$/, '') : '';
  const receita = dentro && entries.find((e) => e.path === `${base}source/${dentro}.ts`);
  const estado = h('p', { class: 'nota', role: 'status' }), saida = h('pre', { class: 'saida', hidden: true }), botoes = [], peca = dentro || ctx.owner;
  const rodar = executor({ ctx, opcoes, peca, signal, botoes, estado, saida });
  const acao = (texto, f, extra) => { const b = botao(texto, f, extra); botoes.push(b); return b; };
  const formato = escolha('Formato', [['png', 'PNG, com transparência'], ['jpeg', 'JPEG, sem transparência']], 'png', () => mudar()), destino = h('code'), moldura = chave('Simular apresentação', false, () => mudar()), comando = h('code');
  const mudar = () => {
    const f = formato.querySelector('select').value;
    destino.textContent = `${base}assets/${dentro}.${f === 'jpeg' ? 'jpg' : 'png'}`;
    comando.textContent = `npm run forge -- 2d export ${ctx.owner} ${dentro} --format ${f}${moldura.querySelector('input').checked ? ' --mockup' : ''}`;
  };
  mudar();
  const pasta = dentro.split('/').slice(0, -1).join('/');
  corpo.replaceChildren(
    receita
      ? bloco('Exportar esta peça', ficha([['Receita', receita.path.slice(base.length)]]), formato, moldura, h('span', { class: 'nota' }, 'Destino'), destino, acao('Exportar', () => rodar('Exportar', { engine: '2d', action: 'export', asset: dentro, format: formato.querySelector('select').value, ...(moldura.querySelector('input').checked && { mockup: true }) }), { class: 'primary wide' }), h('span', { class: 'nota' }, 'O mesmo pelo terminal'), comando, botao('Copiar comando', () => ctx.copiar(comando.textContent)))
      : bloco('Exportar', h('p', { class: 'nota' }, 'Este arquivo não tem receita neste projeto. Ele veio pronto ou foi gerado por prompt.')),
    receita && pasta ? bloco('Folha com a pasta', h('p', { class: 'nota' }, `Junta todas as peças de “${pasta}” numa imagem só, dentro da mesma pasta.`), h('div', { class: 'dois' }, [['grid', 'Em grade'], ['compact', 'Compacta']].map(([k, t]) => acao(t, () => rodar('Folha ' + t.toLowerCase(), { engine: '2d', action: 'export', asset: pasta, sheet: k }))))) : '',
    bloco('Projeto', acao('Verificar receitas', () => rodar('Verificar', { engine: '2d', action: 'check' }, { so_leitura: true }), { class: 'wide' })),
    estado, saida, cenasMontadas(ctx, '2d'),
  );
}
