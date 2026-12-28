// Palco e inspetor da Forja Music, e a leitura do acervo de áudio.
import { h, bloco, botao, ficha, chave, numero } from './ui.js';
import { executor, montarAbas } from './bancada2d.js';
import { relogio } from './tocador.js';

export const cores = ['#b7f478', '#7cc7ff', '#ffb86b', '#e59bff', '#ff8f8f', '#6fe3c4'];
export const tipos = { musica: 'Músicas', voz: 'Vozes', efeito: 'Efeitos' };
const origens = { edicao: 'Edição de áudio', codigo: 'Por código', suno: 'Suno', elevenlabs: 'ElevenLabs', 'voz-local': 'Voz local' };
const comandos = { tocar: 'Gerar música', novo: 'Criar partitura', editar: 'Modificar áudio', falar: 'Voz local', registrar: 'Guardar áudio de IA', bench: 'Bench', importar: 'Importar instrumentos', 'instalar-voz': 'Instalar voz local' };
const pastas = { Miscellaneous: 'diversas', Grunting: 'esforço', Death: 'morte', Damage: 'dano', Refusal: 'recusa', Farewell: 'despedida', Greeting: 'saudação', Confirmation: 'confirmação', Completion: 'conclusão', Shouting: 'grito', Male: 'masculina', Female: 'feminina', Footsteps: 'passos', 'Combat and Gore': 'combate', Weapons: 'armas', Environment: 'ambiente', Items: 'itens', Machines: 'máquinas', Materials: 'materiais', 'Card and Board': 'cartas e tabuleiro', Human: 'humano', 'Musical Effects': 'efeito musical', Retro: 'retrô', UI: 'interface', Other: 'outros' };
const nomeSolto = (t) => String(t).replaceAll('_', ' ');

// Capa em rosácea, desenhada a partir do nome: a mesma música tem sempre a mesma capa.
export function capa(texto) {
  let semente = 7;
  for (const letra of texto) semente = (semente * 31 + letra.charCodeAt(0)) >>> 0;
  const tom = semente % 360, petalas = 6 + ((semente >>> 9) % 7);
  const anel = (raio, tamanho, luz, giro) => Array.from({ length: petalas }, (_, i) => `<ellipse cx="50" cy="${50 - raio}" rx="${tamanho}" ry="${tamanho * 1.7}" transform="rotate(${((i + giro) * 360) / petalas} 50 50)" fill="hsl(${(tom + 28) % 360} 45% ${luz}%)" fill-opacity=".75" stroke="hsl(${tom} 40% 12%)"/>`).join('');
  return `<svg class="capa" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="100" height="100" fill="hsl(${tom} 38% 17%)"/>${anel(31, 9, 38, 0)}${anel(19, 6, 52, 0.5)}<circle cx="50" cy="50" r="8" fill="hsl(${(tom + 28) % 360} 55% 62%)" stroke="hsl(${tom} 40% 12%)"/></svg>`;
}

const caminho = (url) => decodeURIComponent(url.replace(/^\/media\//, ''));
// Liga cada arquivo à música dele. As camadas e a partitura levam à faixa principal.
export function indexar(dados) {
  const musicas = new Map(), partes = new Map();
  for (const { id: projeto, itens } of dados.projetos) for (const item of itens) {
    const base = `generated/projects/${projeto}/audio/`;
    const partitura = item.partitura !== null ? `${base}source/${item.nome}.py` : '', principal = item.audio ? caminho(item.audio) : partitura;
    if (!principal) continue;
    const andamento = dados.historico.find((r) => r.estado === 'fazendo' && r.jogo === projeto && r.alvo === item.nome);
    musicas.set(principal, { ...item, projeto, andamento });
    if (partitura && partitura !== principal) partes.set(partitura, principal);
    for (const c of item.camadas) partes.set(caminho(c.url), principal);
  }
  return { musicas, partes };
}
export const problemas = (m) => (m.ficha?.conferencia || []).flatMap((r) => r.falhas.map((t) => `${r.arquivo}: ${t}`));
export function descrever(f, m) {
  if (m) {
    const s = m.ficha || {};
    return {
      titulo: s.titulo || nomeSolto(m.nome), tipo: tipos[s.tipo] ? s.tipo : 'musica', segundos: s.segundos,
      tags: [...(s.tags || []), origens[s.origem] || (m.partitura !== null ? 'Por código' : 'origem não anotada'), ...(m.camadas.length > 1 ? ['em camadas'] : []), ...(s.loop ? ['loop'] : []), ...(s.pode_vender === false ? ['rascunho'] : s.licenca ? ['pode vender'] : [])],
      busca: (s.instrumentos || []).map(nomeSolto).join(' '),
    };
  }
  const partes = f.path.split('/').slice(f.project ? 5 : 1, -1).map((p) => p.replace(/^\d+ - /, '')).map((p) => pastas[p] || nomeSolto(p).toLowerCase());
  return { titulo: nomeSolto(f.name.replace(/\.[^.]+$/, '')), tipo: f.category === 'Voices' ? 'voz' : 'efeito', tags: [...new Set([...partes, f.project ? 'importado' : 'acervo'])], busca: '' };
}
export function selo(m) {
  if (!m) return null;
  if (m.andamento) return ['fazendo', m.andamento.etapa];
  if (!m.audio) return ['espera', 'só partitura'];
  if (m.desatualizada) return ['espera', 'partitura mudou'];
  if (problemas(m).length) return ['falha', 'conferir'];
  return null;
}
// Medidas das músicas de referência, para notar quando o gerador muda o som.
export const referencia = (dados) => Object.entries(dados?.bench || {}).map(([nome, v]) => [nomeSolto(nome), `${numero(v.lufs)} LUFS · pico ${numero(v.pico_db)} dB · afinação até ${numero(v.afinacao)} cents fora · ${relogio(v.segundos)}`]);
export function ultimas(dados, projeto) {
  const lista = (dados?.historico || []).filter((r) => r.jogo === projeto).slice(0, 12);
  return lista.map((r) => ({ estado: { fazendo: 'running', pronto: 'done', falhou: 'failed' }[r.estado], titulo: (comandos[r.comando] || r.comando) + (r.alvo ? ' · ' + r.alvo : ''), detalhe: `${r.etapa} · ${numero(r.segundos, 1)} s`, erro: r.detalhe, quando: r.quando }));
}

// Forma de onda clicável. Sem leitura possível, sobra o tocador.
export async function onda(caixa, url, tamanho, chaveDaFaixa, tocador, tocar, signal) {
  try {
    if (tamanho > 16e6) throw Error();
    const dados = await fetch(url, { signal }).then((r) => r.arrayBuffer()), pcm = await new OfflineAudioContext(1, 1, 12000).decodeAudioData(dados);
    if (signal.aborted) return;
    const amostras = pcm.getChannelData(0), n = 160;
    const picos = Array.from({ length: n }, (_, i) => { let p = 0; for (let j = Math.floor((i * amostras.length) / n); j < ((i + 1) * amostras.length) / n; j++) p = Math.max(p, Math.abs(amostras[j])); return p; });
    const maior = Math.max(0.001, ...picos);
    caixa.replaceChildren(...picos.map((v) => h('i', { style: `height:${Math.max(2, (95 * v) / maior)}%` })));
    caixa.classList.add('loaded');
    caixa.onclick = async (e) => {
      const r = caixa.getBoundingClientRect(), parte = (e.clientX - r.left) / r.width;
      if (tocador.chave !== chaveDaFaixa) await tocar();
      tocador.ir(parte * tocador.duracao);
    };
    tocador.ouvir((t) => {
      const parte = t.chave === chaveDaFaixa && t.duracao ? t.posicao() / t.duracao : 0;
      [...caixa.children].forEach((b, i) => b.classList.toggle('past', i / n < parte));
    }, signal);
  } catch {
    if (!signal.aborted) caixa.textContent = 'Forma de onda indisponível. O som toca normalmente.';
  }
}

// Cada trilha é uma faixa: a altura mostra a nota e a cor mostra a camada.
function pauta(m, notas) {
  const [cima, baixo] = m.ficha.compasso.split('/').map(Number), total = (m.ficha.compassos * cima * 4) / baixo, camadas = m.ficha.camadas || [];
  return notas.map((trilha) => {
    const alturas = [...new Set(trilha.notas.map((n) => n[2]))], bateria = alturas.some((a) => typeof a === 'string');
    const min = bateria ? 0 : Math.min(...alturas) - 1, max = bateria ? alturas.length : Math.max(...alturas) + 1;
    const barras = trilha.notas.map(([inicio, dura, altura, forca]) => `<rect x="${Number(inicio)}" width="${Math.max(bateria ? 0.12 : dura * 0.94, 0.1)}" y="${(((max - (bateria ? alturas.indexOf(altura) + 0.5 : altura)) / (max - min)) * 34 + 1).toFixed(2)}" height="3" opacity="${(0.35 + forca * 0.65).toFixed(2)}"/>`).join('');
    const faixa = h('div', { class: 'trilha', 'data-camada': trilha.camada || '' }, h('span', { title: nomeSolto(trilha.instrumento) }, nomeSolto(trilha.nome), h('small', {}, nomeSolto(trilha.instrumento))));
    faixa.insertAdjacentHTML('beforeend', `<svg viewBox="0 0 ${total} 40" preserveAspectRatio="none" fill="${cores[Math.max(0, camadas.indexOf(trilha.camada)) % cores.length]}" aria-hidden="true">${barras}</svg>`);
    return faixa;
  });
}

export const abasMusica = [['ficha', 'Ficha'], ['camadas', 'Camadas'], ['gerar', 'Gerar'], ['partitura', 'Partitura'], ['arquivo', 'Arquivo']];
export async function montarMusica({ alvo, pe, abas, corpo, ctx, opcoes }) {
  const { entry, signal, tocador } = ctx;
  let m = ctx.musica, d = descrever(entry, m);
  const tocar = () => ctx.tocar(entry), vivo = {};
  const play = h('button', { type: 'button', class: 'primary tocarFaixa', onclick: tocar }), tempo = h('span', { class: 'relogio' });
  const cabeca = h('div', { class: 'faixaTopo' }), tela = h('div', { class: 'partitura' });
  alvo.classList.add('palcoMusica');
  alvo.replaceChildren(cabeca, tela);
  const topo = () => {
    const s = selo(m);
    cabeca.innerHTML = m ? capa(entry.path) : ctx.icon('music');
    cabeca.append(h('div', {}, h('h2', {}, d.titulo, s && h('em', { class: 'selo ' + s[0] }, s[1])), h('p', { class: 'nota' }, [tipos[d.tipo], d.segundos && relogio(d.segundos)].filter(Boolean).join(' · ')), h('div', { class: 'etiquetas' }, d.tags.map((t) => h('span', {}, t)))), entry.preview === 'audio' ? play : '');
  };
  topo();
  async function desenhar() {
    if (entry.preview !== 'audio' && !m?.notas) return tela.replaceChildren(h('p', { class: 'nota vazio' }, 'Só a partitura existe. Gere a música na aba Gerar.'));
    const notas = m?.notas && m.ficha?.bpm ? await fetch(m.notas + '?v=' + m.feito, { signal }).then((r) => (r.ok ? r.json() : null)).catch(() => null) : null;
    if (signal.aborted) return;
    if (!notas) {
      const caixa = h('div', { class: 'signal' }, 'Lendo forma de onda…');
      tela.replaceChildren(caixa);
      return onda(caixa, entry.url + '?v=' + entry.mtime, entry.size, entry.path, tocador, tocar, signal);
    }
    const cursor = h('div', { class: 'cursor', hidden: true }), pista = h('div', { class: 'pista' }, cursor), folha = h('div', { class: 'folha' }, pauta(m, notas), pista);
    tela.replaceChildren(folha);
    folha.onclick = async (e) => {
      const r = pista.getBoundingClientRect(), parte = (e.clientX - r.left) / r.width;
      if (parte < 0) return;
      if (tocador.chave !== entry.path) await tocar();
      tocador.ir(parte * tocador.duracao);
    };
    vivo.cursor = (t) => {
      const meu = t.chave === entry.path;
      cursor.hidden = !meu;
      if (meu) cursor.style.left = (t.duracao ? (t.posicao() / t.duracao) * 100 : 0) + '%';
      for (const el of folha.querySelectorAll('.trilha')) el.classList.toggle('muda', t.muda(entry.path, el.dataset.camada));
    };
    vivo.cursor(tocador);
  }
  pe.replaceChildren(tempo, h('span', { class: 'legenda' }, entry.preview === 'audio' ? 'Clique na partitura ou na onda para ir ao ponto' : 'Partitura ainda sem áudio'));
  let estado;
  tocador.ouvir((t) => {
    const meu = t.chave === entry.path;
    tempo.textContent = meu && t.duracao ? `${relogio(t.posicao())} / ${relogio(t.duracao)}` : '';
    vivo.cursor?.(t);
    const novo = meu && t.tocando;
    if (novo === estado) return;
    estado = novo;
    play.innerHTML = ctx.icon(novo ? 'pause' : 'play') + `<span>${novo ? 'Pausar' : 'Tocar'}</span>`;
  }, signal);

  const paineis = {
    ficha() {
      const s = m?.ficha || {}, medida = s.conferencia?.[0]?.medidas || {}, avisos = m ? [...problemas(m), ...(s.avisos || [])] : [];
      corpo.replaceChildren(
        bloco('', ficha([['Tipo', { musica: 'Música', voz: 'Voz', efeito: 'Efeito' }[d.tipo]], ['Duração', d.segundos && relogio(d.segundos)], ['Andamento', s.bpm && `${s.bpm} bpm, ${s.compasso}`], ['Tom', s.tom], ['Volume', medida.lufs !== undefined && numero(medida.lufs) + ' LUFS'], ['Pico', medida.pico_db !== undefined && numero(medida.pico_db) + ' dB'], ['Instrumentos', s.instrumentos?.map(nomeSolto).join(', ')]].filter(([, v]) => v !== false))),
        s.pedido || s.voz || s.plano || s.licenca ? bloco('Origem', ficha([['Pedido', s.pedido], ['Voz', s.voz], ['Modelo', s.modelo], ['Plano', s.plano], ['Licença', s.licenca]])) : '',
        avisos.length ? bloco('Para conferir', h('ul', { class: 'avisos' }, avisos.map((t) => h('li', {}, t)))) : m?.audio ? bloco('', h('p', { class: 'nota' }, 'A conferência não achou nada para olhar.')) : '',
        bloco('Baixar', h('div', { class: 'dois' }, entry.preview === 'audio' && h('a', { class: 'btn', download: '', href: entry.url + '?download=1' }, 'Áudio'), m?.midi && h('a', { class: 'btn', download: '', href: m.midi + '?download=1' }, 'MIDI'))),
      );
    },
    camadas() {
      if (!(m?.camadas.length > 1)) return corpo.replaceChildren(h('p', { class: 'nota' }, 'Este áudio não tem camadas separadas.'));
      const nomes = m.camadas.map((c) => c.nome), chaves = new Map();
      const linhas = m.camadas.map((c, i) => {
        const troca = chave(nomeSolto(c.nome), !tocador.muda(entry.path, c.nome), (v) => tocador.camada(entry.path, c.nome, v));
        troca.prepend(h('i', { class: 'cor', style: 'background:' + cores[i % cores.length] }));
        chaves.set(c.nome, troca.querySelector('input'));
        return h('div', { class: 'camada', 'data-camada': c.nome }, troca, h('div', { class: 'dois' }, botao('Só esta', () => nomes.forEach((n) => tocador.camada(entry.path, n, n === c.nome))), h('a', { class: 'btn', download: '', href: c.url + '?download=1' }, 'Baixar')));
      });
      vivo.camadas = (t) => { for (const [n, el] of chaves) el.checked = !t.muda(entry.path, n); };
      corpo.replaceChildren(bloco('', h('div', { class: 'linha' }, h('b', {}, nomes.length + ' camadas'), botao('Ligar todas', () => nomes.forEach((n) => tocador.camada(entry.path, n, true)))), h('p', { class: 'nota' }, 'Ligue e desligue com a música tocando. Todas correm juntas, como no jogo.'), ...linhas));
    },
    gerar() {
      const s = m?.ficha || {}, falhas = m ? problemas(m) : [], codigo = m?.partitura !== null && m?.partitura !== undefined;
      if (!m) return corpo.replaceChildren(h('p', { class: 'nota' }, 'Este som veio pronto. Só músicas do projeto têm etapas.'), ctx.edit ? botao('Nova partitura', ctx.nova, { class: 'wide' }) : '');
      const etapas = codigo
        ? [['Partitura escrita', 'pronto', ''], ['Instrumentos tocados', m.andamento ? 'fazendo' : m.audio && !m.desatualizada ? 'pronto' : 'espera', m.andamento ? m.andamento.etapa : m.desatualizada ? 'a partitura mudou depois do áudio' : m.feito ? new Date(m.feito).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' }) : 'ainda não'], ['Conferência', !m.audio ? 'espera' : falhas.length ? 'falha' : 'pronto', falhas.length ? falhas.length + ' para olhar' : m.audio ? 'passou' : '']]
        : [['Gerado: ' + (origens[s.origem] || 'origem não anotada'), 'pronto', s.modelo || ''], ['Receita guardada', m.ficha ? 'pronto' : 'falha', s.guardado || ''], ['Licença', s.pode_vender ? 'pronto' : 'espera', s.licenca || 'não anotada']];
      const situacao = h('p', { class: 'nota', role: 'status' }), saida = h('pre', { class: 'saida', hidden: true }), botoes = [], rodar = executor({ ctx, opcoes, peca: m.nome, signal, botoes, estado: situacao, saida });
      if (codigo && ctx.edit) botoes.push(botao(m.audio ? 'Gerar de novo' : 'Gerar música', () => rodar('Gerar música', { engine: 'audio', action: 'tocar', asset: m.nome }), { class: 'primary wide', disabled: Boolean(m.andamento) }));
      corpo.replaceChildren(bloco('Etapas', h('ol', { class: 'etapas' }, etapas.map(([n, e, t]) => h('li', { class: e }, h('strong', {}, n), h('small', {}, t))))), ...botoes, situacao, saida, ctx.edit ? bloco('Outra música', botao('Nova partitura', ctx.nova, { class: 'wide' })) : '');
    },
    partitura() {
      if (typeof m?.partitura !== 'string') return corpo.replaceChildren(h('p', { class: 'nota' }, 'Este áudio não tem partitura em código.'));
      corpo.replaceChildren(bloco('', h('div', { class: 'linha' }, h('b', {}, m.nome + '.py'), botao('Copiar', () => ctx.copiar(m.partitura))), h('pre', { class: 'saida codigo', tabindex: '0' }, m.partitura)));
    },
    arquivo() {},
  };
  tocador.ouvir((t) => vivo.camadas?.(t), signal);
  const mostrar = () => {
    vivo.camadas = null;
    const aba = abasMusica.some(([k]) => k === opcoes.aba) ? opcoes.aba : m && !m.audio ? 'gerar' : 'ficha';
    for (const b of abas.children) { const a = b.dataset.aba === aba; b.setAttribute('aria-selected', String(a)); b.tabIndex = a ? 0 : -1; }
    corpo.hidden = aba === 'arquivo';
    ctx.arquivo.hidden = aba !== 'arquivo';
    corpo.setAttribute('aria-label', abasMusica.find(([k]) => k === aba)[1]);
    paineis[aba]();
  };
  if (corpo) { montarAbas(abas, abasMusica, (k) => { opcoes.aba = k; ctx.guardar(); mostrar(); }); mostrar(); }
  await desenhar();
  return {
    alternar: () => entry.preview === 'audio' && tocar(),
    // Só o que mudou é refeito. O som continua.
    atualizar(nova) {
      const refazer = nova?.feito !== m?.feito;
      m = nova;
      d = descrever(entry, m);
      topo();
      if (corpo) mostrar();
      if (refazer) desenhar();
    },
  };
}
