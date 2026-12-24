# Usar o Suno pelo conector

Bom para música instrumental com cara de gravação e para cantiga. Precisa do conector ligado ([README](../README.md#conectar-o-suno-e-o-elevenlabs)). Os nomes abaixo são das ferramentas do MCP: confira os parâmetros na descrição da ferramenta, porque mudam.

## Passo a passo

1. **`account-usage`**: veja plano, créditos, downloads restantes e modelos liberados. No grátis, o resultado é rascunho e não pode ser vendido.
2. **`audio-create`**: cada chamada gera **duas** versões e gasta crédito.
   - Fundo de jogo: `instrumental: true` e descrição ou estilo.
   - `idempotency_key`: uma nova por criação. Só repita a mesma chave se a chamada caiu sem resposta.
3. **`audio-wait`** até ficar pronto. Mande os links para a pessoa ouvir.
4. **`audio-listen`** e `audio-listen-wait` descrevem a música em texto. Ajuda a descartar o que veio com voz ou com o clima errado.
5. **`audio-download`** só depois da escolha e do ok: gasta download da conta. Chame primeiro sem confirmar para ver o custo.
6. Guarde com a receita:

```json
{"origem": "suno", "tipo": "musica", "id": "<id da música>", "modelo": "v6-mini",
 "titulo": "Tema do menu", "tags": ["menu", "calma"],
 "pedido": "<estilo e descrição exatos>", "plano": "grátis", "pode_vender": false}
```

```powershell
npm run forge -- audio registrar meu-jogo menu_tema baixada.mp3 receita.json
```

## Escrever o pedido

Diga gênero, dois ou três instrumentos, andamento, clima e o que não quer. Nome de artista é recusado.

> Medieval folk instrumental, solo lute and wooden flute, hand drum, 92 bpm, calm village at night, sparse, no vocals, no modern drums

Para língua inventada, use letra própria com sílabas sem sentido no modo com letra. Para loop, gere mais longo e emende: `audio editar musica.mp3 loop.ogg --cortar 4 64 --loop 2`.

## Da partitura para o Suno

Com plano pago e um modelo v6 que aceite MIDI, dá para compor em código e deixar o Suno tocar:

1. `audio tocar <jogo> <nome>` gera o `.mid`.
2. `midi-upload-create`, envio do arquivo e `midi-upload-complete`.
3. `audio-create` com `midi_upload_id` e a descrição do som.

O caminho contrário existe: `audio-midi` tira o MIDI de uma música e `audio-stems-create` separa os instrumentos. Os dois dependem do plano.

Esta ponte ainda não foi testada aqui, porque a conta estava no plano grátis.
