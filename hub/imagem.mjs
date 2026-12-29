#!/usr/bin/env node
// Gera ou edita imagens por prompt. A fonte padrão é o Nano Banana, pela API do Google AI Studio. A outra é o ElevenLabs, em elevenlabs.mjs.
// A chave vem de GEMINI_API_KEY ou de .dados/google-ai-studio.env. Ela nunca é impressa nem gravada na receita.
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, extname, isAbsolute, join, relative, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { z } from 'zod';
import { chaveGoogle } from './ambiente.mjs';
import * as eleven from './elevenlabs.mjs';
import { liberar as liberarOperacao, pendentes, umaVez } from './imagem-operacoes.mjs';
import { idPattern, library, projectPath, projects, root, sourcePattern } from './workspace.mjs';

export const arquivoDaChave = chaveGoogle();
// O teste troca o endereço por um servidor local. Outro destino é recusado, porque a chave vai junto.
const apiDeTeste = process.env.FORJA_GOOGLE_TESTE;
if (apiDeTeste && !/^http:\/\/127\.0\.0\.1:\d+$/.test(apiDeTeste)) throw new Error('FORJA_GOOGLE_TESTE precisa ser http://127.0.0.1:<porta>.');
const api = apiDeTeste || 'https://generativelanguage.googleapis.com/v1beta';
const espera = apiDeTeste ? Number(process.env.FORJA_GOOGLE_ESPERA || 300000) : 300000;
const modeloPadrao = 'gemini-nano-banana-3';
// Dólares por imagem no nível pago, conferidos em https://ai.google.dev/gemini-api/docs/pricing em 26/12/2026.
const precos = { '1K': 0.0336, '2K': 0.0504, '4K': 0.113, '8K': 0.3402 };
// Dólares por token no mesmo preço: entrada, texto e raciocínio, imagem.
const porToken = { entrada: 1.5e-6, texto: 7.5e-6, imagem: 30e-6 };
// Extras da estimativa: raciocínio do modelo (de 516 a 3.984 tokens nas 7 primeiras gerações reais) e 1.120 tokens por referência.
const extras = { raciocinio: 0.004, raciocinioMaximo: 0.03, referencia: 1120 * porToken.entrada };
export const avisoDeCusto = 'PAGO POR USO: cada imagem gerada é cobrada na conta do Google AI Studio do dono da chave. Não há nível gratuito.';
const proporcoes = ['1:1', '1:4', '1:8', '2:3', '3:2', '3:4', '4:1', '4:3', '4:5', '5:4', '8:1', '9:16', '16:9', '21:9'];
const fontes = ['google', 'elevenlabs'];
// O que cada fonte aceita. No ElevenLabs depende do modelo.
const limites = (op) => (op.fonte === 'elevenlabs' ? { ...eleven.modelos[op.modelo], maximo: eleven.maximoDeReferencias } : { tamanhos: Object.keys(precos), proporcoes, transparente: true, maximo: 14 });
const padraoDaFonte = (fonte) => (fonte === 'elevenlabs' ? eleven.modeloPadrao : modeloPadrao);
const mimes = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp' };
const uso = `${avisoDeCusto}
Com --fonte elevenlabs: ${eleven.avisoDeCreditos}

Uso: npm run imagem -- <jogo> <pasta/nome> "<prompt>" [opções] --gerar
Sem --gerar no fim, só simula: mostra o pedido e a estimativa, sem cobrar.
  --fonte <f>           google (padrão) ou elevenlabs
  --prompt-arquivo <a>  lê o prompt de um arquivo de texto, no lugar do "<prompt>". Use para prompt com mais de uma linha
  --transparente        fundo transparente
  --proporcao <l:a>     ${proporcoes.join(', ')} (padrão 1:1)
  --tamanho <t>         1K, 2K, 4K ou 8K (padrão 1K)
  --referencia <arq>    imagem de entrada para editar ou copiar o estilo; repita para até 14, ou ${eleven.maximoDeReferencias} no ElevenLabs
  --modelo <id>         padrão ${modeloPadrao}. No ElevenLabs: ${Object.keys(eleven.modelos).join(', ')}
  --maximo-creditos <n> só no ElevenLabs: não gera se a estimativa passar deste valor
  --simular             só simula, mesmo com --gerar
  --forcar              grava por cima
  --gerar               chama a API e cobra. Precisa ser a última palavra do comando
Conferir a chave, sem custo: npm run imagem -- --conferir. O login do ElevenLabs: --fonte elevenlabs --conferir
Pedidos sem resposta: npm run imagem -- --pendentes. Depois de olhar a conta: npm run imagem -- --liberar <operação>
Chave: ${arquivoDaChave}`;

class ErroDeUso extends Error { status = 400; }

export function lerChave() {
  const linha = existsSync(arquivoDaChave)
    && /^\s*GEMINI_API_KEY\s*=\s*(.*?)\s*$/m.exec(readFileSync(arquivoDaChave, 'utf8').replace(/^\uFEFF/, ''))?.[1];
  const chave = (process.env.GEMINI_API_KEY || linha || '').replace(/^(["'])(.*)\1$/, '$2');
  if (!chave) throw new ErroDeUso(`Falta a chave do Google AI Studio. Escreva GEMINI_API_KEY=<chave> em ${arquivoDaChave}`);
  if (!/^[\x21-\x7e]+$/.test(chave)) throw new ErroDeUso(`A chave em ${arquivoDaChave} tem espaço ou caractere inválido. Cole de novo.`);
  return chave;
}

export function lerArgumentos(args) {
  const op = { fonte: 'google', referencias: [], tamanho: '1K', proporcao: '1:1' }, livres = [];
  // No Windows, o npm corta o comando na primeira quebra de linha e perde tudo o que vem depois.
  // Por isso a cobrança depende da última palavra: se ela chegou, o comando chegou inteiro.
  const onde = args.indexOf('--gerar');
  if (onde >= 0 && onde !== args.length - 1) throw new ErroDeUso('Ponha --gerar no fim do comando. Nada foi enviado nem cobrado.');
  op.gerar = onde >= 0;
  if (op.gerar) args = args.slice(0, -1);
  for (let i = 0; i < args.length; i++) {
    if (!args[i].startsWith('--')) { livres.push(args[i]); continue; }
    const nome = args[i].slice(2);
    if (['transparente', 'simular', 'forcar', 'conferir'].includes(nome)) { op[nome] = true; continue; }
    if (!['proporcao', 'tamanho', 'referencia', 'modelo', 'fonte', 'maximo-creditos', 'prompt-arquivo'].includes(nome)) throw new ErroDeUso(`Opção inválida: --${nome}\n${uso}`);
    const valor = args[++i];
    if (!valor || valor.startsWith('--')) throw new ErroDeUso(`Falta o valor de --${nome}`);
    if (nome === 'referencia') op.referencias.push(valor); else op[nome] = valor;
  }
  if (!fontes.includes(op.fonte)) throw new ErroDeUso('Fonte inválida: ' + op.fonte + '. Use google ou elevenlabs.');
  op.modelo ??= padraoDaFonte(op.fonte);
  if (op['maximo-creditos'] !== undefined) op.maximo_creditos = Number(op['maximo-creditos']);
  if (op.conferir) return op;
  const arquivo = op['prompt-arquivo'];
  if (arquivo) {
    if (livres.length !== 2) throw new ErroDeUso('Use o prompt no comando ou --prompt-arquivo, não os dois.');
    if (!existsSync(arquivo)) throw new ErroDeUso(`Não achei ${resolve(arquivo)}`);
    livres.push(readFileSync(arquivo, 'utf8').replace(/^\uFEFF/, '').trim());
  }
  if (livres.length !== 3) throw new ErroDeUso(uso);
  [op.jogo, op.nome, op.prompt] = livres;
  return conferirOpcoes(op);
}

function conferirOpcoes(op) {
  if (typeof op.prompt !== 'string' || !op.prompt.trim()) throw new ErroDeUso('Escreva o que a imagem deve mostrar.');
  op.tamanho = op.tamanho.toUpperCase();
  if (!idPattern.test(op.jogo) || !sourcePattern.test(op.nome)) throw new ErroDeUso('Use um ID de jogo e um nome sem espaço nem acento, por exemplo medieval-runner icones/pocao.');
  if (op.fonte === 'elevenlabs' && !Object.hasOwn(eleven.modelos, op.modelo)) throw new ErroDeUso(`Modelo do ElevenLabs inválido: ${op.modelo}. Use ${Object.keys(eleven.modelos).join(', ')}.`);
  if (op.maximo_creditos !== undefined && (op.fonte !== 'elevenlabs' || !(typeof op.maximo_creditos === 'number' && op.maximo_creditos > 0))) throw new ErroDeUso('O máximo de créditos precisa ser um número positivo e vale só para o ElevenLabs.');
  const aceita = limites(op);
  if (!aceita.tamanhos.includes(op.tamanho)) throw new ErroDeUso(`Tamanho inválido: ${op.tamanho}. Use ${aceita.tamanhos.join(', ')}.`);
  if (!aceita.proporcoes.includes(op.proporcao)) throw new ErroDeUso(`Proporção inválida: ${op.proporcao}. Use ${aceita.proporcoes.join(', ')}.`);
  if (op.transparente && !aceita.transparente) throw new ErroDeUso(`O modelo ${op.modelo} não faz fundo transparente.`);
  if (!/^[a-z0-9.-]+$/.test(op.modelo)) throw new ErroDeUso('Modelo inválido.');
  if ((op.imagens ?? op.referencias).length > aceita.maximo) throw new ErroDeUso(`O modelo aceita até ${aceita.maximo} referências.`);
  return op;
}

const lerReferencias = (op) => op.imagens?.map(({ mime, data }) => ({ type: 'image', mime_type: mime, data })) ?? op.referencias.map((arquivo) => {
  const mime_type = mimes[extname(arquivo).toLowerCase()];
  if (!mime_type) throw new ErroDeUso(`Referência precisa ser PNG, JPG ou WebP: ${arquivo}`);
  if (!existsSync(arquivo)) throw new ErroDeUso(`Não achei ${resolve(arquivo)}`);
  return { type: 'image', mime_type, data: readFileSync(arquivo).toString('base64') };
});
export function montarPedido(op) {
  const imagens = lerReferencias(op);
  return {
    model: op.modelo,
    store: false,
    input: [...imagens, { type: 'text', text: op.prompt }],
    response_format: {
      type: 'image', mime_type: 'image/png', aspect_ratio: op.proporcao, image_size: op.tamanho,
      ...(op.transparente ? { background: 'transparent' } : {}),
    },
  };
}

export function lerImagem(resposta) {
  const blocos = (resposta.steps ?? []).filter((s) => s.type === 'model_output').flatMap((s) => s.content ?? []);
  const imagem = blocos.filter((b) => b.type === 'image' && b.data).at(-1);
  if (!imagem) {
    const texto = blocos.filter((b) => b.type === 'text').map((b) => b.text).join(' ').slice(0, 500);
    throw new Error(`O modelo não devolveu imagem (${resposta.status ?? 'sem status'}). ${texto}`);
  }
  const bytes = Buffer.from(imagem.data, 'base64');
  if (bytes.length < 26 || bytes.readUInt32BE(0) !== 0x89504e47) throw new Error('A API devolveu um arquivo que não é PNG. Nada foi gravado.');
  return { bytes, largura: bytes.readUInt32BE(16), altura: bytes.readUInt32BE(20), alfa: [4, 6].includes(bytes[25]) };
}

async function chamar(caminho, corpo) {
  const chave = lerChave();
  const r = await fetch(api + caminho, {
    redirect: 'error', // a chave não segue para outro endereço
    method: corpo ? 'POST' : 'GET',
    headers: { 'x-goog-api-key': chave, 'Content-Type': 'application/json', 'Api-Revision': '2026-05-20' },
    body: corpo && JSON.stringify(corpo),
    signal: AbortSignal.timeout(espera),
  }).catch((e) => {
    // Sem conexão, nada saiu daqui. Nos outros casos o pedido pode ter chegado.
    const semConexao = ['ECONNREFUSED', 'ENOTFOUND', 'EAI_AGAIN', 'UND_ERR_CONNECT_TIMEOUT'].includes(e.cause?.code);
    throw Object.assign(new Error(semConexao ? 'Sem conexão com o Google. Nada foi enviado nem cobrado.' : 'O Google não respondeu.'), { semCobranca: semConexao });
  });
  const texto = await r.text();
  let dados;
  try { dados = JSON.parse(texto); } catch { dados = {}; }
  if (r.ok) return dados;
  const dica = { 400: 'Pedido ou chave inválidos.', 401: 'Chave recusada.', 403: 'Chave sem permissão.',
    429: 'Limite ou crédito esgotado. O Nano Banana 3 não tem nível gratuito: confira a cobrança em https://aistudio.google.com' }[r.status] ?? '';
  // O Google pode repetir a chave na mensagem de erro.
  const detalhe = String(dados.error?.message ?? texto).replaceAll(chave, '[chave]').slice(0, 800);
  // 4xx é recusa antes de gerar. Em 5xx a cobrança fica em dúvida.
  throw Object.assign(new Error(`A API respondeu ${r.status}. ${dica}\n${detalhe}`), { semCobranca: r.status < 500 });
}

const extensoes = ['png', 'jpg', 'webp'];
// O Google sempre devolve PNG. No ElevenLabs o arquivo fica no formato em que veio.
const caminhos = (op, extensao = 'png') => {
  const base = join(projectPath(op.jogo, '2d'), 'assets', 'ia', op.nome);
  return { saida: `${base}.${extensao}`, receita: `${base}.json` };
};
const ocupados = (op) => [...extensoes.map((e) => caminhos(op, e).saida), caminhos(op).receita].filter((f) => existsSync(f));
export const estimar = ({ modelo = modeloPadrao, tamanho = '1K', quantas = 0 }) => (modelo === modeloPadrao
  ? [extras.raciocinio, extras.raciocinioMaximo].map((r) => Number((precos[tamanho] + r + quantas * extras.referencia).toFixed(4))) : null);
const estimativaDe = (op) => estimar({ ...op, quantas: (op.imagens ?? op.referencias).length });
// Custo pelo uso que o Google devolve na resposta. A fatura do Google é a referência final.
export function custoPeloUso(uso, modelo = modeloPadrao) {
  if (modelo !== modeloPadrao || !Number.isFinite(uso?.total_output_tokens)) return null;
  const imagem = (uso.output_tokens_by_modality ?? []).filter((m) => m.modality === 'image').reduce((s, m) => s + m.tokens, 0);
  return Number(((uso.total_input_tokens ?? 0) * porToken.entrada + imagem * porToken.imagem
    + (uso.total_output_tokens - imagem + (uso.total_thought_tokens ?? 0)) * porToken.texto).toFixed(4));
}
const faixa = (f) => (f ? `de US$ ${f.map((v) => v.toFixed(3).replace('.', ',')).join(' a ')}` : dolar(null));
const dolar = (v) => (v === null ? 'preço não cadastrado para este modelo' : `cerca de US$ ${v.toFixed(3).replace('.', ',')}`);

// Confere o conteúdo, não só o nome: referência quebrada é recusada antes de cobrar.
function conferirReferencias(pedido) {
  for (const [i, { type, mime_type, data }] of pedido.input.entries()) {
    if (type !== 'image') continue;
    const b = Buffer.from(data, 'base64'), hex = b.subarray(0, 12).toString('hex');
    const certo = { 'image/png': hex.startsWith('89504e470d0a1a0a'), 'image/jpeg': hex.startsWith('ffd8ff'), 'image/webp': hex.startsWith('52494646') && hex.endsWith('57454250') }[mime_type];
    if (!certo || b.length < 32) throw new ErroDeUso(`A referência ${i + 1} não é uma imagem válida. Nada foi enviado nem cobrado.`);
  }
}

async function gerar(op) {
  // Antes de cobrar: projeto arquivado ou em conflito não recebe imagem.
  await (await import('./projetos/servico.mjs')).liberar(op.jogo);
  if (!op.forcar && !op.numerar) for (const f of ocupados(op)) throw new ErroDeUso(`Já existe ${f}. Troque o nome ou use --forcar.`);
  if (op.fonte === 'elevenlabs') return gerarNoElevenLabs(op);
  const pedido = montarPedido(op), estimativa = estimativaDe(op);
  conferirReferencias(pedido);
  lerChave();
  if (op.maximo_usd !== undefined && !(estimativa && estimativa[1] <= op.maximo_usd + 1e-9))
    throw Object.assign(new ErroDeUso(`A estimativa agora é ${faixa(estimativa)}. Confirme o valor novo. Nada foi enviado nem cobrado.`), { status: 409, code: 'ESTIMATE_CHANGED' });
  return umaVez({ operationId: op.operationId, pedido: [pedido, op.nome], jogo: op.jogo, nome: op.nome, estimativa_usd: estimativa }, () => enviar(op, pedido));
}

// O número de créditos só o servidor sabe. Ele é conferido de novo dentro da operação, antes de gerar.
async function gerarNoElevenLabs(op) {
  const input = lerReferencias(op), { ligado, conectado, aviso } = eleven.estado();
  conferirReferencias({ input });
  if (!ligado || !conectado) throw Object.assign(new ErroDeUso(aviso), { status: 409, code: ligado ? 'LOGIN' : 'DESLIGADO' });
  const imagens = input.map(({ mime_type: mime, data }, i) => ({ nome: op.imagens?.[i].nome ?? basename(op.referencias[i]), mime, data }));
  return umaVez({ operationId: op.operationId, pedido: ['elevenlabs', eleven.montarPedido(op), imagens, op.nome], jogo: op.jogo, nome: op.nome, fonte: 'elevenlabs', estimativa_creditos: op.maximo_creditos }, async (anotar) => {
    const { estimativa_creditos, custo_creditos, fluxo, ...imagem } = await eleven.gerar({ ...op, imagens }, anotar);
    return gravarImagem(op, imagem, { estimativa_creditos, custo_creditos, fluxo });
  });
}

async function enviar(op, pedido) {
  const resposta = await chamar('/interactions', pedido);
  let imagem;
  try { imagem = lerImagem(resposta); } catch (e) { throw Object.assign(e, { respondida: true }); }
  return gravarImagem(op, imagem, { estimativa_usd: estimativaDe(op), custo_usd: custoPeloUso(resposta.usage, op.modelo), uso: resposta.usage ?? null });
}

function gravarImagem(op, imagem, custos) {
  const { bytes, extensao, ...medidas } = imagem;
  let { saida, receita } = caminhos(op, extensao);
  // O número é escolhido na hora de gravar, e o arquivo nasce só se não existir: dois pedidos com o mesmo nome não se apagam.
  mkdirSync(dirname(saida), { recursive: true });
  for (let n = 1, base = op.nome; ; n++) {
    if (n > 1) { op.nome = `${base}_${n}`; ({ saida, receita } = caminhos(op, extensao)); }
    if (op.numerar && ocupados(op).length) continue;
    try { writeFileSync(saida, bytes, { flag: op.numerar ? 'wx' : 'w' }); break; }
    catch (e) { if (e.code !== 'EEXIST' || !op.numerar) throw e; }
  }
  writeFileSync(receita, JSON.stringify({
    ferramenta: 'forja-imagem', fonte: op.fonte, modelo: op.modelo, prompt: op.prompt, proporcao: op.proporcao, tamanho: op.tamanho,
    transparente: !!op.transparente, referencias: op.imagens?.map((i) => i.nome) ?? op.referencias.map((r) => {
      const local = relative(root, resolve(r));
      return local.startsWith('..') || /^[a-z]:/i.test(local) ? basename(r) : local.replaceAll('\\', '/');
    }),
    gerado_em: new Date().toISOString(), ...custos,
  }, null, 2) + '\n');
  return { ...medidas, nome: op.nome, saida, receita, custo: custos.custo_usd ?? null, custo_creditos: custos.custo_creditos ?? custos.estimativa_creditos ?? null };
}

// Daqui até principal: usado pela aba Imagens do painel e pelo MCP.
export { liberarOperacao };
export function estadoDoPainel() {
  let pronta = true, aviso = '';
  try { lerChave(); } catch (e) { pronta = false; aviso = e.message; }
  return { pronta, aviso, pendentes: pendentes(), modelo: modeloPadrao, precos, extras, avisoDeCusto, proporcoes, elevenlabs: eleven.estado() };
}
export { caminhoDoRetorno, entrar, retorno } from './elevenlabs.mjs';
// GRÁTIS: o servidor do ElevenLabs diz quantos créditos o pedido gastaria. As referências só entram na conta na hora de gerar.
export async function estimarNoPainel({ jogo = 'estimativa', modelo = eleven.modeloPadrao, tamanho = '1K', proporcao = '1:1', transparente = false }) {
  if ([modelo, tamanho, proporcao].some((v) => typeof v !== 'string')) throw new ErroDeUso('Dados da imagem inválidos.');
  const op = conferirOpcoes({ fonte: 'elevenlabs', jogo, nome: 'estimativa', prompt: 'Estimativa de custo', modelo, tamanho, proporcao, transparente: transparente === true, referencias: [] });
  return { creditos: await eleven.estimar(op) };
}

export function listarImagens(jogo) {
  if (typeof jogo !== 'string' || !idPattern.test(jogo)) throw new ErroDeUso('Escolha um projeto.');
  const pasta = join(projectPath(jogo, '2d'), 'assets', 'ia');
  if (!existsSync(pasta)) return [];
  return readdirSync(pasta, { recursive: true }).filter((f) => /\.(png|jpg|webp)$/.test(f)).map((f) => {
    const arquivo = join(pasta, f), nome = f.replaceAll('\\', '/').replace(/\.\w+$/, '');
    let ficha = {};
    try { ficha = JSON.parse(readFileSync(arquivo.replace(/\.\w+$/, '.json'), 'utf8')); } catch { /* Imagem sem receita continua na lista. */ }
    const mtime = statSync(arquivo).mtimeMs;
    return { nome, extensao: extname(f).slice(1), mtime, fonte: ficha.fonte ?? (ficha.prompt ? 'google' : undefined), modelo: ficha.modelo, prompt: ficha.prompt ?? '', proporcao: ficha.proporcao, tamanho: ficha.tamanho, transparente: ficha.transparente,
      ...(ficha.fonte === 'elevenlabs' && { custo_creditos: ficha.custo_creditos ?? ficha.estimativa_creditos ?? null }),
      custo_usd: ficha.custo_usd ?? custoPeloUso(ficha.uso, ficha.modelo) ?? null,
      url: '/media/' + relative(library, arquivo).split(/[\\/]/).map(encodeURIComponent).join('/') + `?v=${Math.round(mtime)}` };
  }).sort((a, b) => b.mtime - a.mtime);
}

const limpar = (texto) => texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');

export async function gerarNoPainel(dados) {
  const { jogo, prompt, nome = '', tamanho = '1K', proporcao = '1:1', transparente = false, imagens = [], operationId, maximo_usd, fonte = 'google', modelo = padraoDaFonte(fonte), maximo_creditos } = dados;
  if (typeof jogo !== 'string' || !idPattern.test(jogo) || !existsSync(join(projects, jogo))) throw new ErroDeUso('Escolha um projeto que já existe na Forja.');
  if (!fontes.includes(fonte) || typeof modelo !== 'string') throw new ErroDeUso('Fonte ou modelo inválido.');
  if (fonte === 'google' && modelo !== modeloPadrao) throw new ErroDeUso(`No Google, use o modelo ${modeloPadrao}.`);
  if (typeof prompt !== 'string' || typeof nome !== 'string' || typeof tamanho !== 'string' || typeof proporcao !== 'string'
    || !Array.isArray(imagens) || imagens.some((i) => !i || typeof i.nome !== 'string' || typeof i.data !== 'string' || !Object.values(mimes).includes(i.mime)))
    throw new ErroDeUso('Dados da imagem inválidos.');
  if (maximo_usd !== undefined && !(typeof maximo_usd === 'number' && maximo_usd > 0)) throw new ErroDeUso('maximo_usd precisa ser um número positivo.');
  const base = nome.split('/').map(limpar).filter(Boolean).join('/').slice(0, 120) || limpar(prompt).slice(0, 40) || 'imagem';
  // Painel e MCP nunca gravam por cima: nome repetido ganha um número.
  const op = { fonte, operationId, maximo_usd, maximo_creditos, jogo, nome: base, numerar: true, prompt: prompt.trim(), tamanho, proporcao, transparente: transparente === true, modelo, referencias: [],
    imagens: imagens.map((i) => ({ ...i, nome: basename(i.nome) })) };
  conferirOpcoes(op);
  const { nome: final, largura, altura, alfa, saida, custo, custo_creditos, repetida } = await gerar(op);
  if (fonte === 'elevenlabs') return { nome: final, ...(repetida && { repetida }), largura, altura, alfa, arquivo: saida, fonte, modelo, custo_creditos };
  return { nome: final, ...(repetida && { repetida }), largura, altura, alfa, arquivo: saida, custo_usd: custo, estimativa_usd: estimativaDe(op) };
}

const jogoMcp = z.string().regex(idPattern).describe('ID do projeto da Forja, por exemplo medieval-runner');
const todos = (campo, doGoogle) => [...new Set([...doGoogle, ...Object.values(eleven.modelos).flatMap((m) => m[campo])])];
const fonteMcp = z.enum(fontes).default('google').describe('De onde vem a imagem: google cobra em dólares, elevenlabs gasta créditos do plano');
const modeloMcp = z.string().optional().describe('Só no ElevenLabs: ' + Object.keys(eleven.modelos).join(', '));
const tamanhoMcp = z.enum(todos('tamanhos', Object.keys(precos))).default('1K').describe('No Google: ' + Object.keys(precos).join(', ') + '. No ElevenLabs depende do modelo');
const proporcaoMcp = z.enum(todos('proporcoes', proporcoes)).default('1:1');
export const comandosMcp = {
  imagem_estimar: {
    descricao: 'GRÁTIS. Estimar quanto imagem_gerar vai cobrar: em dólares no Google, sem chamar o Google, ou em créditos no ElevenLabs, que pede login pela aba Imagens. Use antes de gerar e informe o valor ao usuário.',
    entrada: {
      fonte: fonteMcp, modelo: modeloMcp,
      tamanho: tamanhoMcp,
      proporcao: proporcaoMcp,
      transparente: z.boolean().default(false),
      referencias: z.number().int().min(0).max(14).default(0).describe('Quantas imagens de referência'),
      quantidade: z.number().int().min(1).max(100).default(1).describe('Quantas imagens serão geradas'),
    },
    leitura: true,
    executar: async ({ fonte, modelo, tamanho, proporcao, transparente, referencias, quantidade }) => {
      if (fonte === 'elevenlabs') {
        const { creditos } = await estimarNoPainel({ modelo, tamanho, proporcao, transparente });
        return { aviso: eleven.avisoDeCreditos, por_imagem_creditos: creditos, total_creditos: creditos === null ? null : creditos * quantidade, ...(referencias && { nota: 'As referências entram na conta só na hora de gerar. Use maximo_creditos.' }) };
      }
      if (!precos[tamanho]) throw new ErroDeUso(`Tamanho inválido no Google: ${tamanho}`);
      const cada = estimar({ tamanho, quantas: referencias });
      const [minimo, maximo] = cada.map((v) => Number((v * quantidade).toFixed(4)));
      return { aviso: avisoDeCusto, por_imagem_usd: { minimo: cada[0], maximo: cada[1] }, total_usd: { minimo, maximo } };
    },
  },
  imagem_gerar: {
    descricao: `${avisoDeCusto} Estimativa por imagem: ${Object.keys(precos).map((t) => `${t} ${faixa(estimar({ tamanho: t }))}`).join('; ')}. Antes de chamar, diga ao usuário quantas imagens são e quanto devem custar. Gere só o que ele pediu e não repita sozinho. Com fonte elevenlabs não cobra do Google: gasta créditos do plano do ElevenLabs, com o valor de imagem_estimar. Use essa fonte só se o usuário pedir. Gera ou edita uma imagem por prompt, com o Nano Banana 3 por padrão, salva em 2d/assets/ia do projeto e devolve o caminho do arquivo e o custo.`,
    entrada: {
      jogo: jogoMcp,
      fonte: fonteMcp, modelo: modeloMcp,
      prompt: z.string().trim().min(1).max(20000).describe('O que a imagem deve mostrar'),
      nome: z.string().max(120).optional().describe('Pasta e nome, por exemplo icones/pocao. Nome repetido ganha um número'),
      proporcao: proporcaoMcp,
      tamanho: tamanhoMcp,
      transparente: z.boolean().default(false),
      maximo_usd: z.number().positive().optional().describe('Valor máximo que o usuário aceitou, visto em imagem_estimar. Se a estimativa passar dele, nada é enviado'),
      maximo_creditos: z.number().positive().optional().describe('O mesmo limite, em créditos, para fonte elevenlabs'),
      operationId: z.string().regex(/^[\w-]{8,100}$/).optional().describe('ID único deste pedido. Repetir o mesmo ID nunca cobra de novo'),
      referencias: z.array(z.string()).max(14).default([]).describe('Caminhos absolutos de PNG, JPG ou WebP para editar ou copiar o estilo'),
    },
    leitura: false,
    executar: ({ referencias, ...dados }) => gerarNoPainel({ ...dados, imagens: referencias.map((arquivo) => {
      const mime = mimes[extname(arquivo).toLowerCase()];
      if (!mime) throw new ErroDeUso(`Referência precisa ser PNG, JPG ou WebP: ${arquivo}`);
      if (!isAbsolute(arquivo) || !existsSync(arquivo)) throw new ErroDeUso(`Não achei ${arquivo}. Use o caminho absoluto.`);
      return { nome: basename(arquivo), mime, data: readFileSync(arquivo).toString('base64') };
    }) }),
  },
  imagem_pendentes: {
    descricao: 'Listar pedidos pagos que ficaram sem resposta e podem ter sido cobrados. Não gere de novo: peça ao usuário para conferir a conta e liberar com npm run imagem -- --liberar <operação>. GRÁTIS.',
    entrada: {},
    leitura: true,
    executar: async () => ({ pendentes: pendentes() }),
  },
  imagem_listar: {
    descricao: 'Listar as imagens geradas por prompt num projeto, com o prompt, o caminho e o custo de cada uma. GRÁTIS.',
    entrada: { jogo: jogoMcp },
    leitura: true,
    executar: async ({ jogo }) => ({ imagens: listarImagens(jogo).map(({ url, mtime, extensao, ...i }) => ({ ...i,
      arquivo: caminhos({ jogo, nome: i.nome }, extensao).saida, gerada_em: new Date(mtime).toISOString() })) }),
  },
};

async function principal(args) {
  if (args[0] === '--pendentes') return console.log(JSON.stringify(pendentes(), null, 2));
  if (args[0] === '--liberar') return console.log(JSON.stringify(liberarOperacao(args[1]), null, 2));
  const op = lerArgumentos(args);
  if (op.conferir && op.fonte === 'elevenlabs') {
    const { conectado, aviso } = eleven.estado();
    if (!conectado) throw new ErroDeUso(aviso);
    await eleven.estimar(conferirOpcoes({ ...op, jogo: 'estimativa', nome: 'estimativa', prompt: 'Estimativa de custo' }));
    return console.log('Login do ElevenLabs aceito. Nada foi gerado nem gasto.');
  }
  if (op.conferir) {
    const m = await chamar(`/models/${op.modelo}`);
    console.log(`Chave aceita. Modelo disponível: ${m.displayName ?? op.modelo} (${op.modelo})`);
    return;
  }
  if (op.fonte === 'elevenlabs') return noElevenLabs(op);
  if (op.simular || !op.gerar) {
    const pedido = montarPedido(op);
    const resumo = { ...pedido, input: pedido.input.map((p) => (p.data ? { ...p, data: `${p.data.length} caracteres` } : p)) };
    console.log(`${JSON.stringify(resumo, null, 2)}\nSaída: ${caminhos(op).saida}\n${avisoDeCusto}\nEstimativa: ${faixa(estimativaDe(op))}. Nada foi enviado nem cobrado.\n`
      + 'Confira se o prompt acima está inteiro. Para gerar e pagar, repita o comando com --gerar no fim. Prompt com mais de uma linha: --prompt-arquivo.');
    return;
  }
  console.error(`${avisoDeCusto}\nEstimativa: ${faixa(estimativaDe(op))}. Gerando…`);
  const { saida, receita, largura, altura, alfa, custo } = await gerar(op);
  console.log(`${saida}\n${largura}x${altura} · ${alfa ? 'com' : 'sem'} canal alfa · custou ${custo === null ? `provavelmente ${faixa(estimativaDe(op))}` : dolar(custo)}\nReceita: ${receita}`);
}

async function noElevenLabs(op) {
  const quanto = (n) => (n === null ? 'número de créditos não informado' : `cerca de ${n} créditos`);
  if (op.simular || !op.gerar) {
    conferirReferencias({ input: lerReferencias(op) });
    const estimativa = await eleven.estimar(op).then((n) => quanto(n) + (op.referencias.length ? ', sem contar as referências' : ''), (e) => 'indisponível. ' + e.message);
    console.log(`${JSON.stringify({ fonte: 'elevenlabs', ...eleven.montarPedido(op), referencias: op.referencias }, null, 2)}\nSaída: ${caminhos(op).saida}, ou .jpg ou .webp, conforme o modelo devolver\n${eleven.avisoDeCreditos}\nEstimativa: ${estimativa}\nNada foi gerado nem gasto. Para gerar, repita o comando com --gerar no fim.`);
    return;
  }
  console.error(`${eleven.avisoDeCreditos} Gerando…`);
  const { saida, receita, largura, altura, custo_creditos } = await gerar(op);
  console.log(`${saida}\n${largura ?? '?'}x${altura ?? '?'} · gastou ${quanto(custo_creditos)}\nReceita: ${receita}`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try { await principal(process.argv.slice(2)); }
  catch (e) { console.error(e.message); process.exitCode = e instanceof ErroDeUso ? 2 : 1; }
}
