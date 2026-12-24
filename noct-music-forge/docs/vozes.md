# Vozes

| Preciso de | Use |
| --- | --- |
| Voz final de um personagem | [ElevenLabs](elevenlabs.md) |
| Fala para testar tempo, legenda e cena, ou NPC de passagem | `falar` |
| Resmungo, bicho, língua inventada | `resmungar` |
| Coro sem palavras em uma música | Instrumentos `coro_a`, `coro_o` e `coro_u` |

## `falar`: IA local, sem placa de vídeo

```powershell
npm run forge -- audio falar "Abre o portão!" .runtime/portao.ogg --personagem goblin
npm run forge -- audio falar "Open the gate!" .runtime/gate.ogg --idioma en-us --voz am_michael
```

`audio vozes` lista tudo. Personagem é uma voz mais um tratamento de tom, corpo e eco. Os prontos ficam em `PERSONAGENS`, em `musica/voz.py`. O modelo é o Kokoro-82M. Ele fala claro, mas atua pouco: não grita nem ri. Só há três vozes em português.

## `resmungar`: só código

```powershell
npm run forge -- audio resmungar .runtime/ogro.ogg --tipo ogro --silabas 6 --semente 3
```

Soa robótico de propósito. Serve para fala sem palavras, não para diálogo. Outra semente dá outra frase.

## Guardar no jogo

Os dois comandos deixam um `.voz.json` com a receita ao lado. Para entrar no projeto:

```powershell
npm run forge -- audio registrar meu-jogo ogro_01 .runtime/ogro.ogg .runtime/ogro.voz.json
```

Voz limpa demais destoa do mundo. Trate no barramento do jogo ou com [`editar`](editar.md): `--corta-graves 120 --sala aberto .15`.

## Com placa de vídeo

**Ainda não testado nesta forja.** Os números e comandos vêm das páginas dos projetos. Instale cada um em uma pasta própria, fora do repositório, e teste antes de prometer resultado.

### VoxCPM2: voz criada por descrição

[Projeto](https://github.com/OpenBMB/VoxCPM), licença Apache 2.0. Fala português, inglês, espanhol e japonês. Pede Python de 3.10 a 3.12, CUDA 12 e cerca de 8 GB de memória de vídeo.

```powershell
py -3.12 -m venv C:\ia\voxcpm
C:\ia\voxcpm\Scripts\pip install voxcpm
C:\ia\voxcpm\Scripts\voxcpm design --text "Quem ousa cruzar a minha ponte?" --control "Guerreiro velho, voz grave e rouca, bravo" --seed 42 --output ponte.wav
```

Para manter a mesma voz nas próximas falas, use a primeira como referência: `voxcpm clone --text "..." --reference-audio ponte.wav --output fala2.wav`. Clone apenas voz criada aqui ou de quem autorizou.

Receita para `registrar`: `{"origem": "voz-local", "tipo": "voz", "modelo": "VoxCPM2", "voz": "<a descrição>", "semente": 42, "pedido": "<o texto>", "plano": "local", "pode_vender": true}`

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
