import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { basename, delimiter, join, resolve } from 'node:path';
import { conferirArgumentos, proprio, root } from './ambiente.mjs';

export { root };
// Raiz do acervo: variável, depois Assets Library, depois Assets Libary. Com as duas pastas, só lê até alguém escolher.
export function escolherRaiz(pasta, variavel) {
  if (variavel) return { library: resolve(variavel), duplicada: false };
  const [nova, atual] = ['Assets Library', 'Assets Libary'].map(nome => join(pasta, nome));
  return { library: existsSync(nova) ? nova : atual, duplicada: existsSync(nova) && existsSync(atual) };
}
const raiz = escolherRaiz(process.env.FORJA_ACERVO_BASE ? resolve(process.env.FORJA_ACERVO_BASE) : root, process.env.ASSET_LIBRARY_ROOT);
export const library = proprio(raiz.library);
export function raizUnica() {
  if (raiz.duplicada) throw Object.assign(new Error('Existem duas bibliotecas, Assets Library e Assets Libary. Defina ASSET_LIBRARY_ROOT com a que vale antes de gravar.'), { status: 409, code: 'RAIZ_DUPLA' });
}
export const projects = join(library, 'generated', 'projects');
export const forge2d = join(root, 'forja-2d');
export const forge3d = join(root, 'forja-3d');
export const forgeAudio = join(root, 'forja-music');
export const commonCategories = ['Textures', 'Models', 'Animations', 'Masks', 'Smokes', 'Sounds', 'Voices', 'VFX', 'Text', 'Other'];
export const idPattern = /^[a-z0-9][a-z0-9_-]{0,79}$/;
export const sourcePattern = /^[a-zA-Z0-9][a-zA-Z0-9_-]*(?:\/[a-zA-Z0-9][a-zA-Z0-9_-]*)*$/;

export function projectPath(id, engine) {
  if (!idPattern.test(id) || !['2d', '3d', 'audio'].includes(engine)) throw new Error('Projeto ou gerador inválido.');
  return join(projects, id, engine);
}

const python = process.env.FORGE_PYTHON || (process.platform === 'win32' ? 'py' : 'python3.12');
const pythonFlags = basename(python).toLowerCase().replace(/\.exe$/, '') === 'py' ? ['-3.12'] : [];

export function launch(engine, args, options = {}) {
  conferirArgumentos(args, engine === '2d' ? forge2d : engine === '3d' ? forge3d : root);
  const common = { windowsHide: true, ...options, env: { ...process.env, PYTHONUTF8: '1', FORGE_PROJECTS_ROOT: projects } };
  if (engine === '2d') {
    const [action, ...rest] = args;
    const script = action === 'export' ? 'tools/export.ts' : 'tools/forge.ts';
    return spawn(process.execPath, [join(forge2d, 'node_modules', 'tsx', 'dist', 'cli.mjs'), script,
      ...(action === 'export' ? rest : [action, ...rest])], { ...common, cwd: forge2d });
  }
  if (engine === '3d') {
    return spawn(python, [...pythonFlags, '-m', 'Tools.forge', ...args], { ...common, cwd: forge3d });
  }
  if (engine === 'audio') {
    // Roda na raiz para os caminhos digitados valerem a partir dela.
    const target = args[0] === 'testar' ? [join(forgeAudio, 'tests', 'test_audio.py'), ...args.slice(1)] : ['-m', 'musica', ...args];
    return spawn(python, [...pythonFlags, ...target], { ...common, cwd: root,
      env: { ...common.env, ASSET_LIBRARY_ROOT: library, PYTHONPATH: [forgeAudio, process.env.PYTHONPATH].filter(Boolean).join(delimiter) } });
  }
  throw new Error('Gerador inválido.');
}

// Roda o gerador até o fim e devolve o que ele escreveu. children permite encerrar junto com o servidor.
export function capturar(engine, args, children = new Set(), limite = 180000) {
  return new Promise((ok, falha) => {
    const child = launch(engine, args);
    children.add(child);
    const timer = setTimeout(() => child.kill(), limite);
    let stdout = '', stderr = '';
    child.stdout.setEncoding('utf8').on('data', chunk => { stdout = (stdout + chunk).slice(-1000000); });
    child.stderr.setEncoding('utf8').on('data', chunk => { stderr = (stderr + chunk).slice(-64000); });
    child.on('error', error => { clearTimeout(timer); children.delete(child); falha(error); });
    child.on('close', code => { clearTimeout(timer); children.delete(child); ok({ ok: code === 0, code, stdout, stderr }); });
  });
}
