// Fonte ElevenLabs das imagens. A Forja entra como cliente do servidor MCP oficial, com o login do dono da conta, e gasta os créditos do plano dele.
// O acesso fica em .dados/elevenlabs.json, fora do Git. Ele nunca é impresso, nem vai para receita, diário ou painel.
import { randomUUID } from 'node:crypto';
import { mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { auth } from '@modelcontextprotocol/sdk/client/auth.js';
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js';
import { CallToolResultSchema } from '@modelcontextprotocol/sdk/types.js';
import { portas, registroHome } from './ambiente.mjs';

const config = JSON.parse(readFileSync(new URL('./elevenlabs.json', import.meta.url), 'utf8'));
// O teste troca o servidor por um local. Só nesse caso o cliente também pode vir do ambiente.
const teste = process.env.FORJA_ELEVENLABS_TESTE;
if (teste && !/^http:\/\/127\.0\.0\.1:\d+$/.test(teste)) throw new Error('FORJA_ELEVENLABS_TESTE precisa ser http://127.0.0.1:<porta>.');
// Endereço público do documento que identifica a Forja (CIMD). Vazio: a fonte aparece desligada e nada é conectado.
const cliente = (teste ? process.env.FORJA_ELEVENLABS_CLIENTE : config.client_id) || '';
const servidor = teste ? teste + '/mcp' : config.mcp;
const espera = teste ? Number(process.env.FORJA_ELEVENLABS_ESPERA || 20000) : 300000;
export const caminhoDoRetorno = '/oauth/elevenlabs';
export const avisoDeCreditos = 'GASTA CRÉDITOS: cada imagem gerada usa créditos do plano do ElevenLabs de quem entrou.';

// Opções lidas de creative_get_model_schema em 28/12/2026. O servidor confere de novo a cada pedido.
const comuns = ['1:1', '2:3', '3:2', '3:4', '4:3', '4:5', '5:4', '9:16', '16:9', '21:9'];
export const modelos = {
  'gemini-nano-banana-3': { nome: 'Nano Banana 3', tamanhos: ['1K', '2K', '4K', '8K'], proporcoes: [...comuns, '1:4', '4:1', '1:8', '8:1'], transparente: true },
  'gemini-3-pro-image': { nome: 'Nano Banana Pro', tamanhos: ['1K', '2K', '4K'], proporcoes: comuns, transparente: false },
  'gemini-3.1-flash-image': { nome: 'Nano Banana 2', tamanhos: ['512', '1K', '2K', '4K'], proporcoes: [...comuns, '1:4', '4:1', '1:8', '8:1'], transparente: false },
  'gpt-image-2.5-sunburst': { nome: 'GPT Image 2.5', tamanhos: ['1K', '2K', '4K'], proporcoes: [...comuns, '1:2', '2:1', '1:3', '3:1'], transparente: true },
  'flux-3-image': { nome: 'FLUX 3', tamanhos: ['1K', '2K', '4K'], proporcoes: [...comuns, '1:2', '2:1', '5:7', '7:5'], transparente: false },
  'bytedance-seedream-5.5': { nome: 'Seedream 5.5', tamanhos: ['1K', '1.5K', '2K', '3K'], proporcoes: ['1:1', '3:4', '4:3', '9:16', '16:9'], transparente: true },
};
export const modeloPadrao = 'gemini-nano-banana-3';
export const maximoDeReferencias = 10;

const erro = (message, extra) => Object.assign(new Error(message), { status: 400, semCobranca: true, ...extra });
const desligado = 'ElevenLabs ainda não ligado. Falta publicar o documento que identifica a Forja e pôr o endereço dele em hub/elevenlabs.json.';
const semLogin = 'Entre com a sua conta do ElevenLabs na aba Imagens do painel.';

const arquivo = () => join(registroHome(), 'elevenlabs.json');
function ler() {
  try {
    const dados = JSON.parse(readFileSync(arquivo(), 'utf8'));
    return dados.cliente?.client_id === cliente ? dados : {};
  } catch (e) { if (e.code === 'ENOENT' || e instanceof SyntaxError) return {}; throw e; }
}
function gravar(mudanca) {
  const destino = arquivo(), provisorio = `${destino}.${randomUUID()}.tmp`;
  mkdirSync(dirname(destino), { recursive: true });
  writeFileSync(provisorio, JSON.stringify({ ...ler(), ...mudanca }, null, 2) + '\n', { mode: 0o600 });
  renameSync(provisorio, destino);
}
const conectado = () => Boolean(cliente && ler().tokens?.access_token);
export const estado = () => ({ ligado: Boolean(cliente), conectado: conectado(), aviso: !cliente ? desligado : conectado() ? '' : semLogin, modelo: modeloPadrao, modelos, maximoDeReferencias, avisoDeCreditos });

// O acesso só viaja para o ElevenLabs, e nunca segue um desvio.
function confiavel(endereco) {
  const url = new URL(endereco);
  if (teste ? url.origin !== teste : url.protocol !== 'https:' || !/(^|\.)elevenlabs\.io$/.test(url.hostname)) throw erro('O ElevenLabs indicou um endereço que a Forja não reconhece. Nada foi enviado.');
  return url;
}
const buscar = async (endereco, opcoes) => fetch(confiavel(endereco), { ...opcoes, redirect: 'error' });
// Arquivos usam links assinados de outro domínio. Eles são abertos sem o acesso.
function linkDeArquivo(endereco) {
  const url = new URL(endereco);
  if (teste ? url.origin !== teste : url.protocol !== 'https:') throw new Error('Link de arquivo inválido.');
  return url;
}

// Login: uma tentativa por vez, guardada só na memória do painel.
let login = null;
function provedor(tentativa) {
  let usados;
  return {
    clientMetadataUrl: cliente,
    redirectUrl: tentativa?.retorno ?? `http://127.0.0.1:${portas.painel}${caminhoDoRetorno}`,
    clientMetadata: { client_name: 'Forja', redirect_uris: [`http://127.0.0.1:${portas.painel}${caminhoDoRetorno}`], grant_types: ['authorization_code', 'refresh_token'], response_types: ['code'], token_endpoint_auth_method: 'none' },
    state: () => tentativa?.state,
    clientInformation: () => tentativa?.cliente ?? ler().cliente,
    saveClientInformation: (dados) => { if (tentativa) tentativa.cliente = dados; else gravar({ cliente: dados }); },
    // Um login novo não reaproveita o acesso antigo.
    tokens: () => (tentativa ? undefined : (usados = ler().tokens)),
    saveTokens: (tokens) => gravar({ cliente: tentativa?.cliente ?? ler().cliente, tokens }),
    codeVerifier: () => tentativa.verificador,
    saveCodeVerifier: (v) => { if (tentativa) tentativa.verificador = v; },
    discoveryState: () => tentativa?.descoberta,
    saveDiscoveryState: (d) => { if (tentativa) tentativa.descoberta = d; },
    // Outro processo pode ter renovado o acesso agora há pouco: só apaga o que este usou.
    invalidateCredentials: (qual) => { if (!tentativa && ['all', 'tokens'].includes(qual) && ler().tokens?.access_token === usados?.access_token) gravar({ tokens: null }); },
    redirectToAuthorization: (url) => {
      if (!tentativa) throw erro('O acesso ao ElevenLabs venceu. ' + semLogin, { status: 401, code: 'LOGIN' });
      tentativa.url = confiavel(url).href;
    },
  };
}
export async function entrar(porta) {
  if (!cliente) throw erro(desligado, { status: 409, code: 'DESLIGADO' });
  if (!teste && porta !== portas.painel) throw erro(`O login do ElevenLabs só funciona com o painel na porta ${portas.painel}.`);
  const tentativa = { state: randomUUID(), retorno: `http://127.0.0.1:${porta}${caminhoDoRetorno}`, criada: Date.now() };
  await auth(provedor(tentativa), { serverUrl: servidor, scope: config.escopos, fetchFn: buscar });
  login = tentativa;
  return { url: tentativa.url };
}
export async function retorno(parametros) {
  const tentativa = login;
  if (!tentativa || parametros.get('state') !== tentativa.state || Date.now() - tentativa.criada > 600000) throw erro('Este login venceu ou não foi pedido por esta Forja. Comece de novo pela aba Imagens.');
  login = null;
  const dados = tentativa.descoberta?.authorizationServerMetadata, iss = parametros.get('iss');
  if ((iss || dados?.authorization_response_iss_parameter_supported) && iss !== dados?.issuer) throw erro('A resposta do login não veio do ElevenLabs. Nada foi guardado.');
  if (!parametros.get('code')) throw erro('O login não foi autorizado no ElevenLabs.');
  await auth(provedor(tentativa), { serverUrl: servidor, authorizationCode: parametros.get('code'), scope: config.escopos, fetchFn: buscar });
}

async function comServidor(usar) {
  if (!cliente) throw erro(desligado, { status: 409, code: 'DESLIGADO' });
  if (!conectado()) throw erro(semLogin, { status: 401, code: 'LOGIN' });
  const conversa = new Client({ name: 'forja-de-assets', version: '1.0.0' });
  try {
    await conversa.connect(new StreamableHTTPClientTransport(new URL(servidor), { authProvider: provedor(), fetch: buscar })).catch((e) => {
      throw e.semCobranca ? e : erro('O ElevenLabs não respondeu. Nada foi enviado nem gasto. ' + limpo(e.message), { status: 502 });
    });
    return await usar(conversa);
  } finally { await conversa.close().catch(() => {}); }
}
const limpo = (texto) => [ler().tokens?.access_token, ler().tokens?.refresh_token].filter(Boolean).reduce((t, segredo) => t.replaceAll(segredo, '[acesso]'), String(texto ?? '')).slice(0, 600);

// O pedido vai direto, sem a conferência de saída do SDK: ela poderia recusar uma resposta que já foi paga.
async function chamar(conversa, name, args) {
  const r = await conversa.request({ method: 'tools/call', params: { name, arguments: args } }, CallToolResultSchema, { timeout: Math.min(espera, 120000) });
  const textos = r.content.filter((c) => c.type === 'text').map((c) => c.text);
  if (r.isError) throw new Error(limpo(textos.join(' ')) || 'O ElevenLabs recusou o pedido.');
  const dados = {};
  for (const texto of textos) try { const v = JSON.parse(texto); if (v && typeof v === 'object') Object.assign(dados, v); } catch { /* Texto comum. */ }
  return Object.assign(dados, r.structuredContent);
}
// Antes de gerar, qualquer falha é certeza de que nada foi gasto.
const gratis = async (conversa, name, args) => {
  try { return await chamar(conversa, name, args); }
  catch (e) { throw e.semCobranca ? e : erro(limpo(e.message) + ' Nada foi gerado nem gasto.', { status: 502 }); }
};

function* campos(valor, nome = '') {
  if (Array.isArray(valor)) for (const v of valor) yield* campos(v, nome);
  else if (valor && typeof valor === 'object') for (const [k, v] of Object.entries(valor)) { yield [k, v]; yield* campos(v, k); }
}
// O servidor não publica o formato do custo: procura o número de créditos e prefere o total.
export function creditosDe(dados) {
  const achados = [...campos(dados)].filter(([k, v]) => /credit|cost/i.test(k) && !/remain|balance|limit|avail|usd|dollar|count/i.test(k) && v !== '' && v !== null && typeof v !== 'object' && Number.isFinite(Number(v)) && typeof v !== 'boolean');
  const melhor = achados.find(([k]) => /total/i.test(k)) ?? achados.find(([k]) => /credit/i.test(k)) ?? achados[0];
  return melhor ? Number(melhor[1]) : null;
}
const parametros = (op) => ({ aspect_ratio: op.proporcao, resolution: op.tamanho, ...(op.transparente ? { background: 'transparent' } : {}) });
export const montarPedido = (op) => ({ prompt: op.prompt, model_id: op.modelo, model_parameters: parametros(op), generations_count: 1 });
async function orcar(conversa, pedido) {
  const dados = await gratis(conversa, 'creative_generate_image', { ...pedido, estimate_only: true });
  const [, falhas] = [...campos(dados)].find(([k, v]) => /errors$/i.test(k) && Array.isArray(v) && v.length) ?? [];
  if (falhas) throw erro('O ElevenLabs não aceita este pedido: ' + limpo(JSON.stringify(falhas)) + ' Nada foi gerado nem gasto.');
  return creditosDe(dados);
}
const orcados = new Map();
export async function estimar(op) {
  const chave = JSON.stringify([op.modelo, parametros(op)]), guardado = orcados.get(chave);
  if (guardado && Date.now() - guardado.em < 600000) return guardado.creditos;
  const creditos = await comServidor((c) => orcar(c, montarPedido({ ...op, prompt: op.prompt || 'Estimativa de custo' })));
  if (creditos !== null) orcados.set(chave, { creditos, em: Date.now() });
  return creditos;
}

// Referências: os nomes dos campos vêm do esquema que o servidor publica. Campo obrigatório desconhecido para tudo antes de gastar.
const nomesDosCampos = { nome: /^(file_?name|name|display_name|label)$/i, mime: /^(mime_type|content_type|media_type)$/i, bytes: /^(size|size_bytes|file_size|file_size_bytes|content_length)$/i, tipo: /^modality$/i };
function preencher(ferramenta, valores, anteriores = {}) {
  const { properties = {}, required = [] } = ferramenta.inputSchema, args = {};
  for (const campo of Object.keys(properties)) {
    const [qual] = Object.entries(nomesDosCampos).find(([, padrao]) => padrao.test(campo)) ?? [];
    const valor = anteriores[campo] ?? valores[qual];
    if (valor !== undefined) args[campo] = valor;
  }
  const falta = required.filter((campo) => args[campo] === undefined);
  if (falta.length) throw erro(`O envio de referências do ElevenLabs mudou (${ferramenta.name}: ${falta.join(', ')}). Nada foi gerado nem gasto.`);
  return args;
}
async function subirReferencias(conversa, imagens) {
  const ferramentas = [];
  let cursor;
  do { const p = await conversa.listTools({ cursor }); ferramentas.push(...p.tools); cursor = p.nextCursor; } while (cursor);
  const [fluxo, criar, fechar] = ['creative_create_flow', 'creative_create_asset_upload', 'creative_finalize_asset_upload'].map((nome) => ferramentas.find((f) => f.name === nome));
  if (!fluxo || !criar || !fechar) throw erro('O ElevenLabs não oferece envio de referências para esta conta. Tire as referências ou use o Google. Nada foi gerado nem gasto.');
  const { flow_id } = await gratis(conversa, fluxo.name, preencher(fluxo, { nome: 'Forja de Assets' })), nos = [];
  if (!flow_id) throw erro('O ElevenLabs não abriu o Flow das referências. Nada foi gerado nem gasto.');
  for (const { nome, mime, data } of imagens) {
    const bytes = Buffer.from(data, 'base64'), valores = { nome, mime, bytes: bytes.length, tipo: 'image' };
    const aberto = await gratis(conversa, criar.name, preencher(criar, valores, { flow_id }));
    const lista = [...campos(aberto)], destino = lista.find(([k, v]) => /url$/i.test(k) && typeof v === 'string')?.[1];
    const cabecalhos = lista.find(([k, v]) => /headers$/i.test(k) && v && typeof v === 'object' && !Array.isArray(v))?.[1];
    if (!destino) throw erro('O ElevenLabs não abriu o envio da referência. Nada foi gerado nem gasto.');
    const r = await fetch(linkDeArquivo(destino), { method: 'PUT', headers: cabecalhos ?? { 'Content-Type': mime }, body: bytes, redirect: 'error', signal: AbortSignal.timeout(120000) }).catch(() => null);
    if (!r?.ok) throw erro(`A referência ${nome} não subiu para o ElevenLabs. Nada foi gerado nem gasto.`, { status: 502 });
    const fim = await gratis(conversa, fechar.name, preencher(fechar, valores, { ...aberto, flow_id })), no = fim.node_id ?? aberto.node_id;
    if (!no) throw erro('O ElevenLabs não ligou a referência ao pedido. Nada foi gerado nem gasto.');
    nos.push(no);
  }
  return { flow_id, connect_from: nos };
}

const pausa = (ms) => new Promise((r) => setTimeout(r, ms));
async function baixar(url) {
  for (let i = 0; ; i++) {
    try {
      const r = await fetch(linkDeArquivo(url), { signal: AbortSignal.timeout(60000) });
      if (!r.ok) throw new Error(`O download respondeu ${r.status}.`);
      return Buffer.from(await r.arrayBuffer());
    } catch (e) { if (i === 2) throw e; await pausa(teste ? 20 : 1500); }
  }
}
export function formato(bytes) {
  const hex = bytes.subarray(0, 12).toString('hex');
  return hex.startsWith('89504e470d0a1a0a') ? 'png' : hex.startsWith('ffd8ff') ? 'jpg' : hex.startsWith('52494646') && hex.endsWith('57454250') ? 'webp' : null;
}

// creative_generate_image roda uma vez só por operação. Depois dela, só leituras, que são grátis e podem repetir.
export const gerar = (op, anotar) => comServidor(async (conversa) => {
  const pedido = { ...montarPedido(op), ...(op.imagens.length ? await subirReferencias(conversa, op.imagens) : {}) };
  const estimativa = await orcar(conversa, pedido);
  if (estimativa === null) throw erro('O ElevenLabs não informou quantos créditos esta imagem gasta. Por segurança, nada foi gerado nem gasto.', { status: 502 });
  if (op.maximo_creditos !== undefined && estimativa > op.maximo_creditos) throw erro(`A estimativa agora é de ${estimativa} créditos. Confirme o valor novo. Nada foi gerado nem gasto.`, { status: 409, code: 'ESTIMATE_CHANGED' });
  let inicio;
  try { inicio = await chamar(conversa, 'creative_generate_image', pedido); } catch (e) {
    // 4xx e parâmetro inválido são recusas antes de gerar. O resto fica em dúvida, e ninguém repete sozinho.
    if (e.semCobranca || (e.code >= 400 && e.code < 500) || e.code === -32602) throw erro('O ElevenLabs recusou o pedido. ' + limpo(e.message), { status: 502 });
    throw new Error(limpo(e.message));
  }
  const { flow_id, session_ids } = inicio, link = typeof inicio.url === 'string' && /^https:\/\/([\w-]+\.)*elevenlabs\.io\//.test(inicio.url) ? inicio.url : '';
  anotar({ fluxo: link || flow_id || '' });
  if (!flow_id || !session_ids?.length) throw new Error('A geração começou, mas o ElevenLabs não disse como acompanhar.');
  const fim = Date.now() + espera;
  let situacao;
  for (;;) {
    try { situacao = await chamar(conversa, 'creative_get_flow_run_status', { flow_id, session_ids }); }
    catch (e) { if (e.code === 'LOGIN') throw new Error(e.message); situacao = null; }
    if (situacao?.has_failures) throw Object.assign(new Error('O ElevenLabs terminou sem imagem. Confira os créditos na sua conta antes de tentar de novo.'), { respondida: true });
    if (situacao?.all_completed) break;
    if (Date.now() > fim) throw new Error('A geração demorou demais.');
    await pausa(Math.min(30, Math.max(teste ? 0.02 : 1, Number(situacao?.poll_after_seconds) || (teste ? 0.05 : 5))) * 1000);
  }
  const inteira = (dados) => [...campos(dados)].find(([k, v]) => k === 'full_res_url' && typeof v === 'string')?.[1];
  let detalhe = situacao, url = inteira(situacao);
  if (!url) {
    const ids = [...campos(situacao)].flatMap(([k, v]) => (k === 'generation_id' ? [v] : k === 'generation_ids' && Array.isArray(v) ? v : k === 'generations' && Array.isArray(v) ? v.map((g) => g?.generation_id ?? g?.id) : [])).filter((v) => typeof v === 'string');
    if (ids.length) { detalhe = await chamar(conversa, 'creative_get_generations', { flow_id, generation_ids: [...new Set(ids)].slice(0, 1) }); url = inteira(detalhe); }
  }
  if (!url) throw new Error('A imagem ficou pronta, mas o ElevenLabs não entregou o link.');
  const bytes = await baixar(url), extensao = formato(bytes);
  if (!extensao) throw new Error('A imagem ficou pronta, mas o arquivo não é PNG, JPG nem WebP.');
  const medida = (nome) => [...campos(detalhe)].find(([k, v]) => k === nome && Number.isInteger(v))?.[1] ?? null;
  const png = extensao === 'png';
  return { bytes, extensao, largura: png ? bytes.readUInt32BE(16) : medida('width'), altura: png ? bytes.readUInt32BE(20) : medida('height'), alfa: png && [4, 6].includes(bytes[25]),
    estimativa_creditos: estimativa, custo_creditos: creditosDe(situacao), fluxo: link || flow_id };
});
