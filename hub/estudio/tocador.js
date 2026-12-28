// Tocador único da Forja. Fica no rodapé e continua tocando ao trocar de peça ou de área.
import { h } from './ui.js';

export const relogio = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

// faixa: { chave, titulo, detalhe, tipo, url, camadas: [{ nome, url }] }
export function criarTocador({ raiz, icon, capa, aviso, abrir, volume = 1, guardarVolume }) {
  let contexto, atual = null, vez = 0, repetir = false, fila = [], quadro;
  const mudas = new Map(), ouvintes = new Set();
  const mudasDe = (chave) => { if (!mudas.has(chave)) mudas.set(chave, new Set()); return mudas.get(chave); };
  const calar = () => {
    for (const s of atual?.fontes || []) { s.onended = null; s.stop(); }
    if (atual) atual.fontes = [];
  };
  const posicao = () => {
    if (!atual?.duracao) return 0;
    const em = atual.tocando ? atual.desde + Math.max(0, contexto.currentTime - atual.inicio) : atual.desde;
    return repetir ? em % atual.duracao : Math.min(em, atual.duracao);
  };
  const avisar = () => {
    cancelAnimationFrame(quadro);
    desenhar();
    for (const f of ouvintes) f(api);
    if (atual?.tocando) quadro = requestAnimationFrame(avisar);
  };
  // Todas as camadas começam no mesmo instante. Ligar e desligar só muda o volume, como no jogo.
  function soar(desde) {
    calar();
    Object.assign(atual, { desde, inicio: contexto.currentTime + 0.05, tocando: true, ganhos: new Map() });
    const caladas = mudasDe(atual.faixa.chave);
    atual.fontes = atual.sons.map((som, i) => {
      const fonte = contexto.createBufferSource(), ganho = contexto.createGain(), nome = atual.partes[i].nome;
      fonte.buffer = som;
      fonte.loop = repetir;
      ganho.gain.value = caladas.has(nome) ? 0 : 1;
      fonte.connect(ganho).connect(atual.saida);
      fonte.start(atual.inicio, desde);
      atual.ganhos.set(nome, ganho);
      return fonte;
    });
    atual.fontes[0].onended = () => {
      Object.assign(atual, { tocando: false, desde: 0, fontes: [] });
      if (atual.faixa.tipo === 'musica') passo(1, true);
      else avisar();
    };
    avisar();
  }
  async function tocar(faixa, lista) {
    if (lista) fila = lista;
    if (atual?.faixa.chave === faixa.chave && atual.faixa.url === faixa.url) return atual.duracao ? alternar() : undefined;
    calar();
    const minha = ++vez;
    contexto ||= new AudioContext();
    contexto.resume();
    const saida = contexto.createGain();
    saida.gain.value = volume;
    saida.connect(contexto.destination);
    const este = (atual = { faixa, saida, partes: faixa.camadas?.length > 1 ? faixa.camadas : [{ nome: '', url: faixa.url }], sons: [], fontes: [], ganhos: new Map(), duracao: 0, desde: 0, tocando: false });
    avisar();
    try {
      este.sons = await Promise.all(este.partes.map(async (parte) => {
        const r = await fetch(parte.url);
        if (!r.ok) throw new Error('Este áudio não foi encontrado.');
        const dados = await r.arrayBuffer();
        if (minha !== vez) throw new DOMException('', 'AbortError');
        return contexto.decodeAudioData(dados);
      }));
      if (minha !== vez) return;
      este.duracao = este.sons[0].duration;
      soar(0);
    } catch (erro) {
      if (minha !== vez) return;
      atual = null;
      avisar();
      aviso(erro.name === 'EncodingError' ? 'O navegador não abre este formato de áudio.' : erro.message);
    }
  }
  function alternar() {
    if (!atual?.duracao) return;
    if (!atual.tocando) return soar(atual.desde >= atual.duracao ? 0 : atual.desde);
    atual.desde = posicao();
    atual.tocando = false;
    calar();
    avisar();
  }
  function ir(segundos) {
    if (!atual?.duracao) return;
    const em = Math.max(0, Math.min(segundos, atual.duracao - 0.01));
    if (atual.tocando) return soar(em);
    atual.desde = em;
    avisar();
  }
  function passo(direcao, sozinho = false) {
    const lista = sozinho ? fila.filter((f) => f.tipo === 'musica') : fila, i = lista.findIndex((f) => f.chave === atual?.faixa.chave), outra = lista[i + direcao];
    if (outra && (i >= 0 || !sozinho)) return tocar(outra);
    avisar();
  }
  function parar() {
    vez++;
    calar();
    atual = null;
    fila = [];
    mudas.clear();
    contexto?.close();
    contexto = null;
    avisar();
  }
  function camada(chave, nome, ligada) {
    const caladas = mudasDe(chave);
    if (ligada) caladas.delete(nome);
    else caladas.add(nome);
    if (atual?.faixa.chave === chave) atual.ganhos.get(nome)?.gain.setTargetAtTime(ligada ? 1 : 0, contexto.currentTime, 0.12);
    avisar();
  }

  // Rodapé
  const b = (nome, texto, f, extra = {}) => h('button', { type: 'button', svg: icon(nome), title: texto, 'aria-label': texto, onclick: f, ...extra });
  const agora = h('button', { type: 'button', class: 'agora', onclick: () => atual && abrir(atual.faixa) });
  const play = b('play', 'Continuar', () => alternar(), { class: 'play' }), rep = b('reset', 'Repetir', () => { const em = posicao(); repetir = !repetir; if (atual?.tocando) soar(em); else avisar(); }, { 'aria-pressed': 'false' });
  const linha = h('input', { type: 'range', min: '0', max: '1000', value: '0', 'aria-label': 'Posição da faixa', onchange: (e) => ir((e.target.valueAsNumber / 1000) * (atual?.duracao || 0)) }), em = h('span'), total = h('span');
  const vol = h('input', { type: 'range', min: '0', max: '1', step: '.01', 'aria-label': 'Volume', oninput: (e) => { volume = e.target.valueAsNumber; guardarVolume(volume); if (atual) atual.saida.gain.value = volume; } });
  vol.value = String(volume);
  raiz.replaceChildren(agora, h('div', { class: 'controles' }, b('back', 'Faixa anterior', () => passo(-1)), play, b('arrow', 'Próxima faixa', () => passo(1)), rep), h('div', { class: 'posicao' }, em, linha, total), h('label', { class: 'volume', svg: icon('volume') }, vol), b('close', 'Parar e fechar o tocador', parar));
  let pintada = '';
  function desenhar() {
    raiz.hidden = !atual;
    raiz.toggleAttribute('data-tocando', Boolean(atual?.tocando));
    if (!atual) return void (pintada = '');
    const { faixa, tocando, duracao } = atual, t = posicao(), marca = [faixa.chave, tocando, repetir].join('|');
    if (document.activeElement !== linha || !linha.matches(':active')) linha.value = String(duracao ? (t / duracao) * 1000 : 0);
    linha.setAttribute('aria-valuetext', relogio(t));
    em.textContent = relogio(t);
    total.textContent = duracao ? relogio(duracao) : '…';
    if (pintada === marca) return;
    pintada = marca;
    agora.innerHTML = capa(faixa);
    agora.append(h('span', {}, h('strong', {}, faixa.titulo), h('small', {}, faixa.detalhe || '')));
    agora.title = 'Abrir ' + faixa.titulo;
    play.innerHTML = icon(tocando ? 'pause' : 'play');
    play.title = tocando ? 'Pausar' : 'Continuar';
    play.setAttribute('aria-label', play.title);
    rep.setAttribute('aria-pressed', String(repetir));
  }
  const api = {
    tocar, alternar, ir, passo, parar, camada, posicao,
    get chave() { return atual?.faixa.chave || ''; },
    get tocando() { return Boolean(atual?.tocando); },
    get duracao() { return atual?.duracao || 0; },
    muda: (chave, nome) => Boolean(mudas.get(chave)?.has(nome)),
    ouvir(f, signal) { ouvintes.add(f); signal?.addEventListener('abort', () => ouvintes.delete(f), { once: true }); f(api); },
  };
  desenhar();
  return api;
}
