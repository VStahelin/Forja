// Lugar dos dados e das portas desta instalação, separado da Forja original por padrão.
// Nenhuma variável é necessária para isso, e nenhuma permite apontar para os dados da original.
import { lstatSync, realpathSync } from 'node:fs';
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
  resolve(root, '..', 'forja de assets'),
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
export function daOriginal(path) {
  const alvo = fisico(path);
  return protegidas.some(pasta => dentro(fisico(pasta), alvo));
}
const recusa = path => Object.assign(new Error('Esta Forja não usa os dados da instalação original: ' + path), { status: 403, code: 'DADOS_DA_ORIGINAL' });

// Raiz onde esta instalação grava. Também recusa uma pasta que contenha a original.
export function proprio(path) {
  const alvo = fisico(path);
  if (daOriginal(path) || protegidas.some(pasta => dentro(alvo, fisico(pasta)))) throw recusa(path);
  return resolve(path);
}
// Argumentos dos geradores: caminho da original é recusado antes de abrir o processo, inclusive em --opcao=caminho.
export function conferirArgumentos(args, cwd) {
  for (const arg of args) for (const valor of new Set([arg, arg.slice(arg.indexOf('=') + 1)])) {
    if (!/[\\/]/.test(valor) || /[\r\n\0]/.test(valor) || /^https?:/i.test(valor)) continue;
    if (daOriginal(resolve(cwd, valor))) throw recusa(valor);
  }
}
export const kanbanHome = () => proprio(process.env.FORJA_KANBAN_HOME || join(dados, 'kanban'));
// Registro de projetos, vínculos e travas ficam ao lado dos quadros.
export const registroHome = () => proprio(process.env.FORJA_REGISTRO_HOME || dirname(kanbanHome()));
export const catalogoHome = () => proprio(process.env.FORJA_CATALOG_HOME || join(dados, 'catalogos'));
export const chaveGoogle = () => proprio(process.env.FORJA_GOOGLE_ENV || join(dados, 'google-ai-studio.env'));
