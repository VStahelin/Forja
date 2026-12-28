// Peças de interface usadas pelos inspetores. O texto entra sempre como texto, nunca como HTML.
export function h(tag, props = {}, ...filhos) {
  const el = document.createElement(tag);
  for (const [nome, valor] of Object.entries(props)) {
    if (valor === undefined || valor === null || valor === false) continue;
    if (nome === 'class') el.className = valor;
    else if (nome === 'svg') el.insertAdjacentHTML('afterbegin', valor);
    else if (nome.startsWith('on')) el.addEventListener(nome.slice(2), valor);
    else if (nome in el && !nome.startsWith('aria') && typeof valor !== 'string') el[nome] = valor;
    else el.setAttribute(nome, valor === true ? '' : valor);
  }
  el.append(...filhos.flat().filter((x) => x !== null && x !== undefined && x !== false));
  return el;
}
export const numero = (n, casas = 3) => Number(n).toLocaleString('pt-BR', { maximumFractionDigits: casas });
export const segundos = (s) => Number(s || 0).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
export const bloco = (titulo, ...filhos) => h('section', { class: 'bloco' }, titulo && h('h3', {}, titulo), ...filhos);
export const botao = (texto, onclick, extra = {}) => h('button', { type: 'button', onclick, ...extra }, texto);
export function ficha(linhas) {
  const dl = h('dl');
  for (const [nome, valor] of linhas) if (valor !== undefined && valor !== null && valor !== '') dl.append(h('dt', {}, nome), h('dd', {}, typeof valor === 'number' ? numero(valor) : String(valor)));
  return dl;
}
export const chave = (texto, ligado, mudar, extra = {}) =>
  h('label', { class: 'chave' }, h('span', {}, texto), h('input', { type: 'checkbox', role: 'switch', checked: Boolean(ligado), onchange: (e) => mudar(e.target.checked), ...extra }));
export const escolha = (texto, opcoes, valor, mudar, extra = {}) => {
  const select = h('select', { 'aria-label': texto, onchange: (e) => mudar(e.target.value), ...extra }, opcoes.map(([v, t]) => h('option', { value: String(v) }, t)));
  select.value = String(valor);
  return h('label', { class: 'campo' }, h('span', {}, texto), select);
};
export const segmentos = (nome, opcoes, valor, mudar) => {
  const caixa = h('div', { class: 'segmentos', role: 'group', 'aria-label': nome });
  for (const [v, t] of opcoes)
    caixa.append(botao(t, () => {
      for (const b of caixa.children) b.setAttribute('aria-pressed', String(b.dataset.valor === String(v)));
      mudar(v);
    }, { 'data-valor': String(v), 'aria-pressed': String(v === valor) }));
  return caixa;
};
export const regua = (texto, { min, max, step, valor, mostrar = String, mudar, fim }) => {
  const saida = h('output', {}, mostrar(valor));
  const entrada = h('input', { type: 'range', min: String(min), max: String(max), step: String(step), 'aria-label': texto, oninput: (e) => { saida.textContent = mostrar(e.target.valueAsNumber); mudar(e.target.valueAsNumber); }, onchange: (e) => fim?.(e.target.valueAsNumber) });
  entrada.value = String(valor);
  return h('label', { class: 'campo regua' }, h('span', {}, texto, saida), entrada);
};
// Setas somam o passo da casa e Enter confirma. Valor inválido volta ao anterior.
export function campoNumero(nome, valor, { passo = 0.1, min, disabled = false, mudar }) {
  const limpo = (v) => String(Number(Number(v).toFixed(7)));
  let atual = Number(valor);
  const entrada = h('input', { type: 'number', step: 'any', 'aria-label': nome, disabled, ...(min !== undefined && { min: String(min) }) });
  entrada.value = limpo(atual);
  const confirmar = () => {
    if (!entrada.validity.valid || !Number.isFinite(entrada.valueAsNumber)) return void (entrada.value = limpo(atual));
    atual = entrada.valueAsNumber;
    mudar(atual);
  };
  entrada.addEventListener('change', confirmar);
  entrada.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') entrada.blur();
    if (e.key !== 'ArrowUp' && e.key !== 'ArrowDown') return;
    e.preventDefault();
    const novo = entrada.valueAsNumber + (e.key === 'ArrowUp' ? passo : -passo);
    if (!Number.isFinite(novo) || (min !== undefined && novo < min)) return;
    entrada.value = limpo(novo);
    confirmar();
  });
  entrada.receber = (v) => { atual = Number(v); entrada.value = limpo(v); };
  return entrada;
}
export function baixar(nome, conteudo) {
  const url = typeof conteudo === 'string' ? conteudo : URL.createObjectURL(conteudo);
  h('a', { href: url, download: nome }).click();
  if (typeof conteudo !== 'string') setTimeout(() => URL.revokeObjectURL(url), 1000);
}
export const nomeDeArquivo = (nome) => (nome || 'modelo').replace(/[<>:"/\\|?*]/g, '_');
