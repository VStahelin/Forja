# Escrever música em código

```powershell
npm run forge -- audio novo meu-jogo praca_noite
npm run forge -- audio tocar meu-jogo praca_noite
```

A partitura é um arquivo Python que guarda a música na variável `m`:

```python
from musica import Musica, acorde

m = Musica("Praça à noite", bpm=84, compassos=16, compasso="3/4", tom="d dorico", sala="aberto", volume_lufs=-19)
flauta = m.trilha("flauta", "flauta_doce_tenor", camada="melodia", volume=-3, pan=.2, sala=.4)
flauta.toca(1, "a4:2 g4:1 | f4:1.5~ e4:.5 d4:1 |", vezes=8)
harpa = m.trilha("harpa", "harpa", camada="base", volume=-6)
for i, nome in enumerate(["Dm", "C"] * 8):
    harpa.soa(i + 1, acorde(nome, 3), 3, arrasto=.2)
```

## Notação de `toca`

| Escreva | Significa |
| --- | --- |
| `d4:1` | Nota ré da oitava 4, com 1 tempo (semínima). A duração vale até você mudar |
| `eb4` `f#4` | Bemol e sustenido |
| `r:2` | Pausa de 2 tempos |
| `[d3 a3]:2` | Notas juntas |
| `!` `?` `~` | Acento, nota fraca, ligada na próxima: `d4:1!` |
| `\|` | Confere se a conta do compasso fechou, e dá erro se não fechou |

`toca(compasso, texto, forca=.7, oitava=0, vezes=1)`. O primeiro compasso é o 1. Em 6/8, o compasso tem 3 semínimas.

- `soa(compasso, notas, duracao, forca, tempo, arrasto)` toca números de nota (dó central = 60). `arrasto` espalha o acorde como a mão no alaúde.
- `bate(compasso, golpe, "X..x..o.", passo=.25, vezes=1)` é percussão: `X` forte, `x` média, `o` fraca, `.` nada.

## Música que reage à cena

Para cutscene, use `bpm=60`: 1 tempo vale 1 segundo, e cada acento cai no segundo do acontecimento. Anote os tempos num dicionário no topo da partitura. Se a cena mudar, só ele muda.

- `em(segundo, texto, forca, passo=1, tom=0)` toca a partir de um segundo exato, sem barras. `passo=.5` anda no dobro da velocidade, e `tom` transpõe em semitons: o mesmo tema serve para momentos diferentes.
- `golpe(segundo, golpe, forca)` é uma batida só.
- `dinamica((0, -12), (4, 0), (4.1, -60))` muda o volume da trilha entre pares de segundo e dB: cresce, some ou corta seco.

- `m.silencios((18, 19), (27, 31))` cala a música inteira nesses trechos, até o eco. `m.dinamica(...)` faz o mesmo com volume livre.

Para durar meio segundo certo, use `compasso="1/8"`: cada compasso vale 0,5 s.

Som de uma vez só pede `loop=False`. Deixe silêncio antes do golpe mais forte e confira se o volume realmente varia de um momento para o outro. Exemplo: `golpe_sol.py`, no Medieval Runner.

## Música por gatilhos

Melhor que uma faixa inteira quando a cena ainda muda ou espera o jogador: o jogo troca de trecho na hora do acontecimento, e mudar um tempo não pede música nova.

- **Climas**: trechos em laço, um por emoção, todos no mesmo tom e em 60 ou 120 bpm. Cada um tem camadas que entram e saem.
- **Golpes**: uma batida curta com o acontecimento no instante zero. Tocam por cima do clima.
- **Passagens**: subidas que cortam seco no acontecimento, e um compasso que leva do menor ao maior.
- **Silêncio** também é gatilho. Use antes do golpe mais forte.

A tabela fica em `audio/gatilhos/<cutscene>.json`, com `clima`, `liga`, `desliga`, `calar` e `golpe` por segundo. Para ouvir antes de ligar no jogo: `npm run forge -- audio gatilhos <tabela.json> <saida.ogg>`. Exemplo: `abertura.json`, no Medieval Runner.

No Godot, use um `AudioStreamPlayer` com `AudioStreamInteractive` para os climas, com um `AudioStreamSynchronized` por clip quando as camadas mudam, e outro tocador com `AudioStreamPolyphonic` para os golpes.

## Escolhas da música

- `tom`: nota e modo, como `d dorico`. O comando avisa quando uma nota sai da escala. Sair de propósito é permitido.
- `sala`: `seco`, `taverna`, `aberto`, `salao` ou `catedral`.
- `volume_lufs`: -16 para ação, -19 para fundo calmo.
- `tags`: palavras separadas por vírgula, como `"vila, noite, calma"`. Diga lugar, momento e clima: são os filtros da biblioteca no painel. Origem, instrumentos e licença entram sozinhos.
- `camada`: grupos que o jogo liga e desliga. Somadas, as camadas dão exatamente a música inteira.
- `semente`: a mesma partitura com a mesma semente gera o mesmo áudio.

## Como compor bem aqui

1. Comece pela função: onde toca, quanto tempo a pessoa ouve, o que não pode atrapalhar. Fundo pede melodia com pausas.
2. Escreva uma frase de 4 compassos que pergunta e outra que responde. Repita com mudança pequena, e guarde uma parte B.
3. Dê um papel a cada instrumento: grave, ritmo, acorde, melodia. Dois na mesma região se embolam.
4. Varie a força. Tudo em .7 soa máquina.
5. Olhe `instrumentos` antes: cada um tem extensão e jeitos de tocar (`articulacao="curta"` para cordas picadas).
6. Use de 24 a 32 compassos no mínimo. Loop curto cansa.

## Resultado de `tocar`

`OK` passou. `FALHOU` diz o motivo: volume fora do alvo, pico alto, silêncio longo, duração ou emenda errada. O erro na partitura diz a trilha e o compasso.

## No Godot

Ponha as camadas em um `AudioStreamSynchronized` e mude o volume de cada uma: elas têm a mesma duração e seguem juntas. Marque `loop` na importação de cada OGG.

## Suno tocando a sua partitura

Todo `tocar` gera um `.mid`. Com plano pago, o Suno usa esse arquivo como base: veja [suno.md](suno.md#da-partitura-para-o-suno).
