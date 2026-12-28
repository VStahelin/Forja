// Motores sob demanda. O painel abre sem eles, e cada um sobe no primeiro uso e encerra junto com o painel.
import { existsSync } from 'node:fs';
import { mkdir } from 'node:fs/promises';
import { join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { pathToFileURL } from 'node:url';
import { portas } from './ambiente.mjs';
import { forge2d, launch, projects } from './workspace.mjs';

const limite = { iniciar: 20000, saude: 4000, encerrar: 3000, falhas: 3, janela: 60000 };
const falha = (status, code, message) => Object.assign(new Error(message), { status, code });
async function responde(url, conferir) {
  const response = await fetch(url, { signal: AbortSignal.timeout(limite.saude) });
  if (!response.ok) throw new Error(`O serviço respondeu ${response.status}.`);
  return conferir ? conferir(await response.json()) : response.body?.cancel();
}

async function iniciar2d() {
  const vite = join(forge2d, 'node_modules/vite/dist/node/index.js');
  if (!existsSync(vite)) throw new Error('Faltam as dependências da Forja 2D. Rode npm install em forja-2d.');
  await mkdir(projects, { recursive: true });
  process.env.FORGE_PROJECTS_ROOT = projects;
  const { createServer } = await import(pathToFileURL(vite));
  const server = await createServer({
    root: forge2d,
    server: { port: portas.vite, strictPort: false, open: false, host: '127.0.0.1', watch: null },
    logLevel: 'error',
  });
  try {
    await server.listen();
    const origin = `http://127.0.0.1:${server.httpServer.address().port}`;
    const saude = () => responde(origin + '/api/health', data => { if (data.app !== 'forja-2d') throw new Error('O serviço 2D não é o esperado.'); });
    await saude();
    return { origin, close: () => server.close(), saude };
  } catch (error) { await server.close(); throw error; }
}

async function iniciar3d(aoCair) {
  await mkdir(projects, { recursive: true });
  // Com --exit-with-parent, o visualizador sai sozinho quando o painel fecha, mesmo se o painel cair.
  const child = launch('3d', ['view', '--all', '--projects-root', projects, '--port', '0', '--exit-with-parent'], { stdio: 'pipe' });
  const saiu = new Promise(ok => { child.once('exit', ok); child.once('error', ok); });
  child.stdin.on('error', () => {});
  let output = '', erros = '', fechando = false;
  child.stderr.on('data', chunk => { erros = (erros + chunk).slice(-4000); });
  const close = async () => {
    fechando = true;
    child.stdin.end();
    await Promise.race([saiu, delay(limite.encerrar, undefined, { ref: false })]);
    if (child.exitCode === null && child.signalCode === null) { child.kill(); await saiu; }
  };
  try {
    const pronto = new Promise(ok => child.stdout.on('data', chunk => {
      output = (output + chunk).slice(-8000);
      const url = /Direct link: (http:\/\/127\.0\.0\.1:\d+)\//.exec(output)?.[1];
      if (url) ok(url);
    }));
    const origin = await Promise.race([pronto,
      saiu.then(motivo => { throw new Error('O serviço 3D encerrou ao iniciar. ' + (motivo?.message ?? erros.trim().slice(-500))); }),
      delay(limite.iniciar, undefined, { ref: false }).then(() => { throw new Error('O serviço 3D não iniciou em 20 s.'); })]);
    const saude = () => responde(origin + '/api/health', data => {
      if (data.app !== 'forja-3d-viewer' || data.mode !== 'global' || data.protocolVersion !== 2) throw new Error('O serviço 3D não é o esperado.');
    });
    await saude();
    saiu.then(() => { if (!fechando) aoCair(); });
    return { origin, close, saude };
  } catch (error) { await close(); throw error; }
}

export function createEngines({ iniciar = { '2d': iniciar2d, '3d': iniciar3d } } = {}) {
  const motores = new Map(Object.keys(iniciar).map(nome => [nome, { estado: 'parado', atual: null, subindo: null, falhas: [], erro: null }]));
  let fechado = false;
  const motor = nome => motores.get(nome) ?? (() => { throw falha(400, 'ENGINE', 'Motor inválido.'); })();
  const anotar = (m, mensagem) => {
    m.estado = 'falhou'; m.erro = mensagem; m.atual = null;
    m.falhas = [...m.falhas.filter(t => Date.now() - t < limite.janela), Date.now()];
  };
  // Pedidos simultâneos esperam a mesma subida.
  async function origem(nome) {
    const m = motor(nome);
    if (fechado) throw falha(503, 'CLOSING', 'O painel está encerrando.');
    if (m.atual) return m.atual.origin;
    if (m.subindo) return m.subindo;
    if (m.falhas.filter(t => Date.now() - t < limite.janela).length >= limite.falhas)
      throw falha(503, 'ENGINE_DOWN', `A Forja ${nome.toUpperCase()} falhou várias vezes. Tente de novo em um minuto. ${m.erro ?? ''}`.trim());
    m.estado = 'iniciando';
    m.subindo = (async () => {
      try {
        const atual = await iniciar[nome](() => { if (m.atual === atual) anotar(m, 'O serviço encerrou sozinho.'); });
        if (fechado) { await atual.close(); throw new Error('O painel está encerrando.'); }
        m.atual = atual; m.estado = 'pronto'; m.erro = null;
        return atual.origin;
      } catch (error) {
        anotar(m, error.message);
        throw falha(503, 'ENGINE_DOWN', `A Forja ${nome.toUpperCase()} não abriu. ${error.message}`);
      } finally { m.subindo = null; }
    })();
    return m.subindo;
  }
  // Só conferir: nenhuma consulta de estado sobe motor.
  async function estado() {
    return Object.fromEntries(await Promise.all([...motores].map(async ([nome, m]) => {
      const saudavel = m.atual ? await m.atual.saude().then(() => true, () => false) : null;
      return [nome, { state: m.estado, ...(m.atual && { origin: m.atual.origin, healthy: saudavel }), ...(m.erro && { error: m.erro }) }];
    })));
  }
  async function close() {
    fechado = true;
    await Promise.allSettled([...motores.values()].map(async m => {
      await m.subindo?.catch(() => {});
      await m.atual?.close();
      m.atual = null; m.estado = 'parado';
    }));
  }
  const atual = nome => motor(nome).atual?.origin ?? null;
  return { origem, atual, estado, close };
}
