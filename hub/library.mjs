import { createReadStream, createWriteStream } from 'node:fs';
import { link, lstat, mkdir, open, readdir, realpath, rename, rm } from 'node:fs/promises';
import { randomUUID } from 'node:crypto';
import { dirname, extname, join, relative, sep } from 'node:path';
import { Transform } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { commonCategories, idPattern, library, projects } from './workspace.mjs';

const types = {
  png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp',
  gif: 'image/gif', avif: 'image/avif', webm: 'video/webm', ogg: 'audio/ogg', mp3: 'audio/mpeg',
  wav: 'audio/wav', m4a: 'audio/mp4', flac: 'audio/flac', glb: 'model/gltf-binary',
  gltf: 'model/gltf+json', obj: 'model/obj', fbx: 'application/octet-stream',
  bbmodel: 'application/json', tga: 'application/octet-stream',
};
export const httpError = (status, message) => Object.assign(new Error(message), { status });
const format = path => extname(path).slice(1).toLowerCase();
const slash = path => path.split(sep).join('/');
const modelTypes = new Set(['glb', 'gltf', 'obj', 'fbx', 'bbmodel', 'blend', 'stl', 'dae', 'usd', 'usdz']);
const textTypes = new Set(['txt', 'md', 'csv', 'json', 'xml', 'fnt', 'yaml', 'yml', 'ini', 'mtl',
  'tscn', 'tres', 'gdshader', 'gdshaderinc', 'anim']);
const missing = error => { if (error.code !== 'ENOENT') throw error; };

export async function getCategories() {
  const directories = await readdir(library, { withFileTypes: true });
  const extra = directories.filter(dir => dir.isDirectory() && !dir.name.startsWith('.') && dir.name.toLowerCase() !== 'generated')
    .map(dir => dir.name).sort((a, b) => a.localeCompare(b));
  return [...new Set([...commonCategories, ...extra])];
}

function parts(path) {
  if (typeof path !== 'string' || !path || path.length > 1000) throw httpError(400, 'Caminho inválido.');
  const segments = path.split('/');
  for (const part of segments) {
    if (!part || part.startsWith('.') || /[<>:"\\|?*\x00-\x1f]|[ .]$/.test(part)
      || /^(con|prn|aux|nul|com[0-9¹²³]|lpt[0-9¹²³])(?:\.|$)/i.test(part)) {
      throw httpError(400, 'Nome de arquivo ou pasta inválido.');
    }
  }
  return segments;
}

function generatedParts(segments) {
  return segments.length >= 6 && segments[0] === 'generated' && segments[1] === 'projects'
    && idPattern.test(segments[2]) && (['2d', '3d', 'audio'].includes(segments[3]) && segments[4] === 'assets' || segments[3] === 'imports');
}
// Receitas, bibliotecas de código, perfis, referências e renders do projeto. Só leitura: importar e mover não chegam aqui.
const supportRoots = ['2d', '3d', 'audio', 'perfil'];
const supportParts = segments => segments.length >= 5 && segments[0] === 'generated' && segments[1] === 'projects' && idPattern.test(segments[2])
  && supportRoots.includes(segments[3]) && !segments.includes('__pycache__') && !/\.lock$/i.test(segments.at(-1));
// Material privado: o mesmo caminho por categoria, dentro do projeto.
export function importPath(path, project) {
  if (project === null || project === undefined) return path;
  if (typeof project !== 'string' || !idPattern.test(project)) throw httpError(400, 'Projeto inválido.');
  if (parts(path).length < 2) throw httpError(400, 'Informe a categoria e o arquivo.');
  return `generated/projects/${project}/imports/${path}`;
}

async function resolveLibraryPath(path, { importedOnly = false, createParents = false, support = false } = {}) {
  const segments = parts(path);
  const rootName = segments[0];
  if (segments.length < 2 || (!commonCategories.includes(rootName) && !(importedOnly === false && (generatedParts(segments) || support && supportParts(segments)))
    && (rootName.toLowerCase() === 'generated' || !(await lstat(join(library, rootName)).catch(missing))?.isDirectory()))) {
    throw httpError(403, 'Caminho fora do acervo.');
  }
  let current = await realpath(library);
  for (const [index, segment] of segments.entries()) {
    current = join(current, segment);
    const info = await lstat(current).catch(missing);
    if (info?.isSymbolicLink()) throw httpError(403, 'Links de arquivo ficam fora do acervo.');
    if (index < segments.length - 1) {
      if (createParents && !info) await mkdir(current, { recursive: true });
      else if (!info?.isDirectory()) throw httpError(404, 'Pasta não encontrada.');
    }
  }
  return current;
}

async function walk(dir, add) {
  // Uma pasta por vez deixava a lista inteira esperando cada arquivo do disco.
  await Promise.all((await readdir(dir, { withFileTypes: true }).catch(missing) || []).map(async entry => {
    if (entry.name.startsWith('.') || entry.isSymbolicLink()) return;
    const path = join(dir, entry.name);
    if (entry.isDirectory()) await walk(path, add);
    else if (entry.isFile()) {
      const info = await lstat(path).catch(missing);
      if (info?.isFile()) add(path, info);
    }
  }));
}

// Tudo o que as telas sabem de um arquivo sem abri-lo.
function describe(path, { size, mtimeMs }, category, project = null, engine = null) {
  const key = slash(relative(library, path));
  const name = key.split('/').at(-1);
  const kind = format(name);
  const mime = types[kind] || '';
  const atlas = ['VFX', 'FX', 'Smokes'].includes(category) && /(?:^|[_ -])(\d{1,2})x(\d{1,2})\.[^.]+$/i.exec(name);
  return {
    path: key, name, size, mtime: mtimeMs, category, project, engine, format: kind,
    preview: mime.startsWith('image/') ? 'image' : mime.startsWith('audio/') ? 'audio'
      : ['glb', 'gltf'].includes(kind) ? 'model' : kind === 'tga' ? 'tga' : textTypes.has(kind) ? 'text' : null,
    ...(atlas && Number(atlas[1]) * Number(atlas[2]) > 1 ? { columns: Number(atlas[1]), rows: Number(atlas[2]) } : {}),
    url: '/media/' + key.split('/').map(encodeURIComponent).join('/'),
  };
}

const engineCategory = (inside, kind) => modelTypes.has(kind)
  ? /(?:^|[\\/])animations?(?:[\\/]|$)/i.test(inside) ? 'Animations' : 'Models'
  : types[kind]?.startsWith('audio/') ? 'Sounds' : types[kind]?.startsWith('image/') ? 'Textures' : 'Other';
// Os mesmos campos da lista para caminhos avulsos, vindos do observador. Pasta grande devolve null: melhor ler tudo.
export async function describePaths(paths, limit = 500) {
  const changed = new Map(), removed = [];
  const add = (file, info) => {
    const key = slash(relative(library, file)), segments = key.split('/');
    if (segments.some(part => part.startsWith('.'))) return;
    if (segments[0].toLowerCase() !== 'generated') { if (segments.length > 1) changed.set(key, describe(file, info, segments[0])); return; }
    if (generatedParts(segments)) {
      const engine = segments[3] === 'imports' ? 'import' : segments[3];
      changed.set(key, describe(file, info, engine === 'import' ? segments[4] : engineCategory(segments.slice(5).join('/'), format(file)), segments[2], engine));
    } else if (supportParts(segments)) changed.set(key, { ...describe(file, info, 'Apoio', segments[2], segments[3]), support: true });
  };
  for (const path of paths) {
    const file = join(library, path), info = await lstat(file).catch(missing);
    if (!info) removed.push(slash(path));
    else if (info.isFile()) add(file, info);
    else if (info.isDirectory()) {
      if (path.split(sep).length < 2) return null;
      await walk(file, add);
    }
    if (changed.size > limit) return null;
  }
  return { changed: [...changed.values()], removed };
}

export async function listLibrary({ support = false } = {}) {
  const entries = [];
  const entry = (...args) => entries.push(describe(...args));
  const rootEntries = await readdir(library, { withFileTypes: true });
  await Promise.all(rootEntries.filter(dir => dir.isDirectory() && !dir.name.startsWith('.') && dir.name.toLowerCase() !== 'generated')
    .map(dir => walk(join(library, dir.name), (file, info) => entry(file, info, dir.name))));
  for (const collection of await readdir(projects, { withFileTypes: true })) {
    if (!collection.isDirectory() || !idPattern.test(collection.name)) continue;
    for (const engine of ['2d', '3d', 'audio']) {
      const dir = join(projects, collection.name, engine, 'assets');
      if (!(await lstat(dirname(dir)).catch(missing))?.isDirectory() || !(await lstat(dir).catch(missing))?.isDirectory()) continue;
      await walk(dir, (file, info) => {
        const kind = format(file);
        const category = engineCategory(relative(dir, file), kind);
        entry(file, info, category, collection.name, engine);
      });
    }
  }
  for (const collection of await readdir(projects, { withFileTypes: true })) {
    if (!collection.isDirectory() || !idPattern.test(collection.name)) continue;
    const dir = join(projects, collection.name, 'imports');
    if ((await lstat(dir).catch(missing))?.isDirectory()) await walk(dir, (file, info) => entry(file, info, slash(relative(dir, file)).split('/')[0], collection.name, 'import'));
  }
  if (support) for (const collection of await readdir(projects, { withFileTypes: true })) {
    if (!collection.isDirectory() || !idPattern.test(collection.name)) continue;
    for (const root of supportRoots) {
      const dir = join(projects, collection.name, root);
      if (!(await lstat(dir).catch(missing))?.isDirectory()) continue;
      await walk(dir, (file, info) => {
        const segments = slash(relative(library, file)).split('/');
        if (!supportParts(segments) || generatedParts(segments)) return;
        entry(file, info, 'Apoio', collection.name, root);
        entries.at(-1).support = true;
      });
    }
  }
  return entries.sort((a, b) => b.mtime - a.mtime || a.path.localeCompare(b.path));
}

function waveInfo(header) {
  if (header.length < 12 || header.toString('ascii', 0, 4) !== 'RIFF' || header.toString('ascii', 8, 12) !== 'WAVE') return {};
  let result = {};
  let dataSize;
  let rate;
  for (let offset = 12; offset + 8 <= header.length;) {
    const type = header.toString('ascii', offset, offset + 4);
    const length = header.readUInt32LE(offset + 4);
    const start = offset + 8;
    if (type === 'fmt ' && start + 16 <= header.length) {
      result = {
        channels: header.readUInt16LE(start + 2),
        sampleRate: header.readUInt32LE(start + 4),
        bitDepth: header.readUInt16LE(start + 14),
      };
      rate = header.readUInt32LE(start + 8);
    }
    if (type === 'data') dataSize = length;
    if (rate && dataSize !== undefined) break;
    offset = start + length + length % 2;
  }
  if (rate && dataSize !== undefined) result.duration = dataSize / rate;
  return result;
}

export async function readMetadata(path) {
  const file = await resolveLibraryPath(path, { support: true });
  const info = await lstat(file).catch(missing);
  if (!info?.isFile()) throw httpError(404, 'Arquivo não encontrado.');
  const kind = format(file);
  const result = { modified: info.mtime.toISOString() };
  if (!['wav', 'png', 'tga', 'gltf', 'glb', 'bbmodel'].includes(kind) && !textTypes.has(kind)) return result;
  const handle = await open(file, 'r');
  try {
    const { buffer, bytesRead } = await handle.read(Buffer.alloc(Math.min(65536, info.size)), 0, Math.min(65536, info.size), 0);
    const header = buffer.subarray(0, bytesRead);
    if (kind === 'wav') Object.assign(result, waveInfo(header));
    if (kind === 'png' && header.length >= 26 && header.toString('ascii', 1, 4) === 'PNG') {
      Object.assign(result, { width: header.readUInt32BE(16), height: header.readUInt32BE(20), bitDepth: header[24] });
    }
    if (kind === 'tga' && header.length >= 18) {
      Object.assign(result, { width: header.readUInt16LE(12), height: header.readUInt16LE(14), bitDepth: header[16] });
    }
    if (textTypes.has(kind)) {
      const text = header.subarray(0, 32768).toString('utf8');
      Object.assign(result, { text, truncated: info.size > 32768 });
      if (['tscn', 'tres'].includes(kind)) {
        result.godotType = header.toString('utf8', 0, 1024).match(/^\[gd_resource\s+type="([^"]+)"/)?.[1]
          || (kind === 'tscn' ? 'Cena Godot' : 'Recurso Godot');
        result.references = [...text.matchAll(/^\[ext_resource[^\r\n]*?\bpath="([^"]+)"/gm)]
          .map(match => match[1]).slice(0, 25);
      }
    }
    let document;
    try {
      if (kind === 'glb' && header.length >= 20 && header.toString('ascii', 0, 4) === 'glTF') {
        const length = header.readUInt32LE(12);
        if (length <= 8 * 1024 * 1024 && length + 20 <= info.size) {
          const { buffer } = await handle.read(Buffer.alloc(length), 0, length, 20);
          document = JSON.parse(buffer.toString('utf8').trim());
        }
      }
      if (kind === 'gltf' && info.size === header.length) document = JSON.parse(header.toString('utf8'));
      if (kind === 'bbmodel' && info.size <= 12 * 1024 * 1024) {
        const model = JSON.parse(await handle.readFile({ encoding: 'utf8' }));
        return { ...result, meshes: model.elements?.filter(element => ['cube', 'mesh'].includes(element.type)).length ?? 0,
          materials: model.textures?.length ?? 0, clips: model.animations?.map(clip => clip.name) ?? [] };
      }
    } catch { /* Uma malha sem metadados legíveis ainda pode ser baixada. */ }
    if (document) Object.assign(result, {
      meshes: document.meshes?.length ?? 0, materials: document.materials?.length ?? 0,
      clips: document.animations?.map((clip, index) => clip.name || `Clipe ${index + 1}`) ?? [],
    });
    return result;
  } finally { await handle.close(); }
}

export async function importFile(path, request, project) {
  const maxBytes = 2 * 1024 * 1024 * 1024;
  if (Number(request.headers['content-length']) > maxBytes) throw httpError(413, 'Limite de 2 GB por arquivo.');
  path = importPath(path, project);
  const target = await resolveLibraryPath(path, { importedOnly: !project, createParents: true });
  const temp = join(dirname(target), `.upload-${randomUUID()}`);
  let size = 0;
  try {
    await pipeline(request, new Transform({ transform(chunk, _encoding, done) {
      size += chunk.length;
      done(size > maxBytes ? httpError(413, 'Limite de 2 GB por arquivo.') : null, chunk);
    } }), createWriteStream(temp, { flags: 'wx' }));
    await link(temp, target).catch(error => {
      if (error.code === 'EEXIST') throw httpError(409, 'Já existe um arquivo com esse nome.');
      throw error;
    });
    return { path, size };
  } finally {
    await rm(temp, { force: true });
  }
}

let moves = Promise.resolve();
export function moveImport(from, to, project) {
  const operation = moves.then(async () => {
    [from, to] = [from, to].map(path => importPath(path, project));
    const source = await resolveLibraryPath(from, { importedOnly: !project });
    const target = await resolveLibraryPath(to, { importedOnly: !project, createParents: true });
    const sourceInfo = await lstat(source).catch(missing);
    if (!sourceInfo) throw httpError(404, 'Origem não encontrada.');
    if (await lstat(target).catch(missing)) throw httpError(409, 'Já existe um item nesse destino.');
    if (relative(source, target).startsWith('..') === false && sourceInfo.isDirectory()) {
      throw httpError(400, 'Escolha um destino fora da pasta movida.');
    }
    if (sourceInfo.isDirectory()) await rename(source, target);
    else {
      await link(source, target);
      await rm(source);
    }
    return { path: to };
  });
  moves = operation.catch(() => {});
  return operation;
}

export async function serveMedia(path, request, response, download) {
  const file = await resolveLibraryPath(path, { support: true });
  const info = await lstat(file).catch(missing);
  if (!info?.isFile()) throw httpError(404, 'Arquivo não encontrado.');
  const mime = types[format(file)] || 'application/octet-stream';
  const headers = {
    'Content-Type': mime, 'Content-Length': info.size,
    'Accept-Ranges': 'bytes', 'Cache-Control': 'no-cache',
    'X-Content-Type-Options': 'nosniff',
  };
  if (download || mime === 'application/octet-stream') {
    headers['Content-Disposition'] = "attachment; filename*=UTF-8''" + encodeURIComponent(parts(path).at(-1));
  }
  let range;
  if (request.headers.range) {
    const match = /^bytes=(\d*)-(\d*)$/.exec(request.headers.range);
    const start = match?.[1] ? Number(match[1]) : Math.max(info.size - Number(match?.[2]), 0);
    const end = match?.[1] && match[2] ? Math.min(Number(match[2]), info.size - 1) : info.size - 1;
    if (!match || !Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start > end) {
      response.writeHead(416, { 'Content-Range': `bytes */${info.size}` }).end();
      return;
    }
    range = { start, end };
    headers['Content-Range'] = `bytes ${start}-${end}/${info.size}`;
    headers['Content-Length'] = end - start + 1;
  }
  response.writeHead(range ? 206 : 200, headers);
  if (request.method === 'HEAD') response.end();
  else await pipeline(createReadStream(file, range), response);
}
