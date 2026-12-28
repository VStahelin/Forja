// Cena 3D da Forja. Uma só para a janela inteira: a tela muda em volta e o modelo aberto continua.
// Leitura do modelo, luz, câmera e reprodução vêm dos módulos do gerador 3D.
import { loadDependencies as carregar3d, loadScript as carregarScript, openGltf as abrirGltf, localTextures as prepararBBModel } from './model.js';
import { h } from './ui.js';

let prontos;
const dependencias = () =>
  (prontos ??= carregar3d().then(() => Promise.all(['bbmodel_parser', 'animation_player', 'asset_loader', 'rig_document', 'rig_overlay', 'reference_plane', 'model_details'].map((n) => carregarScript('/vendor/' + n + '.js')))).catch((e) => { prontos = null; throw e; }));

export const visualPadrao = { camera: 'perspective', luz: true, textura: true, filtro: '', malha: false, grade: true, eixos: true, fundo: 'forja', osso: false, pivo: false };
export const fundos = { forja: 0x10151c, neutro: 0x55585f, claro: 0xe9ecf2, preto: 0x000000 };
export const vistas = [['iso', 'Livre'], ['front', 'Frente'], ['back', 'Costas'], ['left', 'Esquerda'], ['right', 'Direita'], ['top', 'Topo'], ['bottom', 'Base']];
export const tipoDe = (no) => no.userData?.kind || (no.isBone ? 'bone' : no.isMesh ? 'mesh' : 'group');
export const nomesDeTipo = { group: 'Grupo', bone: 'Osso', mesh: 'Malha', cube: 'Cubo', armature: 'Armação', skinned_mesh: 'Malha' };
// Nós de apoio do leitor não aparecem, só o que eles contêm.
export const filhosDe = (no) => (no?.children || []).flatMap((f) => (f.userData?.internal ? filhosDe(f) : [f]));

function linhas(cor) {
  const geometria = new THREE.BufferGeometry();
  const objeto = new THREE.LineSegments(geometria, new THREE.LineBasicMaterial({ color: cor, depthTest: false, transparent: true }));
  objeto.renderOrder = 998;
  objeto.frustumCulled = false;
  return objeto;
}

class Cena {
  constructor(alvo) {
    this.raiz = h('div', { class: 'cena', tabIndex: -1 });
    alvo.append(this.raiz);
    this.sobre = h('canvas', { id: 'rig-overlay', hidden: true });
    this.aviso = h('div', { class: 'model-message', role: 'status' });
    this.ficha = h('div', { class: 'escolhido', hidden: true });
    this.raiz.append(this.sobre, this.aviso, this.ficha);
    this.setup = new SceneSetup(this.raiz);
    this.raiz.prepend(this.setup.renderer.domElement);
    this.setup.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.rigTela = new RigOverlay(this.setup, (id) => this.painel?.junta?.(id), this.sobre);
    this.referencia = new ReferencePlane(this.setup.scene);
    this.visual = { ...visualPadrao };
    this.tocador = { speed: 1, repeat: 'original' };
    this.pedido = 0;
    this.sobreNo = [];
    this.uso = {};
    new ResizeObserver(() => this.setup.onResize()).observe(this.raiz);
    this.ouvirPalco();
    const quadro = (agora) => {
      requestAnimationFrame(quadro);
      const visivel = this.raiz.isConnected && this.raiz.clientWidth > 0;
      this.setup.renderEnabled = visivel;
      if (visivel) {
        this.fora = 0;
        if (this.modelo) this.acompanhar();
      } else if (this.modelo) {
        // Saiu da área: o modelo espera um pouco e depois libera a memória.
        this.fora ||= agora;
        if (agora - this.fora > 4000) this.soltar();
      }
    };
    requestAnimationFrame(quadro);
  }
  ouvirPalco() {
    const tela = this.setup.renderer.domElement;
    let inicio;
    tela.addEventListener('pointerdown', (e) => { this.raiz.focus({ preventScroll: true }); inicio = e.button === 0 && [e.clientX, e.clientY]; });
    tela.addEventListener('pointerup', (e) => {
      if (!inicio || !this.modelo || !this.sobre.hidden || Math.hypot(e.clientX - inicio[0], e.clientY - inicio[1]) > 5) return;
      const area = tela.getBoundingClientRect(), raio = new THREE.Raycaster();
      raio.setFromCamera({ x: ((e.clientX - area.left) / area.width) * 2 - 1, y: 1 - ((e.clientY - area.top) / area.height) * 2 }, this.setup.camera);
      const visivel = (no) => { for (let n = no; n; n = n.parent) if (!n.visible) return false; return true; };
      const toque = raio.intersectObject(this.modelo.object, true).find((x) => x.object.isMesh && visivel(x.object));
      let no = toque?.object;
      while (no && no.userData?.internal) no = no.parent;
      this.escolher(no || null, true);
    });
  }
  mostrarEm(alvo) {
    if (this.raiz.parentNode !== alvo) alvo.append(this.raiz);
    this.setup.onResize();
  }
  foto() {
    const { setup, modelo } = this, clips = modelo.clips, ocultos = [];
    modelo.object.traverse((n) => { if (n.userData?.uuid && !n.visible) ocultos.push(n.userData.uuid); });
    return {
      camera: { tipo: setup.currentCameraType, posicao: setup.camera.position.toArray(), cima: setup.camera.up.toArray(), alvo: setup.controls.target.toArray(), zoom: setup.camera.zoom, area: setup.orthoFrustumSize },
      clipe: clips.clip?.name || '', tempo: clips.time, tocando: clips.playing, escolhido: this.escolhido?.userData?.uuid, ocultos,
      ...this.painel?.foto?.(),
    };
  }
  async abrir({ chave, versao, url, bbmodel, nome, textura, filtro = 'nearest', identidade }, signal) {
    this.filtroPadrao = filtro;
    if (this.modelo && this.chave === chave && this.versao === versao) { this.aviso.textContent = ''; return this.modelo; }
    const pedido = ++this.pedido, mesma = this.modelo && this.chave === chave;
    const valido = () => pedido === this.pedido && !signal?.aborted;
    if (!mesma) { this.uso = {}; this.soltar(); this.aviso.textContent = 'Carregando ' + nome + '…'; }
    let modelo;
    try {
      const opcoes = { onTime: () => this.tempo?.(), textureFilter: this.visual.filtro || filtro };
      if (bbmodel) {
        const r = await fetch(url, { signal, cache: 'no-store' });
        if (!r.ok) throw Error('O arquivo não abriu.');
        const modelData = prepararBBModel(await r.json(), url);
        modelo = await loadAssetObject({ kind: 'bbmodel', modelData, textureData: textura || null }, opcoes);
      } else modelo = await loadAssetObject({ kind: 'glb', gltf: await abrirGltf(THREE, url, signal) }, opcoes);
    } catch (erro) {
      if (valido()) this.aviso.textContent = mesma ? 'O arquivo mudou, mas a versão nova não abriu. Mostrando a anterior.' : 'Não foi possível abrir este modelo. ' + erro.message;
      throw erro;
    }
    if (!valido()) { modelo.dispose(); return null; }
    // A foto sai na hora da troca, para não perder o que mudou durante a leitura.
    const foto = mesma ? this.foto() : null;
    this.soltar();
    Object.assign(this, { modelo, chave, versao, nome });
    this.setup.modelGroup.add(modelo.object);
    ForgeRender.setOutput(this.setup.renderer, modelo.kind);
    this.rig = new RigDocument(modelo, identidade);
    this.rig.editavel = modelo.kind === 'bbmodel' && this.rig.entries.size > 0;
    if (this.rig.editavel && this.rig.rest.size) this.rig.applyRest();
    this.montarGrade();
    this.referencia.update(modelo.bbox);
    Object.assign(modelo.clips, this.tocador);
    this.aplicarVisual();
    const nomes = modelo.clips.names;
    if (foto) this.restaurar(foto);
    else {
      this.enquadrar();
      if (nomes.length) modelo.clips.select(nomes[0]);
    }
    const faltam = modelo.parser?.textureErrors?.length || 0;
    this.aviso.textContent = faltam ? `Aberto sem ${faltam} textura(s): o arquivo da imagem não foi encontrado.` : foto?.clipe && !nomes.includes(foto.clipe) ? 'A animação que tocava não existe mais nesta versão.' : '';
    this.mudou?.(foto);
    return modelo;
  }
  restaurar(foto) {
    const { setup, modelo } = this, c = foto.camera;
    setup.setCameraType(c.tipo);
    setup.orthoFrustumSize = c.area;
    setup.onResize();
    setup.camera.position.fromArray(c.posicao);
    setup.camera.up.fromArray(c.cima);
    setup.camera.zoom = c.zoom;
    setup.camera.updateProjectionMatrix();
    setup.controls.target.fromArray(c.alvo);
    setup.controls.update();
    if (foto.clipe && modelo.clips.names.includes(foto.clipe)) {
      modelo.clips.select(foto.clipe);
      modelo.clips.seek(foto.tempo);
      if (foto.tocando) modelo.clips.play();
    }
    modelo.object.traverse((n) => {
      if (foto.ocultos.includes(n.userData?.uuid)) n.visible = false;
      if (foto.escolhido && n.userData?.uuid === foto.escolhido) this.escolher(n);
    });
  }
  soltar() {
    this.escolher(null);
    this.limparNos();
    this.modelo?.dispose();
    this.setup.modelGroup.clear();
    this.modelo = this.rig = null;
    this.chave = this.versao = undefined;
    this.sobre.hidden = true;
  }
  montarGrade() {
    const { setup, modelo } = this, maior = modelo.bbox.maxDimension || 1;
    setup.gridHelper.geometry.dispose();
    setup.scene.remove(setup.gridHelper);
    // Quadrados de 1, 2 ou 5, na unidade do arquivo, até cobrir o dobro do modelo.
    const base = 10 ** Math.floor(Math.log10(maior / 8)), passo = [1, 2, 5, 10].map((n) => n * base).find((n) => maior / n <= 12) || base;
    const lados = Math.max(8, Math.ceil(maior / passo) * 2 + 4);
    setup.gridHelper = new THREE.GridHelper(passo * lados, lados, 0x5a6b7f, 0x2b3543);
    setup.scene.add(setup.gridHelper);
    this.quadrado = passo;
    setup.axesHelper.scale.setScalar((maior * 0.6) / 16);
  }
  enquadrar(vista = 'iso') {
    if (!this.modelo) return;
    const tipo = this.setup.currentCameraType;
    this.setup.camera.zoom = 1;
    this.setup.setViewPreset(vista, this.modelo.bbox);
    // A vista livre mantém a câmera escolhida; as fixas são ortográficas, como no gerador.
    if (vista === 'iso' && tipo !== this.setup.currentCameraType) this.trocarCamera(tipo);
    this.visual.camera = this.setup.currentCameraType;
  }
  orbitar(giro, altura) {
    if (this.modelo) this.setup.setOrbit(giro, altura, this.modelo.bbox, this.visual.camera);
  }
  trocarCamera(tipo) {
    this.setup.setCameraType(tipo);
    if (tipo === 'orthographic' && this.modelo) this.setup.fitOrthoToBbox(this.modelo.bbox);
    this.visual.camera = tipo;
  }
  aplicarVisual() {
    const { setup, modelo, visual: v } = this;
    setup.gridHelper.visible = v.grade;
    setup.axesHelper.visible = v.eixos;
    setup.scene.background = v.fundo in fundos ? new THREE.Color(fundos[v.fundo]) : null;
    this.raiz.classList.toggle('transparente', !(v.fundo in fundos));
    if (setup.currentCameraType !== v.camera) this.trocarCamera(v.camera);
    if (!modelo) return;
    if (modelo.shaded !== v.luz) modelo.setShading(v.luz);
    if (!v.textura || !modelo.textureVisible) modelo.setTextureVisible(v.textura);
    modelo.setTextureFilter(v.filtro || this.filtroPadrao);
    modelo.setWireframe(v.malha);
    this.apoiar();
  }
  limparNos() {
    for (const o of this.sobreNo) { o.parent?.remove(o); o.geometry?.dispose(); o.material?.dispose(); }
    this.sobreNo = [];
    this.ossos = null;
  }
  apoiar() {
    this.limparNos();
    const { modelo, visual: v } = this;
    if (v.osso) {
      this.ossos = linhas(0xff5c8d);
      this.setup.scene.add(this.ossos);
      this.sobreNo.push(this.ossos);
    }
    if (v.pivo) {
      const tamanho = modelo.bbox.maxDimension / 14, nos = [];
      modelo.object.traverse((n) => { if (['group', 'bone', 'armature'].includes(tipoDe(n)) && !n.userData?.internal) nos.push(n); });
      for (const n of nos) {
        const eixo = new THREE.AxesHelper(tamanho);
        eixo.userData = { internal: true };
        eixo.material.depthTest = false;
        eixo.renderOrder = 997;
        n.add(eixo);
        this.sobreNo.push(eixo);
      }
    }
  }
  escolher(no, doPalco = false) {
    if (this.caixa) {
      this.setup.scene.remove(this.caixa);
      this.caixa.geometry.dispose();
      this.caixa.material.dispose();
      this.caixa = null;
    }
    this.escolhido = no;
    if (no) {
      this.caixa = new THREE.BoxHelper(no, 0xffad72);
      this.caixa.material.depthTest = false;
      this.caixa.material.transparent = true;
      this.caixa.renderOrder = 999;
      this.setup.scene.add(this.caixa);
    }
    this.selecao?.(no, doPalco);
  }
  // Move com a animação tudo que é desenhado por cima do modelo.
  acompanhar() {
    this.caixa?.update();
    if (this.ossos) {
      const pontos = [], a = new THREE.Vector3(), b = new THREE.Vector3();
      for (const j of this.rig.entries.values())
        if (j.parent) pontos.push(...a.setFromMatrixPosition(j.parent.object.matrixWorld).toArray(), ...b.setFromMatrixPosition(j.object.matrixWorld).toArray());
      this.ossos.geometry.dispose();
      this.ossos.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pontos, 3));
    }
    this.painel?.quadro?.();
  }
  capturar() {
    const apoio = [this.caixa, this.ossos].filter(Boolean);
    for (const o of apoio) o.visible = false;
    const imagem = this.setup.captureScreenshot();
    for (const o of apoio) o.visible = true;
    return imagem;
  }
}
let cena;
export async function abrirCena(alvo) {
  await dependencias();
  cena ??= new Cena(alvo);
  cena.mostrarEm(alvo);
  return cena;
}
