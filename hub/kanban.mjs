import { readFile, writeFile, mkdir, readdir, rename, realpath, lstat, unlink } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { join, resolve, sep } from 'node:path';
import { randomUUID } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import lockfile from 'proper-lockfile';
import { z } from 'zod';
import { daOriginal, kanbanHome } from './ambiente.mjs';
import { projects, root, idPattern } from './workspace.mjs';

const home = kanbanHome();
const project = z.string().regex(idPattern);
const text = z.string().trim().min(1);
const id = z.number().int().positive().safe();
const date = z.iso.datetime();
const status = z.enum(['todo', 'doing', 'review', 'done']);
const fields = z.strictObject({
  title: text.max(180), type: z.enum(['epic','task','subtask']).default('task'),
  parent: id.nullable().default(null), description: z.string().max(30000).default(''),
  assignee: z.string().trim().max(80).default(''), priority: z.enum(['low','normal','high','urgent']).default('normal'),
  status: status.default('todo'), archived: z.boolean().default(false),
});
const comment = z.strictObject({ author: text.max(80), body: text.max(12000), created: date });
const card = fields.extend({ id, created: date, updated: date, comments: z.array(comment) });
const board = z.strictObject({ format: z.literal(1), project, revision: z.number().int().nonnegative(),
  next: id, cards: z.array(card) });
const base = { project };
const change = { project, revision: z.number().int().nonnegative() };
export const commands = {
  list: z.strictObject({}),
  read: z.strictObject({ ...base,
    status: status.optional().describe('Só os cards desta coluna: todo (a fazer), doing (fazendo), review (em revisão) ou done (feito).'),
    ids: z.array(id).min(1).max(50).optional().describe('Só os cards com estes números.'),
    parent: id.optional().describe('Só os filhos diretos deste card.'),
    summary: z.boolean().optional().describe('true devolve cada card em uma linha, sem descrição e com o total de comentários.') }),
  create: z.strictObject({ ...change, card: fields }),
  update: z.strictObject({ ...change, id, patch: z.strictObject({
    title: text.max(180).optional(), type: z.enum(['epic','task','subtask']).optional(),
    parent: id.nullable().optional(), description: z.string().max(30000).optional(),
    assignee: z.string().trim().max(80).optional(), priority: z.enum(['low','normal','high','urgent']).optional(),
    status: status.optional(), archived: z.boolean().optional() }) }),
  move: z.strictObject({ ...change, id, status, before: id.nullable().default(null) }),
  comment: z.strictObject({ ...change, id, author: text.max(80), body: text.max(12000) }),
  backup: z.strictObject(change), restore: z.strictObject({...change, confirm: z.literal(true) }),
};
function fail(message, status = 400) { throw Object.assign(new Error(message), { status }); }
function parse(schema, value) {
  const result = schema.safeParse(value);
  if (!result.success) fail('Dados inválidos em ' + result.error.issues[0].path.join('.') + '. Confira os campos e os limites.');
  return result.data;
}
function validate(input, name) {
  const b = parse(board, input);
  if (b.project !== name) fail('O backup pertence a outro projeto.');
  const cards = new Map(b.cards.map(c => [c.id, c]));
  if (cards.size !== b.cards.length || b.cards.some(c => c.id >= b.next)) fail('Identificadores inválidos.');
  for (const c of b.cards) {
    const parent = cards.get(c.parent);
    if (c.type === 'epic' && c.parent !== null ||
        c.type === 'task' && c.parent !== null && parent?.type !== 'epic' ||
        c.type === 'subtask' && parent?.type !== 'task')
      fail('Verifique os vínculos. Tarefas podem pertencer a épicos e subtarefas precisam de uma tarefa.');
    if (!c.archived && parent?.archived) fail('Antes de arquivar, mova ou arquive os itens filhos.');
  }
  return b;
}
async function read(path, fallback) {
  try { return JSON.parse(await readFile(path, 'utf8')); }
  catch (e) {
    if (e.code === 'ENOENT') return fallback;
    if (e instanceof SyntaxError) fail('JSON inválido. Nenhuma alteração foi salva.');
    throw e;
  }
}
async function atomic(path, data) {
  const temp = path + '.' + randomUUID() + '.tmp';
  try {
    await writeFile(temp, JSON.stringify(data, null, 2) + '\n', { flag: 'wx', mode: 0o600 });
    await rename(temp, path);
  } finally { await unlink(temp).catch(() => {}); }
}
export async function gameRoot(path) {
  const dir = await realpath(path);
  const forge = await realpath(root);
  if (process.env.FORJA_RUN) {
    const run = await realpath(process.env.FORJA_RUN);
    if (run.startsWith(join(forge, 'temp') + sep) && dir.startsWith(run + sep) &&
        (dir === join(run,'game') || dir.startsWith(join(run,'tmp') + sep)) &&
        (await lstat(dir)).isDirectory()) return dir;
    fail('O vínculo de teste deve permanecer dentro da sessão isolada.');
  }
  if (dir === forge || dir.startsWith(forge + sep) || daOriginal(dir) || !(await lstat(dir)).isDirectory())
    fail('Escolha a pasta do jogo fora da Forja.');
  return dir;
}
const mark = name => join(home, name + '.backup.json');
const digest = b => createHash('sha256').update(JSON.stringify(b)).digest('hex');
const connection = name => join(home, name + '.link.json');
export async function link(name, dir) {
  parse(project, name);
  await mkdir(home, { recursive:true });
  await atomic(connection(name), { dir: await gameRoot(dir) });
}
export const vinculo = async name => (await read(connection(name)))?.dir ?? null;
async function backupPath(name, create) {
  const config = await read(connection(name));
  if (!config) fail('Vincule a pasta do jogo pelo comando npm run quadro:vincular.');
  let dir = await gameRoot(config.dir);
  for (const folder of ['docs','planejamento']) {
    dir = join(dir, folder);
    if (create) await mkdir(dir).catch(e => { if (e.code !== 'EEXIST') throw e; });
    const stat = await lstat(dir).catch(e => { if (e.code !== 'ENOENT') throw e; });
    if (!stat) fail('Backup ainda não encontrado.');
    if (!stat.isDirectory() || stat.isSymbolicLink()) fail('Pasta de backup inválida.');
  }
  const path = join(dir, 'kanban-' + name + '.json');
  const stat = await lstat(path).catch(e => { if (e.code !== 'ENOENT') throw e; });
  if (stat && !stat.isFile()) fail('Caminho de backup inválido.');
  return path;
}
// Leitura parcial: devolve só o que foi pedido, para a resposta caber na conversa do agente.
export function select(b, { status, ids, parent, summary }) {
  const titles = new Map(b.cards.map(c => [c.id, c.title]));
  const cards = b.cards.filter(c => (!status || c.status === status) &&
    (!ids || ids.includes(c.id)) && (!parent || c.parent === parent));
  return { ...b, total: b.cards.length, count: cards.length, cards: !summary ? cards : cards.map(c => ({
    id: c.id, title: c.title, type: c.type, status: c.status, priority: c.priority, updated: c.updated,
    ...(c.parent && { parent: c.parent, parentTitle: titles.get(c.parent) }),
    ...(c.assignee && { assignee: c.assignee }), ...(c.archived && { archived: true }),
    ...(c.comments.length && { comments: c.comments.length }),
  })) };
}
export async function execute(action, args) {
  if (!Object.hasOwn(commands, action)) fail('Comando inválido.');
  const input = parse(commands[action], args);
  await mkdir(home, { recursive:true });
  if (action === 'list') {
    const local = (await readdir(home)).filter(f => /^[a-z0-9_-]+(?:\.link)?\.json$/.test(f)).map(f => f.split('.')[0]);
    const dirs = await readdir(projects,{withFileTypes:true}).catch(e => { if (e.code === 'ENOENT') return []; throw e; });
    return { projects:[...new Set([...local, ...dirs.filter(d => d.isDirectory() && idPattern.test(d.name)).map(d => d.name)])].sort() };
  }
  const name = input.project, path = join(home, name + '.json');
  const load = async () => validate(await read(path,{format:1,project:name,revision:0,next:1,cards:[]}),name);
  const result = async b => ({ board:b, linked:!!(await read(connection(name))) });
  if (action === 'read') {
    const b = await load(), { project: _, ...filters } = input;
    return result(Object.values(filters).some(Boolean) ? select(b, filters) : b);
  }
  const release = await lockfile.lock(path,{realpath:false,retries:{retries:8,minTimeout:30,maxTimeout:300}});
  try {
    let b = await load();
    if (input.revision !== b.revision) fail('O quadro mudou. Atualize antes de salvar para preservar as duas alterações.',409);
    const now = new Date().toISOString();
    const c = b.cards.find(item => item.id === input.id);
    if (input.id && !c) fail('Card não encontrado.',404);
    if (action === 'backup') {
      const target = await backupPath(name,true);
      const old = await read(target);
      if (old !== undefined) {
        validate(old,name);
        // O arquivo no jogo pode ser o backup da Forja original. Só substitui o que esta instalação gravou ou restaurou.
        if ((await read(mark(name)))?.digest !== digest(old)) fail('O backup no jogo veio de outra instalação. Restaure-o antes de salvar por cima.',409);
        if (!b.cards.length && old.cards.length) fail('O quadro está vazio. Restaure o backup primeiro.');
        await atomic(join(home,name+'.previous-backup.json'),old);
      }
      await atomic(target,b);
      await atomic(mark(name),{digest:digest(b)});
      return { path:target, revision:b.revision, count:b.cards.length };
    }
    if (action === 'restore') {
      const saved = await read(await backupPath(name,false));
      if (!saved) fail('Backup não encontrado.');
      const restored = validate(saved,name);
      await atomic(mark(name),{digest:digest(saved)});
      await atomic(join(home,name+'.previous.json'),b);
      b = {...restored, next:Math.max(restored.next,b.next), revision:Math.max(restored.revision,b.revision)};
    }
    if (action === 'create') b.cards.push({...input.card,id:b.next++,created:now,updated:now,comments:[]});
    if (action === 'update') Object.assign(c,input.patch);
    if (action === 'comment') c.comments.push({author:input.author,body:input.body,created:now});
    if (action === 'move') {
      b.cards.splice(b.cards.indexOf(c),1);
      const index = input.before === null ? b.cards.length : b.cards.findIndex(x => x.id === input.before && x.status === input.status);
      if (index < 0) fail('Destino inválido.');
      c.status = input.status;
      b.cards.splice(index,0,c);
    }
    if (c) c.updated = now;
    b.revision++;
    b = validate(b,name);
    await atomic(path,b);
    return result(b);
  } finally { await release(); }
}
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (!process.argv[3]) fail('Informe o projeto e a pasta do jogo.');
  await link(process.argv[2], process.argv[3]);
  console.log('Pasta vinculada. O backup é manual.');
}
