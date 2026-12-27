# Forja Music: comece aqui

Esta forja faz música por código, vozes de teste, efeitos locais, edição de gravações e mixagem de cenas, e guarda o que veio do Suno e do ElevenLabs. Leia esta página e abra só o documento do seu pedido.

## Para onde ir

| O pedido é | Faça com | Abra |
| --- | --- | --- |
| Música de fundo, melodia, trilha em camadas | Partitura em código | [docs/musica.md](docs/musica.md) |
| Música medieval | O mesmo motor, com danças, acordes e climas prontos | [docs/medieval.md](docs/medieval.md) |
| Criar efeito local por descrição em inglês ou buscar no catálogo | `criar` (earshot) | [docs/criar-efeitos.md](docs/criar-efeitos.md) |
| Sobrepor efeitos, ressintetizar uma gravação, compor ou comparar sons | `editar --earshot`, `remodelar`, `construir`, `comparar` e `analisar` | [Sonoplastia](docs/sonoplastia.md) |
| Misturar uma cena e separar a voz para dublagem | `mesa` | [docs/mesa.md](docs/mesa.md) |
| Mudar um áudio que já existe, ou fazer variações dele | `editar` | [docs/editar.md](docs/editar.md) |
| Qualquer fala por IA, antes de gerar | Ficha de direção: como cada frase começa e termina | [docs/direcao-de-voz.md](docs/direcao-de-voz.md) |
| Fala de teste ou de NPC de passagem | Voz local | [docs/vozes.md](docs/vozes.md) |
| Fala de personagem em inglês, sem serviço externo | `atuar`, na placa de vídeo | [docs/vozes.md](docs/vozes.md#atuar-fala-em-inglês-na-placa-de-vídeo) |
| Música gravada com cara de produção, canto, cantiga | MCP do Suno | [docs/suno.md](docs/suno.md) |
| Voz final de personagem, efeito sonoro, ambiente | MCP do ElevenLabs | [docs/elevenlabs.md](docs/elevenlabs.md) |
| Bipe ou efeito retrô 8 bits | `npm run gerar-som` | [AGENTS.md da raiz](../AGENTS.md) |
| Instalar, conectar o Suno ou o ElevenLabs | | [README.md](README.md) |
| Mexer no motor | Rode `bench` antes e depois | [Mudar o motor](#mudar-o-motor) |

Suno e ElevenLabs seguem sendo a escolha para o resultado final de canto e voz. O código complementa: trilha em camadas, loop exato, uma nota que muda sem refazer o resto, e áudio que pode ser vendido sem assinatura.

Para sonoplastia, procure no acervo, crie o que falta, edite, misture, confira e entregue para o Vitor ouvir. Em lugar aberto, mantenha a voz sem reverberação.

## Regras que valem sempre

1. **Procure antes de gerar.** Veja `Assets Libary/Sounds/` e `npm run forge -- audio lista <jogo>`. Para impacto físico (madeira, metal, passo), gravação real costuma ficar melhor que som gerado.
2. **Licença.** O que sai do plano grátis do Suno ou do ElevenLabs não pode ser vendido, nem assinando depois. É rascunho.
3. **Receita junto.** Todo áudio de IA entra com `registrar`, que guarda pedido, modelo, voz e plano ao lado do arquivo.
4. **Voz de IA só com direção.** Nenhuma fala final é gerada sem a [ficha](docs/direcao-de-voz.md). A direção é instrução antes de gerar, nunca remendo no som.
5. **Baixou da internet?** Vai para `Assets Libary/Sounds/<autor>_<pacote>/` com `License.txt`.
6. **Medir não é ouvir.** Os comandos conferem volume, pico, silêncio, emenda e afinação. Se ficou bonito, quem decide é a pessoa: entregue o áudio e peça a opinião.
7. **Crédito é da pessoa.** Diga o custo antes de gastar download do Suno, e não repita uma geração para tentar de novo.

## Comandos

Rode na raiz da Forja, com `npm run forge -- audio` na frente. Os caminhos valem a partir da raiz.

| Comando | O que faz |
| --- | --- |
| `novo <jogo> <nome>` | Cria a partitura em `audio/source/<nome>.py` |
| `tocar <jogo> <nome>` | Gera OGG, uma faixa por camada, MIDI e ficha, e confere tudo |
| `lista <jogo>` | Mostra o que o jogo tem, com origem e licença |
| `instrumentos` | Lista os instrumentos, até onde cada um vai e os jeitos de tocar |
| `conferir <arquivos>` | Mede qualquer OGG, WAV ou FLAC. Som que não repete: `--sem-loop` |
| `criar "large bird wings flapping" asa.wav --variacoes 2` | Gera efeitos e receitas. Pesquise com `criar --procurar "wings"` |
| `editar entrada.wav mix.wav --earshot horse/trot -5 0.1` | Sobrepõe efeito por ID, ganho e atraso |
| `remodelar livro.wav grande.wav --tipo modal --ajuste size 1.2` | Extrai modelo reutilizável e sintetiza uma variação |
| `construir "horse in panic" patio.wav --parte "horse trot" --parte "horse neighing"` | Cria efeito composto e receita editável |
| `comparar a.wav b.wav` ou `analisar a.wav` | Mede diferenças acústicas ou descreve com modelos locais opcionais |
| `mesa cena.json cena.ogg` | Mistura a cena e exporta barramentos, cama sem voz quando aplicável e ficha |
| `editar <entrada> <saida> ...` | Muda um áudio e grava em outro arquivo |
| `direcao "texto"` | Mostra como cada frase vai ser dita e o texto pronto para o ElevenLabs. `--salvar` grava a ficha |
| `falar <texto ou ficha.json> <saida>` | Rascunho com a voz local, que não segue a direção. Antes, uma vez: `instalar-voz` |
| `atuar <lote.json> <pasta>` | Falas em inglês com a mesma voz, pela IA local FireRedTTS3, na placa de vídeo |
| `vozes` | Personagens e vozes da voz local |
| `registrar <jogo> <nome> <arquivo> <receita.json>` | Guarda áudio do Suno, do ElevenLabs ou de voz |
| `bench` | Toca as músicas medievais de referência e compara com a última medição |
| `testar` | Testes da forja |

O painel (`npm start`, aba **Forja Music**) é um player com tudo o que o jogo e o acervo têm, com busca e tags. Mostra cada comando enquanto roda. No detalhe de uma música ficam a partitura, a conferência e as camadas, que ligam e desligam com ela tocando.

## Onde fica

```text
Assets Libary/generated/projects/<jogo>/audio/
  source/<nome>.py          partitura
  assets/<nome>/            <nome>.ogg, <nome>__<camada>.ogg, .mid, .json
Assets Libary/Sounds/versilian_instrumentos/   44 instrumentos gravados, CC0
Assets Libary/Sounds/forja_viela_de_roda/      hurdy-gurdy feita por código (musica/viela.py): melodia, bordão e cachorro
forja-music/musica/    o motor
```

## Mudar o motor

1. `audio bench` antes de mexer.
2. Mude, rode `audio testar` e `audio bench` de novo.
3. `MUDOU` mostra o que saiu diferente. Só use `--aceitar` se a mudança era a intenção e alguém ouviu o resultado.

As músicas do bench ficam em `bench/`: dança, canto e batalha.
