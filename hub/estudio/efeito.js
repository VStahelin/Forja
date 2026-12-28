// Palco e inspetor dos efeitos do Godot. A gravação mostra o resultado do Godot. A órbita é uma aproximação em 3D.
import { h, bloco, botao, ficha, chave, escolha, segmentos, segundos } from './ui.js';
import { loadPreviewRuntime } from './model.js';

const numbers = value => (value?.match(/[-+]?\d*\.?\d+(?:e[-+]?\d+)?/gi) || []).map(Number);
const vector = (value, fallback) => value ? numbers(value.replace(/^\w+\(/, '')) : fallback;
const ref = value => /(?:ExtResource|SubResource)\("([^"]+)"\)/.exec(value || '')?.[1];
const attr = (line, name) => new RegExp(`\\b${name}="([^"]*)"`).exec(line)?.[1];
const bounded = (number, min, max) => Math.max(min, Math.min(max, number));

export function parseFxScene(source) {
  const resources = new Map(), external = new Map(), nodes = [];
  let current;
  for (const raw of source.split(/\r?\n/)) {
    const line = raw.trim();
    if (line.startsWith('[')) {
      current = { type: attr(line, 'type'), name: attr(line, 'name'), parent: attr(line, 'parent'), fields: {} };
      if (line.startsWith('[ext_resource ')) external.set(attr(line, 'id'), { ...current, path: attr(line, 'path') });
      else if (line.startsWith('[sub_resource ')) resources.set(attr(line, 'id'), current);
      else if (line.startsWith('[node ')) {
        current.instance = ref(/instance=(.+)\]$/.exec(line)?.[1]);
        nodes.push(current);
      } else current = null;
    } else if (current) {
      const equals = line.indexOf(' = ');
      if (equals !== -1) current.fields[line.slice(0, equals)] = line.slice(equals + 3);
    }
  }
  return { nodes, resources, external };
}

function particleSpec(document, node) {
  const { fields } = node;
  const { resources, external } = document;
  const particle = node.type !== 'MeshInstance3D';
  const process = resources.get(ref(fields.process_material))?.fields || {};
  const mesh = resources.get(ref(particle ? fields.draw_pass_1 : fields.mesh));
  const material = resources.get(ref(fields.material_override || mesh?.fields.material))?.fields || {};
  const shader = external.get(ref(material.shader))?.path?.split('/').at(-1) || '';
  const ramp = resources.get(ref(process.color_initial_ramp || process.color_ramp))?.fields.gradient;
  const palette = vector(resources.get(ref(ramp))?.fields.colors, []);
  const color = Object.entries(material).find(([key, value]) => /(?:secondary|tint|emission)_?color/i.test(key) && /^Color\(/.test(value))?.[1]
    || Object.entries(material).find(([key, value]) => /color/i.test(key) && /^Color\(/.test(value))?.[1]
    || process.color;
  const curve = key => {
    const texture = resources.get(ref(process[key]));
    const values = resources.get(ref(texture?.fields.curve))?.fields._data || '';
    return [...values.matchAll(/Vector2\(([^,]+),\s*([^)]+)\)/g)].map(point => [Number(point[1]), Number(point[2])]);
  };
  return {
    name: node.name, particle, shader, type: mesh?.type, mesh: mesh?.fields || {},
    origin: vector(fields.transform, []), position: vector(fields.position, [0, 0, 0]),
    direction: vector(process.direction, [1, 0, 0]), 
    // Só partícula cai. Malha fica parada onde a cena a pôs.
    gravity: particle ? vector(process.gravity, [0, -9.8, 0]) : [0, 0, 0],
    offset: vector(process.emission_shape_offset, [0, 0, 0]), extents: vector(process.emission_box_extents, [1, 1, 1]),
    spread: Number(process.spread ?? 45), shape: Number(process.emission_shape || 0),
    radius: Number(process.emission_sphere_radius || process.emission_ring_radius || 0.4),
    velocity: [Number(process.initial_velocity_min || 0), Number(process.initial_velocity_max || 0)],
    scales: [Number(process.scale_min ?? 1), Number(process.scale_max ?? 1)],
    duration: bounded(Number(fields.lifetime || (particle ? 1 : 2.2)), 0.06, 10),
    amount: particle ? bounded(Number(fields.amount ?? 8), 1, 90) : 1,
    burst: Number(fields.explosiveness ?? (fields.one_shot === 'true' ? 1 : 0)),
    repeat: fields.one_shot !== 'true',
    color: vector(color, palette.length > 4 ? palette.slice(4, 8) : null),
    alpha: curve('alpha_curve'), scale: curve('scale_curve'),
  };
}

function extractFxLayers(document) {
  return document.nodes
    .filter(node => ['GPUParticles3D', 'CPUParticles3D', 'MeshInstance3D'].includes(node.type))
    .map(node => particleSpec(document, node));
}

function curveAt(points, t, fallback) {
  if (!points.length) return fallback;
  const after = points.findIndex(point => point[0] >= t);
  if (after === 0) return points[0][1];
  if (after < 0) return points.at(-1)[1];
  const [a, b] = points.slice(after - 1, after + 1);
  return a[1] + (b[1] - a[1]) * (t - a[0]) / Math.max(0.0001, b[0] - a[0]);
}

function seeded(seed) {
  let value = seed >>> 0;
  return () => {
    value = (Math.imul(value, 1664525) + 1013904223) >>> 0;
    return value / 4294967296;
  };
}

function family(path) {
  if (/electric|lightning|zap/i.test(path)) return '#55d7ff';
  if (/portal|status/i.test(path)) return '#c082ff';
  if (/magic/i.test(path)) return '#76a9ff';
  if (/explosion|muzzle|impact|hit/i.test(path)) return '#ff9b47';
  return '#a9dd9a';
}

function geometryFor(THREE, spec) {
  const number = (key, fallback) => bounded(Number(spec.mesh[key] ?? fallback), 0.01, 45);
  const size = vector(spec.mesh.size, [0.5, 0.5, 0.5]);
  if (/zap\.gdshader/i.test(spec.shader) && spec.type === 'CylinderMesh') {
    const height = number('height', 2);
    const random = seeded(55 + spec.name.length);
    const points = Array.from({ length: 13 }, (_, index) => new THREE.Vector3(
      index === 0 || index === 12 ? 0 : (random() - 0.5) * height * 0.19,
      (index / 12 - 0.5) * height,
      index === 0 || index === 12 ? 0 : (random() - 0.5) * height * 0.16,
    ));
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), 34, number('top_radius', 0.04) * 0.38, 5, false);
  }
  if (/portal|ring|streak|ground_impact/.test(spec.shader) && ['QuadMesh', 'PlaneMesh'].includes(spec.type)) {
    const radius = Math.max(...size.slice(0, 2)) / 2;
    const ring = new THREE.RingGeometry(radius * 0.7, radius, 42);
    if (spec.type === 'PlaneMesh') ring.rotateX(-Math.PI / 2);
    return ring;
  }
  if (spec.type === 'SphereMesh') return new THREE.SphereGeometry(number('radius', 0.48), 12, 10);
  if (spec.type === 'BoxMesh') return new THREE.BoxGeometry(...size);
  if (spec.type === 'PlaneMesh') return new THREE.PlaneGeometry(size[0], size[1]).rotateX(-Math.PI / 2);
  if (spec.type === 'QuadMesh') return new THREE.PlaneGeometry(size[0], size[1]);
  if (spec.type === 'CylinderMesh') return new THREE.CylinderGeometry(number('top_radius', 0.1), number('bottom_radius', 0.13), number('height', 0.7), 9);
  if (spec.type === 'TubeTrailMesh') return new THREE.CylinderGeometry(0.015, number('radius', 0.12), 0.9, 8);
  if (spec.type === 'CapsuleMesh') return new THREE.SphereGeometry(number('radius', 0.3), 10, 8).scale(1, number('height', 1.5), 1);
  return new THREE.IcosahedronGeometry(0.13, 0);
}

function transformFor(THREE, spec) {
  const values = spec.origin;
  if (values.length !== 12) return new THREE.Matrix4().makeTranslation(...spec.position);
  return new THREE.Matrix4().set(values[0], values[3], values[6], values[9],
    values[1], values[4], values[7], values[10], values[2], values[5], values[8], values[11], 0, 0, 0, 1);
}

function coneVelocity(THREE, spec, random) {
  const axis = new THREE.Vector3(...spec.direction).normalize();
  if (!axis.lengthSq()) axis.set(1, 0, 0);
  const radians = spec.spread * Math.PI / 180;
  const y = 1 - random() * (1 - Math.cos(radians));
  const angle = random() * Math.PI * 2;
  const tangent = Math.sqrt(Math.max(0, 1 - y * y));
  const direction = new THREE.Vector3(Math.cos(angle) * tangent, y, Math.sin(angle) * tangent);
  direction.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), axis));
  return direction.multiplyScalar(spec.velocity[0] + random() * (spec.velocity[1] - spec.velocity[0]));
}

function sourceOffset(THREE, spec, random) {
  const source = new THREE.Vector3(...spec.offset);
  if ([1, 2, 3, 6].includes(spec.shape)) {
    const yaw = random() * 2 * Math.PI, y = random() * 2 - 1;
    const size = spec.shape === 1 ? spec.radius * Math.cbrt(random()) : spec.radius;
    const radius = Math.sqrt(1 - y * y) * size;
    if (spec.shape === 3) source.add(new THREE.Vector3(...spec.extents.map(value => (random() * 2 - 1) * value)));
    else source.add(new THREE.Vector3(Math.cos(yaw) * radius, spec.shape === 6 ? 0 : size * y, Math.sin(yaw) * radius));
  }
  return source;
}

function softEdgeMap(THREE) {
  const size = 48;
  const pixels = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const radius = Math.hypot((x + 0.5) * 2 / size - 1, (y + 0.5) * 2 / size - 1);
    pixels.set([255, 255, 255, Math.round(255 * Math.max(0, 1 - radius) ** 1.5)], (y * size + x) * 4);
  }
  const texture = new THREE.DataTexture(pixels, size, size, THREE.RGBAFormat);
  texture.magFilter = THREE.LinearFilter;
  texture.minFilter = THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

const contagem = (camadas) => [['Emissores', camadas.filter((c) => c.particle).length], ['Malhas', camadas.filter((c) => !c.particle).length]];

async function orbita(target, file, signal, avisar) {
  const [THREE, request] = await Promise.all([loadPreviewRuntime(), fetch(file.url, { signal })]);
  if (!request.ok) throw new Error('A cena não pôde ser aberta.');
  const document = parseFxScene(await request.text());
  const specs = extractFxLayers(document).slice(0, 40);
  if (signal.aborted) return;
  if (!specs.length) throw new Error('Esta cena não tem emissores ou malhas locais para visualizar.');
  const scene = new THREE.Scene();
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.setClearColor(0x101824);
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  const camera = new THREE.PerspectiveCamera(48, 1, 0.01, 220);
  const orbit = new THREE.OrbitControls(camera, renderer.domElement);
  orbit.enableDamping = true;
  const grid = new THREE.GridHelper(40, 40, 0x405366, 0x283949);
  scene.add(grid);
  const assets = new Set();
  const soft = softEdgeMap(THREE);
  assets.add(soft);
  const bounds = new THREE.Box3();
  const layers = specs.map((spec, index) => {
    const random = seeded(index * 117 + 26);
    const base = geometryFor(THREE, spec);
    assets.add(base);
    const transform = transformFor(THREE, spec);
    base.computeBoundingBox();
    bounds.union(base.boundingBox.clone().applyMatrix4(transform));
    const parent = new THREE.Group();
    parent.matrixAutoUpdate = false;
    parent.matrix.copy(transform);
    scene.add(parent);
    const color = new THREE.Color(family(file.path));
    if (spec.color) color.setRGB(...spec.color.slice(0, 3).map(value => bounded(value, 0, 1)));
    const members = Array.from({ length: spec.amount }, (_, item) => {
      const billboard = ['PlaneMesh', 'QuadMesh'].includes(spec.type) && !/portal|ring|streak|ground_impact/.test(spec.shader);
      const material = new THREE.MeshBasicMaterial({ color, map: billboard ? soft : null, transparent: true, opacity: 0.8, depthWrite: false,
        side: THREE.DoubleSide, blending: /smoke|dust/i.test(spec.shader) ? THREE.NormalBlending : THREE.AdditiveBlending });
      assets.add(material);
      const mesh = new THREE.Mesh(base, material);
      parent.add(mesh);
      return {
        mesh, initial: sourceOffset(THREE, spec, random), velocity: coneVelocity(THREE, spec, random),
        size: spec.scales[0] + random() * (spec.scales[1] - spec.scales[0]),
        delay: spec.particle ? item / spec.amount * spec.duration * (1 - bounded(spec.burst, 0, 1)) : 0,
        turn: random() * Math.PI * 2, billboard,
      };
    });
    return { spec, members };
  });
  const center = bounds.getCenter(new THREE.Vector3());
  center.y = Math.max(0.25, center.y);
  const dimensions = bounds.getSize(new THREE.Vector3());
  const extent = bounded(Math.max(dimensions.x, dimensions.y, dimensions.z,
    ...specs.map(spec => Math.max(...spec.velocity.map(Math.abs)) * spec.duration * 0.5)), 2.3, 22);
  function recenter() {
    camera.position.copy(center).add(new THREE.Vector3(extent * 0.82, extent * 0.56, extent * 0.96));
    orbit.target.copy(center);
    orbit.update();
  }
  recenter();
  target.replaceChildren(renderer.domElement);
  const resize = new ResizeObserver(() => {
    if (!target.clientHeight || !target.clientWidth) return;
    renderer.setSize(target.clientWidth, target.clientHeight);
    camera.aspect = target.clientWidth / target.clientHeight;
    camera.updateProjectionMatrix();
  });
  resize.observe(target);
  const duration = bounded(Math.max(1.4, ...specs.map(spec => spec.duration * 1.65)), 1.4, 10);
  let time = 0, playing = true, frame, speed = 1, loop = true;
  const clock = new THREE.Clock();
  const position = new THREE.Vector3();
  const update = () => {
    const delta = Math.min(clock.getDelta(), 0.05);
    if (playing) time += delta * speed;
    if (time >= duration) {
      if (loop) time %= duration;
      else { time = duration; playing = false; }
    }
    avisar();
    for (const { spec, members } of layers) for (const item of members) {
      const elapsed = time - item.delay;
      const life = elapsed / spec.duration;
      const progress = spec.repeat && spec.particle ? life % 1 : life;
      item.mesh.visible = !spec.particle || (elapsed >= 0 && progress <= 1);
      if (!item.mesh.visible) continue;
      const age = spec.duration * bounded(progress, 0, 1);
      position.copy(item.initial).addScaledVector(item.velocity, age);
      position.x += spec.gravity[0] * age * age / 2;
      position.y += spec.gravity[1] * age * age / 2;
      position.z += spec.gravity[2] * age * age / 2;
      item.mesh.position.copy(position);
      const scale = spec.particle ? Math.max(0.02, item.size * curveAt(spec.scale, progress, 1)) : 1 + Math.sin(time * 3) * 0.035;
      item.mesh.scale.setScalar(scale);
      if (spec.type === 'QuadMesh' && !/portal/i.test(spec.shader)) item.mesh.quaternion.copy(camera.quaternion);
      else if (/portal|ring/i.test(spec.shader)) item.mesh.rotation.z = time * 0.85;
      else if (spec.particle && spec.type !== 'CylinderMesh' && spec.type !== 'PlaneMesh') item.mesh.rotation.y = item.turn + age;
      const opacity = spec.particle ? curveAt(spec.alpha, progress, 1 - Math.max(0, progress - 0.5) * 1.55) : 0.8;
      const intensity = item.billboard ? 0.72 : /glow/i.test(spec.name) ? 0.28 : 0.86;
      item.mesh.material.opacity = bounded(opacity, 0, 1) * intensity;
    }
    orbit.update();
    renderer.render(scene, camera);
    frame = requestAnimationFrame(update);
  };
  signal.addEventListener('abort', () => {
    cancelAnimationFrame(frame);
    resize.disconnect();
    orbit.dispose();
    for (const asset of assets) asset.dispose();
    grid.geometry.dispose();
    grid.material.dispose();
    renderer.dispose();
  }, { once: true });
  const controle = {
    alternar() { playing = !playing; if (playing && time >= duration) time = 0; },
    reiniciar() { time = 0; playing = true; },
    ir(em) { time = bounded(em, 0, duration); },
    recentrar: recenter,
    velocidade(v) { speed = v; },
    repetir(v) { loop = v; },
    get tempo() { return time; }, get duracao() { return duration; }, get tocando() { return playing; },
    fatos: [...contagem(specs), ['Shaders', new Set(specs.map((spec) => spec.shader).filter(Boolean)).size], ['Ciclo da prévia', segundos(duration) + ' s']],
  };
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) playing = false;
  queueMicrotask(update);
  return controle;
}


async function gravacao(alvo, cena, arquivo, signal, avisar) {
  const texto = await fetch(cena.url, { signal }).then((r) => { if (!r.ok) throw new Error('A cena não pôde ser aberta.'); return r.text(); });
  if (signal.aborted) return;
  const video = h('video', { 'aria-label': 'Gravação de ' + cena.name });
  Object.assign(video, { muted: true, playsInline: true, loop: true, src: arquivo.url });
  await new Promise((pronto, falha) => { video.onloadedmetadata = pronto; video.onerror = () => falha(new Error('Não foi possível abrir a gravação. Escolha a órbita 3D.')); });
  if (signal.aborted) return;
  // Gravação sem duração no cabeçalho: ir até o fim faz o navegador calcular.
  if (!Number.isFinite(video.duration)) {
    await new Promise((pronto) => { video.addEventListener('seeked', pronto, { once: true }); video.currentTime = 1e7; });
    video.currentTime = 0;
    if (signal.aborted) return;
  }
  alvo.replaceChildren(video);
  let quadro;
  const seguir = () => { avisar(); if (!video.paused) quadro = requestAnimationFrame(seguir); };
  for (const e of ['play', 'pause', 'ended', 'seeked']) video.addEventListener(e, () => { cancelAnimationFrame(quadro); seguir(); }, { signal });
  signal.addEventListener('abort', () => { cancelAnimationFrame(quadro); video.pause(); video.removeAttribute('src'); video.load(); }, { once: true });
  const tocar = () => video.play().catch(() => {});
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) tocar();
  return {
    alternar() { video.paused ? tocar() : video.pause(); },
    reiniciar() { video.currentTime = 0; tocar(); },
    ir(em) { video.currentTime = em; },
    velocidade(v) { video.playbackRate = v; },
    repetir(v) { video.loop = v; },
    get tempo() { return video.currentTime; }, get duracao() { return Number.isFinite(video.duration) ? video.duration : 0; }, get tocando() { return !video.paused; },
    fatos: [...contagem(extractFxLayers(parseFxScene(texto))), ['Gravação', video.videoWidth + ' × ' + video.videoHeight], ['Duração', segundos(video.duration) + ' s']],
  };
}

export async function montarEfeito({ alvo, pe, abas, corpo, ctx, opcoes }) {
  const { entry, entries, signal } = ctx, video = entries.find((e) => e.path === entry.path.replace(/\.tscn$/i, '.godot.webm'));
  let fonte, vez;
  const tela = h('div', { class: 'palcoFx' }), ico = (nome, texto, acao) => h('button', { type: 'button', title: texto, 'aria-label': texto, svg: ctx.icon(nome), onclick: acao });
  alvo.replaceChildren(tela);
  const play = ico('play', 'Tocar', () => { fonte?.alternar(); avisar(); }), relogio = h('span', { class: 'relogio' });
  const linha = h('input', { type: 'range', min: '0', step: '0.01', 'aria-label': 'Linha do tempo', oninput: (e) => fonte?.ir(e.target.valueAsNumber) });
  pe.classList.add('tempo');
  pe.replaceChildren(ico('inicio', 'Reiniciar o efeito', () => { fonte?.reiniciar(); avisar(); }), play, linha, relogio);
  let antes;
  function avisar() {
    if (!fonte) return;
    linha.max = String(fonte.duracao);
    linha.value = String(fonte.tempo);
    relogio.textContent = segundos(fonte.tempo) + ' / ' + segundos(fonte.duracao) + ' s';
    if (antes === fonte.tocando) return;
    antes = fonte.tocando;
    play.innerHTML = ctx.icon(antes ? 'pause' : 'play');
    play.title = antes ? 'Pausar' : 'Tocar';
    play.setAttribute('aria-label', play.title);
  }
  const modo = () => (video && opcoes.modo !== 'orbita' ? 'gravacao' : 'orbita');
  async function abrir() {
    vez?.abort();
    vez = new AbortController();
    const meu = vez.signal;
    fonte = null;
    antes = undefined;
    tela.replaceChildren(h('p', { class: 'model-message', role: 'status' }, 'Abrindo a cena…'));
    try {
      const nova = modo() === 'gravacao' ? await gravacao(tela, entry, video, meu, avisar) : await orbita(tela, entry, meu, avisar);
      if (!nova || meu.aborted) return;
      fonte = nova;
      fonte.velocidade(opcoes.velocidade || 1);
      fonte.repetir(opcoes.repetir !== false);
      avisar();
    } catch (erro) {
      if (!meu.aborted) tela.replaceChildren(h('p', { class: 'model-message', role: 'status' }, erro.message));
    }
    if (corpo && !meu.aborted) painel();
  }
  function painel() {
    corpo.setAttribute('aria-label', 'Efeito');
    corpo.replaceChildren(
      bloco('Prévia', video ? segmentos('Prévia', [['gravacao', 'Gravação do Godot'], ['orbita', 'Órbita 3D']], modo(), (v) => { opcoes.modo = v; abrir(); }) : '',
        h('p', { class: 'nota' }, modo() === 'gravacao' ? 'Cena gravada no Godot, com os materiais do pacote.' : (video ? '' : 'Esta cena não tem gravação do Godot. ') + 'A órbita usa materiais simplificados. Arraste para girar e use a roda para aproximar.'),
        fonte?.recentrar && botao('Recentrar', () => fonte?.recentrar(), { class: 'wide' })),
      bloco('Reprodução', escolha('Velocidade', [[0.25, '0,25×'], [0.5, '0,5×'], [1, '1×'], [2, '2×']], opcoes.velocidade || 1, (v) => { opcoes.velocidade = Number(v); fonte?.velocidade(opcoes.velocidade); }), chave('Repetir', opcoes.repetir !== false, (v) => { opcoes.repetir = v; fonte?.repetir(v); })),
      fonte ? bloco('Cena', ficha(fonte.fatos)) : '',
    );
  }
  signal.addEventListener('abort', () => vez?.abort(), { once: true });
  if (abas) abas.hidden = true;
  await abrir();
  return { alternar() { fonte?.alternar(); avisar(); } };
}
