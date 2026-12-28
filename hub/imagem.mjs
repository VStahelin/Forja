#!/usr/bin/env node
// Gera ou edita imagens por prompt com o Nano Banana, pela API do Google AI Studio.
// A chave vem de GEMINI_API_KEY ou de .dados/google-ai-studio.env. Ela nunca é impressa nem gravada na receita.
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, extname, isAbsolute, join, relative, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { z } from 'zod';
import { chaveGoogle } from './ambiente.mjs';
import { idPattern, library, projectPath, projects, root, sourcePattern } from './workspace.mjs';

export const arquivoDaChave = chaveGoogle();
// O teste troca o endereço por um servidor local. Outro destino é recusado, porque a chave vai junto.
const apiDeTeste = process.env.FORJA_GOOGLE_TESTE;
if (apiDeTeste && !/^http:\/\/127\.0\.0\.1:\d+$/.test(apiDeTeste)) throw new Error('FORJA_GOOGLE_TESTE precisa ser http://127.0.0.1:<porta>.');
const api = apiDeTeste || 'https://generativelanguage.googleapis.com/v1beta';
const modeloPadrao = 'gemini-nano-banana-3';
// Dólares por imagem no nível pago, conferidos em https://ai.google.dev/gemini-api/docs/pricing em 26/12/2026.
const precos = { '1K': 0.0336, '2K': 0.0504, '4K': 0.113, '8K': 0.3402 };
// Dólares por token no mesmo preço: entrada, texto e raciocínio, imagem.
const porToken = { entrada: 1.5e-6, texto: 7.5e-6, imagem: 30e-6 };
// Extras da estimativa: raciocínio do modelo (de 516 a 3.984 tokens nas 7 primeiras gerações reais) e 1.120 tokens por referência.
const extras = { raciocinio: 0.004, raciocinioMaximo: 0.03, referencia: 1120 * porToken.entrada };
export const avisoDeCusto = 'PAGO POR USO: cada imagem gerada é cobrada na conta do Google AI Studio do dono da chave. Não há nível gratuito.';
const proporcoes = ['1:1', '1:4', '1:8', '2:3', '3:2', '3:4', '4:1', '4:3', '4:5', '5:4', '8:1', '9:16', '16:9', '21:9'];
const mimes = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp' };
const uso = `${avisoDeCusto}

Uso: npm run imagem -- <jogo> <pasta/nome> "<prompt>" [opções] --gerar
Sem --gerar no fim, só simula: mostra o pedido e a estimativa, sem cobrar.
  --prompt-arquivo <a>  lê o prompt de um arquivo de texto, no lugar do "<prompt>". Use para prompt com mais de uma linha
  --transparente        fundo transparente
  --proporcao <l:a>     ${proporcoes.join(', ')} (padrão 1:1)
  --tamanho <t>         1K, 2K, 4K ou 8K (padrão 1K)
  --referencia <arq>    imagem de entrada para editar ou copiar o estilo; repita para até 14
  --modelo <id>         padrão ${modeloPadrao}
  --simular             só simula, mesmo com --gerar
  --forcar              grava por cima
  --gerar               chama a API e cobra. Precisa ser a última palavra do comando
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
    if (!['proporcao', 'tamanho', 'referencia', 'modelo', 'prompt-arquivo'].includes(nome)) throw new ErroDeUso(`Opção inválida: --${nome}\n${uso}`);
    const valor = args[++i];
    if (!valor || valor.startsWith('--')) throw new ErroDeUso(`Falta o valor de --${nome}`);
    if (nome === 'referencia') op.referencias.push(valor); else op[nome] = valor;
  }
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

async function gerar(op) {
  // Antes de cobrar: projeto arquivado ou em conflito não recebe imagem.
  await (await import('./projetos/servico.mjs')).liberar(op.jogo);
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
    gerado_em: new Date().toISOString(), estimativa_usd: estimativaDe(op), custo_usd: custoPeloUso(resposta.usage, op.modelo), uso: resposta.usage ?? null,
  }, null, 2) + '\n');
  return { ...imagem, saida, receita, custo: custoPeloUso(resposta.usage, op.modelo) };
}

// Daqui até principal: usado pela aba Imagens do painel e pelo MCP.
export function estadoDoPainel() {
  let pronta = true, aviso = '';
  try { lerChave(); } catch (e) { pronta = false; aviso = e.message; }
  return { pronta, aviso, modelo: modeloPadrao, precos, extras, avisoDeCusto, proporcoes };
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
      custo_usd: ficha.custo_usd ?? custoPeloUso(ficha.uso, ficha.modelo) ?? null,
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
  const { largura, altura, alfa, saida, custo } = await gerar(op);
  return { nome: op.nome, largura, altura, alfa, arquivo: saida, custo_usd: custo, estimativa_usd: estimativaDe(op) };
}

const jogoMcp = z.string().regex(idPattern).describe('ID do projeto da Forja, por exemplo medieval-runner');
export const comandosMcp = {
  imagem_estimar: {
    descricao: 'GRÁTIS. Estimar quanto imagem_gerar vai cobrar, em dólares, sem chamar o Google. Use antes de gerar e informe o valor ao usuário.',
    entrada: {
      tamanho: z.enum(Object.keys(precos)).default('1K'),
      referencias: z.number().int().min(0).max(14).default(0).describe('Quantas imagens de referência'),
      quantidade: z.number().int().min(1).max(100).default(1).describe('Quantas imagens serão geradas'),
    },
    leitura: true,
    executar: async ({ tamanho, referencias, quantidade }) => {
      const cada = estimar({ tamanho, quantas: referencias });
      const [minimo, maximo] = cada.map((v) => Number((v * quantidade).toFixed(4)));
      return { aviso: avisoDeCusto, por_imagem_usd: { minimo: cada[0], maximo: cada[1] }, total_usd: { minimo, maximo } };
    },
  },
  imagem_gerar: {
    descricao: `${avisoDeCusto} Estimativa por imagem: ${Object.keys(precos).map((t) => `${t} ${faixa(estimar({ tamanho: t }))}`).join('; ')}. Antes de chamar, diga ao usuário quantas imagens são e quanto devem custar. Gere só o que ele pediu e não repita sozinho. Gera ou edita uma imagem por prompt com o Nano Banana 3, salva em 2d/assets/ia do projeto e devolve o caminho do PNG e o custo.`,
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
    descricao: 'Listar as imagens geradas por prompt num projeto, com o prompt, o caminho e o custo de cada uma. GRÁTIS.',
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

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try { await principal(process.argv.slice(2)); }
  catch (e) { console.error(e.message); process.exitCode = e instanceof ErroDeUso ? 2 : 1; }
}
