// Imagens: gera por prompt com o Nano Banana e salva no projeto escolhido.
const ratios = { '1:1': 'Quadrada', '16:9': 'Paisagem', '9:16': 'Retrato', '21:9': 'Panorâmica' };
const money = value => `US$ ${value.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 3 })}`;

// O front novo passa `owner` (projeto fixo), `draft` (rascunho por projeto) e `confirm` (segundo clique antes de cobrar).
export async function mount(target, { api, post, esc, svg, announce, signal, projects, saved, owner, draft, confirm }) {
  const info = await api('/api/images', { signal });
  const remembered = localStorage.getItem('forge-image-project');
  let project = owner ?? (projects.includes(remembered) ? remembered : '');
  let images = [];
  let chosen = '';
  let references = []; // { nome, mime, data, url }
  let busy = info.gerando;
  let operation = null; // Mesmo pedido, mesmo ID: repetir depois de uma falha de conexão não cobra de novo.

  target.innerHTML = `
    <div class="page-head"><div><h1>Imagens <span class="im-paid">Pago por uso</span></h1><p class="sub">Descreva a imagem, escolha o projeto e gere. O arquivo já fica salvo nele.</p></div></div>
    <p class="im-notice"><strong>Esta aba cobra por uso.</strong> Cada imagem gerada é cobrada na sua conta do Google AI Studio, mesmo que você não goste do resultado. Ver e baixar o que já foi gerado é grátis.
      <a href="https://ai.google.dev/gemini-api/docs/pricing" target="_blank" rel="noreferrer">Tabela de preços</a></p>
    ${info.pronta ? '' : `<p class="im-warning" role="alert">${esc(info.aviso)}</p>`}
    <div class="im-layout">
      <form class="panel im-form">
        <label>Projeto <select name="project" required><option value="">Escolha o projeto</option>
          ${projects.map(id => `<option${id === project ? ' selected' : ''}>${esc(id)}</option>`).join('')}</select></label>
        <label>O que gerar <textarea name="prompt" rows="6" required placeholder="Ex.: ícone de poção vermelha em frasco redondo de vidro, rolha com corda, pixel art, sem texto"></textarea></label>
        <label>Pasta e nome <input name="name" placeholder="Ex.: icones/pocao (opcional)" autocomplete="off"></label>
        <div class="im-pair">
          <label>Proporção <select name="ratio">${info.proporcoes.map(value => `<option value="${value}">${value}${ratios[value] ? ` · ${ratios[value]}` : ''}</option>`).join('')}</select></label>
          <label>Tamanho <select name="size">${Object.keys(info.precos).map(value => `<option>${value}</option>`).join('')}</select></label>
        </div>
        <label class="im-check"><input type="checkbox" name="transparent"> Fundo transparente</label>
        <label>Imagens de referência <input type="file" name="files" accept="image/png,image/jpeg,image/webp" multiple></label>
        <ul class="im-refs" aria-label="Referências escolhidas"></ul>
        <div class="im-cost" role="status"></div>
        <div class="im-confirm" role="alertdialog" aria-label="Confirmar cobrança" hidden></div>
        <button class="btn primary" type="submit"></button>
      </form>
      <div class="im-results">
        <section class="im-stage" aria-live="polite"></section>
        <h2 class="im-title"></h2>
        <div class="grid im-grid"></div>
      </div>
    </div>`;
  const form = target.querySelector('form');
  const field = form.elements;
  const stage = target.querySelector('.im-stage');
  const question = form.querySelector('.im-confirm');
  const written = ['prompt', 'name', 'ratio', 'size', 'transparent'];
  // O ID do pedido fica no rascunho: sair e voltar não transforma uma repetição em outra cobrança.
  const keep = () => draft?.write({ ...Object.fromEntries(written.map(name => [name, field[name].type === 'checkbox' ? field[name].checked : field[name].value])), operation });
  const kept = draft?.read();
  if (kept) {
    for (const name of written) if (name in kept) { if (field[name].type === 'checkbox') field[name].checked = kept[name]; else field[name].value = kept[name]; }
    operation = kept.operation ?? null;
  }
  function unask() { question.hidden = true; form.querySelector('[type=submit]').hidden = false; }
  form.addEventListener('input', () => { unask(); keep(); });

  const estimate = reasoning => info.precos[field.size.value] + reasoning + references.length * info.extras.referencia;

  function drawForm() {
    unask();
    const submit = form.querySelector('[type=submit]');
    submit.disabled = busy || !info.pronta;
    submit.innerHTML = busy ? 'Gerando…' : `${svg('spark')} Gerar imagem · até ${money(estimate(info.extras.raciocinioMaximo))}`;
    form.querySelector('.im-cost').innerHTML = `<span>Estimativa desta imagem</span><strong>${money(estimate(info.extras.raciocinio))} a ${money(estimate(info.extras.raciocinioMaximo)).slice(4)}</strong>
      <small>Tamanho ${esc(field.size.value)}${references.length ? `, ${references.length} ${references.length === 1 ? 'referência' : 'referências'}` : ''} e raciocínio do modelo. Pedido complexo ou com referências costuma ficar perto do valor maior.</small>`;
    form.querySelector('.im-refs').innerHTML = references.map((item, index) =>
      `<li><img src="${esc(item.url)}" alt=""><span>${esc(item.nome)}</span><button type="button" class="btn icon-only" data-drop="${index}" aria-label="Tirar ${esc(item.nome)}">${svg('close')}</button></li>`).join('');
  }

  function drawResults() {
    const image = images.find(item => item.nome === chosen);
    stage.innerHTML = busy ? '<p class="im-wait">Gerando a imagem. Costuma levar menos de um minuto.</p>'
      : image ? `<img src="${esc(image.url)}" alt="${esc(image.prompt || image.nome)}">
        <div class="im-info"><strong>${esc(image.nome)}</strong>${image.prompt ? `<p>${esc(image.prompt)}</p>` : ''}
          ${image.custo_usd == null ? '' : `<small>Custou cerca de ${money(image.custo_usd)}</small>`}
          <div class="actions"><a class="btn" href="${esc(image.url)}&download=1" download>Baixar</a>
          <button type="button" class="btn" data-use>Usar como referência</button>
          ${image.prompt ? '<button type="button" class="btn" data-repeat>Repetir o pedido</button>' : ''}</div></div>`
      : '<p class="im-wait">A imagem gerada aparece aqui.</p>';
    const spent = images.reduce((sum, item) => sum + (item.custo_usd || 0), 0);
    target.querySelector('.im-title').innerHTML = project ? `Geradas em ${esc(project)}${spent ? ` <small>· as imagens abaixo custaram cerca de ${money(spent)}</small>` : ''}` : '';
    target.querySelector('.im-grid').innerHTML = images.map(item => `<button type="button" class="asset" data-image="${esc(item.nome)}" aria-pressed="${item.nome === chosen}">
      <div class="thumb"><img loading="lazy" alt="" src="${esc(item.url)}"></div><div class="asset-info"><strong>${esc(item.nome)}</strong></div></button>`).join('')
      || (project ? '<p class="empty">Nenhuma imagem gerada neste projeto ainda.</p>' : '');
  }

  async function load(select) {
    const asked = project;
    const data = asked ? await api('/api/images?' + new URLSearchParams({ project: asked }), { signal }) : { imagens: [] };
    if (signal.aborted || asked !== project) return;
    images = data.imagens;
    chosen = images.some(item => item.nome === select) ? select : images[0]?.nome || '';
    drawResults();
    return data;
  }

  const readFile = (blob, nome) => new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error(`Não foi possível ler ${nome}.`));
    reader.onload = () => resolve({ nome, mime: blob.type, data: reader.result.split(',')[1], url: reader.result });
    reader.readAsDataURL(blob);
  });
  async function addReferences(files) {
    for (const { blob, nome } of files) {
      if (!['image/png', 'image/jpeg', 'image/webp'].includes(blob.type)) announce(`${nome}: use PNG, JPG ou WebP.`);
      else if (references.length >= 14) { announce('São até 14 referências.'); break; }
      else if (references.reduce((sum, item) => sum + item.data.length, 0) + blob.size * 4 / 3 > 40e6) { announce('As referências somam mais de 30 MB.'); break; }
      else references.push(await readFile(blob, nome));
    }
    drawForm();
  }

  form.addEventListener('change', async event => {
    try {
      if (event.target === field.project) {
        project = field.project.value;
        localStorage.setItem('forge-image-project', project);
        images = []; chosen = '';
        drawResults();
        await load();
      } else if (event.target === field.files) {
        const files = [...field.files.files].map(blob => ({ blob, nome: blob.name }));
        field.files.value = '';
        await addReferences(files);
      } else drawForm();
    } catch (error) { if (!signal.aborted) announce(error.message); }
  });

  form.addEventListener('submit', event => {
    event.preventDefault();
    if (busy) return;
    if (!confirm) return generate();
    question.innerHTML = `<p>Gerar 1 imagem em <strong>${esc(project)}</strong> cobra até <strong>${money(estimate(info.extras.raciocinioMaximo))}</strong> na sua conta do Google.</p>
      <button type="button" class="btn" data-cancel>Cancelar</button><button type="button" class="btn primary" data-confirm>Confirmar e gerar</button>`;
    question.hidden = false;
    form.querySelector('[type=submit]').hidden = true;
    question.querySelector('[data-cancel]').focus();
  });
  const release = id => `<button type="button" class="btn" data-release="${esc(id)}">Já conferi a conta, liberar</button>`;
  async function generate() {
    if (busy) return;
    busy = true;
    drawForm(); drawResults();
    const destination = project;
    const request = { jogo: destination, prompt: field.prompt.value, nome: field.name.value, tamanho: field.size.value,
      proporcao: field.ratio.value, transparente: field.transparent.checked, imagens: references.map(({ nome, mime, data }) => ({ nome, mime, data })) };
    const key = JSON.stringify(request);
    if (operation?.key !== key) operation = { key, id: crypto.randomUUID() };
    keep();
    let failure = null;
    try {
      const done = await post('/api/images', { ...request, operationId: operation.id, maximo_usd: Number(estimate(info.extras.raciocinioMaximo).toFixed(4)) });
      operation = null;
      announce(`${done.nome} salva em ${destination}.${done.custo_usd == null ? '' : ` Custou cerca de ${money(done.custo_usd)}.`}`);
      saved();
      busy = false;
      if (project === destination && !signal.aborted) await load(done.nome);
    } catch (error) {
      failure = error;
      // Só um pedido encerrado de verdade ganha ID novo na próxima tentativa.
      if (error.status && !['UNCERTAIN', 'BUSY'].includes(error.code)) operation = null;
      if (error.code === 'UNCERTAIN') operation = { ...operation, uncertain: failure.operationId };
    }
    busy = false;
    keep();
    if (signal.aborted) return;
    drawForm(); drawResults();
    if (failure) stage.innerHTML = `<p class="im-warning" role="alert">${esc(failure.message)}</p>${failure.code === 'UNCERTAIN' ? release(failure.operationId) : ''}`;
  }

  target.addEventListener('click', async event => {
    const button = event.target.closest('button');
    if (!button) return;
    const image = images.find(item => item.nome === chosen);
    if ('confirm' in button.dataset) generate();
    else if ('cancel' in button.dataset) { unask(); form.querySelector('[type=submit]').focus(); }
    else if (button.dataset.release) {
      try {
        await post('/api/images/release', { operationId: button.dataset.release });
        operation = null;
        keep();
        announce('Pedido liberado. Gerar de novo cobra outra imagem.');
        drawResults();
      } catch (error) { announce(error.message); }
    } else if (button.dataset.image) { chosen = button.dataset.image; drawResults(); }
    else if (button.dataset.drop) { references.splice(Number(button.dataset.drop), 1); drawForm(); }
    else if ('use' in button.dataset) {
      try { await addReferences([{ blob: await (await fetch(image.url)).blob(), nome: `${image.nome.split('/').at(-1)}.png` }]); }
      catch (error) { announce(error.message); }
    } else if ('repeat' in button.dataset) {
      field.prompt.value = image.prompt;
      field.name.value = image.nome;
      field.ratio.value = image.proporcao || '1:1';
      field.size.value = image.tamanho || '1K';
      field.transparent.checked = !!image.transparente;
      drawForm();
      field.prompt.focus();
    }
  });

  drawForm();
  drawResults();
  await load();
  if (operation?.uncertain) stage.innerHTML = `<p class="im-warning" role="alert">Um pedido anterior ficou sem resposta e pode ter sido cobrado. Confira a conta antes de repetir.</p>${release(operation.uncertain)}`;
  // Uma geração pedida antes de sair da aba continua no servidor: espera e mostra.
  while (busy && !signal.aborted) {
    await new Promise(resolve => setTimeout(resolve, 2500));
    if (signal.aborted) return;
    const state = await api('/api/images', { signal }).catch(() => null);
    if (state && !state.gerando) { busy = false; drawForm(); await load(); drawResults(); }
  }
}
