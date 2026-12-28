// Operações do painel, com o dono de cada uma. Ficam na memória: outra janela, ou a mesma depois de recarregar, vê o que está em curso.
import { randomUUID } from 'node:crypto';

const texto = value => typeof value === 'string' ? value.slice(0, 160) : '';
export function createOperations(limit = 40) {
  const items = [];
  async function track({ project, engine, action, asset }, run) {
    const item = { id: randomUUID(), project: texto(project), engine: texto(engine), action: texto(action), asset: texto(asset), state: 'running', started: new Date().toISOString() };
    items.unshift(item);
    // Só sai da lista o que já terminou.
    while (items.length > limit) {
      const old = items.findLastIndex(i => i.state !== 'running');
      if (old < 0) break;
      items.splice(old, 1);
    }
    const end = (state, message) => Object.assign(item, { state, ended: new Date().toISOString(), ...(message && { message: message.slice(-400) }) });
    try {
      const result = await run();
      if (result?.ok === false) end('failed', String(result.stderr || result.message || '')); else end('done');
      return result;
    } catch (error) { end('failed', error.message); throw error; }
  }
  return { track, list: () => items.map(item => ({ ...item })) };
}
