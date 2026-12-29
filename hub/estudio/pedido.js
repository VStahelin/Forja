// Pedido de imagem por prompt, dentro do inspetor da área Imagens. Cobra por uso e sempre confirma o valor antes.
import { h, bloco, botao, ficha, chave, escolha, segmentos } from './ui.js';

const nomes = { '1:1': 'Quadrada', '16:9': 'Paisagem', '9:16': 'Retrato', '21:9': 'Panorâmica' };
const tipos = ['image/png', 'image/jpeg', 'image/webp'];
const quantia = (v) => v.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 3 });
const dinheiro = (v) => 'US$ ' + quantia(v);
const emCreditos = (v) => `${v.toLocaleString('pt-BR')} ${v === 1 ? 'crédito' : 'créditos'}`;
const nomeDaFonte = { google: 'Google', elevenlabs: 'ElevenLabs' };
// O que não cabe no rascunho fica por projeto enquanto a página estiver aberta.
const mesas = new Map();
const mesaDe = (dono) => mesas.get(dono) || mesas.set(dono, { referencias: [], falha: '', foco: null, redesenhar: null }).get(dono);
let gerando = false;

const receitas = async (ctx) => (await ctx.pedir('/api/images?' + new URLSearchParams({ project: ctx.owner }), { signal: ctx.signal })).imagens;
const pastaIa = (dono) => `generated/projects/${dono}/2d/assets/ia/`;
const receitaDe = (lista, ctx) => lista.find((i) => pastaIa(ctx.owner) + i.nome + '.' + (i.extensao || 'png') === ctx.entry?.path);

const lerArquivo = (blob, nome) => new Promise((certo, errado) => {
  const leitor = new FileReader();
  leitor.onerror = () => errado(new Error(`Não foi possível ler ${nome}.`));
  leitor.onload = () => certo({ nome, mime: blob.type, data: leitor.result.split(',')[1], url: leitor.result });
  leitor.readAsDataURL(blob);
});
async function juntar(mesa, arquivos, toast, maximo = 14) {
  for (const { blob, nome } of arquivos) {
    if (!tipos.includes(blob.type)) toast(`${nome}: use PNG, JPG ou WebP.`);
    else if (mesa.referencias.length >= maximo) { toast(`São até ${maximo} referências.`); break; }
    else if (mesa.referencias.reduce((soma, r) => soma + r.data.length, 0) + blob.size * 4 / 3 > 40e6) { toast('As referências somam mais de 30 MB.'); break; }
    else mesa.referencias.push(await lerArquivo(blob, nome));
  }
}
async function usarAberta(ctx) {
  const resposta = await fetch(ctx.entry.url, { signal: ctx.signal });
  if (!resposta.ok) throw new Error('A imagem aberta não respondeu.');
  await juntar(mesaDe(ctx.owner), [{ blob: await resposta.blob(), nome: ctx.entry.name }], ctx.toast);
}

// Aba Receita: como a imagem aberta foi pedida e quanto custou.
export async function painelReceita({ corpo, ctx, irGerar }) {
  corpo.replaceChildren(h('p', { class: 'nota', role: 'status' }, 'Lendo a receita…'));
  let lista;
  try { lista = await receitas(ctx); } catch (erro) {
    if (!ctx.signal.aborted && ctx.vigente()) corpo.replaceChildren(h('p', { class: 'nota', role: 'alert' }, 'A receita não abriu. ' + erro.message));
    return;
  }
  if (ctx.signal.aborted || !ctx.vigente()) return;
  const imagem = receitaDe(lista, ctx), somar = (campo) => lista.reduce((soma, i) => soma + (i[campo] || 0), 0), gasto = somar('custo_usd'), creditos = somar('custo_creditos');
  const custou = imagem?.custo_creditos != null ? 'cerca de ' + emCreditos(imagem.custo_creditos) : imagem?.custo_usd != null ? 'cerca de ' + dinheiro(imagem.custo_usd) : 'Não informado';
  const referencia = ctx.edit && /\.(png|jpe?g|webp)$/i.test(ctx.entry.name) && botao('Usar como referência', async () => {
    try { await usarAberta(ctx); irGerar(); } catch (erro) { if (!ctx.signal.aborted) ctx.toast(erro.message); }
  }, { class: 'wide' });
  corpo.replaceChildren(
    imagem?.prompt
      ? bloco('Pedido', h('p', { class: 'pedidoTexto' }, imagem.prompt),
        ficha([['Fonte', nomeDaFonte[imagem.fonte]], ['Modelo', imagem.fonte === 'elevenlabs' && imagem.modelo], ['Proporção', imagem.proporcao], ['Tamanho', imagem.tamanho], ['Fundo', imagem.transparente ? 'Transparente' : 'Normal'], ['Custo', custou]].filter(([, v]) => v)),
        ctx.edit && botao('Repetir o pedido', () => {
          ctx.drafts.write('imagem.' + ctx.owner, { fonte: imagem.fonte || 'google', modelo: imagem.modelo, prompt: imagem.prompt, name: imagem.nome, ratio: imagem.proporcao || '1:1', size: imagem.tamanho || '1K', transparent: Boolean(imagem.transparente), operation: null });
          irGerar();
        }, { class: 'wide' }), referencia, botao('Copiar a descrição', () => ctx.copiar(imagem.prompt), { class: 'wide' }))
      : bloco('Pedido', h('p', { class: 'nota' }, 'Esta imagem não tem receita. Ela veio pronta ou foi feita fora da geração por prompt.'), referencia),
    bloco('Neste projeto', ficha([['Geradas por prompt', lista.length], ['Custo conhecido', [gasto && dinheiro(gasto), creditos && emCreditos(creditos)].filter(Boolean).map((v) => 'cerca de ' + v).join(' e ') || 'Nenhum']])),
  );
}

// Aba Gerar. Funciona também sem imagem aberta, no projeto que ainda não tem nenhuma.
export async function painelGerar({ corpo, ctx }) {
  const { owner, signal, toast } = ctx, mesa = mesaDe(owner), chaveRascunho = 'imagem.' + owner;
  if (!ctx.edit) return corpo.replaceChildren(h('p', { class: 'nota' }, 'Esta entrada é só de consulta.'));
  corpo.replaceChildren(h('p', { class: 'nota', role: 'status' }, 'Preparando…'));
  let info;
  try { info = await ctx.pedir('/api/images', { signal }); } catch (erro) {
    if (!signal.aborted && ctx.vigente()) corpo.replaceChildren(h('p', { class: 'nota', role: 'alert' }, 'A geração não respondeu. ' + erro.message));
    return;
  }
  if (signal.aborted || !ctx.vigente()) return;
  let deFora = info.gerando && !gerando;
  const ocupado = () => gerando || deFora;
  const guardado = ctx.drafts.read(chaveRascunho) || {};
  // Um painel aberto antes da atualização não informa a outra fonte: a tela fica só com o Google.
  const el = info.elevenlabs, eleven = Boolean(el) && guardado.fonte === 'elevenlabs', fonte = eleven ? 'elevenlabs' : 'google';
  const modelo = eleven ? (el.modelos[guardado.modelo] ? guardado.modelo : el.modelo) : null;
  const aceita = eleven ? el.modelos[modelo] : { tamanhos: Object.keys(info.precos), proporcoes: info.proporcoes, transparente: true };
  const maximoDeReferencias = eleven ? el.maximoDeReferencias : 14, pronta = () => (eleven ? info.elevenlabs.conectado : info.pronta);
  const texto = h('textarea', { name: 'prompt', rows: '6', required: true, 'aria-label': 'O que gerar', placeholder: 'Ex.: ícone de poção vermelha em frasco redondo de vidro, rolha com corda, pixel art, sem texto' });
  const nome = h('input', { name: 'name', 'aria-label': 'Pasta e nome', autocomplete: 'off', placeholder: 'Ex.: icones/pocao' });
  texto.value = guardado.prompt || '';
  nome.value = guardado.name || '';
  const valido = (v, lista, padrao) => (lista.includes(v) ? v : padrao);
  const proporcao = escolha('Proporção', aceita.proporcoes.map((v) => [v, v + (nomes[v] ? ' · ' + nomes[v] : '')]), valido(guardado.ratio, aceita.proporcoes, '1:1'), () => {}, { name: 'ratio' });
  const tamanhos = aceita.tamanhos, tamanho = escolha('Tamanho', tamanhos.map((v) => [v, v]), valido(guardado.size, tamanhos, '1K'), () => {}, { name: 'size' });
  const fundo = chave('Fundo transparente' + (aceita.transparente ? '' : ' · este modelo não faz'), aceita.transparente && guardado.transparent, () => {}, { name: 'transparent', disabled: !aceita.transparente });
  const arquivos = h('input', { type: 'file', name: 'files', accept: tipos.join(','), multiple: true, 'aria-label': 'Imagens de referência' });
  const lista = h('ul', { class: 'referencias', 'aria-label': 'Referências escolhidas' }), custo = h('div', { class: 'custo', role: 'status' });
  const pergunta = h('div', { class: 'cobranca', role: 'alertdialog', 'aria-label': 'Confirmar cobrança', hidden: true });
  const enviar = h('button', { type: 'submit', class: 'primary wide' }), avisos = h('div', { class: 'avisosPedido' });
  const campo = { ratio: proporcao.querySelector('select'), size: tamanho.querySelector('select'), transparent: fundo.querySelector('input') };
  // O ID do pedido fica no rascunho: repetir depois de uma falha de conexão não cobra de novo.
  let operacao = guardado.operation ?? null;
  const guardar = () => ctx.drafts.write(chaveRascunho, { fonte, modelo: modelo ?? guardado.modelo, prompt: texto.value, name: nome.value, ratio: campo.ratio.value, size: campo.size.value, transparent: campo.transparent.checked, operation: operacao });
  const estimar = (raciocinio) => info.precos[campo.size.value] + raciocinio + mesa.referencias.length * info.extras.referencia;
  const maximo = () => estimar(info.extras.raciocinioMaximo);
  // Créditos: undefined enquanto o servidor calcula, null quando ele não respondeu.
  let creditos = null, semCreditos = '', vez = 0, relogio;
  const orcar = () => {
    if (!eleven || !pronta()) return;
    const esta = ++vez;
    creditos = undefined;
    clearTimeout(relogio);
    relogio = setTimeout(async () => {
      let valor = null, falha = 'O ElevenLabs não informou o custo.';
      try { valor = (await ctx.enviar('/api/images/estimate', { modelo, tamanho: campo.size.value, proporcao: campo.ratio.value, transparente: campo.transparent.checked })).creditos; } catch (erro) { falha = erro.message; }
      if (esta !== vez || signal.aborted || !corpo.contains(form)) return;
      creditos = valor;
      semCreditos = valor === null ? falha : '';
      desenhar();
    }, 400);
  };
  const trocar = (mudanca) => { guardar(); ctx.drafts.write(chaveRascunho, { ...ctx.drafts.read(chaveRascunho), ...mudanca }); mesa.falha = ''; return painelGerar({ corpo, ctx }); };
  const desistir = () => { pergunta.hidden = true; enviar.hidden = false; };

  const desenhar = () => {
    desistir();
    const n = mesa.referencias.length, demais = n > maximoDeReferencias;
    enviar.disabled = ocupado() || !pronta() || demais || (eleven && !(creditos > 0));
    enviar.textContent = ocupado() ? 'Gerando…' : !eleven ? 'Gerar imagem · até ' + dinheiro(maximo()) : creditos > 0 ? 'Gerar imagem · ' + emCreditos(creditos) : 'Gerar imagem';
    if (eleven) custo.replaceChildren(h('span', {}, 'Estimativa'), h('strong', {}, !pronta() ? 'Depois do login' : creditos === undefined ? 'Calculando…' : creditos === null ? 'Indisponível' : emCreditos(creditos)),
      h('small', {}, semCreditos && pronta() ? semCreditos : `Tamanho ${campo.size.value}. O valor vem do ElevenLabs, sem gastar.${n ? ' Com referências, ele é conferido de novo antes de gerar.' : ''}`));
    else custo.replaceChildren(h('span', {}, 'Estimativa'), h('strong', {}, `${dinheiro(estimar(info.extras.raciocinio))} a ${quantia(maximo())}`),
      h('small', {}, `Tamanho ${campo.size.value}${n ? `, ${n} ${n === 1 ? 'referência' : 'referências'}` : ''} e raciocínio do modelo. Pedido complexo costuma ficar perto do valor maior.`));
    lista.replaceChildren(...mesa.referencias.map((r, i) => h('li', {}, h('img', { src: r.url, alt: '' }), h('span', {}, r.nome), botao('Tirar', () => { mesa.referencias.splice(i, 1); desenhar(); }, { 'aria-label': 'Tirar ' + r.nome }))));
    const meus = info.pendentes.filter((p) => p.jogo === owner);
    avisos.replaceChildren(...[
      demais && h('p', { class: 'alerta', role: 'alert' }, `Esta fonte aceita até ${maximoDeReferencias} referências. Tire ${n - maximoDeReferencias}.`),
      ocupado() && h('p', { class: 'nota', role: 'status' }, 'Gerando a imagem. Costuma levar menos de um minuto, e dá para usar outras áreas enquanto isso.'),
      mesa.falha && h('p', { class: 'alerta', role: 'alert' }, mesa.falha),
      ...meus.map((p) => h('div', { class: 'alerta pendente', role: 'alert' }, h('p', {}, `O pedido “${p.nome}” ficou sem resposta e pode ter sido cobrado. Confira ${p.fonte === 'elevenlabs' ? 'o Flow na conta do ElevenLabs' : 'a conta do Google'} antes de repetir.`),
        /^https:/.test(p.fluxo || '') && h('a', { href: p.fluxo, target: '_blank', rel: 'noreferrer' }, 'Abrir o Flow'),
        botao('Já conferi a conta, liberar', async () => {
          try {
            await ctx.enviar('/api/images/release', { operationId: p.operationId });
            info.pendentes = info.pendentes.filter((x) => x !== p);
            if (operacao?.id === p.operationId) operacao = null;
            mesa.falha = '';
            guardar();
            desenhar();
            toast('Pedido liberado. Gerar de novo cobra outra imagem.');
          } catch (erro) { toast(erro.message); }
        }))),
    ].filter(Boolean));
  };
  const reler = async () => {
    try { info = await ctx.pedir('/api/images', { signal }); deFora = info.gerando && !gerando; } catch { if (signal.aborted) return; }
    if (corpo.contains(form)) desenhar();
  };
  async function gerar() {
    if (ocupado()) return;
    const pedido = { ...(eleven && { fonte, modelo }), jogo: owner, prompt: texto.value, nome: nome.value, tamanho: campo.size.value, proporcao: campo.ratio.value, transparente: campo.transparent.checked,
      imagens: mesa.referencias.map(({ nome, mime, data }) => ({ nome, mime, data })) };
    const marca = await resumo(JSON.stringify(pedido)), teto = eleven ? { maximo_creditos: creditos } : { maximo_usd: Number(maximo().toFixed(4)) };
    if (ocupado()) return;
    if (operacao?.key !== marca) operacao = { key: marca, id: crypto.randomUUID() };
    gerando = true;
    mesa.falha = '';
    guardar();
    desenhar();
    const encerrar = () => {
      // O rascunho pode ter mudado durante a espera. Só o pedido enviado perde o ID.
      const agora = ctx.drafts.read(chaveRascunho);
      if (agora?.operation?.id === operacao?.id) ctx.drafts.write(chaveRascunho, { ...agora, operation: null });
      operacao = null;
    };
    let feito;
    try {
      feito = await ctx.enviar('/api/images', { ...pedido, operationId: operacao.id, ...teto });
      encerrar();
      toast(`${feito.nome} salva em ${owner}.${feito.custo_creditos != null ? ` Gastou cerca de ${emCreditos(feito.custo_creditos)}.` : feito.custo_usd == null ? '' : ` Custou cerca de ${dinheiro(feito.custo_usd)}.`}`);
      ctx.record('Imagem gerada · ' + feito.nome, owner);
    } catch (erro) {
      // Só um pedido encerrado de verdade ganha ID novo na próxima tentativa.
      if (erro.status && !['UNCERTAIN', 'BUSY'].includes(erro.code)) encerrar();
      mesa.falha = erro.code === 'UNCERTAIN' ? '' : erro.message;
      // As referências podem encarecer o pedido: o valor novo aparece no botão e pede outra confirmação.
      const novo = eleven && erro.code === 'ESTIMATE_CHANGED' && Number(/de ([\d.]+) créditos/.exec(erro.message)?.[1]);
      if (novo) creditos = novo;
      if (signal.aborted) toast('A imagem não foi gerada. ' + erro.message);
    }
    gerando = false;
    const ativo = document.activeElement;
    if (feito && ativo?.name && ativo.closest('.pedidoImagem')) mesa.foco = [ativo.name, ativo.selectionStart, ativo.selectionEnd];
    mesa.redesenhar?.();
    if (feito) await ctx.pronta(pastaIa(owner) + feito.nome + '.' + (/\.(\w+)$/.exec(feito.arquivo || '')?.[1] || 'png'), owner);
  }
  const aberta = ctx.entry && /\.(png|jpe?g|webp)$/i.test(ctx.entry.name) && botao('Usar a imagem aberta', async () => {
    try { await usarAberta(ctx); desenhar(); } catch (erro) { if (!signal.aborted) toast(erro.message); }
  }, { class: 'wide' });
  // Login do ElevenLabs em outra aba. Sem o endereço da Forja configurado, o botão fica parado e nada é conectado.
  function entrada() {
    if (!el.ligado) return [h('button', { type: 'button', class: 'wide', disabled: true }, 'ElevenLabs ainda não ligado'), h('p', { class: 'nota' }, el.aviso.replace(/^ElevenLabs ainda não ligado\. /, ''))];
    return [botao('Entrar com ElevenLabs', async () => {
      const aba = window.open('about:blank', '_blank');
      try {
        const { url } = await ctx.enviar('/api/images/login', {});
        if (!aba) return toast('O navegador bloqueou a aba do login. Libere e tente de novo.');
        aba.opener = null;
        aba.location.replace(url);
      } catch (erro) { aba?.close(); return toast(erro.message); }
      for (const fim = Date.now() + 600000; Date.now() < fim && !signal.aborted && corpo.contains(form);) {
        await new Promise((r) => setTimeout(r, 1500));
        const agora = await ctx.pedir('/api/images', { signal }).catch(() => null);
        if (agora?.elevenlabs?.conectado && corpo.contains(form)) { toast('ElevenLabs conectado.'); return trocar({}); }
      }
    }, { class: 'primary wide' }), h('p', { class: 'nota' }, 'Abre o site do ElevenLabs. A Forja não vê a sua senha.')];
  }
  const form = h('form', { class: 'pedidoImagem', oninput: () => { desistir(); guardar(); },
    onchange: async (e) => {
      // Redesenhar ao sair de um texto trocaria o botão que está sendo clicado.
      if (e.target === campo.size || (eleven && [campo.ratio, campo.transparent].includes(e.target))) { orcar(); return desenhar(); }
      if (e.target !== arquivos) return;
      const novos = [...arquivos.files].map((blob) => ({ blob, nome: blob.name }));
      arquivos.value = '';
      try { await juntar(mesa, novos, toast, maximoDeReferencias); } catch (erro) { toast(erro.message); }
      desenhar();
    },
    onsubmit: (e) => {
      e.preventDefault();
      if (ocupado() || enviar.disabled) return;
      const cancelar = botao('Cancelar', () => { desistir(); enviar.focus(); });
      pergunta.replaceChildren(eleven ? h('p', {}, 'Gerar 1 imagem em ', h('strong', {}, owner), ' gasta cerca de ', h('strong', {}, emCreditos(creditos)), ' do seu plano do ElevenLabs.') : h('p', {}, 'Gerar 1 imagem em ', h('strong', {}, owner), ' cobra até ', h('strong', {}, dinheiro(maximo())), ' na sua conta do Google.'), cancelar, botao('Confirmar e gerar', gerar, { class: 'primary' }));
      pergunta.hidden = false;
      enviar.hidden = true;
      cancelar.focus();
    } },
  el && bloco('Fonte', segmentos('Fonte da imagem', Object.entries(nomeDaFonte), fonte, async (qual) => {
    if (qual === fonte || ocupado()) return;
    await trocar({ fonte: qual });
    corpo.querySelector('.segmentos [aria-pressed=true]')?.focus();
  }), eleven && escolha('Modelo', Object.entries(el.modelos).map(([id, m]) => [id, m.nome]), modelo, (id) => trocar({ modelo: id }), { name: 'model' }), eleven && !el.conectado && entrada()),
  !eleven && !info.pronta && h('p', { class: 'alerta', role: 'alert' }, info.aviso),
  avisos,
  bloco('Pedido', h('label', { class: 'campo' }, h('span', {}, 'O que gerar'), texto), h('label', { class: 'campo' }, h('span', {}, 'Pasta e nome, se quiser escolher'), nome), h('div', { class: 'dois' }, proporcao, tamanho), fundo),
  bloco('Referências', h('p', { class: 'nota' }, `Até ${maximoDeReferencias} imagens e 30 MB no total.`), h('label', { class: 'btn wide escolherArquivos' }, 'Escolher imagens do computador', arquivos), aberta, lista),
  bloco('Custo', custo, pergunta, enviar, eleven ? h('p', { class: 'nota' }, 'Cada imagem gasta créditos do seu plano do ElevenLabs, mesmo que você não goste do resultado.') : h('p', { class: 'nota' }, 'Cada imagem é cobrada na sua conta do Google AI Studio, mesmo que você não goste do resultado. ', h('a', { href: 'https://ai.google.dev/gemini-api/docs/pricing', target: '_blank', rel: 'noreferrer' }, 'Tabela de preços'))));
  mesa.redesenhar = reler;
  signal.addEventListener('abort', () => { if (mesa.redesenhar === reler) mesa.redesenhar = null; }, { once: true });
  corpo.replaceChildren(form);
  orcar();
  desenhar();
  if (mesa.foco) {
    const [qual, de, ate] = mesa.foco, alvo = form.elements[qual];
    mesa.foco = null;
    alvo?.focus();
    if (de != null) alvo?.setSelectionRange?.(de, ate);
  }
  // Geração pedida em outra janela ou pelo MCP: espera e libera o botão.
  while (deFora && !signal.aborted) {
    await new Promise((r) => setTimeout(r, 2500));
    if (signal.aborted || !corpo.contains(form)) return;
    await reler();
  }
}
// As referências pesam até 40 MB em texto: no rascunho entra só o resumo do pedido.
async function resumo(texto) {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(texto));
  return [...new Uint8Array(bytes)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
