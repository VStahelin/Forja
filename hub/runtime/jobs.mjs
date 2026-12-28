import {lstat} from 'node:fs/promises'
import {join} from 'node:path'
import {httpError} from '../library.mjs'
import {idPattern,sourcePattern,projectPath,projects,launch} from '../workspace.mjs'
export async function body(request, limit = 65536) {
  if (!/^application\/json(?:\s*;|$)/i.test(request.headers['content-type'] || '')) {
    throw httpError(415, 'Envie os dados como JSON.');
  }
  let data = '';
  for await (const chunk of request.setEncoding('utf8')) {
    data += chunk;
    if (data.length > limit) throw httpError(413, 'Dados do comando acima do limite.');
  }
  try {
    const value = JSON.parse(data);
    if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error();
    return value;
  } catch { throw httpError(400, 'Dados do comando inválidos.'); }
}

export function createJobs({getOrigin, children = new Set()}) {
const running=new Set()
function run(engine, args) {
  return new Promise((resolve, reject) => {
    const child = launch(engine, args);
    children.add(child)
    const timer=setTimeout(()=>child.kill(),180000)
    child.once('close',()=>clearTimeout(timer))
    let stdout = '';
    let stderr = '';
    child.stdout.setEncoding('utf8').on('data', chunk => { stdout = (stdout + chunk).slice(-1000000); });
    child.stderr.setEncoding('utf8').on('data', chunk => { stderr = (stderr + chunk).slice(-64000); });
    child.on('error', error => { children.delete(child); reject(error); });
    child.on('close', code => { children.delete(child); resolve({ ok: code === 0, code, stdout, stderr }); });
  });
}

async function checkProjectDirectory(id, engine) {
  for (const folder of [join(projects, id), projectPath(id, engine)]) {
    const info = await lstat(folder).catch(error => { if (error.code !== 'ENOENT') throw error; });
    if (info && !info.isDirectory()) throw httpError(409, 'O caminho do projeto não é uma pasta regular.');
  }
}

async function job(input) {
  const { engine, project, action, asset } = input;
  if (!['2d', '3d', 'audio'].includes(engine) || typeof project !== 'string' || !idPattern.test(project)
    || /^(con|prn|aux|nul|com[0-9]|lpt[0-9])$/i.test(project)) {
    throw httpError(400, 'Informe um identificador de projeto válido.');
  }
  const validAsset = typeof asset === 'string' && asset.length <= 160
    && (engine === '2d' ? sourcePattern.test(asset) : idPattern.test(asset))
    && !asset.split('/').some(part => /^(con|prn|aux|nul|com[0-9]|lpt[0-9])$/i.test(part));
  let args;
  if (engine === 'audio') {
    if (['tocar','novo'].includes(action) && validAsset) args = [action, project, asset];
  } else if (engine === '2d') {
    if (action === 'init') args = ['new-project', project, '--style'];
    if (action === 'create' && validAsset && ['brush', 'pixel'].includes(input.mode)) {
      const size = input.size || '128x128';
      if (typeof size !== 'string' || !/^\d{1,4}x\d{1,4}$/.test(size) || size.split('x').some(n => +n < 1 || +n > 4096)) {
        throw httpError(400, 'Use dimensões entre 1 e 4096, por exemplo 128x128.');
      }
      args = ['new-asset', project, asset, '--engine', input.mode, '--size', size];
      if (input.frames) {
        const frames = Number(input.frames);
        const fps = Number(input.fps || 6);
        if (!Number.isInteger(frames) || frames < 1 || frames > 128 || !Number.isFinite(fps) || fps <= 0) {
          throw httpError(400, 'Informe de 1 a 128 quadros e um FPS positivo.');
        }
        args.push('--frames', String(frames), '--fps', String(fps));
      }
    }
    if (action === 'sandbox') args = ['new-sandbox', project];
    if (action === 'check') args = ['check', project];
    if (action === 'export' && (validAsset || asset === '') && ['', 'png', 'jpeg'].includes(input.format ?? '')) {
      args = ['export', project, ...(asset ? [asset] : []), '--server', await getOrigin('2d')];
      if (input.format) args.push('--format', input.format);
      if (['grid', 'compact'].includes(input.sheet)) args.push('--' + input.sheet);
      if (input.mockup === true) args.push('--mockup');
    }
  } else {
    const target = projectPath(project, engine);
    const mode = input.mode || 'free';
    if (action === 'init' && validAsset && ['free', 'box', 'mixed'].includes(mode)) {
      args = ['project', 'init', target, '--project-id', project, '--asset', asset, '--mode', mode];
    }
    if (action === 'create' && validAsset && ['free', 'box', 'mixed'].includes(mode)) {
      args = ['asset', 'init', target, '--asset', asset, '--mode', mode, '--animation'];
    }
    if (['model', 'uv', 'texture', 'animation', 'status', 'preview', 'export'].includes(action) && validAsset) {
      args = [action, target, '--asset', asset];
      if (action === 'export' && input.format) {
        if (!['glb', 'png', 'bbmodel'].includes(input.format)) throw httpError(400, 'Formato de exportação inválido.');
        args.push('--format', input.format, '--output', `${asset}/exports/${asset}.${input.format}`);
      }
    }
  }
  if (!args) throw httpError(400, 'Comando ou identificador de asset inválido.');
  const key = `${engine}:${project}`;
  if (running.has(key)) throw httpError(409, 'Já existe uma operação neste projeto.');
  running.add(key);
  try {
    await checkProjectDirectory(project, engine);
    const existing = { '3d': 'project.json', '2d': 'source/_theme.ts', audio: `source/${asset}.py` }[engine];
    if (action !== 'init' && action !== 'novo' && !(await lstat(join(projectPath(project, engine), existing)).catch(error => {
      if (error.code !== 'ENOENT') throw error;
    }))?.isFile()) throw httpError(404, engine === 'audio' ? 'Esta música não tem partitura.' : 'Ative o gerador neste projeto primeiro.');
    return await run(engine, args);
  } finally { running.delete(key); }
}
return {job,run}
}
