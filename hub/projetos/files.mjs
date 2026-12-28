import { createHash, randomUUID } from 'node:crypto';
import { join, relative, resolve, isAbsolute, dirname } from 'node:path';
import { lstat, realpath, mkdir, readFile, rename, link, unlink, open, rmdir, copyFile, constants } from 'node:fs/promises';
import lockfile from 'proper-lockfile';

export const hash = bytes => createHash('sha256').update(bytes).digest('hex');
export function fail(code, message, status = 400) {
  throw Object.assign(new Error(message), { code, status });
}

export function segment(name, internal = false) {
  if (typeof name !== 'string' || !name || name.length > 240 || name !== name.normalize('NFC') ||
      name === '..' || name === '.' || (!internal && name.startsWith('.')) ||
      /[<>:"/\\|?*\u0000-\u001f]|[. ]$/.test(name) ||
      /^(?:con|prn|aux|nul|com[0-9¹²³]|lpt[0-9¹²³])(?:\.|$)/i.test(name)) {
    fail('INVALID_PATH', 'Segmento de caminho inválido.');
  }
  return name;
}

export function checkPath(path) {
  if (typeof path !== 'string' || !path || path.length > 1000) fail('INVALID_PATH', 'Caminho inválido.');
  return path.split('/').map(part => segment(part)).join('/');
}

export function disjoint(...roots) {
  if (roots.some(p => typeof p !== 'string' || !isAbsolute(p))) fail('INVALID_ROOT','Informe raízes absolutas.');
  for (const a of roots) for (const b of roots) {
    if (a === b) continue;
    const rel = relative(a,b);
    if (!isAbsolute(rel) && !/^\.\.(?:[\\/]|$)/.test(rel)) fail('OVERLAP','As raízes precisam ser independentes.',409);
  }
  if (new Set(roots).size !== roots.length) fail('OVERLAP','As raízes precisam ser independentes.',409);
}
export async function info(p) {
  try {return await lstat(p);} catch (e) {if(e.code !== 'ENOENT')throw e; return null;}
}

// Nunca seguir links nem criar diretórios durante consultas.
export async function rootAt(root, create=false) {
  const path = resolve(root);
  if (create && !await info(path)) {
    await rootAt(dirname(path), true);
    try {await mkdir(path);} catch(e){if(e.code!=='EEXIST')throw e;}
  }
  const st = await info(path);
  if (!st) return null;
  if (!st.isDirectory() || st.isSymbolicLink() || relative(path,await realpath(path)) !== '') {
    fail('UNSAFE_ROOT', 'Diretório inválido ou redirecionado.',403);
  }
  return path;
}

export async function safe(root, rel, {parents=false}={}) {
  const parts = rel.split('/');
  let current = await rootAt(root, parents);
  if (!current) fail('ROOT_MISSING','Raiz indisponível.',503);
  for (const [i,name] of parts.entries()) {
    current = join(current,segment(name,true));
    const intermediate = i < parts.length - 1;
    let st = await info(current);
    if (parents && intermediate && !st) {
      try {await mkdir(current);} catch(e) {if(e.code!=='EEXIST')throw e;}
      st = await info(current);
    }
    if (st?.isSymbolicLink() || (intermediate && st && !st.isDirectory())) {
      fail('UNSAFE_PATH','O caminho passa por um link ou por um arquivo.',403);
    }
  }
  return current;
}

export async function json(root, path) {
  if (!await rootAt(root)) return null;
  const target = await safe(root,path);
  if (!await info(target))return null;
  try {
    const data = JSON.parse(await readFile(target,'utf8'));
    if (!data || typeof data!=='object' || Array.isArray(data)) throw new TypeError();
    return data;
  } catch {fail('INVALID_DOCUMENT','Documento de registro inválido.',409);}
}

// A publicação exclusiva usa link apenas entre estágio novo e destino no mesmo diretório.
export async function write(root,path,bytes,replace=false) {
  const target = await safe(root,path,{parents:true});
  const stage = join(dirname(target),'.forja-'+randomUUID());
  const handle = await open(stage,'wx');
  try {
    try {await handle.writeFile(bytes); await handle.sync();} finally {await handle.close();}
    await safe(root,path);
    if (replace) await rename(stage,target);
    else {
      try {await link(stage,target);}
      catch(e){
        if(!['EPERM','ENOTSUP','ENOSYS'].includes(e.code))throw e;
        await copyFile(stage,target,constants.COPYFILE_EXCL);
      }
    }
  } catch(e){
    if (e.code==='EEXIST')fail('EXISTS','O destino já existe.',409);
    throw e;
  } finally {await unlink(stage).catch(e=>{if(e.code!=='ENOENT')throw e;});}
}
export const put = (root,path,value,replace=false)=>write(root,path,JSON.stringify(value,null,2)+'\n',replace);

// Trava entre processos. Vence sozinha se o dono cair, e quem a perder no meio não segue calado.
export async function locked(root, path, action) {
  const lock = await safe(root,path,{parents:true});
  let release,lost=null;
  try {release=await lockfile.lock(root,{lockfilePath:lock,stale:10000,update:3000,retries:{retries:60,factor:1,minTimeout:40,maxTimeout:60},onCompromised:e=>{lost=e;}});}
  catch(e){if(e.code==='ELOCKED')fail('BUSY','Operação em andamento. Tente de novo em instantes.',423);throw e;}
  try {
    const result=await action();
    if(lost)fail('BUSY','A trava foi perdida durante a operação. Confira o registro.',423);
    return result;
  } finally {if(!lost)await release();}
}

export function validateId(id) {
  if(typeof id !== 'string'||!/^[a-z0-9][a-z0-9_-]{0,79}$/.test(id))fail('INVALID_ID','ID de projeto inválido.');
  return segment(id);
}
