#!/usr/bin/env node
// Forja de vídeo: edição descrita em dados (edicao.json ou edicao.mjs), imagem no Remotion, cortes, cor e som no FFmpeg.
import { execFile, spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { createReadStream, existsSync, mkdirSync, readFileSync, renameSync, statSync, writeFileSync, rmSync } from 'node:fs';
import { createServer } from 'node:http';
import { availableParallelism, tmpdir } from 'node:os';
import { basename, dirname, extname, isAbsolute, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { promisify } from 'node:util';

const roda = promisify(execFile), aqui = import.meta.dirname, G = { maxBuffer: 1e9 };
const [acao, ...args] = process.argv.slice(2), op = {}, livres = [];
for (let i = 0; i < args.length; i++) {
  if (!args[i].startsWith('--')) livres.push(args[i]);
  else { const k = args[i].slice(2); op[k] = args[i + 1] && !args[i + 1].startsWith('--') ? args[++i] : true; }
}
const sair = (m) => { console.error(m); process.exit(2); };
const uso = `Uso, em segundos:
  montar <edicao.json|.mjs> [--rascunho] [--de 12 --ate 20] [--saida video.mp4]   monta o vídeo; só refaz o que mudou
  som <edicao>                                                  refaz só a mistura e troca o som do vídeo montado
  quadro <edicao> <segundo> [segundo...] [--saida pasta]        PNG de instantes da edição, sem montar tudo
  falas <voz.mp3> <de> <ate> "texto dito"                       quando cada palavra é dita, pelas pausas
  folha <video> <saida.jpg> [--de 0 --ate 10 --passo 0.25]      folha de quadros com o tempo escrito
  conferir <video> [--edicao edicao]                            piscadas, telas pretas, imagem parada, volume e duração`;
const emParalelo = async (lista, n, f) => { const fila = lista.map((x, i) => [x, i]), out = []; await Promise.all(Array.from({ length: Math.min(n, fila.length) }, async () => { while (fila.length) { const [x, i] = fila.shift(); out[i] = await f(x, i); } })); return out; };
const sha = (o) => createHash('sha1').update(typeof o === 'string' ? o : JSON.stringify(o)).digest('hex').slice(0, 14);
const marca = (a) => { const s = statSync(a); return `${a}|${s.size}|${s.mtimeMs}`; };

async function abrir(arq) {
  const p = resolve(arq ?? sair(uso)); if (!existsSync(p)) sair(`Não achei ${p}`);
  const e = extname(p) === '.mjs' ? (await import(pathToFileURL(p) + '?' + Date.now())).default : JSON.parse(readFileSync(p, 'utf8'));
  const base = dirname(p), cam = (a) => (isAbsolute(a) ? a : resolve(base, a));
  e.largura ??= 1920; e.altura ??= 1080; e.fps ??= 60;
  for (const k of ['planos', 'efeitos', 'textos', 'imagens', 'vozes', 'sons']) e[k] ??= [];
  // Sem "t", o plano começa onde o anterior acabou.
  let t = 0; for (const pl of e.planos) { pl.t ??= t; t = pl.t + pl.dura; if (pl.video) pl.video = cam(pl.video); }
  e.dura ??= t;
  e.fontes = Object.fromEntries(Object.entries({ titulo: 'C:/Windows/Fonts/seguibl.ttf', legenda: 'C:/Windows/Fonts/seguibl.ttf', ...e.fontes }).map(([k, a]) => [k, cam(a)]));
  for (const x of e.imagens) x.arquivo = cam(x.arquivo);
  for (const x of [...e.vozes, ...e.sons, ...(e.musica ? [e.musica] : [])]) x.arquivo = cam(x.arquivo);
  const faltam = [...e.planos.map((x) => x.video), ...[...e.imagens, ...e.vozes, ...e.sons, e.musica].map((x) => x?.arquivo), ...Object.values(e.fontes)].filter((a) => a && !existsSync(a));
  if (faltam.length) sair('Faltam arquivos:\n' + [...new Set(faltam)].join('\n'));
  for (let i = 1; i < e.planos.length; i++) { const d = e.planos[i].t - e.planos[i - 1].t - e.planos[i - 1].dura; if (Math.abs(d) > .5 / e.fps) sair(`Entre os planos ${i - 1} e ${i} há ${d.toFixed(3)} s de ${d > 0 ? 'vazio' : 'sobreposição'}`); }
  return { e, base, saida: resolve(op.saida ?? join(base, 'saida', (e.nome ?? basename(p, extname(p))) + (op.rascunho ? '_rascunho' : '') + '.mp4')), cache: join(tmpdir(), 'forja-video', sha(p)) };
}

/** Quando cada palavra é dita: acha os trechos com voz e reparte as palavras neles pelo tamanho. "|" no texto marca uma pausa. */
async function falas(arq, de, ate, texto) {
  const { stderr } = await roda('ffmpeg', ['-hide_banner', '-ss', String(de), '-t', String(ate - de), '-i', arq, '-af', 'silencedetect=n=-36dB:d=0.13', '-f', 'null', '-'], G);
  const cortes = [...stderr.matchAll(/silence_(start|end): (-?[\d.]+)/g)].map((m) => [m[1], +m[2]]);
  const falado = []; let ini = 0, dentro = true;
  for (const [q, t] of cortes) if (q === 'start') { if (dentro && t - ini > .05) falado.push([ini, t]); dentro = false; } else { ini = t; dentro = true; }
  if (dentro && ate - de - ini > .05) falado.push([ini, ate - de]);
  if (!falado.length) falado.push([0, ate - de]);
  const frases = texto.split('|').map((f) => f.trim().split(/\s+/)), peso = (p) => p.replace(/[^\p{L}\p{N}]/gu, '').length + 1.4;
  const espalha = (palavras, blocos) => {
    const total = blocos.reduce((s, b) => s + b[1] - b[0], 0), soma = palavras.reduce((s, p) => s + peso(p), 0); let a = 0;
    const no = (x) => { for (const b of blocos) { const d = b[1] - b[0]; if (x <= d + 1e-6) return b[0] + x; x -= d; } return blocos.at(-1)[1]; };
    return palavras.map((p) => { const i = a / soma * total; a += peso(p); return { texto: p, de: +(no(i + 1e-4)).toFixed(3), ate: +no(a / soma * total).toFixed(3) }; });
  };
  if (frases.length === 1) return espalha(frases[0], falado);
  // Com "|", as maiores pausas separam as frases.
  const vaos = falado.slice(1).map((b, i) => [b[0] - falado[i][1], i + 1]).sort((a, b) => b[0] - a[0]).slice(0, frases.length - 1).map((v) => v[1]).sort((a, b) => a - b);
  if (vaos.length < frases.length - 1) return espalha(frases.flat(), falado);
  return frases.flatMap((f, i) => espalha(f, falado.slice(i ? vaos[i - 1] : 0, vaos[i] ?? falado.length)));
}

async function preparar({ e, cache }) {
  mkdirSync(cache, { recursive: true });
  // Cada plano vira um arquivo curto, já cortado, colorido e no quadro certo. O Remotion abre só isso.
  await emParalelo(e.planos.filter((p) => p.video), 4, async (p) => {
    const v = p.velocidade ?? 1, f = [v !== 1 && `setpts=(PTS-STARTPTS)/${v}`, `fps=${e.fps}`, `scale=${e.largura}:${e.altura}:flags=lanczos`, p.filtro, 'tpad=stop_mode=clone:stop_duration=2', 'format=yuv420p'].filter(Boolean).join(',');
    const n = Math.round((p.t + p.dura) * e.fps) - Math.round(p.t * e.fps) + 2, out = join(cache, `plano_${sha([marca(p.video), p.de, n, f])}.mp4`); p.arquivo = out;
    if (existsSync(out)) return;
    await roda('ffmpeg', ['-v', 'error', '-y', '-ss', String(p.de ?? 0), '-i', p.video, '-vf', f, '-frames:v', String(n), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-g', '12', '-bf', '0', '-f', 'mp4', out + '.tmp'], G);
    renameSync(out + '.tmp', out);
  });
  // Cada frase separada por "|" vira uma legenda própria.
  e.legendas = (await Promise.all(e.vozes.filter((v) => v.texto).map(async (v) => {
    const todas = (await falas(v.arquivo, v.de, v.ate, v.texto)).map((p) => ({ texto: p.texto, de: +(p.de + v.t).toFixed(3), ate: +(p.ate + v.t).toFixed(3) }));
    let n = 0;
    return v.texto.split('|').map((f) => { const palavras = todas.slice(n, n += f.trim().split(/\s+/).length); return { quem: v.quem ?? '', cor: v.cor ?? '#ffcf5a', sussurro: v.sussurro, sobe: v.sobe, de: palavras[0].de - .05, ate: palavras.at(-1).ate + (v.sobra ?? .45), palavras }; });
  }))).flat().sort((a, b) => a.de - b.de);
  e.legendas.forEach((l, i) => { const p = e.legendas[i + 1]; if (p) l.ate = Math.min(l.ate, p.de); });
}

function servir(e) {
  const pode = new Set([...e.planos.map((p) => p.arquivo), ...e.imagens.map((x) => x.arquivo), ...Object.values(e.fontes)].filter(Boolean).map((a) => resolve(a)));
  const s = createServer((req, res) => {
    const a = resolve(decodeURIComponent(req.url.slice(1).split('?')[0]));
    if (!pode.has(a)) return res.writeHead(404).end();
    const { size } = statSync(a), m = /bytes=(\d+)-(\d*)/.exec(req.headers.range ?? ''), i = m ? +m[1] : 0, f = m?.[2] ? +m[2] : size - 1;
    res.writeHead(m ? 206 : 200, { 'access-control-allow-origin': '*', 'accept-ranges': 'bytes', 'content-length': f - i + 1, 'content-type': { '.mp4': 'video/mp4', '.png': 'image/png', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.otf': 'font/otf', '.jpg': 'image/jpeg' }[extname(a).toLowerCase()] ?? 'application/octet-stream', ...(m ? { 'content-range': `bytes ${i}-${f}/${size}` } : {}) });
    if (req.method === 'HEAD') return res.end();
    createReadStream(a, { start: i, end: f }).on('error', () => res.destroy()).pipe(res);
  });
  return new Promise((ok) => s.listen(0, '127.0.0.1', () => ok(s)));
}

async function remotion(e) {
  const { bundle } = await import('@remotion/bundler'), r = await import('@remotion/renderer');
  const fontes = ['index.ts', 'tipos.ts', 'Raiz.tsx', 'Video.tsx', 'Textos.tsx', 'Legendas.tsx'].map((f) => readFileSync(join(aqui, 'src', f), 'utf8')).join('');
  const pasta = join(tmpdir(), 'forja-video', 'pacote_' + sha(fontes));
  if (!existsSync(join(pasta, 'index.html'))) await bundle({ entryPoint: join(aqui, 'src/index.ts'), outDir: pasta });
  process.chdir(aqui); // o navegador fica guardado em forja-video, qualquer que seja a pasta de onde o comando roda
  await r.ensureBrowser();
  const s = await servir(e); e.servidor = `http://127.0.0.1:${s.address().port}`;
  const inputProps = { ...e, vozes: undefined, sons: undefined, musica: undefined };
  const composition = await r.selectComposition({ serveUrl: pasta, id: 'edicao', inputProps });
  return { r, s, pasta, inputProps, composition, versao: sha(fontes) };
}

/** Som: música abaixa quando alguém fala; vozes niveladas; efeitos por cima. */
async function mixar({ e, cache }, out) {
  const ent = [], fl = [], fx = [], vz = []; let n = 0;
  const poe = (x, de, dura, em, vol, lista, extra = '') => {
    ent.push('-ss', String(de), '-t', dura.toFixed(3), '-i', x);
    fl.push(`[${n}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS${extra},afade=in:d=0.01,afade=out:st=${Math.max(0, dura - .08).toFixed(3)}:d=0.08,volume=${vol},adelay=${Math.round(em * 1000)}:all=1[a${n}]`); lista.push(`[a${n++}]`);
  };
  for (const p of e.planos) if (p.volume && p.video) poe(p.video, p.de ?? 0, p.dura * (p.velocidade ?? 1), p.t, p.volume, fx, (p.velocidade ?? 1) !== 1 ? `,atempo=${p.velocidade}` : '');
  const mede = new Map(); await emParalelo([...new Set(e.sons.map((s) => s.arquivo))], 8, async (a) => mede.set(a, +(await roda('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a])).stdout));
  for (const s of e.sons) { const tom = s.tom ? `,asetrate=48000*${2 ** (s.tom / 12)},aresample=48000` : ''; poe(s.arquivo, s.de ?? 0, Math.min(s.dura ?? 99, mede.get(s.arquivo) - (s.de ?? 0), e.dura - s.t), s.t, s.volume ?? 1, fx, tom + (s.entra ? `,afade=in:d=${s.entra}` : '') + (s.pan ? `,stereobalance=balance_in=${s.pan}`.replace('stereobalance', 'stereotools') : '')); }
  for (const v of e.vozes) poe(v.arquivo, v.de, v.ate - v.de, v.t, v.volume ?? 1, vz, `,highpass=f=70,loudnorm=I=${v.sussurro ? -20 : -16}:TP=-2:LRA=7,aresample=48000`);
  // O amix começa a contar no primeiro som que chega. O silêncio desde o zero segura a faixa no lugar.
  const T = e.dura, mudo = (nome) => { fl.push(`anullsrc=r=48000:cl=stereo:d=${T}[z_${nome}]`); return `[z_${nome}]`; };
  const junta = (l, nome, fim) => fl.push(l.length ? `${mudo(nome)}${l.join('')}amix=inputs=${l.length + 1}:normalize=0:duration=longest,apad=whole_dur=${T},atrim=0:${T}${fim}[${nome}]` : `anullsrc=r=48000:cl=stereo:d=${T}${fim}[${nome}]`);
  junta(fx, 'fx', ',alimiter=limit=0.75'); junta(vz, 'vv', ''); fl.push('[vv]asplit=4[v][v2][k1][k2]');
  if (e.musica) { ent.push('-i', e.musica.arquivo); fl.push(`[${n}:a]aresample=48000,aformat=channel_layouts=stereo,adelay=${Math.round((e.musica.t ?? 0) * 1000)}:all=1,volume=${e.musica.volume ?? .9}[m1]`); junta(['[m1]'], 'm0', ''); } else fl.push(`anullsrc=r=48000:cl=stereo:d=${T}[m0]`);
  fl.push('[m0][k1]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=280,asplit[m][m2]', '[fx][k2]sidechaincompress=threshold=0.05:ratio=2.5:attack=8:release=180,asplit[f][f2]',
    `[v][m][f]amix=inputs=3:normalize=0,atrim=0:${T},alimiter=limit=0.89:level=disabled,aresample=48000[mix]`);
  const faixas = join(cache, 'faixas'); mkdirSync(faixas, { recursive: true });
  const bruto = join(faixas, 'mix.wav'), grafo = join(faixas, 'grafo.txt'); writeFileSync(grafo, fl.join(';\n'));
  await roda('ffmpeg', ['-v', 'error', '-y', ...ent, '-/filter_complex', grafo, '-map', '[mix]', bruto, ...['voz', 'musica', 'efeitos'].flatMap((x, i) => ['-map', `[${'vmf'[i]}2]`, join(faixas, x + '.wav')])], G);
  // Volume final em duas passadas, sem mexer na dinâmica.
  const alvo = e.lufs ?? -15, m = JSON.parse((await roda('ffmpeg', ['-hide_banner', '-i', bruto, '-af', `loudnorm=I=${alvo}:TP=-1.2:LRA=14:print_format=json`, '-f', 'null', '-'], G)).stderr.match(/\{[^{}]*"input_i"[^{}]*\}/)[0]);
  await roda('ffmpeg', ['-v', 'error', '-y', '-i', bruto, '-af', `volume=${(alvo - m.input_i).toFixed(2)}dB,alimiter=limit=0.68:level=disabled`, '-ar', '48000', out], G);
}

async function montar() {
  const x = await abrir(livres[0]), { e, cache, saida } = x, t0 = Date.now(), diz = (m) => console.log(`${((Date.now() - t0) / 1000).toFixed(0)} s  ${m}`);
  await preparar(x); diz(`${e.planos.length} planos cortados`);
  const som = join(cache, 'som.wav'), comSom = mixar(x, som).then(() => diz('som misturado'));
  const { r, s, pasta, inputProps, composition, versao } = await remotion(e);
  const de = Math.round((+op.de || 0) * e.fps), ate = Math.min(Math.round((+op.ate || e.dura) * e.fps), composition.durationInFrames);
  // Pedaços fechados nos cortes: muda um plano, só o pedaço dele é refeito.
  const cortes = [...new Set([de, ...e.planos.map((p) => Math.round(p.t * e.fps)).filter((q) => q > de && q < ate), ate])], ped = [];
  for (let i = 0; i < cortes.length - 1; i++) ped.push([cortes[i], cortes[i + 1]]);
  const vale = (a, b, y, d) => y / 1 < b / e.fps + .001 && y + d > a / e.fps - .001;
  let feito = 0, novos = 0; const total = Math.max(1, availableParallelism() - 4), juntos = 3, escala = op.rascunho ? .5 : 1;
  const arqs = await emParalelo(ped, juntos, async ([a, b]) => {
    const i = e.planos.findIndex((p) => Math.round((p.t + p.dura) * e.fps) > a);
    const chave = sha([versao, escala, a, b, i, e.fontes, e.largura, e.planos.slice(i, i + 2).map(({ volume, ...p }) => p), e.efeitos.filter((f) => vale(a, b, f.t, f.dura ?? .5)), e.textos.filter((f) => vale(a, b, f.t, f.dura)), e.imagens.filter((f) => vale(a, b, f.t, f.dura)), e.legendas.filter((l) => vale(a, b, l.de, l.ate - l.de))]);
    const out = join(cache, `pedaco_${chave}.mp4`);
    if (!existsSync(out)) {
      novos++;
      await r.renderMedia({ serveUrl: pasta, composition, inputProps, codec: 'h264', crf: op.rascunho ? 23 : 13, x264Preset: 'veryfast', pixelFormat: 'yuv420p', imageFormat: 'jpeg', jpegQuality: op.rascunho ? 80 : 96, scale: escala, muted: true, frameRange: [a, b - 1], concurrency: Math.max(1, Math.floor(total / juntos)), outputLocation: out + '.tmp.mp4', logLevel: 'error', offthreadVideoCacheSizeInBytes: 6e8 });
      renameSync(out + '.tmp.mp4', out);
    }
    if (++feito % 5 === 0 || feito === ped.length) diz(`${feito} de ${ped.length} pedaços`);
    return out;
  });
  s.close(); await comSom;
  const lista = join(cache, 'lista.txt'); writeFileSync(lista, arqs.map((a) => `file '${a.replaceAll('\\', '/')}'`).join('\n'));
  mkdirSync(dirname(saida), { recursive: true });
  await roda('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-ss', String(de / e.fps), '-i', som, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'fast', '-crf', op.rascunho ? '26' : '19', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-r', String(e.fps), '-c:a', 'aac', '-b:a', '320k', '-t', ((ate - de) / e.fps).toFixed(4), '-movflags', '+faststart', saida], G);
  diz(`${novos} pedaços refeitos. ${saida}`);
}

async function som() {
  const x = await abrir(livres[0]); if (!existsSync(x.saida)) sair('Monte o vídeo primeiro.');
  const w = join(x.cache, 'som.wav'); mkdirSync(x.cache, { recursive: true }); await mixar(x, w);
  const tmp = x.saida.replace(/\.mp4$/, '.tmp.mp4'); await roda('ffmpeg', ['-v', 'error', '-y', '-i', x.saida, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-shortest', '-movflags', '+faststart', tmp], G);
  renameSync(tmp, x.saida); console.log(x.saida);
}

async function quadro() {
  const x = await abrir(livres[0]), { e } = x, pasta = resolve(op.saida ?? join(x.base, 'saida/quadros')); mkdirSync(pasta, { recursive: true });
  await preparar(x); const c = await remotion(e);
  await emParalelo(livres.slice(1).map(Number), 4, async (t) => { const out = join(pasta, `t${t.toFixed(2)}.png`); await c.r.renderStill({ serveUrl: c.pasta, composition: c.composition, inputProps: c.inputProps, frame: Math.min(Math.round(t * e.fps), c.composition.durationInFrames - 1), output: out, scale: +(op.escala ?? .5), logLevel: 'error' }); console.log(out); });
  c.s.close();
}

async function folha() {
  const [v, out] = livres; if (!out) sair(uso);
  const de = +(op.de ?? 0), passo = +(op.passo ?? .5), dura = +(await roda('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v])).stdout, ate = +(op.ate ?? dura), n = Math.ceil((ate - de) / passo), col = +(op.colunas ?? Math.min(6, Math.ceil(Math.sqrt(n))));
  await roda('ffmpeg', ['-v', 'error', '-y', '-ss', String(de), '-t', String(ate - de), '-copyts', '-i', v, '-vf', `fps=1/${passo}:round=up:start_time=${de},scale=${op.largura ?? 480}:-2,drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='%{pts\\:flt}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=${col}x${Math.ceil(n / col)}`, '-frames:v', '1', '-q:v', '3', out], G);
  console.log(`${n} quadros em ${out}`);
}

async function conferir() {
  const v = resolve(livres[0] ?? sair(uso)); if (!existsSync(v)) sair(`Não achei ${v}`);
  const cortes = op.edicao ? (await abrir(op.edicao)).e.planos.map((p) => p.t) : [], perto = (t) => cortes.some((c) => Math.abs(c - t) < .3);
  const [luz, resto, info] = await Promise.all([
    new Promise((ok, ruim) => { const p = spawn('ffmpeg', ['-v', 'error', '-i', v, '-vf', 'scale=96:54,format=gray', '-f', 'rawvideo', '-']), b = []; p.stdout.on('data', (d) => b.push(d)); p.on('error', ruim); p.on('close', () => ok(Buffer.concat(b))); }),
    roda('ffmpeg', ['-hide_banner', '-i', v, '-vf', 'scale=480:-2,blackdetect=d=0.2:pix_th=0.06,freezedetect=n=0.0006:d=0.6', '-af', 'ebur128=peak=true', '-f', 'null', '-'], G),
    roda('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_type,width,height,avg_frame_rate,duration', '-of', 'json', v])]);
  const st = JSON.parse(info.stdout).streams, vd = st.find((s) => s.codec_type === 'video'), [a, b] = vd.avg_frame_rate.split('/'), fps = a / b, N = 96 * 54, q = Math.floor(luz.length / N);
  console.log(`${vd.width}x${vd.height}, ${fps.toFixed(2)} quadros por segundo, ${(q / fps).toFixed(2)} s`);
  // Piscada: um pedaço da tela muda num quadro e volta no seguinte.
  const pisca = [];
  for (let i = 1; i < q - 1; i++) { let c = 0; for (let k = 0; k < N; k++) { const x = luz[(i - 1) * N + k], y = luz[i * N + k], z = luz[(i + 1) * N + k]; if (Math.abs(y - x) > 38 && Math.abs(y - z) > 38 && Math.abs(x - z) < 14) c++; } if (c / N > .006) pisca.push([i / fps, c / N]); }
  const grupos = []; for (const [t, f] of pisca) { const g = grupos.at(-1); if (g && t - g.ate < .35) { g.ate = t; g.n++; g.f = Math.max(g.f, f); } else grupos.push({ de: t, ate: t, n: 1, f }); }
  console.log(grupos.length ? 'Piscadas (olhe na folha):' : 'Nenhuma piscada de um quadro.'); for (const g of grupos) console.log(`  ${g.de.toFixed(2)} a ${g.ate.toFixed(2)} s, ${g.n} quadros, até ${(g.f * 100).toFixed(1)}% da tela${perto(g.de) ? ', perto de um corte' : ''}`);
  for (const m of resto.stderr.matchAll(/black_start:([\d.]+) black_end:([\d.]+)/g)) console.log(`Tela preta de ${(+m[1]).toFixed(2)} a ${(+m[2]).toFixed(2)} s`);
  const f0 = [...resto.stderr.matchAll(/freeze_start: ([\d.]+)/g)], f1 = [...resto.stderr.matchAll(/freeze_end: ([\d.]+)/g)]; f0.forEach((m, i) => console.log(`Imagem parada de ${(+m[1]).toFixed(2)} a ${f1[i] ? (+f1[i][1]).toFixed(2) : 'o fim'} s`));
  const fim = resto.stderr.slice(resto.stderr.lastIndexOf('Summary')); console.log(`Volume ${fim.match(/I:\s+(-?[\d.]+)/)?.[1]} LUFS, pico ${fim.match(/Peak:\s+(-?[\d.]+)/)?.[1]} dBFS`);
}

const acoes = { montar, som, quadro, folha, conferir, falas: async () => { const [a, d, f, ...t] = livres; if (!t.length) sair(uso); console.log(JSON.stringify(await falas(resolve(a), +d, +f, t.join(' ')), null, 1)); } };
if (!acoes[acao]) { console.log(uso); process.exit(acao && acao !== '--help' ? 2 : 0); }
try { await acoes[acao](); process.exit(0); } catch (e) { console.error(String(e.stderr || e.stack || e).slice(-3000)); process.exit(1); }
