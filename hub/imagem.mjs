#!/usr/bin/env node
// Gera ou edita imagens por prompt com o Nano Banana, pela API do Google AI Studio.
// A chave vem de GEMINI_API_KEY ou de ~/.forja/google-ai-studio.env. Ela nunca é impressa nem gravada na receita.
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename, dirname, extname, isAbsolute, join, relative, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { z } from 'zod';
import { idPattern, library, projectPath, projects, root, sourcePattern } from './workspace.mjs';

export const arquivoDaChave = process.env.FORJA_GOOGLE_ENV || join(homedir(), '.forja', 'google-ai-studio.env');
// O teste troca o endereço por um servidor local. Outro destino é recusado, porque a chave vai junto.
const api = /^http:\/\/127\.0\.0\.1:\d+$/.test(process.env.FORJA_GOOGLE_TESTE || '') ? process.env.FORJA_GOOGLE_TESTE
  : 'https://generativelanguage.googleapis.com/v1beta';
const modeloPadrao = 'gemini-nano-banana-3';
// Dólares por imagem no nível pago, conferidos em https://ai.google.dev/gemini-api/docs/pricing em 26/12/2026.
const precos = { '1K': 0.0336, '2K': 0.0504, '4K': 0.113, '8K': 0.3402 };
const proporcoes = ['1:1', '1:4', '1:8', '2:3', '3:2', '3:4', '4:1', '4:3', '4:5', '5:4', '8:1', '9:16', '16:9', '21:9'];
const mimes = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp' };
const uso = `Uso: npm run imagem -- <jogo> <pasta/nome> "<prompt>" [opções]
  --transparente        fundo transparente
  --proporcao <l:a>     ${proporcoes.join(', ')} (padrão 1:1)
  --tamanho <t>         1K, 2K, 4K ou 8K (padrão 1K)
  --referencia <arq>    imagem de entrada para editar ou copiar o estilo; repita para até 14
  --modelo <id>         padrão ${modeloPadrao}
  --simular             mostra o pedido e o custo, sem chamar a API
  --forcar              grava por cima
Conferir a chave, sem custo: npm run imagem -- --conferir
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
  const op = { referencias: [], tamanho: '1K', proporcao: '1:1', modelo: modeloPadrao }, livres = [];
  for (let i = 0; i < args.length; i++) {
    if (!args[i].startsWith('--')) { livres.push(args[i]); continue; }
    const nome = args[i].slice(2);
    if (['transparente', 'simular', 'forcar', 'conferir'].includes(nome)) { op[nome] = true; continue; }
    if (!['proporcao', 'tamanho', 'referencia', 'modelo'].includes(nome)) throw new ErroDeUso(`Opção inválida: --${nome}\n${uso}`);
    const valor = args[++i];
    if (!valor || valor.startsWith('--')) throw new ErroDeUso(`Falta o valor de --${nome}`);
    if (nome === 'referencia') op.referencias.push(valor); else op[nome] = valor;
  }
  if (op.conferir) return op;
  if (livres.length !== 3) throw new ErroDeUso(uso);
  [op.jogo, op.nome, op.prompt] = livres;
  return conferirOpcoes(op);
}

function conferirOpcoes(op) {
  if (typeof op.prompt !== 'string' || !op.prompt.trim()) throw new ErroDeUso('Escreva o que a imagem deve mostrar.');
  op.tamanho = op.tamanho.toUpperCase();
  if (!idPattern.test(op.jogo) || !sourcePattern.test(op.nome)) throw new ErroDeUso('Use um ID de jogo e um nome sem espaço nem acento, por exemplo medieval-runner icones/pocao.');
  if (!precos[op.tamanho]) throw new ErroDeUso(`Tamanho inválido: ${op.tamanho}`);
  if (!proporcoes.includes(op.proporcao)) throw new ErroDeUso(`Proporção inválida: ${op.proporcao}`);
  if (!/^[a-z0-9.-]+$/.test(op.modelo)) throw new ErroDeUso('Modelo inválido.');
  if (op.referencias.length > 14) throw new ErroDeUso('O modelo aceita até 14 referências.');
  return op;
}

export function montarPedido(op) {
  const imagens = op.imagens?.map(({ mime, data }) => ({ type: 'image', mime_type: mime, data })) ?? op.referencias.map((arquivo) => {
    const mime_type = mimes[extname(arquivo).toLowerCase()];
    if (!mime_type) throw new ErroDeUso(`Referência precisa ser PNG, JPG ou WebP: ${arquivo}`);
    if (!existsSync(arquivo)) throw new ErroDeUso(`Não achei ${resolve(arquivo)}`);
    return { type: 'image', mime_type, data: readFileSync(arquivo).toString('base64') };
  });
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
    method: corpo ? 'POST' : 'GET',
    headers: { 'x-goog-api-key': chave, 'Content-Type': 'application/json', 'Api-Revision': '2026-05-20' },
    body: corpo && JSON.stringify(corpo),
    signal: AbortSignal.timeout(300000),
  });
  const texto = await r.text();
  let dados;
  try { dados = JSON.parse(texto); } catch { dados = {}; }
  if (r.ok) return dados;
  const dica = { 400: 'Pedido ou chave inválidos.', 401: 'Chave recusada.', 403: 'Chave sem permissão.',
    429: 'Limite ou crédito esgotado. O Nano Banana 3 não tem nível gratuito: confira a cobrança em https://aistudio.google.com' }[r.status] ?? '';
  // O Google pode repetir a chave na mensagem de erro.
  const detalhe = String(dados.error?.message ?? texto).replaceAll(chave, '[chave]').slice(0, 800);
  throw new Error(`A API respondeu ${r.status}. ${dica}\n${detalhe}`);
}

const caminhos = (op) => {
  const saida = join(projectPath(op.jogo, '2d'), 'assets', 'ia', `${op.nome}.png`);
  return { saida, receita: saida.replace(/\.png$/, '.json') };
};
const custoDe = (op) => (op.modelo === modeloPadrao ? precos[op.tamanho] : null);

async function gerar(op) {
  let { saida, receita } = caminhos(op);
  if (!op.forcar && !op.numerar) for (const f of [saida, receita]) if (existsSync(f)) throw new ErroDeUso(`Já existe ${f}. Troque o nome ou use --forcar.`);
  const resposta = await chamar('/interactions', montarPedido(op));
  const imagem = lerImagem(resposta);
  // Escolhe o número só na hora de gravar: dois pedidos simultâneos com o mesmo nome não se apagam.
  for (let n = 2, base = op.nome; op.numerar && (existsSync(saida) || existsSync(receita)); n++) {
    op.nome = `${base}_${n}`;
    ({ saida, receita } = caminhos(op));
  }
  mkdirSync(dirname(saida), { recursive: true });
  writeFileSync(saida, imagem.bytes);
  writeFileSync(receita, JSON.stringify({
    ferramenta: 'forja-imagem', modelo: op.modelo, prompt: op.prompt, proporcao: op.proporcao, tamanho: op.tamanho,
    transparente: !!op.transparente, referencias: op.imagens?.map((i) => i.nome) ?? op.referencias.map((r) => {
      const local = relative(root, resolve(r));
      return local.startsWith('..') || /^[a-z]:/i.test(local) ? basename(r) : local.replaceAll('\\', '/');
    }),
    gerado_em: new Date().toISOString(), custo_estimado_usd: custoDe(op), uso: resposta.usage ?? null,
  }, null, 2) + '\n');
  return { ...imagem, saida, receita };
}

// Daqui até principal: usado pela aba Imagens do painel e pelo MCP.
export function estadoDoPainel() {
  let pronta = true, aviso = '';
  try { lerChave(); } catch (e) { pronta = false; aviso = e.message; }
  return { pronta, aviso, modelo: modeloPadrao, precos, proporcoes };
}

export function listarImagens(jogo) {
  if (typeof jogo !== 'string' || !idPattern.test(jogo)) throw new ErroDeUso('Escolha um projeto.');
  const pasta = join(projectPath(jogo, '2d'), 'assets', 'ia');
  if (!existsSync(pasta)) return [];
  return readdirSync(pasta, { recursive: true }).filter((f) => f.endsWith('.png')).map((f) => {
    const arquivo = join(pasta, f);
    let ficha = {};
    try { ficha = JSON.parse(readFileSync(arquivo.replace(/\.png$/, '.json'), 'utf8')); } catch { /* Imagem sem receita continua na lista. */ }
    const mtime = statSync(arquivo).mtimeMs;
    return { nome: f.replaceAll('\\', '/').replace(/\.png$/, ''), mtime, prompt: ficha.prompt ?? '', proporcao: ficha.proporcao, tamanho: ficha.tamanho, transparente: ficha.transparente,
      url: '/media/' + relative(library, arquivo).split(/[\\/]/).map(encodeURIComponent).join('/') + `?v=${Math.round(mtime)}` };
  }).sort((a, b) => b.mtime - a.mtime);
}

const limpar = (texto) => texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');

export async function gerarNoPainel(dados) {
  const { jogo, prompt, nome = '', tamanho = '1K', proporcao = '1:1', transparente = false, imagens = [] } = dados;
  if (typeof jogo !== 'string' || !idPattern.test(jogo) || !existsSync(join(projects, jogo))) throw new ErroDeUso('Escolha um projeto que já existe na Forja.');
  if (typeof prompt !== 'string' || typeof nome !== 'string' || typeof tamanho !== 'string' || typeof proporcao !== 'string'
    || !Array.isArray(imagens) || imagens.some((i) => !i || typeof i.nome !== 'string' || typeof i.data !== 'string' || !Object.values(mimes).includes(i.mime)))
    throw new ErroDeUso('Dados da imagem inválidos.');
  const base = nome.split('/').map(limpar).filter(Boolean).join('/').slice(0, 120) || limpar(prompt).slice(0, 40) || 'imagem';
  // Painel e MCP nunca gravam por cima: nome repetido ganha um número.
  const op = { jogo, nome: base, numerar: true, prompt: prompt.trim(), tamanho, proporcao, transparente: transparente === true, modelo: modeloPadrao, referencias: [],
    imagens: imagens.map((i) => ({ ...i, nome: basename(i.nome) })) };
  if (op.imagens.length > 14) throw new ErroDeUso('O modelo aceita até 14 referências.');
  conferirOpcoes(op);
  const { largura, altura, alfa, saida } = await gerar(op);
  return { nome: op.nome, largura, altura, alfa, arquivo: saida, custo_estimado_usd: custoDe(op) };
}

const jogoMcp = z.string().regex(idPattern).describe('ID do projeto da Forja, por exemplo medieval-runner');
export const comandosMcp = {
  imagem_gerar: {
    descricao: 'Gerar ou editar uma imagem por prompt com o Nano Banana 3 e salvar em 2d/assets/ia do projeto. Cada chamada é cobrada na conta do Google do usuário (1K cerca de US$ 0,034; 2K 0,05; 4K 0,11; 8K 0,34): gere só o que foi pedido e não repita sozinho. Devolve o caminho do PNG.',
    entrada: {
      jogo: jogoMcp,
      prompt: z.string().trim().min(1).max(20000).describe('O que a imagem deve mostrar'),
      nome: z.string().max(120).optional().describe('Pasta e nome, por exemplo icones/pocao. Nome repetido ganha um número'),
      proporcao: z.enum(proporcoes).default('1:1'),
      tamanho: z.enum(Object.keys(precos)).default('1K'),
      transparente: z.boolean().default(false),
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
  imagem_listar: {
    descricao: 'Listar as imagens geradas por prompt num projeto, com o prompt e o caminho de cada uma. Sem custo.',
    entrada: { jogo: jogoMcp },
    leitura: true,
    executar: async ({ jogo }) => ({ imagens: listarImagens(jogo).map(({ url, mtime, ...i }) => ({ ...i,
      arquivo: caminhos({ jogo, nome: i.nome }).saida, gerada_em: new Date(mtime).toISOString() })) }),
  },
};

async function principal(args) {
  const op = lerArgumentos(args);
  if (op.conferir) {
    const m = await chamar(`/models/${op.modelo}`);
    console.log(`Chave aceita. Modelo disponível: ${m.displayName ?? op.modelo} (${op.modelo})`);
    return;
  }
  const custo = custoDe(op);
  const preco = custo ? `cerca de US$ ${custo}` : 'preço não cadastrado para este modelo';
  if (op.simular) {
    const pedido = montarPedido(op);
    const resumo = { ...pedido, input: pedido.input.map((p) => (p.data ? { ...p, data: `${p.data.length} caracteres` } : p)) };
    console.log(`${JSON.stringify(resumo, null, 2)}\nSaída: ${caminhos(op).saida}\nCusto: ${preco}. Nada foi enviado.`);
    return;
  }
  const { saida, receita, largura, altura, alfa } = await gerar(op);
  console.log(`${saida}\n${largura}x${altura} · ${alfa ? 'com' : 'sem'} canal alfa · ${preco}\nReceita: ${receita}`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try { await principal(process.argv.slice(2)); }
  catch (e) { console.error(e.message); process.exitCode = e instanceof ErroDeUso ? 2 : 1; }
}
