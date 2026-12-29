// Diário das gerações pagas. Cada operação envia no máximo um pedido à fonte, Google ou ElevenLabs, mesmo repetida, em outro processo ou depois de uma queda.
// Guarda só o resumo do pedido em hash, sem prompt, referência ou chave.
import { createHash, randomUUID } from 'node:crypto';
import { mkdirSync, readFileSync, readdirSync, renameSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { registroHome } from './ambiente.mjs';

const pasta = () => join(registroHome(), 'imagens');
const formato = /^[\w-]{8,100}$/;
const erro = (status, code, message, extra) => Object.assign(new Error(message), { status, code, ...extra });
const caminho = id => join(pasta(), id + '.json');
const ler = id => { try { return JSON.parse(readFileSync(caminho(id), 'utf8')); } catch (e) { if (e.code === 'ENOENT') return null; throw e; } };
const vivo = pid => { try { process.kill(pid, 0); return true; } catch (e) { return e.code !== 'ESRCH'; } };
function gravar(item) {
  const destino = caminho(item.operationId), provisorio = destino + '.' + randomUUID() + '.tmp';
  writeFileSync(provisorio, JSON.stringify(item, null, 2) + '\n');
  renameSync(provisorio, destino);
}
// Enviada e sem resposta, inclusive quando o processo caiu no meio.
const incerta = item => item.estado === 'incerta' || (item.estado === 'enviando' && !vivo(item.pid));
const aviso = item => `O pedido de ${item.jogo}/${item.nome} foi enviado e ficou sem resposta. Ele pode ter sido cobrado. ${item.fonte === 'elevenlabs' ? `Confira ${item.fluxo ? `o Flow ${item.fluxo}` : 'os créditos'} na sua conta do ElevenLabs` : 'Confira em https://aistudio.google.com'} e libere a operação ${item.operationId} antes de pedir de novo.${item.motivo ? ' Motivo: ' + item.motivo : ''}`;

export function pendentes() {
  let nomes = [];
  try { nomes = readdirSync(pasta()); } catch (e) { if (e.code !== 'ENOENT') throw e; }
  return nomes.filter(n => n.endsWith('.json')).map(n => ler(n.slice(0, -5))).filter(i => i && incerta(i))
    .map(({ operationId, jogo, nome, criada, estimativa_usd, fonte = 'google', estimativa_creditos, fluxo }) => ({ operationId, jogo, nome, criada, fonte, estimativa_usd, ...(fonte !== 'google' && { estimativa_creditos, fluxo }) }));
}
// Depois de conferir a conta: a operação continua encerrada, e um pedido igual volta a ser aceito.
export function liberar(operationId) {
  const item = formato.test(operationId ?? '') && ler(operationId);
  if (!item) throw erro(404, 'NOT_FOUND', 'Operação não encontrada.');
  if (!incerta(item)) throw erro(409, 'CONFLICT', 'Esta operação não está pendente.');
  gravar({ ...item, estado: 'conferida', conferida: new Date().toISOString() });
  return { operationId, estado: 'conferida' };
}

// enviar() recebe anotar(), que guarda no diário onde achar o pedido na conta. Devolve o resultado, ou um erro com semCobranca quando é certo que o pedido não foi aceito.
export async function umaVez({ operationId = randomUUID(), pedido, jogo, nome, fonte, estimativa_usd, estimativa_creditos }, enviar) {
  if (typeof operationId !== 'string' || !formato.test(operationId)) throw erro(400, 'INVALID_INPUT', 'operationId inválido.');
  const digest = createHash('sha256').update(JSON.stringify([jogo, pedido])).digest('hex');
  mkdirSync(pasta(), { recursive: true });
  const item = { operationId, digest, jogo, nome, estado: 'enviando', pid: process.pid, criada: new Date().toISOString(), fonte, estimativa_usd, estimativa_creditos };
  const anterior = ler(operationId);
  if (!anterior) {
    const parada = readdirSync(pasta()).filter(n => n.endsWith('.json')).map(n => ler(n.slice(0, -5))).find(i => i?.digest === digest && incerta(i));
    if (parada) throw erro(409, 'UNCERTAIN', aviso(parada), { operationId: parada.operationId });
    // wx: dois processos com o mesmo ID disputam aqui, e só um envia.
    try { writeFileSync(caminho(operationId), JSON.stringify(item, null, 2) + '\n', { flag: 'wx' }); }
    catch (e) { if (e.code !== 'EEXIST') throw e; throw erro(409, 'BUSY', 'Este pedido já está sendo gerado.'); }
  } else {
    if (anterior.digest !== digest) throw erro(409, 'CONFLICT', 'Este operationId pertence a outro pedido.');
    if (anterior.estado === 'concluida') return { ...anterior.resultado, repetida: true };
    if (incerta(anterior)) throw erro(409, 'UNCERTAIN', aviso(anterior), { operationId });
    if (anterior.estado === 'enviando') throw erro(409, 'BUSY', 'Este pedido já está sendo gerado.');
    throw erro(409, 'CONFLICT', 'Esta operação já terminou sem imagem. Comece outra para tentar de novo.');
  }
  try {
    const resultado = await enviar((dados) => gravar(Object.assign(item, dados)));
    gravar({ ...item, estado: 'concluida', resultado });
    return resultado;
  } catch (e) {
    if (fonte === 'elevenlabs' && !e.semCobranca && !e.respondida) item.motivo = e.message;
    gravar({ ...item, estado: e.semCobranca ? 'recusada' : e.respondida ? 'sem-imagem' : 'incerta' });
    if (e.semCobranca || e.respondida) throw e;
    throw erro(504, 'UNCERTAIN', aviso(item), { operationId });
  }
}
