// Junta os blocos de cada junta do esqueleto numa malha só, no GLB já exportado. Uso: node hamsters2_junta.mjs <glb ...>
// Peças que acendem no jogo (glow, fogo, gem) ficam numa malha própria, porque o jogo as reconhece pelo começo do nome.
import { NodeIO } from '@gltf-transform/core';
import { joinPrimitives, prune, transformPrimitive } from '@gltf-transform/functions';
const ACESOS = ['glow', 'fogo', 'gem'];
const io = new NodeIO();
for (const arq of process.argv.slice(2)) {
  const doc = await io.read(arq), raiz = doc.getRoot();
  const usados = new Set(raiz.listAnimations().flatMap(a => a.listChannels().map(c => c.getTargetNode())));
  let antes = 0, depois = 0;
  for (const pai of raiz.listNodes()) {
    const grupos = {};
    for (const n of pai.listChildren()) {
      if (!n.getMesh() || n.listChildren().length || usados.has(n)) continue;
      const nome = ACESOS.find(a => n.getName().startsWith(a)) ?? 'Blocos';
      (grupos[nome] ??= []).push(n);
    }
    for (const [nome, nos] of Object.entries(grupos)) {
      antes += nos.length; depois++;
      const prims = nos.flatMap(n => n.getMesh().listPrimitives().map(p => { transformPrimitive(p, n.getMatrix()); return p; }));
      const malha = doc.createMesh(nome).addPrimitive(joinPrimitives(prims));
      nos.forEach(n => n.dispose());
      pai.addChild(doc.createNode(nome).setMesh(malha));
    }
  }
  // O exportador repete quadros no mesmo instante, e o validador de GLB recusa. Fica o primeiro de cada instante.
  let tirados = 0, maior = 0;
  for (const am of raiz.listAnimations().flatMap(a => a.listSamplers())) {
    const te = am.getInput(), va = am.getOutput(), t = te.getArray(), v = va.getArray(), k = v.length / t.length;
    const fica = []; let ult = -Infinity;
    for (let i = 0; i < t.length; i++) {
      if (t[i] > ult) { fica.push(i); ult = t[i]; continue; }
      const j = fica.at(-1); tirados++;
      for (let c = 0; c < k; c++) maior = Math.max(maior, Math.abs(v[i * k + c] - v[j * k + c]));
    }
    if (fica.length === t.length) continue;
    am.setInput(te.clone().setArray(new t.constructor(fica.map(i => t[i]))));
    am.setOutput(va.clone().setArray(new v.constructor(fica.flatMap(i => [...v.subarray(i * k, i * k + k)]))));
  }
  if (tirados) console.log('  quadros repetidos retirados:', tirados, '· maior diferença de valor:', maior.toFixed(5));
  await doc.transform(prune({ keepLeaves: true }));
  await io.write(arq, doc);
  console.log(arq.split(/[\\/]/).pop(), antes, 'blocos em', depois, 'malhas');
}
