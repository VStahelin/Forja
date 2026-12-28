import { createHash } from 'node:crypto';
import { open, readdir, readFile, stat } from 'node:fs/promises';
import { join } from 'node:path';
import { forgeAudio, idPattern, library, projects } from './workspace.mjs';

const none = error => { if (error.code !== 'ENOENT') throw error; };
const readJson = path => readFile(path, 'utf8').then(JSON.parse).catch(error => {
  if (error.code === 'ENOENT' || error instanceof SyntaxError) return null; // pode estar sendo gravado agora
  throw error;
});

async function history() {
  const file = await open(join(library, '.forja-audio.jsonl')).catch(none);
  if (!file) return [];
  try {
    const { size } = await file.stat();
    const { buffer, bytesRead } = await file.read(Buffer.alloc(Math.min(size, 65536)), 0, Math.min(size, 65536), Math.max(0, size - 65536));
    const runs = new Map();
    for (const line of buffer.toString('utf8', 0, bytesRead).split('\n')) {
      try {
        const event = JSON.parse(line);
        const before = runs.get(event.id);
        runs.delete(event.id);
        runs.set(event.id, { ...event, detalhe: event.detalhe || before?.detalhe || '' });
      } catch { /* a primeira linha pode vir cortada */ }
    }
    return [...runs.values()].reverse().slice(0, 40).map(run =>
      run.estado === 'fazendo' && Date.now() - run.quando > 600000 ? { ...run, estado: 'falhou', etapa: 'interrompido' } : run);
  } finally { await file.close(); }
}

async function project(id) {
  const base = join(projects, id, 'audio');
  const [sources, outputs] = await Promise.all(['source', 'assets'].map(folder => readdir(join(base, folder)).catch(none)));
  if (!sources && !outputs) return null;
  const scores = (sources || []).filter(name => name.endsWith('.py') && idPattern.test(name.slice(0, -3))).map(name => name.slice(0, -3));
  const names = [...new Set([...scores, ...(outputs || []).filter(name => idPattern.test(name))])].sort();
  const items = await Promise.all(names.map(async name => {
    const folder = join(base, 'assets', name);
    const [sheet, files, score] = await Promise.all([
      readJson(join(folder, `${name}.json`)), readdir(folder).catch(none),
      scores.includes(name) ? readFile(join(base, 'source', `${name}.py`), 'utf8') : null,
    ]);
    const main = files?.find(file => file.startsWith(`${name}.`) && /\.(ogg|mp3|wav|flac|m4a)$/i.test(file));
    const made = main && await stat(join(folder, main)).catch(none);
    const url = file => '/media/' + ['generated', 'projects', id, 'audio', 'assets', name, file].map(encodeURIComponent).join('/');
    return {
      nome: name, ficha: sheet, partitura: score,
      feito: made?.mtimeMs || null, desatualizada: Boolean(score && made && sheet?.partitura_sha1
        && sheet.partitura_sha1 !== createHash('sha1').update(score.replaceAll('\r\n', '\n')).digest('hex')),
      audio: made ? url(main) : null,
      notas: files?.includes(`${name}.notas.json`) ? url(`${name}.notas.json`) : null,
      midi: files?.includes(`${name}.mid`) ? url(`${name}.mid`) : null,
      camadas: (sheet?.camadas || []).filter(layer => files?.includes(`${name}__${layer}.ogg`))
        .map(layer => ({ nome: layer, url: url(`${name}__${layer}.ogg`) })),
    };
  }));
  return { id, itens: items };
}

// Com projeto indicado, lê só as músicas dele.
export async function audioState(only) {
  const folders = (await readdir(projects, { withFileTypes: true })).filter(entry => entry.isDirectory() && idPattern.test(entry.name) && (!only || entry.name === only));
  const [found, runs, bench] = await Promise.all([Promise.all(folders.map(entry => project(entry.name))), history(),
    readJson(join(forgeAudio, 'bench', 'referencia.json'))]);
  return { projetos: found.filter(Boolean), historico: runs, bench: bench || {} };
}
