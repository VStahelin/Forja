# Vozes

| Preciso de | Use |
| --- | --- |
| Fala de personagem | [ElevenLabs](elevenlabs.md), com a [ficha de direção](direcao-de-voz.md) |
| Coro, canto ou cantiga | [Suno](suno.md) |
| Música sem voz | [Partitura em código](musica.md), a preferida do Vitor |
| Rascunho para testar tempo, legenda e cena | `falar` |
| Fala de personagem em inglês, sem serviço externo | [`atuar`](#atuar-fala-em-inglês-na-placa-de-vídeo) |

Decisão do Vitor em 23/12/2026, depois de ouvir os testes: em português, voz sai do ElevenLabs. Em inglês, a IA local FireRedTTS3 foi aprovada. Canto sai do Suno. Não volte a testar outras IAs locais sem ele pedir.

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

### `atuar`: fala em inglês na placa de vídeo

Usa o [FireRedTTS3](https://github.com/FireRedTeam/FireRedTTS3), que inventa uma voz a partir de uma descrição e depois a repete em todas as falas. Cada fala leva perto de 10 s e a placa chega a 7,8 GB.

```powershell
npm run forge -- audio atuar noct-music-forge/docs/exemplos/guerreiro_en.json .runtime/guerreiro_en
```

O lote tem `vozes` e `falas`. O comando grava um WAV por fala, guarda as tomadas em `tomadas/` e, em `resultado.json`, a semente escolhida e o que um transcritor ouviu. Fica a tomada com mais palavras certas. Rodar de novo continua de onde parou; para refazer uma fala, apague o WAV dela.

- **A emoção vem da voz de referência.** A fala nova copia o jeito da gravação em `vozes`. Para gritar e para sussurrar, crie duas vozes com a mesma descrição física e humores diferentes.
- Voz aprovada? Guarde o WAV e troque `descricao` por `audio`, com o mesmo `texto`. É o que garante a mesma voz no futuro.
- Escreva números por extenso e não use marcas como `[laughs]`: ele as lê.
- Não use em português. Em 23/12/2026 o transcritor não reconheceu português em nenhuma de seis versões.
- **Antes de vender:** a licença é Apache 2.0, mas o README deles diz que repetir uma voz a partir de um áudio é "solely for academic research purposes". É o que `atuar` faz. Esclareça com os autores antes de lançar um jogo com essas falas.

Instalação, numa pasta `ia-local/firered` ao lado da Forja (ou aponte `FORGE_FIRERED` para ela), com cerca de 20 GB:

1. `repo/`: clone do projeto. `venv/`: Python 3.11 com `torch` e `torchaudio` 2.8.0 (CUDA 12.8), `transformers` 5.6.2, `einops` 0.8.2, `soundfile` e `faster-whisper`. Não precisa da `flash_attn`.
2. `pesos/`: do [Hugging Face](https://huggingface.co/FireRedTeam/FireRedTTS3), as pastas `fireredtts3_instruct`, `redae` e `text_tokenizer`.
3. `cache/hf/`: o modelo `small` do faster-whisper, baixado uma vez com `HF_HOME` nessa pasta.

O VoxCPM2 ocupava este lugar. Falava português, mas o Vitor recusou a voz do rei feita nele.

### ACE-Step 1.5: testado e recusado para canto

[Projeto](https://github.com/ACE-Step/ACE-Step-1.5), licença MIT. Em 23/12/2026 gerou dois cantos graves de 60 s na mesma placa, com pico de 6,6 GB, a partir só de descrição e letra. O Vitor achou horrível. Não tente de novo pelo mesmo caminho. Não foi testado o modo `cover`, em que a IA segue uma melodia escrita aqui, nem os modelos maiores, que pedem 12 GB ou mais.

Evite em jogo vendido: XTTS-v2 e Fish Audio S2, que não têm uso comercial livre.
