# Vozes

| Preciso de | Use |
| --- | --- |
| Voz final de um personagem | [ElevenLabs](elevenlabs.md) |
| Fala atuada, sem pagar serviço | [`atuar`](#atuar-voxcpm2-na-placa-de-vídeo), com a ficha de direção |
| Rascunho para testar tempo, legenda e cena | `falar` |
| Coro, canto ou cantiga | [Suno](suno.md) |

## `falar`: IA local, sem placa de vídeo

```powershell
npm run forge -- audio falar "Abre o portão!" .runtime/portao.ogg --personagem goblin
npm run forge -- audio falar "Open the gate!" .runtime/gate.ogg --idioma en-us --voz am_michael
```

`audio vozes` lista tudo. Personagem é uma voz mais um tratamento de tom, corpo e eco. Os prontos ficam em `PERSONAGENS`, em `musica/voz.py`. O modelo é o Kokoro-82M. Ele fala claro, mas não atua nem segue a [direção de voz](direcao-de-voz.md): serve de rascunho. Só há três vozes em português.

Voz feita só por código, sem IA, foi testada em 23/12/2026 e recusada pelo Vitor. Não refaça.

## Guardar no jogo

O comando deixa um `.voz.json` com a receita ao lado. Para entrar no projeto:

```powershell
npm run forge -- audio registrar meu-jogo goblin_portao .runtime/portao.ogg .runtime/portao.voz.json
```

Voz limpa demais destoa do mundo. Trate no barramento do jogo ou com [`editar`](editar.md): `--corta-graves 120 --sala aberto .15`.

## Com placa de vídeo

Testado em 23/12/2026 numa RTX 4060 Ti de 8 GB. Os 8 GB são o mínimo: feche jogos e o Godot antes. Instale cada IA em uma pasta própria, fora do repositório.

### `atuar`: VoxCPM2 na placa de vídeo

[Projeto](https://github.com/OpenBMB/VoxCPM), licença Apache 2.0. Fala português, inglês, espanhol e japonês. Gerou 8,8 s de fala em 18 s, fora a carga do modelo, com pico de 7,2 GB.

```powershell
$env:FORGE_VOXCPM = "C:\ia\voxcpm\Scripts\voxcpm.exe"
npm run forge -- audio atuar noct-music-forge/docs/exemplos/rei_na_muralha.json .runtime/rei.wav --semente 42
npm run forge -- audio atuar .runtime/outra_fala.json .runtime/rei2.wav --referencia .runtime/rei.wav
```

- **`quem` é o que mais muda o resultado.** Diga idade, timbre, ritmo e como as frases terminam. O exemplo do rei foi a atuação que o Vitor escolheu entre quatro.
- Reticências no texto criam as pausas. Sem elas, a fala corre.
- Mude a `--semente` para outro sorteio da mesma direção. Gere duas ou três e deixe a pessoa escolher.
- Voz aprovada? Use-a em `--referencia` nas próximas falas, para o personagem não mudar de voz. Clone apenas voz criada aqui ou de quem autorizou.

### ACE-Step 1.5: música cantada

[Projeto](https://github.com/ACE-Step/ACE-Step-1.5), licença MIT. Cria a música inteira por descrição, com canto.

| Memória de vídeo | O que roda |
| --- | --- |
| Até 6 GB | Modelo 2B, com parte no processador |
| 6 a 16 GB | Modelo 2B com o modelo de letra |
| 16 GB ou mais | Modelo XL, o melhor |

```powershell
git clone https://github.com/ACE-Step/ACE-Step-1.5.git
cd ACE-Step-1.5
uv sync
uv run acestep
```

Pede Python 3.11 ou 3.12 e o [uv](https://docs.astral.sh/uv/). A tela escolhe a configuração da placa sozinha.

Evite em jogo vendido: XTTS-v2 e Fish Audio S2, que não têm uso comercial livre.
