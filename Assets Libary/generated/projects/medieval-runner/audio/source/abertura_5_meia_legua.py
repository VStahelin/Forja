"""Dois soldados cansados na estrada, à noite. O tema quebrado num violoncelo só.

Parte da trilha da abertura: todas em ré menor, a 60 ou 120 batidas, para passar de uma à outra em fusão.
"""
from musica import Musica, acorde

m = Musica("Abertura 5: Meia Légua", bpm=60, compassos=8, tom="d menor", sala="aberto", loop=True, volume_lufs=-20, semente=55,
           tags="abertura, cutscene, sombria, triste, vazia")
cello = m.trilha("violoncelo", "violoncelos", camada="tema", volume=-3, pan=.1, sala=.4)
passo = m.trilha("contrabaixo_pizz", "contrabaixo", volume=-4, pan=-.1, sala=.3, articulacao="pizz")
harpa = m.trilha("harpa", "harpa", volume=-8, pan=-.35, sala=.5)
fundo = m.trilha("violas", "violas", volume=-15, pan=.35, sala=.5)
cello.toca(1, "d3:2~ a3:2 | bb3:3~ a3:1 | f3:4 | r:4 | d3:2~ g3:2 | f3:3~ e3:1 | d3:4 | r:4 |", .6)
passo.toca(1, "d2:2 r:2 | bb1:2 r:2 | f2:2 r:2 | d2:2 a1:2 | g1:2 r:2 | a1:2 r:2 | d2:2 r:2 | d2:2 a1:2 |", .5)
fundo.toca(1, "[f3 a3]:4 | [d3 f3]:4 | [c3 a3]:4 | [d3 a3]:4 | [d3 bb3]:4 | [d3 a3]:4 | [d3 f3]:4 | [d3 a3]:4 |", .45)
harpa.toca(4, "r:1 a4:1 f4:2 | r:4 | r:4 | r:4 | r:1 f4:1 d4:2 |", .4)
