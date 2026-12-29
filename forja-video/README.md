# Forja de vídeo

Monta vídeo a partir de um arquivo de edição. O [Remotion](https://github.com/remotion-dev/remotion) desenha zoom, transições, legendas e textos. O FFmpeg corta, ajusta cor, mistura o som e confere o resultado.

Em outro PC, rode `npm install` nesta pasta. Precisa de Node 20 ou mais novo e do FFmpeg. Na primeira montagem o Remotion baixa um navegador próprio de 132 MB.

O Remotion é grátis para pessoa física e empresa de até 3 funcionários, inclusive para uso comercial. Acima disso a [licença](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) é paga.

## Comandos

```
npm run video -- montar edicao.mjs --rascunho
npm run video -- montar edicao.mjs --de 12 --ate 20 --saida trecho.mp4
npm run video -- som edicao.mjs
npm run video -- quadro edicao.mjs 3.2 14
npm run video -- falas voz.mp3 0 4.2 "HALT! | Toll road!"
npm run video -- folha video.mp4 folha.jpg --de 10 --ate 20 --passo 0.25
npm run video -- conferir video.mp4 --edicao edicao.mjs
```

O vídeo sai em `saida/`, ao lado do arquivo de edição. Os pedaços já montados ficam em `%TEMP%\forja-video`; apagar essa pasta só faz a próxima montagem demorar mais.

## Arquivo de edição

Um `.json`, ou um `.mjs` com `export default`. Tempos em segundos e posições de 0 a 1.

| Campo | O que é |
| --- | --- |
| `largura`, `altura`, `fps`, `lufs` | Padrão 1920, 1080, 60 e -15 |
| `fontes` | `titulo` e `legenda`, com o caminho de cada fonte |
| `planos` | Em ordem. `video`, `de`, `dura`, `velocidade`, `filtro` (FFmpeg, para cor), `volume` (som da própria cena), `vinheta`, `desfoque`. Sem `video`, tela da `cor`. Sem `t`, começa onde o anterior acabou |
| `planos[].camera` | Chaves `[segundo do plano, escala, foco x, foco y]`, com aceleração e freio entre elas |
| `planos[].entrada` | `tipo`: `corte`, `chicote`, `zoom`, `giro`, `flash` ou `fade`. Também `dura`, `lado` (1 ou -1) e `cor` |
| `efeitos` | `tremor`, `soco`, `flash` ou `cores`, com `t`, `forca` e `dura` |
| `textos` | `estilo`: `titulo`, `carimbo`, `etiqueta`, `rolando`, `convite` ou `legal`. Também `x`, `y`, `tamanho`, `cor`, `fundo`, `giro` |
| `imagens` | `arquivo`, `largura`, `x`, `y` e `entrada`: `pancada` ou `fade` |
| `vozes` | `arquivo`, trecho `de` e `ate`, `t` no vídeo e `texto`, que vira legenda. Use `\|` onde a pessoa faz pausa. `cor` por personagem, `sussurro` e `sobe` (0,15 levanta a legenda para não cobrir a barra do jogo) |
| `sons` | `arquivo`, `t`, `volume`, `tom` em semitons, `de`, `dura`, `entra` |
| `musica` | `arquivo`, `volume` e `t`, o segundo em que entra. Abaixa sozinha quando alguém fala |

O tempo das palavras vem das pausas da gravação e do tamanho de cada palavra, com erro pequeno em frase longa sem pausa. Se precisar de mais precisão, o próximo passo é o [WhisperX](https://github.com/m-bain/whisperX).

## Ferramentas comparadas em 28/12/2026

| Ferramenta | Estrelas | Decisão |
| --- | --- | --- |
| [Remotion](https://github.com/remotion-dev/remotion) | 82 mil | Em uso |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | 116 mil | Feito para agentes e com licença Apache 2.0. Pede Node 22 e este PC tem o 20. Primeiro candidato se o Remotion não servir |
| [WhisperX](https://github.com/m-bain/whisperX) | 27 mil | Guardado para tempo exato de palavra |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | 22 mil | Voltado a animação explicativa |
| [MoviePy](https://github.com/Zulko/moviepy) | 15 mil | Não acrescenta ao que o FFmpeg já faz aqui |
| [auto-editor](https://github.com/WyattBlue/auto-editor) | 7 mil | Corta silêncio de gravação longa. Útil para vídeo falado |
| [DaVinci Resolve MCP](https://github.com/samuelgursky/davinci-resolve-mcp) e [Kdenlive](https://github.com/KDE/kdenlive) | 5 e 6 mil | Editor com janela, para decidir depois |
