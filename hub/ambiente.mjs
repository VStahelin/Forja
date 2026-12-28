// Lugar dos dados e das portas desta instalação. A pasta onde este código está é a legítima, com qualquer nome.
// Dados de outra Forja, e os quadros antigos em ~/.forja, são recusados. Nenhuma variável muda isso.
import { existsSync, lstatSync, realpathSync } from 'node:fs';
import { homedir, userInfo } from 'node:os';
import { dirname, isAbsolute, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

export const root = fileURLToPath(new URL('../', import.meta.url));
export const dados = join(root, '.dados');
export const portas = { painel: 8790, vite: 5184, estudio: 8797 };

const casas = [...new Set([homedir(), userInfo().homedir])];
// FORJA_PROTEGIDAS só acrescenta pastas, para os testes. As fixas não podem ser retiradas.
export const protegidas = [
  ...casas.flatMap(casa => [join(casa, '.forja'), join(casa, '.codex', 'worktrees')]),
  ...(process.env.FORJA_PROTEGIDAS ? JSON.parse(process.env.FORJA_PROTEGIDAS) : []),
].map(path => resolve(path));

// Caminho físico, mesmo que o fim ainda não exista. Assim um link ou outra grafia não escapa da comparação.
function fisico(path) {
  const resto = [];
  for (let atual = resolve(path); ; atual = dirname(atual)) {
    try { lstatSync(atual); return join(realpathSync.native(atual), ...resto); }
    catch (error) {
      if (!['ENOENT', 'ENOTDIR'].includes(error.code) || dirname(atual) === atual) throw error;
      resto.unshift(atual.slice(dirname(atual).length).replace(/^[\\/]/, ''));
    }
  }
}
const dentro = (pasta, path) => {
  const rel = process.platform === 'win32' ? relative(pasta.toLowerCase(), path.toLowerCase()) : relative(pasta, path);
  return !isAbsolute(rel) && !/^\.\.(?:[\\/]|$)/.test(rel);
};
const igual = (a, b) => dentro(a, b) && dentro(b, a);
const casa = fisico(root);
// A Forja mais próxima acima do caminho. Reconhecida pelo conteúdo, para valer depois de renomear a pasta.
function dona(alvo) {
  for (let pasta = alvo; ; pasta = dirname(pasta)) {
    if (['hub/workspace.mjs', 'forja-2d', 'forja-3d'].every(nome => existsSync(join(pasta, nome)))) return pasta;
    if (dirname(pasta) === pasta) return null;
  }
}
export function deOutra(path) {
  const alvo = fisico(path), forja = dona(alvo);
  if (forja && !igual(forja, casa)) return true;
  return protegidas.map(fisico).some(pasta => dentro(pasta, alvo) && !dentro(pasta, casa));
}
const recusa = path => Object.assign(new Error('Esta Forja não usa os dados de outra instalação: ' + path), { status: 403, code: 'DADOS_DE_OUTRA' });
// Nome estável de uma pasta: relativo quando ela e a casa dos dados estão nesta Forja, para sobreviver à troca de nome.
export function lugar(path, dadosEm) {
  const alvo = fisico(path);
  return dentro(casa, alvo) && dentro(casa, fisico(dadosEm)) ? './' + relative(casa, alvo).replaceAll('\\', '/') : resolve(path);
}

// Raiz onde esta instalação grava. Também recusa uma pasta que contenha esta Forja ou outra protegida.
export function proprio(path) {
  const alvo = fisico(path);
  if (deOutra(path) || dentro(alvo, casa) || protegidas.some(pasta => dentro(alvo, fisico(pasta)))) throw recusa(path);
  return resolve(path);
}
// Argumentos dos geradores: caminho de outra Forja é recusado antes de abrir o processo, inclusive em --opcao=caminho.
export function conferirArgumentos(args, cwd) {
  for (const arg of args) for (const valor of new Set([arg, arg.slice(arg.indexOf('=') + 1)])) {
    if (!/[\\/]/.test(valor) || /[\r\n\0]/.test(valor) || /^https?:/i.test(valor)) continue;
    if (deOutra(resolve(cwd, valor))) throw recusa(valor);
  }
}
export const kanbanHome = () => proprio(process.env.FORJA_KANBAN_HOME || join(dados, 'kanban'));
// Registro de projetos, vínculos e travas ficam ao lado dos quadros.
export const registroHome = () => proprio(process.env.FORJA_REGISTRO_HOME || dirname(kanbanHome()));
export const catalogoHome = () => proprio(process.env.FORJA_CATALOG_HOME || join(dados, 'catalogos'));
export const chaveGoogle = () => proprio(process.env.FORJA_GOOGLE_ENV || join(dados, 'google-ai-studio.env'));
