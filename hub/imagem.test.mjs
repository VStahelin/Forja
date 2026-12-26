import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const temp = mkdtempSync(join(tmpdir(), 'forja-imagem-'));
process.env.FORJA_GOOGLE_ENV = join(temp, 'chave.env');
delete process.env.GEMINI_API_KEY;
const { custoPeloUso, estimar, lerArgumentos, lerChave, lerImagem, montarPedido } = await import('./imagem.mjs');
test.after(() => rmSync(temp, { recursive: true, force: true }));

test('chave: falta, BOM, aspas e Windows', () => {
  assert.throws(lerChave, /Falta a chave/);
  writeFileSync(process.env.FORJA_GOOGLE_ENV, '\uFEFF# nota\r\nGEMINI_API_KEY="abc.123"\r\n');
  assert.equal(lerChave(), 'abc.123');
  writeFileSync(process.env.FORJA_GOOGLE_ENV, 'GEMINI_API_KEY=\n');
  assert.throws(lerChave, /Falta a chave/);
});

test('pedido com transparência e referência', () => {
  const ref = join(temp, 'ref.png');
  writeFileSync(ref, 'x');
  const p = montarPedido(lerArgumentos(['jogo', 'icones/pocao', 'uma poção', '--transparente', '--tamanho', '2k', '--referencia', ref]));
  assert.equal(p.response_format.background, 'transparent');
  assert.equal(p.response_format.image_size, '2K');
  assert.deepEqual(p.input.map((i) => i.type), ['image', 'text']);
});

test('recusa nome fora da pasta, opção e proporção inválidas', () => {
  for (const args of [['jogo', '../fora', 'x'], ['jogo', 'a', 'x', '--nada'], ['jogo', 'a', 'x', '--proporcao', '7:7'], ['jogo', 'a']])
    assert.throws(() => lerArgumentos(args));
});

test('estimativa e custo pelo uso', () => {
  assert.deepEqual(estimar({}), [0.0376, 0.0636]);
  assert.deepEqual(estimar({ tamanho: '4K', quantas: 2 }), [0.1204, 0.1464]);
  assert.equal(estimar({ modelo: 'outro' }), null);
  // Uso devolvido na primeira geração real, em 26/12/2026.
  const uso = { total_input_tokens: 54, total_output_tokens: 1120, output_tokens_by_modality: [{ modality: 'image', tokens: 1120 }], total_thought_tokens: 516 };
  assert.equal(custoPeloUso(uso), 0.0376);
  assert.equal(custoPeloUso(null), null);
});

test('só gera com --gerar no fim, e lê prompt de várias linhas de arquivo', () => {
  assert.equal(lerArgumentos(['jogo', 'a', 'x']).gerar, false);
  assert.equal(lerArgumentos(['jogo', 'a', 'x', '--transparente', '--gerar']).gerar, true);
  assert.throws(() => lerArgumentos(['jogo', 'a', '--gerar', 'x']), /no fim/);
  const arquivo = join(temp, 'prompt.txt');
  writeFileSync(arquivo, '\uFEFFlinha um\r\nlinha "dois" 100%\r\n');
  assert.equal(lerArgumentos(['jogo', 'a', '--prompt-arquivo', arquivo, '--gerar']).prompt, 'linha um\r\nlinha "dois" 100%');
  assert.throws(() => lerArgumentos(['jogo', 'a', 'x', '--prompt-arquivo', arquivo]), /não os dois/);
});

test('resposta sem imagem explica o motivo', () => {
  assert.throws(() => lerImagem({ status: 'completed', steps: [{ type: 'model_output', content: [{ type: 'text', text: 'recusado' }] }] }), /recusado/);
});
