// Leitura de imagem, TGA e quadros. Usada pelo palco 2D, pela prévia da Biblioteca e pelas miniaturas.

// TGA sem compressão e em cor cheia, o formato das folhas de efeito do acervo.
export async function lerTga(url, signal) {
  const resposta = await fetch(url, { signal });
  if (!resposta.ok) throw new Error('Não foi possível abrir a imagem.');
  const bytes = new Uint8Array(await resposta.arrayBuffer()), cabeca = new DataView(bytes.buffer);
  if (bytes.length < 18 || bytes[1] || bytes[2] !== 2 || ![24, 32].includes(bytes[16])) throw new Error('Este TGA não tem prévia neste formato.');
  const largura = cabeca.getUint16(12, true), altura = cabeca.getUint16(14, true), passo = bytes[16] / 8, inicio = 18 + bytes[0];
  if (!largura || !altura || largura * altura > 16 * 1024 * 1024 || inicio + largura * altura * passo > bytes.length) throw new Error('Dimensões ou dados do TGA inválidos.');
  const tela = Object.assign(document.createElement('canvas'), { width: largura, height: altura });
  const contexto = tela.getContext('2d'), imagem = contexto.createImageData(largura, altura);
  for (let y = 0; y < altura; y++) {
    const linha = bytes[17] & 32 ? y : altura - 1 - y;
    for (let x = 0; x < largura; x++) {
      const de = inicio + (linha * largura + (bytes[17] & 16 ? largura - 1 - x : x)) * passo, para = (y * largura + x) * 4;
      imagem.data[para] = bytes[de + 2];
      imagem.data[para + 1] = bytes[de + 1];
      imagem.data[para + 2] = bytes[de];
      imagem.data[para + 3] = passo === 4 ? bytes[de + 3] : 255;
    }
  }
  contexto.putImageData(imagem, 0, 0);
  return tela;
}
const versao = (f) => f.url + '?v=' + f.mtime;
async function lerImagem(f, signal) {
  if (f.preview === 'tga') return lerTga(versao(f), signal);
  const imagem = new Image();
  imagem.src = versao(f);
  await imagem.decode();
  return imagem;
}
// Quadros numerados de fumaça formam uma sequência.
export function sequenciaDe(file, entries) {
  const tronco = (f) => (f.category === 'Smokes' ? f.path.match(/^(.*?)(\d{2,3})\.png$/i)?.[1] : undefined), meu = tronco(file);
  if (!meu) return [];
  const todos = entries.filter((f) => tronco(f) === meu).sort((a, b) => a.path.localeCompare(b.path, undefined, { numeric: true }));
  return todos.length > 1 && todos.length <= 100 ? todos : [];
}
// O gerador grava um JSON com os quadros ao lado da folha exportada.
async function folhaGravada(file, entries, signal) {
  const json = entries.find((e) => e.path === file.path.replace(/\.\w+$/, '.json'));
  if (!json || !/\/2d\/assets\//.test(json.path) || json.size > 2e6) return null;
  const dados = await fetch(versao(json), { signal }).then((r) => r.json()).catch(() => null);
  const quadros = Object.entries(dados?.frames || {}).map(([nome, q]) => ({ nome, x: q.x, y: q.y, w: q.width, h: q.height })).filter((q) => [q.x, q.y, q.w, q.h].every(Number.isFinite) && q.w > 0 && q.h > 0);
  return quadros.length ? { quadros, fps: Number(dados.meta?.fps) || 0, animacoes: dados.meta?.animations, montada: ['grid', 'compact'].includes(dados.meta?.mode) } : null;
}
export function recortar(imagem, colunas, linhas) {
  // Folha com colunas que não dividem a largura veio com sobra até a próxima potência de dois.
  const w = imagem.width / (imagem.width % colunas === 0 ? colunas : 2 ** Math.ceil(Math.log2(colunas))), h = imagem.height / linhas;
  return Array.from({ length: colunas * linhas }, (_, i) => ({ imagem, x: (i % colunas) * w, y: Math.floor(i / colunas) * h, w, h }));
}
export async function abrirImagem(file, entries, signal) {
  const serie = sequenciaDe(file, entries);
  if (serie.length) {
    const imagens = await Promise.all(serie.map((f) => lerImagem(f, signal)));
    return { folha: imagens[serie.indexOf(file)], tipo: 'sequencia', quadros: imagens.map((imagem, i) => ({ imagem, x: 0, y: 0, w: imagem.width, h: imagem.height, nome: serie[i].name })), fps: 12 };
  }
  const [folha, gravada] = await Promise.all([lerImagem(file, signal), folhaGravada(file, entries, signal)]);
  if (gravada) return { folha, tipo: gravada.montada ? 'montagem' : 'tira', quadros: gravada.quadros.map((q) => ({ ...q, imagem: folha })), fps: gravada.fps || 12, animacoes: gravada.animacoes };
  if (file.columns * file.rows > 1) return { folha, tipo: 'atlas', colunas: file.columns, linhas: file.rows, quadros: recortar(folha, file.columns, file.rows), fps: 12 };
  return { folha, tipo: 'imagem', quadros: [], fps: 12 };
}
