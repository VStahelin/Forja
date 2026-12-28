// Ordem e filtros das listas. Vale para a lista inteira, então a rolagem não repete nem pula item.
const Ordem = (() => {
const dia = 864e5, mb = 1048576;
// rótulo, sentido natural (1 crescente, -1 decrescente) e como cada sentido é mostrado
const ordens = {
  visual: ['Destaques', 1, 'Por pasta', 'Ao contrário'],
  name: ['Nome', 1, 'A–Z', 'Z–A'],
  recent: ['Data de alteração', -1, 'Mais antigos', 'Mais novos'],
  size: ['Tamanho', -1, 'Menores', 'Maiores'],
  format: ['Formato', 1, 'A–Z', 'Z–A'],
  duration: ['Duração', -1, 'Mais curtos', 'Mais longos'],
  dimensions: ['Dimensões', -1, 'Menores', 'Maiores'],
  project: ['Projeto', 1, 'A–Z', 'Z–A'],
};
const periodos = { hoje: ['Últimas 24 horas', 0, dia], semana: ['Últimos 7 dias', 0, 7 * dia], mes: ['Últimos 30 dias', 0, 30 * dia], ano: ['Último ano', 0, 365 * dia], antigos: ['Há mais de um ano', 365 * dia, Infinity] };
const tamanhos = { p: ['Até 100 KB', 0, 102400], m: ['100 KB a 1 MB', 102400, mb], g: ['1 a 10 MB', mb, 10 * mb], gg: ['Mais de 10 MB', 10 * mb, Infinity] };
const noPeriodo = (f, id, agora = Date.now()) => !periodos[id] || (agora - f.mtime >= periodos[id][1] && agora - f.mtime < periodos[id][2]);
const naFaixa = (f, id) => !tamanhos[id] || (f.size >= tamanhos[id][1] && f.size < tamanhos[id][2]);
// Nome em ordem natural: item_2 antes de item_10, sem diferenciar acento nem maiúscula.
const texto = new Intl.Collator('pt-BR', { numeric: true, sensitivity: 'base' });

// Item sem o dado fica no fim nos dois sentidos. Empate: nome e caminho, sempre crescente.
function ordenar(itens, { por, sentido, nome, valor }) {
  const linhas = itens.map((f) => ({ f, n: nome(f), v: por === 'name' ? nome(f) : valor(f) }));
  const falta = (v) => v === undefined || v === null || v === '';
  linhas.sort((a, b) => {
    const x = falta(a.v), y = falta(b.v);
    if (x !== y) return x ? 1 : -1;
    const c = x ? 0 : typeof a.v === 'string' ? texto.compare(a.v, b.v) : a.v - b.v;
    return c * sentido || texto.compare(a.n, b.n) || (a.f.path < b.f.path ? -1 : a.f.path > b.f.path ? 1 : 0);
  });
  return linhas.map((l) => l.f);
}
return { ordens, periodos, tamanhos, noPeriodo, naFaixa, ordenar };
})();
